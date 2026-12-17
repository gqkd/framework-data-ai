#!/usr/bin/env python3
"""A tracker that records what it is told: the tests' and the behaviour evals' stand-in for the
board a project declares in `tracker.url` (`src/framework_data_ai/tracker.py`).

It answers the contract's tools over HTTP as the real one does -- JSON-RPC 2.0 `tools/call`, a
batch in an array, a refusal as a result with `isError` -- refuses an argument it does not know,
as the real one does, and appends every call it receives to a JSON-lines log.

    python3 tests/fake_tracker.py --log calls.jsonl --board atlas:b1:lead [--port 0]

prints the address it listens on, `http://127.0.0.1:<port>/api/mcp`, and serves until killed.
`--board <product>:<id>[:lead]` says which board follows a product, and whether the caller is
one of its leads. `--pending <board>:<thread>:<who>` adds a reservation the board asked for.
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# The arguments each tool takes, as the contract's schemas give them.
TOOLS = {
    "get_framework_board": {"repo", "product"},
    "framework_thread_taken": {"boardId", "thread", "who", "branch", "ready", "effects", "title",
                               "needs", "nodes"},
    "framework_thread_ready": {"boardId", "thread"},
    "framework_pending_reservations": {"repo", "mine"},
    "framework_reservation_result": {"boardId", "thread", "ok", "branch", "error"},
    "framework_join": {"join", "repo", "state", "threads", "who"},
    "sync_framework_plan": {"boardId", "generatedAt", "base", "projectStart", "people", "threads",
                            "open", "rows", "activities", "milestones", "edges", "functional",
                            "waiting"},
    "sync_framework_waits": {"boardId", "generatedAt", "waits"},
    "sync_questionnaires": {"boardId", "questionnaires"},
}
REQUIRED = {
    "get_framework_board": {"repo", "product"},
    "framework_thread_taken": {"boardId", "thread", "who"},
    "framework_thread_ready": {"boardId", "thread"},
    "framework_reservation_result": {"boardId", "thread", "ok"},
    "framework_join": {"join", "repo", "state"},
    "sync_framework_plan": {"boardId"},
    "sync_framework_waits": {"boardId", "waits"},
    "sync_questionnaires": {"boardId", "questionnaires"},
}
# The tools the server receives, records and then fails on, tool -> how: "503" and "400", that
# HTTP status for the whole batch; "drop", the connection closed with no answer; "rpc", an error
# of the protocol for the call alone. With `BROKEN_WITH` not empty, only the calls whose arguments
# hold one of its names break. A test sets them and puts them back.
BROKEN: dict = {}
BROKEN_WITH: set = set()
LEAD_ONLY = {"sync_framework_plan", "sync_framework_waits", "sync_questionnaires",
             "framework_join"}


class State:
    def __init__(self, log: Path, boards: dict, pending: list, key: str | None):
        self.log, self.boards, self.pending, self.key = log, boards, pending, key
        self.lock = threading.Lock()

    def record(self, entry: dict) -> None:
        with self.lock, self.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def refusal(text: str) -> dict:
    return {"isError": True, "content": [{"type": "text", "text": text}]}


def ok(data) -> dict:
    return {"structuredContent": data, "content": [{"type": "text", "text": json.dumps(data)}]}


def answer(state: State, name: str, args: dict) -> dict:
    if name not in TOOLS:
        return refusal(f"Errore 404 (not_found): unknown tool {name}")
    unknown = set(args) - TOOLS[name]
    if unknown:
        return refusal(f"Errore 400 (bad_request): unknown arguments {sorted(unknown)}")
    missing = REQUIRED.get(name, set()) - set(args)
    if missing:
        return refusal(f"Errore 400 (bad_request): missing {sorted(missing)}")
    if name == "get_framework_board":
        b = state.boards.get(args["product"])
        return ok({"board": None if b is None else
                   {"id": b["id"], "title": args["product"], "member": True, "lead": b["lead"]}})
    if name in LEAD_ONLY:
        board = next((b for b in state.boards.values() if b["id"] == args.get("boardId")), None)
        if name != "framework_join" and (board is None or not board["lead"]):
            return refusal("Errore 403 (forbidden): only the board's leads")
    if name == "framework_pending_reservations":
        return ok({"pending": state.pending})
    if name in ("sync_framework_waits", "sync_questionnaires", "sync_framework_plan"):
        return ok({"created": 0, "updated": 0, "completed": 0, "notes": [], "toResolve": []})
    return ok({"ok": True})


def handler_for(state: State):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):  # quiet
            pass

        def do_POST(self):
            # As a proxy in front of a real tracker may: urllib's default name is refused before
            # the tracker sees the request (4.18.2), so every test that reaches it checks the name.
            if (self.headers.get("User-Agent") or "").startswith("Python-urllib"):
                data = b"access denied: client refused\n"
                self.send_response(403)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if state.key and self.headers.get("Authorization") != f"Bearer {state.key}":
                self.send_response(401)
                self.end_headers()
                return
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            batch = body if isinstance(body, list) else [body]
            out, hows = [], []
            for msg in batch:
                p = msg.get("params") or {}
                name, args = p.get("name"), p.get("arguments") or {}
                how = BROKEN.get(name) if not BROKEN_WITH or BROKEN_WITH & set(args) else None
                hows.append(how)
                if how == "rpc":
                    state.record({"tool": name, "arguments": args, "error": True})
                    out.append({"jsonrpc": "2.0", "id": msg.get("id"),
                                "error": {"code": -32602, "message": "Invalid params"}})
                    continue
                res = answer(state, name, args)
                state.record({"tool": name, "arguments": args,
                              "error": bool(res.get("isError")) or how is not None})
                out.append({"jsonrpc": "2.0", "id": msg.get("id"), "result": res})
            whole = next((h for h in hows if h in ("503", "400", "drop")), None)
            if whole == "drop":
                self.close_connection = True
                return
            if whole:
                self.send_response(int(whole))
                self.end_headers()
                return
            data = json.dumps(out if isinstance(body, list) else out[0]).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    return H


def start(log: Path, boards: dict, pending: list | None = None, key: str | None = None,
          port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    """A server in a thread of this process: `(server, url)`; `server.shutdown()` stops it."""
    state = State(Path(log), boards, pending or [], key)
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler_for(state))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/api/mcp"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", type=Path, required=True)
    ap.add_argument("--board", action="append", default=[])
    ap.add_argument("--pending", action="append", default=[])
    ap.add_argument("--key")
    ap.add_argument("--port", type=int, default=0)
    a = ap.parse_args(argv)
    boards = {}
    for b in a.board:
        product, bid, *rest = b.split(":")
        boards[product] = {"id": bid, "lead": rest[:1] == ["lead"]}
    pending = [dict(zip(("boardId", "thread", "who"), p.split(":", 2))) for p in a.pending]
    srv, url = start(a.log, boards, pending, a.key, a.port)
    print(url, flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        srv.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
