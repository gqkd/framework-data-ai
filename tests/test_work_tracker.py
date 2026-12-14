"""The tracker as `work.py` and the validator read it (`TRACKER_SINCE`): what the commands tell a fake one,
what they never do, and what the validator says of the declaration.

Run by `tests/selfcheck.py`, or alone: `python3 -m unittest tests/test_work_tracker.py`.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import fake_tracker  # noqa: E402

WORK = ROOT / "skills" / "audit" / "scripts" / "work.py"
VALIDATE = ROOT / "skills" / "audit" / "scripts" / "validate.py"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
KEY = "key-of-the-tests"
# The version that reads `tracker`, and the one before it: read from the validator, never typed.
SINCE = re.search(r'^TRACKER_SINCE = "([^"]+)"', VALIDATE.read_text(encoding="utf-8"),
                  re.M).group(1)
_m, _n, _ = (int(x) for x in SINCE.split("."))
BEFORE = f"{_m}.{_n - 1}.0"


def _answering(body: bytes):
    """A server that answers every request with `body`: a tracker that says something else."""
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/api/mcp"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TrackerOfWork(unittest.TestCase):
    """On a copy of the additive fixture `contribute/team`, pinned and declared as each case asks."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="test-work-tracker-"))
        r = subprocess.run([sys.executable, str(ROOT / "evals" / "fixtures" / "generators" /
                                                "additive.py"), str(cls.tmp / "fx" / "team")],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"additive.py did not build the fixture: {r.stderr[-400:]}")
        cls.fixture = cls.tmp / "fx"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.case = Path(tempfile.mkdtemp(prefix="case-", dir=self.tmp))
        shutil.copytree(self.fixture / "team", self.case / "project")
        shutil.copytree(self.fixture / "remote.git", self.case / "remote.git")
        self.project = self.case / "project"
        self.log = self.case / "calls.jsonl"
        self.server, self.url = fake_tracker.start(
            self.log, {"atlas": {"id": "b1", "lead": True}},
            pending=[{"boardId": "b1", "thread": "atlas-od-012", "who": "maria"}], key=KEY)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    # ── helpers ──
    def git(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(self.project), *args], capture_output=True,
                              text=True, env={**os.environ, **GIT_ENV})

    def declare(self, pin: str = SINCE, tracker: str | None = None, confirm: bool = True) -> None:
        """The main line pinning `pin` and declaring `tracker` (YAML text under the key), pushed."""
        fy = self.project / "framework.yaml"
        fy.write_text(f"framework_version: {pin}\n", encoding="utf-8")
        wy = self.project / ".framework" / "work.yaml"
        text = wy.read_text(encoding="utf-8")
        if tracker is not None:
            text += f"tracker: {tracker}\n"
        wy.write_text(text, encoding="utf-8")
        for args in (("commit", "-qam", "the tracker"), ("push", "-q", "origin", "main")):
            r = self.git(*args)
            self.assertEqual(r.returncode, 0, r.stderr)
        if tracker is not None and confirm:
            # What the person does once they have seen the address: `contribute` asks.
            self.work("tracker", "trust")

    def work(self, *args: str, key: str | None = KEY, root: Path | None = None,
             env: dict | None = None, remote: str | None = None) -> subprocess.CompletedProcess:
        e = {**os.environ, **GIT_ENV, **(env or {})}
        e.pop("FRAMEWORK_TRACKER_KEY", None)
        if key is not None:
            e["FRAMEWORK_TRACKER_KEY"] = key
        return subprocess.run([sys.executable, str(WORK), "--root", str(root or self.project),
                               "--retries", "1", "--pause", "0",
                               *(["--remote", remote] if remote else []), *args],
                              capture_output=True, text=True, env=e)

    def store(self, items: str = "{}") -> None:
        """The digest's state of atlas as this machine's store holds it."""
        state = self.project / "_meta" / "digest" / "state-atlas.yaml"
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(f"items: {items}\n", encoding="utf-8")

    def calls(self) -> list[dict]:
        if not self.log.exists():
            return []
        return [json.loads(x) for x in self.log.read_text(encoding="utf-8").splitlines() if x]

    def sent(self, tool: str) -> list[dict]:
        return [c["arguments"] for c in self.calls() if c["tool"] == tool and not c["error"]]

    def findings(self) -> list[dict]:
        r = subprocess.run([sys.executable, str(VALIDATE), "--root", str(self.project), "--json",
                            "--stale-days", "36500"], capture_output=True, text=True)
        return json.loads(r.stdout)["findings"] if r.stdout.strip() else []

    # ── open ──
    def test_open_tells_the_thread_taken(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        self.store()
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("tracker:", r.stdout)
        self.assertIn("tracker: framework_thread_taken sent", r.stderr)
        [taken] = self.sent("framework_thread_taken")
        self.assertEqual((taken["boardId"], taken["thread"], taken["who"], taken["branch"],
                          taken["needs"], taken["effects"]),
                         ("b1", "atlas-ki-003", "luca", "work/atlas-ki-003", "write", 0))
        self.assertEqual([n["id"] for n in taken["nodes"]], ["KI-003", "KI-005"])
        self.assertTrue(all(n.get("title") for n in taken["nodes"]), taken["nodes"])

    def test_without_the_digest_state_the_elements_leave_by_their_id(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        [taken] = self.sent("framework_thread_taken")
        self.assertEqual(taken["nodes"], [{"id": "KI-003"}, {"id": "KI-005"}])
        self.assertNotIn("title", taken)

    def test_the_main_line_of_another_remote(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        self.store()
        self.assertEqual(self.git("remote", "rename", "origin", "upstream").returncode, 0)
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree",
                      remote="upstream")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        [taken] = self.sent("framework_thread_taken")
        self.assertEqual(taken["branch"], "work/atlas-ki-003")

    def test_an_excluded_item_leaves_by_its_id_alone(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        self.store("{KI-005: {excluded: a security issue}}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        [taken] = self.sent("framework_thread_taken")
        nodes = {n["id"]: n for n in taken["nodes"]}
        self.assertEqual(nodes["KI-005"], {"id": "KI-005"})
        self.assertTrue(nodes["KI-003"].get("title"))
        self.assertNotIn("half written", json.dumps(taken))

    def test_below_the_pin_nothing_is_sent_and_the_key_is_a_wk001(self):
        self.declare(pin=BEFORE, tracker=f"{{url: {self.url}}}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.calls(), [])
        self.assertNotIn("tracker:", r.stderr)
        said = [f["message"] for f in self.findings() if f["code"] == "WK001"]
        self.assertTrue(any(f"`tracker` is read from {SINCE}" in m for m in said), said)

    def test_an_address_refused_sends_nothing_and_is_a_wk004(self):
        self.declare(tracker="{url: 'http://tracker.example/api/mcp'}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.calls(), [])
        self.assertIn("`tracker.url` refused", r.stderr)
        self.assertTrue(any(f["code"] == "WK004" for f in self.findings()))

    def test_the_shape_of_tracker(self):
        for text, code, words in (("not-a-mapping", "WK004", "is a mapping"),
                                  ("{name: x}", "WK004", "gives no `url`"),
                                  (f"{{url: {self.url}, key_env: OTHER}}", "WK001",
                                   "`tracker.key_env`")):
            with self.subTest(text=text):
                wy = self.project / ".framework" / "work.yaml"
                base = wy.read_text(encoding="utf-8").split("tracker:")[0]
                wy.write_text(base + f"tracker: {text}\n", encoding="utf-8")
                (self.project / "framework.yaml").write_text(f"framework_version: {SINCE}\n")
                said = [f["message"] for f in self.findings() if f["code"] == code]
                self.assertTrue(any(words in m for m in said), (code, said))

    def test_without_the_key_nothing_is_sent(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree",
                      key=None)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.calls(), [])
        self.assertIn("FRAMEWORK_TRACKER_KEY is not set", r.stderr)

    def test_a_tracker_that_does_not_answer_changes_nothing(self):
        self.declare(tracker=f"{{url: 'http://127.0.0.1:{_free_port()}/api/mcp'}}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Claimed: KI-003, KI-005.", r.stdout)
        self.assertIn("could not be asked", r.stderr)

    def test_a_wrong_key_is_said_and_changes_nothing(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree",
                      key="not-the-key")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("HTTP 401", r.stderr)

    # ── work.py tracker ──
    def test_the_steps_contribute_tells(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("tracker", "pending", "--who", "maria")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["pending"],
                         [{"boardId": "b1", "thread": "atlas-od-012", "who": "maria"}])
        self.assertEqual(self.sent("framework_pending_reservations")[0]["mine"], True)
        r = self.work("open", "--thread", "atlas-od-012", "--who", "maria", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = self.work("tracker", "reserved", "--thread", "atlas-od-012", "--ok", "--board", "b1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.sent("framework_reservation_result"),
                         [{"boardId": "b1", "thread": "atlas-od-012", "ok": True,
                           "branch": "work/atlas-od-012"}])
        r = self.work("tracker", "reserved", "--thread", "atlas-ki-003", "--error",
                      "taking it wants decide", "--board", "b1")
        self.assertEqual(self.sent("framework_reservation_result")[-1],
                         {"boardId": "b1", "thread": "atlas-ki-003", "ok": False,
                          "error": "taking it wants decide"})
        r = self.work("tracker", "ready", "--thread", "atlas-od-012")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.sent("framework_thread_ready"),
                         [{"boardId": "b1", "thread": "atlas-od-012"}])

    def test_pending_gives_what_can_be_written_into_a_line_and_no_more(self):
        self.server.shutdown()
        self.server.server_close()
        self.server, self.url = fake_tracker.start(
            self.log, {"atlas": {"id": "b1", "lead": True}}, key=KEY, pending=[
                {"boardId": "b1", "thread": "atlas-od-012", "who": "maria", "extra": "x"},
                {"boardId": "b1", "thread": "atlas-od-012; rm -rf ~", "who": "maria"},
                {"boardId": "b1 $(id)", "thread": "atlas-od-004", "who": "maria"},
                {"boardId": "b1", "thread": "atlas-od-004", "who": "luca"}])
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("tracker", "pending", "--who", "maria")
        self.assertEqual(r.returncode, 0, r.stderr)
        # The tracker gave only the key owner's (`mine`): a name it holds otherwise is said, with
        # where the two should agree, and the entry kept under the name given.
        self.assertEqual(json.loads(r.stdout)["pending"],
                         [{"boardId": "b1", "thread": "atlas-od-012", "who": "maria"},
                          {"boardId": "b1", "thread": "atlas-od-004", "who": "maria"}])
        self.assertIn("2 reservation(s) left out", r.stderr)
        self.assertIn("names 'luca' for atlas-od-004", r.stderr)
        self.assertIn("a lead of the board changes", r.stderr)

    def test_an_answer_that_is_not_the_contract_changes_nothing(self):
        for body in (b"not json", b'{"jsonrpc": "2.0", "id": 0, "result": {"structuredContent": '
                                  b'"a string"}}',
                     b'[{"jsonrpc": "2.0", "id": 0, "result": {"structuredContent": [1, 2]}}]'):
            with self.subTest(body=body):
                srv, url = _answering(body)
                try:
                    wy = self.project / ".framework" / "work.yaml"
                    base = wy.read_text(encoding="utf-8").split("tracker:")[0]
                    wy.write_text(base + f"tracker: {{url: {url}}}\n", encoding="utf-8")
                    (self.project / "framework.yaml").write_text(f"framework_version: {SINCE}\n")
                    for args in (("commit", "-qam", "x"), ("push", "-q", "origin", "main")):
                        self.git(*args)
                    self.work("tracker", "trust")
                    r = self.work("tracker", "pending", "--who", "maria")
                    self.assertEqual((r.returncode, json.loads(r.stdout)), (0, {"pending": []}),
                                     r.stderr)
                    r = self.work("tracker", "ready", "--thread", "atlas-od-012")
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertNotIn("Traceback", r.stderr)
                finally:
                    srv.shutdown()
                    srv.server_close()

    def test_an_answer_that_redirects_is_not_followed(self):
        class Redirect(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                self.send_response(307)
                self.send_header("Location", "http://127.0.0.1:9/elsewhere")
                self.end_headers()
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Redirect)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            self.declare(tracker=f"{{url: 'http://127.0.0.1:{srv.server_address[1]}/api/mcp'}}")
            r = self.work("tracker", "ready", "--thread", "atlas-od-012")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("HTTP 307", r.stderr)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_the_requests_name_the_framework(self):
        # urllib's default name is refused by a proxy in front of a tracker; the framework's
        # passes, and the tracker answers (4.18.2).
        seen = []

        class Proxy(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                seen.append(self.headers.get("User-Agent") or "")
                self.send_response(401)
                self.end_headers()
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Proxy)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            self.declare(tracker=f"{{url: 'http://127.0.0.1:{srv.server_address[1]}/api/mcp'}}")
            r = self.work("tracker", "ready", "--thread", "atlas-od-012")
            self.assertEqual(r.returncode, 0, r.stderr)
        finally:
            srv.shutdown()
            srv.server_close()
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
        self.assertTrue(seen, r.stderr)
        self.assertEqual(set(seen), {f"framework-data-ai/{version}"})

    def test_a_refusal_in_plain_text_is_said(self):
        # A proxy refuses in a line of text or a page; the line says it, so the person sees whose
        # refusal it is (4.18.2). A refusal in JSON, the tracker's, adds nothing.
        bodies = iter([b"access denied: client \x1b[31mrefused\n", b"<html><head><title>Blocked"
                       b"</title></head><body>no</body></html>", b'{"error": "x"}'])

        class Proxy(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                data = next(bodies)
                self.send_response(403)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Proxy)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            self.declare(tracker=f"{{url: 'http://127.0.0.1:{srv.server_address[1]}/api/mcp'}}")
            got = []
            for _ in range(3):
                r = self.work("tracker", "ready", "--thread", "atlas-od-012")
                self.assertEqual(r.returncode, 0, r.stderr)
                got.append(r.stderr)
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertIn("HTTP 403 (access denied: client [31mrefused)", got[0])
        self.assertNotIn("\x1b", got[0])
        self.assertIn("HTTP 403 (Blocked)", got[1])
        self.assertIn("HTTP 403", got[2])
        self.assertNotIn("HTTP 403 (", got[2])

    def test_pending_wants_the_person(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("tracker", "pending")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_pending_with_no_tracker_is_an_empty_list(self):
        r = self.work("tracker", "pending", "--who", "maria")
        self.assertEqual((r.returncode, json.loads(r.stdout)), (0, {"pending": []}))
        self.assertEqual(self.calls(), [])

    def test_reserved_says_done_or_refused(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("tracker", "reserved", "--thread", "atlas-od-012", "--board", "b1")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.calls(), [])

    # ── join ──
    def test_a_join_opened_reviewed_and_abandoned(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("join", "--who", "maria")
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-400:])
        r = self.work("tracker", "join-review", "--who", "maria")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = self.work("join", "--abandon", "--who", "maria")
        self.assertEqual(r.returncode, 0, r.stderr)
        told = self.sent("framework_join")
        self.assertEqual([t["state"] for t in told], ["open", "review", "abandoned"])
        self.assertTrue(all(t["join"] == "ricongiungimento-1" and t["who"] == "maria"
                            and t["repo"] for t in told), told)
        # The only branch it merged is a parking branch, which is no thread.
        self.assertTrue(all(t["threads"] == [] for t in told), told)

    def test_a_join_landed(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("join", "--who", "maria")
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-400:])
        copy = self.case / "project--ricongiungimento-1"
        r = self.work("join", "--finish", "--who", "maria", "--review", "full", root=copy)
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-400:])
        r = self.work("join", "--merge", "--who", "maria", root=copy)
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-400:])
        self.assertEqual([t["state"] for t in self.sent("framework_join")], ["open", "landed"])

    def test_doctor_says_the_key_in_a_settings_env(self):
        config = self.case / "claude-config"
        config.mkdir()
        (config / "settings.json").write_text(json.dumps({"env": {"FRAMEWORK_TRACKER_KEY": "x"}}))
        r = self.work("doctor", "--who", "maria", env={"CLAUDE_CONFIG_DIR": str(config)})
        self.assertIn("todo  FRAMEWORK_TRACKER_KEY is set in the `env` of", r.stdout)

    def test_doctor_says_the_tracker_without_calling_it(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        r = self.work("doctor", "--who", "maria")
        self.assertIn(f"the tracker of .framework/work.yaml: {self.url}; confirmed on this "
                      "machine; FRAMEWORK_TRACKER_KEY is set", r.stdout)
        r = self.work("doctor", "--who", "maria", key=None)
        self.assertIn("FRAMEWORK_TRACKER_KEY is not set", r.stdout)
        self.assertEqual(self.calls(), [])
        (self.project / ".git" / "framework-data-ai" / "trust.json").unlink()
        r = self.work("doctor", "--who", "maria")
        self.assertIn("not confirmed on this machine, `work.py tracker trust`", r.stdout)



class Confirmed(TrackerOfWork):
    """The key goes only to the address this clone confirmed."""

    def test_unconfirmed_sends_nothing_until_trusted(self):
        self.declare(tracker=f"{{url: {self.url}}}", confirm=False)
        r = self.work("open", "--thread", "atlas-ki-003", "--who", "luca", "--no-worktree")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("not yet confirmed on this machine", r.stderr)
        self.assertEqual(self.calls(), [])
        r = self.work("tracker", "trust")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(self.url, r.stdout)
        r = self.work("tracker", "ready", "--thread", "atlas-ki-003", "--product", "atlas")
        self.assertEqual(self.sent("framework_thread_ready"),
                         [{"boardId": "b1", "thread": "atlas-ki-003"}])

    def test_an_address_changed_at_a_join_asks_again(self):
        self.declare(tracker=f"{{url: {self.url}}}")
        other = f"http://127.0.0.1:{_free_port()}/api/mcp"
        wy = self.project / ".framework" / "work.yaml"
        wy.write_text(wy.read_text(encoding="utf-8").split("tracker:")[0]
                      + f"tracker: {{url: '{other}'}}\n", encoding="utf-8")
        for args in (("commit", "-qam", "moved"), ("push", "-q", "origin", "main")):
            self.git(*args)
        r = self.work("tracker", "ready", "--thread", "atlas-ki-003", "--product", "atlas")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"declares the tracker at {other}, not at {self.url}", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_since_is_the_validators(self):
        sys.path.insert(0, str(ROOT / "skills" / "audit" / "scripts"))
        import validate
        sys.path.insert(0, str(ROOT / "src"))
        from framework_data_ai import tracker
        self.assertEqual(tracker.SINCE, validate.TRACKER_SINCE)


# The fixture and the helpers are inherited; the cases are not run twice.
for _name in [n for n in dir(TrackerOfWork) if n.startswith("test_")]:
    if _name not in Confirmed.__dict__:
        setattr(Confirmed, _name, None)


if __name__ == "__main__":
    unittest.main()
