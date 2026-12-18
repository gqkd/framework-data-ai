"""The tracker a project declares, told by the framework's commands what they did (4.18.0).

A team that follows its work on a board outside the repository -- threads as tasks, the waits on
people outside the team, the questionnaires sent to them, the plan -- declares the board's server
in `.framework/work.yaml`:

    tracker:
      url: https://tracker.example/api/mcp

and the commands that change what the board shows tell it, at the end of their own work: `work.py`
when a thread is taken and at each step of a join, `digest.py` with the waits and the plan,
`consult.py` with the questionnaires. The server speaks the Model Context Protocol over HTTP --
JSON-RPC 2.0, `tools/call`, no session, a batch of at most twenty calls -- and the tools are named
by the contract the framework keeps with it (`references/tracker.md`): any server that offers
them so -- a `POST` of a JSON-RPC array, `Accept: application/json`, no `initialize` and no
session -- is a tracker, and the framework names none.

WHY THE COMMANDS AND NOT THE MODEL. A command knows what it did and the payload it has to send;
a model told to relay it can forget, can retype a plan of sixty threads wrong, and does not see
the output of a line the person pasted in a terminal of their own. The command calls, the call
never changes its outcome: a tracker that does not answer, refuses or is not declared is one line
on stderr -- never stdout, which `--json` readers parse -- and the command's exit status is the one
its own work gave. Every call can be repeated without harm, and the tracker only moves forward.

WHAT IT TRUSTS. The declaration is read from the main line the command reads -- `origin/main`, or
`main`, unless the caller names its own, as `work.py` does with its `--remote` and `--main` --,
as the roles are, never from the working tree: a thread's branch could otherwise point the tracker at an address of its choosing,
and whoever checks it out would send their key there. The address is `https`, or `http` to the
machine itself, which is how the tests run a fake one, and an answer that redirects is not
followed: the key would go with it, wherever it pointed. The key is each person's own, in the
environment variable `FRAMEWORK_TRACKER_KEY`, whose name is the framework's and not the project's:
a committed file that named the variable to read could make a command send any secret of the
person's environment to any address. The launched code session does not inherit it
(`exchange.DROPPED_ENV`). Where the project pins a version before 4.18.0 the key `tracker` is a
`WK001`, only text, and nothing is sent. The declaration holds in any mode: a project outside the
additive mode has waits and a plan too, and no threads.

WHAT EACH PERSON CONFIRMS. Reading the main line keeps a thread's branch out; it does not keep out
a join that lands a new address, and the copy of `ci/branches.yml` only reports, after it lands, a
change to `work.yaml` by somebody without `administer`. So the key goes only to the address this
clone confirmed: `trust.json` in the clone's own folder (`local_dir`) holds it, `work.py tracker
trust` writes it once the person has seen it, and an address at the main line that is not the one
confirmed sends nothing, one line naming it. A key sent is not taken back; an address confirmed
twice costs a question.
"""
from __future__ import annotations

import http.client
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from . import pin as _pin
from . import strict_yaml
from .references import canonical_repo

SINCE = "4.18.0"
ENV_KEY = "FRAMEWORK_TRACKER_KEY"
MAIN_LINE = ("origin/main", "main")
WORK = ".framework/work.yaml"
TIMEOUT = 15
BATCH = 20
# The tools only the leads of a board may call: for a person who is not one, they are left out,
# said once, rather than sent and refused.
LEAD_ONLY = frozenset({"sync_framework_plan", "sync_framework_waits", "sync_questionnaires",
                       "framework_join"})
# The tools that take the repository and no board: a join may touch the boards of several
# products, and the reservations are the caller's own on every board.
BY_REPO = frozenset({"framework_join", "framework_pending_reservations"})
LOOPBACK = {"localhost", "127.0.0.1", "::1"}


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60)


def holds(pin) -> bool:
    """Whether 4.18.0's rules hold for a project pinning `pin`: that version or a later one, or
    none that reads -- as `validate.rules_hold` answers for every rule, and by the same reading
    of the value (`pin.triple`, 4.20.0): a `v` in front, which this used to pass over, is no
    version that reads."""
    declared = _pin.triple(pin)
    return declared is None or declared >= _pin.triple(SINCE)


def main_ref(root: Path) -> str | None:
    return next((b for b in MAIN_LINE
                 if _git(root, "rev-parse", "--verify", "-q", f"{b}^{{commit}}").returncode == 0),
                None)


def _prefix(root: Path) -> str:
    r = _git(root, "rev-parse", "--show-prefix")
    return r.stdout.strip() if r.returncode == 0 else ""


def at_main(root: Path, rel: str, base: str | None = None) -> dict:
    """`rel` as the main line holds it -- `base`, where the caller names it --, parsed; empty where
    there is no main line, no such file, or a file that does not parse. `framework.yaml` is read
    by the one reader of the pin (`pin.read`, 4.20.0)."""
    base = base or main_ref(root)
    if base is None:
        return {}
    if rel == _pin.FILE:
        return _pin.read(root, base).project
    r = _git(root, "show", f"{base}:{_prefix(root)}{rel}")
    if r.returncode:
        return {}
    try:
        data = strict_yaml.safe_load(r.stdout) or {}
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def local_dir(root: Path) -> Path:
    """The folder of this clone that is nobody else's: in git's common directory, shared by every
    worktree of the clone, carried by no commit and left alone when a thread's worktree is
    removed. What a person declares for their machine and what a command keeps between two of
    its runs live here."""
    r = _git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    base = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else root / ".git"
    return base / "framework-data-ai"


TRUST = "trust.json"


def trusted(root: Path) -> dict:
    """What this clone's person confirmed: `{"tracker_url": ..., "consult": {<team>: sha256}}`;
    empty where nothing was, or the file does not read."""
    try:
        data = json.loads((local_dir(root) / TRUST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def confirm(root: Path, **values) -> Path:
    """Record what the person confirmed, beside what they confirmed before."""
    data = trusted(root)
    for k, v in values.items():
        if isinstance(v, dict) and isinstance(data.get(k), dict):
            data[k] = {**data[k], **v}
        else:
            data[k] = v
    path = local_dir(root) / TRUST
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path


def declared_url(root: Path, base: str | None = None) -> str | None:
    """The tracker's address the main line declares, or None."""
    declared = at_main(root, WORK, base).get("tracker")
    return str(declared["url"]) if isinstance(declared, dict) and declared.get("url") else None


def repo_slug(root: Path, remote: str = "origin") -> str | None:
    """`owner/name` of the repository, from the remote's address: what the tracker knows it by."""
    r = _git(root, "remote", "get-url", remote)
    if r.returncode or not r.stdout.strip():
        return None
    _host, _, path = canonical_repo(r.stdout.strip()).partition("/")
    return path or None


def valid_url(url) -> str | None:
    """The reason `url` is not an address the framework sends a key to, or None."""
    try:
        parts = urlsplit(str(url))
    except ValueError:
        return "it does not read as an address"
    if parts.scheme == "https" and parts.hostname:
        return None
    if parts.scheme == "http" and (parts.hostname or "") in LOOPBACK:
        return None
    return "only https is accepted, or http to this machine"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """An answer that redirects is not followed: the request carries the key."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def _user_agent() -> str:
    """The name the requests give, `framework-data-ai/<version>` (4.18.2). Without one, urllib
    sends `Python-urllib/<x.y>`, which a proxy in front of a tracker may refuse before the request
    reaches it: every call then fails, while a tracker on the machine itself, as the tests run it,
    answers. The version is the plugin's, from its `plugin.json`; the bare name where it reads none."""
    try:
        meta = json.loads((Path(__file__).resolve().parents[2] / ".claude-plugin" / "plugin.json")
                          .read_text(encoding="utf-8"))
        version = meta.get("version") if isinstance(meta, dict) else None
    except (OSError, ValueError):
        version = None
    if isinstance(version, str) and re.fullmatch(r"[0-9A-Za-z.+-]{1,32}", version):
        return f"framework-data-ai/{version}"
    return "framework-data-ai"


USER_AGENT = _user_agent()


def _said(e: urllib.error.HTTPError) -> str:
    """What a refusal says in plain text, `" (<text>)"`, so that the line shows whose refusal it
    is: a proxy in front of the tracker answers in a line of text or a page, the tracker in JSON,
    which says nothing here. One line of printable characters, at most 80; a page by its title."""
    try:
        raw = e.read(2048) or b""
    except Exception:  # noqa: BLE001 -- a body that cannot be read says nothing
        return ""
    text = raw.decode("utf-8", "replace").strip()
    if not text or text[:1] in "{[":
        return ""
    if text[:1] == "<":
        m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
        text = m.group(1) if m else "an HTML page"
    text = " ".join("".join(c if c.isprintable() else " " for c in text).split())[:80]
    return f" ({text})" if text else ""


@dataclass
class Tracker:
    root: Path
    url: str
    key: str
    repo: str
    err: object = field(default=None, repr=False)
    boards: dict = field(default_factory=dict)
    unasked: set = field(default_factory=set)

    def say(self, text: str) -> None:
        print(f"tracker: {text}", file=self.err or sys.stderr)

    def rpc(self, calls: list[tuple[str, dict]]) -> list[dict]:
        """The calls, in batches of at most twenty, each answered as `{"tool", "ok", "result"}` or
        `{"tool", "ok": False, "error", "answered"}` -- `answered` where the server refused the
        call itself, with an error of the protocol, `isError` or an HTTP 4xx, and not where it
        gave no answer or failed (5xx). A batch the server does not answer fails each of its
        calls with the reason; nothing raises."""
        out: list[dict] = []
        for start in range(0, len(calls), BATCH):
            chunk = calls[start:start + BATCH]
            body = [{"jsonrpc": "2.0", "id": i, "method": "tools/call",
                     "params": {"name": name, "arguments": args}}
                    for i, (name, args) in enumerate(chunk)]
            req = urllib.request.Request(
                self.url, data=json.dumps(body).encode("utf-8"), method="POST",
                headers={"Content-Type": "application/json", "Accept": "application/json",
                         "User-Agent": USER_AGENT, "Authorization": f"Bearer {self.key}"})
            try:
                with _OPENER.open(req, timeout=TIMEOUT) as resp:
                    answer = json.loads(resp.read().decode("utf-8") or "null")
            except urllib.error.HTTPError as e:
                said = _said(e)
                out += [{"tool": n, "ok": False, "error": f"HTTP {e.code}{said}",
                         "answered": 400 <= e.code < 500} for n, _ in chunk]
                continue
            except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException) as e:
                reason = getattr(e, "reason", None) or e
                out += [{"tool": n, "ok": False, "error": f"no answer ({reason})",
                         "answered": False} for n, _ in chunk]
                continue
            answers = answer if isinstance(answer, list) else [answer]
            by_id = {a.get("id"): a for a in answers if isinstance(a, dict)}
            for i, (name, _args) in enumerate(chunk):
                out.append(_outcome(name, by_id.get(i)))
        return out

    def board(self, product: str) -> dict | None:
        """The board that follows `product`, `{id, title, member, lead}`, or None where none does
        or the tracker did not say; asked once per command."""
        if product not in self.boards:
            got = self.rpc([("get_framework_board", {"repo": self.repo, "product": product})])[0]
            if not got["ok"]:
                self.say(f"which board follows {product} could not be asked: {got['error']}")
                self.unasked.add(product)
                self.boards[product] = None
            else:
                res = got["result"]
                b = res.get("board") if isinstance(res, dict) else None
                self.boards[product] = b if isinstance(b, dict) and b.get("id") else None
        return self.boards[product]

    def send(self, calls: list[tuple[str, dict]], product: str | None = None,
             tell: bool = True) -> list[dict]:
        """Send `calls` for `product`: the board's id put in where a tool takes one, the leads'
        tools left out for a person who is not one, one line on stderr for each call -- sent,
        refused, or not sent and why; with `tell` false the lines of the calls sent are the
        caller's to say (`tell`). Returns the outcomes of the calls sent."""
        board = None
        if any(name not in BY_REPO for name, _ in calls):
            if not product:
                self.say("no product given: nothing sent")
                return []
            board = self.board(product)
            if board is None:
                if product not in self.unasked:
                    self.say(f"no board follows {product}: nothing sent")
                return []
        ready: list[tuple[str, dict]] = []
        for name, args in calls:
            if name not in BY_REPO:
                if name in LEAD_ONLY and not board.get("lead"):
                    self.say(f"{name} is for the board's leads: not sent")
                    continue
                args = {"boardId": board["id"], **args}
            ready.append((name, args))
        outcomes = self.rpc(ready)
        if tell:
            self.tell(outcomes)
        return outcomes

    def tell(self, outcomes: list[dict]) -> None:
        """One line on stderr for each call sent: sent, or not sent and why."""
        for o in outcomes:
            self.say(f"{o['tool']} {'sent' if o['ok'] else 'not sent: ' + o['error']}")


def _outcome(name: str, a: dict | None) -> dict:
    if not isinstance(a, dict):
        return {"tool": name, "ok": False, "error": "no answer for this call", "answered": False}
    if "error" in a:
        e = a["error"]
        return {"tool": name, "ok": False, "answered": True,
                "error": str(e.get("message") if isinstance(e, dict) else e)}
    res = a.get("result") or {}
    if res.get("isError"):
        text = " ".join(c.get("text", "") for c in res.get("content") or []
                        if isinstance(c, dict)).strip()
        return {"tool": name, "ok": False, "error": text or "refused", "answered": True}
    data = res.get("structuredContent")
    if data is None:
        for c in res.get("content") or []:
            if isinstance(c, dict) and c.get("type") == "text":
                try:
                    data = json.loads(c.get("text") or "null")
                except ValueError:
                    data = c.get("text")
                break
    return {"tool": name, "ok": True, "result": data}


def connect(root: Path, err=None, quiet: bool = False, base: str | None = None,
            remote: str = "origin") -> Tracker | None:
    """The tracker the main line declares, ready to send; None, said in one line unless `quiet`
    or nothing is declared, where the project declares none, pins a version before 4.18.0, gives
    an address the framework does not send a key to or that this clone has not confirmed, or the
    person has no key."""
    err = err or sys.stderr

    def say(text: str) -> None:
        if not quiet:
            print(f"tracker: {text}", file=err)

    work = at_main(root, WORK, base)
    declared = work.get("tracker")
    if declared is None:
        return None
    pin = at_main(root, "framework.yaml", base).get("framework_version")
    if not holds(pin):
        return None
    if not isinstance(declared, dict) or not declared.get("url"):
        say("`tracker` in work.yaml gives no `url`: nothing sent")
        return None
    why = valid_url(declared["url"])
    if why:
        say(f"`tracker.url` refused, {why}: nothing sent")
        return None
    confirmed = trusted(root).get("tracker_url")
    if str(declared["url"]) != confirmed:
        say(f"the main line declares the tracker at {declared['url']}, "
            + (f"not at {confirmed}, the address confirmed on this machine"
               if confirmed else "an address not yet confirmed on this machine")
            + ": nothing sent. Once the person has seen it, `work.py tracker trust` confirms it")
        return None
    key = os.environ.get(ENV_KEY, "").strip()
    if not key:
        say(f"{ENV_KEY} is not set on this machine: nothing sent")
        return None
    repo = repo_slug(root, remote)
    if not repo:
        say(f"the repository has no `{remote}` to name it by: nothing sent")
        return None
    return Tracker(root=root, url=str(declared["url"]), key=key, repo=repo, err=err)


def notify(root: Path, calls: list[tuple[str, dict]], product: str | None = None,
           err=None, base: str | None = None, remote: str = "origin") -> list[dict]:
    """Connect and send, never raising: what every command calls after its own work."""
    err = err or sys.stderr
    try:
        t = connect(root, err=err, base=base, remote=remote)
        return t.send(calls, product) if t else []
    except Exception as e:  # noqa: BLE001 -- the tracker never changes a command's outcome
        print(f"tracker: not sent ({type(e).__name__}: {e})", file=err)
        return []
