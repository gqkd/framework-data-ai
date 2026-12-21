#!/usr/bin/env python3
"""The witness of the review (4.19.0): hooks that keep, outside the model, the passes of the
critic that actually finished, and send back whoever is about to answer before them.

WHY. That the critic ran was said, until this version, by the reviser alone -- the agent whose
work it checks --, and the log of the review is written by the reviser too, the critic having no
Write. On 2026-12-13 a reviser launched its critic in the background and answered before the
report: the answer arrived with no review, and nothing in the framework noticed. A rule in a
text is advisory; a hook is not.

WHAT IT DOES. It refuses no launch: a harness may launch every subagent in the background, and
a refusal would leave the critic unlaunched. What it holds is that nobody answers before their
critic.
- `PostToolUse` of `Agent`: a launch of `framework-data-ai:critic`, of `framework-data-ai:reviser`,
  or of an agent whose prompt names `agents/critic.md` -- the fallback of the preamble -- is a
  line of the log: who launched it (the session, or the subagent's `agent_id`), what, its
  `agentId`, and its status. `completed` is a pass finished; `async_launched` a pass running.
  Where the launch finished, the one who launched it reads a line with the result: for a
  reviser, how many passes of the critic finished for it.
- `PostToolUse` of `SubagentHandback`, and `SubagentStop`: the agent that hands back its report,
  or stops, has finished; a pass running becomes a pass finished.
- `PreToolUse` of `Agent`, from the plugin's 4.20.0: the start of a launch it watches, the same
  matching as the line of the launch, a line of its own, `start`, with the hour, its
  `tool_use_id`, who launched it and what. Of a reviser in the foreground nothing else is written
  until it has finished; from the start `work.py status` says it running, and for how long. It
  refuses nothing and says nothing: no output, whatever the log.
- `PreToolUse` of `SubagentHandback`, and `SubagentStop`, of the reviser: if a critic it launched
  is still running, it is sent back to wait for the report; if no pass of its own finished and the
  first line of its answer does not begin with `nessun critico` -- the fixed sign
  `agents/reviser.md` has it write, in every language, with the reason, when it legitimately
  launched none --, it is sent back to launch it, or to say why. Each of the two once per
  reviser, so that no reviser is shut in a loop.
- `Stop` of the session: if a critic or a reviser it launched is still running, it is sent back
  once per agent to wait for the report -- the case of `claude -p`, where the session ended
  before its reviser.

OUTSIDE CLAUDE CODE (4.23.0). There the critic is `skills/audit/scripts/critic.py`, a process of
the session's harness, which writes its own lines in the same log, with the witness's code: the
launch, a pass running, then `done` with a report, or `failed` -- an error, its limit of 20
minutes, the run interrupted --, a pass neither running nor finished. In Codex this hook runs on
the `Stop` of the session, declared by the argument of its command in `hooks/codex.json`
(`--harness codex`, `hooks/harness.py`) -- never by a `FRAMEWORK_DATA_AI_HARNESS` it inherits,
the commands' declaration --, and sends back once a session that ends
while a `critic.py` it started runs: Codex may leave a long command in the background (G-11).
Codex wants JSON from a hook that exits 0: where there is nothing to say it prints `{}`, which
Codex takes for nothing (G-1). In Claude Code the output stays as it was. Where `critic.py` cannot
run in Codex, the critic is Codex's own subagent, and `critic.py --tree` writes its pass, of a kind
of its own, `subagent`: finished where the tree is as before it, `failed` where it changed.

WHERE THE LOG IS. In the framework's state folder, the one `exchange.py` keeps its launches in
(`state_folder()`), one file per session: `revisioni/<session_id>.jsonl`. Outside every
repository -- nothing in the git folder of a code repository, which `exchange.py` watches -- and
outside what the launched code session may write: the log is written by the code of the hooks,
not by the model it accounts for. A line is appended, never rewritten; a launch seen twice, by
two copies of the plugin, counts once, by its `tool_use_id`.

WHAT IT NEVER DOES. It never stops anybody on a log it could not write: where the folder cannot
be written it says so on stderr and lets everything through, since a log with nothing in it
would otherwise read as a reviser with no pass. It runs no git and no network, reads nothing of
the repository, and has the standard library alone, run isolated (`python3 -I`). An input it
cannot read lets everything through, and so does an error of its own. It does not check that
the critic's text has its fixed shape: its closing line has no fixed words, and a resumption may
answer only "nothing found".
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys
from pathlib import Path

CRITIC = "framework-data-ai:critic"
REVISER = "framework-data-ai:reviser"
FALLBACK_MARK = "agents/critic.md"
SIGN = "nessun critico"
# `subagent` from 4.23.0: in Codex, where `critic.py` cannot run, a pass of Codex's own subagent,
# read only as declared, which `critic.py --tree` holds to the tree's fingerprint.
WATCHED = ("critic", "fallback", "reviser", "subagent")
PASSES = ("critic", "fallback", "subagent")
SUBAGENT_AGENT = "critic-subagent-"
PREFIX = "The framework's review witness: "
# What Codex takes for nothing from a hook that exits 0 (4.23.0).
NOTHING = {}


def declared_codex(argv: list[str]) -> bool:
    """Whether Codex runs this hook: its hook file declares the harness as the argument of the
    command, `--harness codex`, since nothing of Codex's own reaches a hook (4.23.0) -- never the
    variable `FRAMEWORK_DATA_AI_HARNESS`, which a hook of Claude Code may inherit from a shell of
    Codex. Read by the profile's `hook_declared`, `hooks/harness.py`, loaded by its path; where it
    does not load, not Codex."""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location(
            "framework_data_ai_harness", Path(__file__).resolve().parent / "harness.py")
        harness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(harness)
        return "codex" in harness.hook_declared(argv)[1]
    except Exception:  # noqa: BLE001 -- the witness never stops anybody on its own error
        return False


def state_folder() -> Path:
    """The person's state folder for the framework, as `exchange.py` computes it."""
    state = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(state) / "framework-data-ai"


def log_path(session: object) -> Path | None:
    """The log of a session, or None where its id is not a plain name."""
    if not isinstance(session, str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}",
                                                         session):
        return None
    return state_folder() / "revisioni" / f"{session}.jsonl"


def read(path: Path | None) -> list[dict]:
    if path is None:
        return []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict):
            out.append(rec)
    return out


def append(path: Path | None, rec: dict) -> bool:
    """Append one line; False, said on stderr, where it cannot be written."""
    if path is None:
        return False
    rec = {"t": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **rec}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return True
    except OSError as e:
        print(f"witness: the review's log could not be written ({path}: {e.strerror or e}); "
              "it lets everything through", file=sys.stderr)
        return False


def kind_of(tool_input: object) -> str | None:
    """critic, reviser or fallback, for a launch the witness watches; None otherwise."""
    if not isinstance(tool_input, dict):
        return None
    sub = tool_input.get("subagent_type")
    if sub == CRITIC:
        return "critic"
    if sub == REVISER:
        return "reviser"
    prompt = tool_input.get("prompt")
    if isinstance(prompt, str) and FALLBACK_MARK in prompt:
        return "fallback"
    return None


class Log:
    """What the lines of a session's log say, read once. `starts`, the start of each launch by its
    `tool_use_id` (4.20.0), read by `work.py status` alone: the rules below read the launches.
    `failed`, from 4.23.0, the agents of `critic.py` that ended with no report: a pass neither
    running nor finished."""

    def __init__(self, records: list[dict]):
        self.starts: dict[str, dict] = {}
        self.launches: dict[str, dict] = {}
        self.done: set[str] = set()
        self.failed: dict[str, dict] = {}
        self.sent: set[tuple[str, str]] = set()
        self.handed: set[str] = set()
        for rec in records:
            e = rec.get("e")
            if e == "launch" and isinstance(rec.get("use"), str) \
                    and rec["use"] not in self.launches:
                self.launches[rec["use"]] = rec
            elif e == "start" and isinstance(rec.get("use"), str) \
                    and rec["use"] not in self.starts:
                self.starts[rec["use"]] = rec
            elif e == "done" and isinstance(rec.get("agent"), str):
                self.done.add(rec["agent"])
            elif e == "failed" and isinstance(rec.get("agent"), str):
                self.failed.setdefault(rec["agent"], rec)
            elif e == "sent_back":
                who = str(rec.get("agent"))
                self.sent.add((who, str(rec.get("why"))))
                for about in rec.get("about") or []:
                    self.sent.add((who, f"{rec.get('why')}:{about}"))
            elif e == "handback" and isinstance(rec.get("agent"), str):
                self.handed.add(rec["agent"])

    def finished(self, launch: dict) -> bool:
        return launch.get("status") == "completed" or launch.get("agent") in self.done

    def ended(self, launch: dict) -> bool:
        """A launch that ended with no report, not finished (4.23.0)."""
        return launch.get("agent") in self.failed and not self.finished(launch)

    def pending(self, launch: dict) -> bool:
        """A launch in the background with no end yet, good or not."""
        return launch.get("status") == "async_launched" and not self.finished(launch) \
            and not self.ended(launch)

    def by(self, caller: str, kinds: tuple[str, ...]) -> list[dict]:
        return [x for x in self.launches.values()
                if x.get("by") == caller and x.get("kind") in kinds]

    def passes(self, caller: str) -> list[dict]:
        return [x for x in self.by(caller, PASSES) if self.finished(x)]

    def running(self, caller: str, kinds: tuple[str, ...]) -> list[dict]:
        return [x for x in self.by(caller, kinds)
                if self.pending(x) and isinstance(x.get("agent"), str)]


def first_line(text: object) -> str:
    """The first line with words, markdown marks taken off its start."""
    if not isinstance(text, str):
        return ""
    for line in text.splitlines():
        line = line.strip().lstrip("#>*_-` ").strip()
        if line:
            return line
    return ""


def reviser_check(path: Path | None, log: Log, reviser: str, answer: object) -> str | None:
    """The reason to send a reviser back, written in the log first; None lets it answer."""
    running = log.running(reviser, PASSES)
    if running:
        ids = [x["agent"] for x in running]
        if all((reviser, f"running:{i}") in log.sent for i in ids):
            return None
        if not append(path, {"e": "sent_back", "agent": reviser, "why": "running",
                             "about": ids}):
            return None
        return (f"{PREFIX}the critic you launched ({', '.join(ids)}) has not finished. Wait for "
                "its report before you answer: an answer before it is not a reviewed one.")
    if log.passes(reviser) or first_line(answer).lower().startswith(SIGN):
        return None
    if (reviser, "no_pass") in log.sent:
        return None
    if not append(path, {"e": "sent_back", "agent": reviser, "why": "no_pass"}):
        return None
    return (f"{PREFIX}no pass of the critic you launched has finished. Launch "
            "framework-data-ai:critic and wait for its report, or begin the first line of your "
            f"answer with `{SIGN}` and say why you launched none.")


def on_pre_agent(data: dict, path: Path | None) -> None:
    """The start of a launch the witness watches, written before the agent runs: never a refusal,
    never an output. Once per `tool_use_id`, as the launch."""
    kind = kind_of(data.get("tool_input"))
    use = data.get("tool_use_id")
    if kind is None or not isinstance(use, str) or path is None:
        return None
    if use in Log(read(path)).starts:
        return None
    tool_input = data.get("tool_input")
    caller = data.get("agent_id") if isinstance(data.get("agent_id"), str) else "session"
    append(path, {"e": "start", "use": use, "by": caller, "by_type": data.get("agent_type"),
                  "kind": kind, "background": bool(tool_input.get("run_in_background"))})
    return None


def on_post_agent(data: dict, path: Path | None) -> dict | None:
    kind = kind_of(data.get("tool_input"))
    resp = data.get("tool_response")
    use = data.get("tool_use_id")
    if kind is None or not isinstance(resp, dict) or not isinstance(use, str):
        return None
    caller = data.get("agent_id") if isinstance(data.get("agent_id"), str) else "session"
    agent = resp.get("agentId") if isinstance(resp.get("agentId"), str) else None
    status = resp.get("status") if isinstance(resp.get("status"), str) else None
    log = Log(read(path))
    if use in log.launches:
        return None
    rec = {"e": "launch", "use": use, "by": caller, "by_type": data.get("agent_type"),
           "kind": kind, "agent": agent, "status": status,
           "ms": resp.get("totalDurationMs"), "tokens": resp.get("totalTokens")}
    if not append(path, rec) or status != "completed":
        return None
    if kind == "reviser":
        n = len(log.passes(agent or ""))
        line = f"{PREFIX}{n} pass{'es' if n != 1 else ''} of the critic finished for this reviser."
        if n == 0:
            line += (" Its answer is not a reviewed one, unless its first line begins with "
                     f"`{SIGN}` and says why.")
    else:
        line = f"{PREFIX}one pass of the critic finished."
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": line}}


def on_handback(data: dict, path: Path | None, before: bool) -> dict | None:
    agent = data.get("agent_id")
    if not isinstance(agent, str) or path is None:
        return None
    tool_input = data.get("tool_input") if isinstance(data.get("tool_input"), dict) else {}
    if before:
        if data.get("agent_type") != REVISER:
            return None
        reason = reviser_check(path, Log(read(path)), agent, tool_input.get("message"))
        if reason:
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                           "permissionDecision": "deny",
                                           "permissionDecisionReason": reason}}
        # Let through, it is handed back now: its stop, which reads only the closing text and not
        # the report, is not checked again -- whether or not the event after the handback comes
        # before that stop.
        append(path, {"e": "handback", "agent": agent, "agent_type": data.get("agent_type")})
        return None
    if path.exists() or data.get("agent_type") in (CRITIC, REVISER):
        append(path, {"e": "handback", "agent": agent, "agent_type": data.get("agent_type")})
        append(path, {"e": "done", "agent": agent, "how": "handback"})
    return None


def on_subagent_stop(data: dict, path: Path | None) -> dict | None:
    agent = data.get("agent_id")
    agent_type = data.get("agent_type")
    if not isinstance(agent, str) or path is None \
            or not (path.exists() or agent_type in (CRITIC, REVISER)):
        return None
    log = Log(read(path))
    reason = None
    if agent_type == REVISER and agent not in log.handed and not data.get("stop_hook_active"):
        reason = reviser_check(path, log, agent, data.get("last_assistant_message"))
    if reason:
        # Sent back, it goes on working: not done, so that its session still waits for it.
        return {"decision": "block", "reason": reason}
    if agent not in log.done:
        append(path, {"e": "done", "agent": agent, "how": "stop"})
    return None


def on_stop(data: dict, path: Path | None) -> dict | None:
    if isinstance(data.get("agent_id"), str) or path is None or not path.exists() \
            or data.get("stop_hook_active"):
        return None
    log = Log(read(path))
    fresh = [x for x in log.running("session", WATCHED)
             if ("session", f"running:{x['agent']}") not in log.sent]
    if not fresh:
        return None
    if not append(path, {"e": "sent_back", "agent": "session", "why": "running",
                         "about": [x["agent"] for x in fresh]}):
        return None
    what = ", ".join(f"{x.get('kind')} {x['agent']}" for x in fresh)
    # A pass of Codex's subagent ends only with `critic.py --tree after <mark>`, the mark in the
    # agent's name `critic.py` gives it (`critic-subagent-<mark>`).
    marks = [x["agent"][len(SUBAGENT_AGENT):] for x in fresh
             if x.get("kind") == "subagent" and x["agent"].startswith(SUBAGENT_AGENT)]
    return {"decision": "block",
            "reason": (f"{PREFIX}what you launched in the background ({what}) has not finished. "
                       "Wait for its report before you answer: an answer before it is not a "
                       "reviewed one."
                       + (" Once Codex's subagent has answered, end its pass with `critic.py "
                          "--tree after <mark> --root <repository>`, mark "
                          + ", ".join(marks) + "." if marks else ""))}


def main(argv: list[str] | None = None) -> int:
    codex = declared_codex(sys.argv[1:] if argv is None else argv)
    try:
        out = answer()
    except Exception as e:  # noqa: BLE001 -- the witness never stops anybody on its own error
        print(f"witness: {type(e).__name__}: {e}; it lets everything through", file=sys.stderr)
        out = None
    if out:
        print(json.dumps(out))
    elif codex:
        print(json.dumps(NOTHING))
    return 0


def answer() -> dict | None:
    """What the hook answers for the input on stdin; None to say nothing."""
    try:
        data = json.load(sys.stdin)
    except Exception:  # noqa: BLE001 -- an input it cannot read lets everything through
        return None
    if not isinstance(data, dict):
        return None
    try:
        event = data.get("hook_event_name")
        tool = data.get("tool_name")
        path = log_path(data.get("session_id"))
        if event == "PreToolUse" and tool == "Agent":
            out = on_pre_agent(data, path)
        elif event == "PostToolUse" and tool == "Agent":
            out = on_post_agent(data, path)
        elif event == "PreToolUse" and tool == "SubagentHandback":
            out = on_handback(data, path, before=True)
        elif event == "PostToolUse" and tool == "SubagentHandback":
            out = on_handback(data, path, before=False)
        elif event == "SubagentStop":
            out = on_subagent_stop(data, path)
        elif event == "Stop":
            out = on_stop(data, path)
        else:
            out = None
    except Exception as e:  # noqa: BLE001 -- the witness never stops anybody on its own error
        print(f"witness: {type(e).__name__}: {e}; it lets everything through", file=sys.stderr)
        return None
    return out


if __name__ == "__main__":
    sys.exit(main())
