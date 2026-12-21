#!/usr/bin/env python3
"""The profile of the harness a session runs in (4.23.0): Claude Code, Codex, pi, or one the
framework does not recognise, and what the framework may do in it.

WHY. Up to 4.22.2 the framework ran in Claude Code alone: its hooks, the launch of the code
session and the review took Claude Code for granted. From 4.23.0 a session may run in Codex or
in pi as well, and they cannot do the same things: pi has no sandbox of the system around what
it runs, so no code session is launched from it, and a harness the framework does not recognise
is given the most prudent profile. What the framework does is decided by the capabilities of the
profile, never by the harness's name alone.

HOW A HARNESS IS RECOGNISED.
- By the signs a harness puts in the environment by itself:
  - `CLAUDECODE=1`, Claude Code's, in its commands (2.1.353) -- its hooks are not shown to
    carry it, and a hook is told by its file instead (`detect_hook`);
  - `PI_CODING_AGENT=true`, or `AI_AGENT=pi`, pi's (1.5.2, documented). `AI_AGENT` is compared
    with its value, never read by its presence: Claude Code 2.1.353 sets
    `AI_AGENT=claude-code_<version>_agent`;
  - `CODEX_THREAD_ID`, Codex's, in its commands (0.150.1 and 0.179.0), the same as the
    `session_id` of its hooks; not in the hooks, where Codex is told by the hook's argument.
- By the declaration `FRAMEWORK_DATA_AI_HARNESS` -- `claude-code`, `codex` or `pi` --, which the
  person writes in Codex's configuration for its commands (`shell_environment_policy.set`) and
  pi's extension in each of its commands: the commands' declaration (`detect`).
- In a hook, by its file alone (`detect_hook`): Codex's hook file and pi's extension give the
  harness as the hook's argument, `--harness codex` or `--harness pi`; Claude Code's
  `hooks/hooks.json` gives none. A hook never reads the declaration from the variables it
  inherits: a Claude Code started from a shell of Codex would carry `FRAMEWORK_DATA_AI_HARNESS`
  into its hooks, and widen its guard -- where the session started, the folders allowed.
A declaration adds a harness and never takes one away: pi declared `codex` stays pi. With the
signs of more than one harness -- a `codex` started from a shell of Claude Code inherits
`CLAUDECODE=1` -- the profile holds only the capabilities they all have, and takes the name of
the most prudent of them. A declaration of a harness the framework does not know counts as one
it does not recognise. With no sign and no declaration the harness is `sconosciuto`, the most
prudent profile.

A RULE AGAINST A MISTAKE, NOT A BOUNDARY. Whoever starts a process sets its environment, and a
variable can be written by hand: the profile keeps a session from doing by mistake what its
harness cannot hold, and the boundary stays the sandbox.

THE SESSION'S FOLDER OUTSIDE CLAUDE CODE. Claude Code gives a session its scratchpad; Codex and
pi give none. There the framework's is `<tmp>/framework-data-ai-sessione-<harness>-<id>`, which
the start of the session creates (`session_folder`), and which the write guard lets the session
write only as a folder of the person's own, never a link: the temporary folder is shared, and the
name can be told in advance (`held_folder`). The start keeps, in Codex and in pi, a record that
it ran in the session (`start_record_path`), which `work.py doctor` and `status` read.

THE GUARD'S MARK IN CODEX (4.23.0). Codex 0.179.0 runs no hook of a plugin updated since the
person last trusted its hooks -- each fails, "plugin contents changed; hook approval required" --,
and the session goes on without the write guard. So the guard, run in Codex, leaves first a mark
for its session (`leave_mark`), on `apply_patch` and on every command of the model, and in Codex a
command of the framework that writes refuses without a mark of its session from the last five
minutes (`mark_refusal`), after it has read its arguments, action by action. A rule against a
mistake too: it says the guard is off, it does not stop whoever goes round it -- a mark can be
written by hand, under a state folder of anyone's choosing --, and the boundary stays the sandbox.

The standard library alone: the hooks beside it and the scripts of `skills/audit/scripts/` load
it by its path with `importlib`, never from `sys.path`, and without registering it as a module --
which is why `Profilo` is a `NamedTuple`, not a dataclass.
"""
from __future__ import annotations

import os
import re
import stat
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Mapping, NamedTuple

# The declaration of the harness, where no sign tells it: in the commands, the variable; in a hook,
# the argument of its command, never the variable it inherits (`detect_hook`, `hook_declared`).
DECLARATION = "FRAMEWORK_DATA_AI_HARNESS"
HOOK_ARGUMENT = "--harness"

# THE CAPABILITIES, each with who reads it:
# - `lancio_codice`, the launch of the code session (`exchange.py code`);
# - `critico`, a critic with an empty context, outside the session (`critic.py`, the texts);
# - `testimone`, the witness of the review (`hooks/witness.py`, `work.py status`);
# - `guardia`, a block before a write (`work.py doctor`, the commands that write);
# - `gabbia`, a sandbox of the system around what the session runs (`doctor`, the texts);
# - `messaggi`, messages between sessions (the bell);
# - `sessione`, a variable with the session's id (`status`, `critic.py`, the guard's mark);
# - `cartella_sessione`, a folder of the session's own (the guard, the start);
# - `senza_finestra`, a session nobody attends told apart (the start).
CAPABILITIES = ("lancio_codice", "critico", "testimone", "guardia", "gabbia", "messaggi",
                "sessione", "cartella_sessione", "senza_finestra")

# How each harness has each capability it has; one it lacks is not in its row. Codex's
# `guardia` and Claude Code's `gabbia` are measured as well, by the steps that read them: Codex's
# hooks run only where the person trusts them, and Claude Code's sandbox only where its settings
# turn it on -- the profile says what the harness can hold, not that it is held.
HARNESSES: dict[str, dict[str, str]] = {
    "claude-code": {
        "lancio_codice": "`claude -p`, from the session",
        "critico": "a subagent",
        "testimone": "the hooks",
        "guardia": "the hooks",
        "gabbia": "Claude Code's sandbox, where it is configured",
        "messaggi": "between the sessions of the machine",
        "sessione": "CLAUDE_CODE_SESSION_ID; `session_id` in the hooks",
        "cartella_sessione": "Claude Code's scratchpad",
        "senza_finestra": "CLAUDE_CODE_SESSION_ATTENDED=0",
    },
    "codex": {
        "lancio_codice": "`claude -p`, from the TUI, on the way out of the sandbox the person "
                         "approves; never from `codex exec` while its sandbox is on",
        "critico": "a `codex` process",
        "testimone": "`critic.py` and the `Stop` hook",
        "guardia": "the hooks, where the person trusts them",
        "gabbia": "Codex's own",
        "sessione": "CODEX_THREAD_ID in the commands; `session_id` in the hooks",
        "cartella_sessione": "the framework's, in the temporary folder",
    },
    "pi": {
        "critico": "a `pi` process",
        "testimone": "`critic.py` and `agent_before_settle`",
        "guardia": "the framework's extension",
        "sessione": "PI_SESSION_ID",
        "cartella_sessione": "the framework's, in the temporary folder",
        "senza_finestra": "told by the framework's extension",
    },
    # Its session's id, where a command needs one, is given on the command line.
    "sconosciuto": {
        "cartella_sessione": "the framework's, in the temporary folder",
    },
}

# The most prudent first: the name of a profile with the signs of more than one harness.
PRUDENCE = ("sconosciuto", "pi", "codex", "claude-code")

# The variable with the session's id in a harness's commands. In a hook the input's
# `session_id` comes first.
SESSION_VARIABLE = {"claude-code": "CLAUDE_CODE_SESSION_ID", "codex": "CODEX_THREAD_ID",
                    "pi": "PI_SESSION_ID"}


class Profilo(NamedTuple):
    """The harness of a session, as `detect` reads it."""
    nome: str                     # claude-code, codex, pi or sconosciuto
    come: tuple[str, ...]         # how it was recognised: the signs and the declaration read
    capacita: frozenset[str]      # what it can do, of CAPABILITIES
    manca: tuple[str, ...]        # what it cannot, in the order of CAPABILITIES
    id_sessione: str | None       # the session's id, where the harness gives one

    def ha(self, capability: str) -> bool:
        """Whether the profile holds `capability`; a name that is none is an error, never a
        silent no."""
        if capability not in CAPABILITIES:
            raise ValueError(f"{capability!r} is not a capability of the profile")
        return capability in self.capacita


def _set(value: str | None) -> bool:
    """A sign of pi's set: anything but empty, `0` or `false`. A sign that takes capabilities
    away is read widely."""
    return (value or "").strip().lower() not in ("", "0", "false")


def _pi_signs(env: Mapping[str, str]) -> list[str]:
    """How pi's own signs show in `env`, one line for each; none where there is none. Read by
    `detect` and by `mark_refusal` alike, so that the two never tell pi apart otherwise."""
    how = []
    if _set(env.get("PI_CODING_AGENT")):
        how.append("PI_CODING_AGENT, pi's sign")
    agent = (env.get("AI_AGENT") or "").strip()
    # `pi`, or the shape Claude Code gives its own, `<name>_<version>_...`, should pi take it.
    if agent == "pi" or agent.startswith("pi_"):
        how.append("AI_AGENT=pi, pi's sign")
    return how


def detect(env: Mapping[str, str], payload: object = None) -> Profilo:
    """The profile of the harness whose process has `env`; `payload`, a hook's input, where a
    hook asks."""
    env = env or {}
    found: list[str] = []
    how: list[str] = []
    if env.get("CLAUDECODE") == "1":
        found.append("claude-code")
        how.append("CLAUDECODE=1, Claude Code's sign")
    for sign in _pi_signs(env):
        found.append("pi")
        how.append(sign)
    if (env.get("CODEX_THREAD_ID") or "").strip():
        found.append("codex")
        how.append("CODEX_THREAD_ID, Codex's sign")
    declared = (env.get(DECLARATION) or "").strip()
    if declared:
        known = declared in HARNESSES
        found.append(declared if known else "sconosciuto")
        how.append(f"{DECLARATION}={declared}" if known
                   else f"{DECLARATION}={declared[:40]!r}, a harness the framework does not know")
    names = set(found) or {"sconosciuto"}
    if not found:
        how.append("no sign of a harness and no declaration")
    name = next(n for n in PRUDENCE if n in names)
    held = frozenset.intersection(*(frozenset(HARNESSES[n]) for n in names))
    session = None
    if isinstance(payload, dict) and isinstance(payload.get("session_id"), str) \
            and payload["session_id"].strip():
        session = payload["session_id"].strip()
    elif name in SESSION_VARIABLE:
        session = (env.get(SESSION_VARIABLE[name]) or "").strip() or None
    return Profilo(name, tuple(how), held, tuple(c for c in CAPABILITIES if c not in held),
                   session)


def hook_declared(argv: list[str]) -> tuple[str | None, frozenset[str]]:
    """The harness a hook's command declares, `--harness <name>` or `--harness=<name>` among its
    arguments (4.23.0): the declaration to give `detect_hook`, `None` where there is none, and the
    names given. Two that differ declare a harness the profile does not know, the most prudent.
    `hooks/guard.py` keeps a copy, read before this file loads."""
    named: list[str] = []
    for i, word in enumerate(argv):
        if word == HOOK_ARGUMENT and i + 1 < len(argv):
            given = argv[i + 1].strip()
        elif word.startswith(HOOK_ARGUMENT + "="):
            given = word.split("=", 1)[1].strip()
        else:
            continue
        if given and given not in named:
            named.append(given)
    return ("+".join(named) or None), frozenset(named)


def detect_hook(env: Mapping[str, str], payload: object = None,
                declared: str | None = None) -> Profilo:
    """The profile of the harness that runs a hook of the framework (4.23.0): told by the hook's
    file, never by the variables the hook inherits. Codex's hook file and pi's extension give
    their harness as the hook's argument, `--harness codex` or `--harness pi` (`hook_declared`),
    passed here as `declared`; Claude Code's `hooks/hooks.json`, which Claude Code alone reads,
    gives none. So a hook with no declaration is Claude Code's, whatever its environment says:
    the hooks of Claude Code 2.1.353 are not shown to carry `CLAUDECODE` -- its commands do --,
    and a `CODEX_THREAD_ID`, pi's signs or a `FRAMEWORK_DATA_AI_HARNESS` may be inherited -- the
    last, from a shell of Codex or of pi, would widen Claude Code's guard, so `env` is never read
    for it. A declaration the framework does not know is `sconosciuto`. `env` gives the session's
    id where the input has none. `detect` stays the reading of the commands."""
    env = env or {}
    declared = (declared or "").strip()
    if not declared:
        name, how = "claude-code", "no declaration: the hook file of Claude Code, which gives none"
    elif declared in HARNESSES:
        name, how = declared, f"{HOOK_ARGUMENT} {declared}, given by the hook's file"
    else:
        name, how = "sconosciuto", (f"{HOOK_ARGUMENT} {declared[:40]!r}, a harness the "
                                    "framework does not know")
    held = frozenset(HARNESSES[name])
    session = None
    if isinstance(payload, dict) and isinstance(payload.get("session_id"), str) \
            and payload["session_id"].strip():
        session = payload["session_id"].strip()
    elif name in SESSION_VARIABLE:
        session = (env.get(SESSION_VARIABLE[name]) or "").strip() or None
    return Profilo(name, (how,), held, tuple(c for c in CAPABILITIES if c not in held), session)


# A session's id as a name the framework puts in a path: the witness's pattern
# (`hooks/witness.py`, `log_path`). Anything else -- a separator, `..`, a name too long -- names no
# folder and no mark.
PLAIN_ID = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}")


def plain(session: object) -> bool:
    return isinstance(session, str) and PLAIN_ID.fullmatch(session) is not None


# THE SESSION'S FOLDER OUTSIDE CLAUDE CODE, in the temporary folder, by harness and id: created by
# the start of the session, and written by the session as Claude Code's sessions write their
# scratchpad.
SESSION_FOLDER = "framework-data-ai-sessione-"


def session_folder(harness: str, session: object, tmp: str | os.PathLike | None = None
                   ) -> Path | None:
    """`<tmp>/framework-data-ai-sessione-<harness>-<id>`: `tmp` the temporary folder where not
    given; `None` where the harness or the id is no plain name."""
    if not plain(harness) or not plain(session):
        return None
    return Path(tmp if tmp is not None else tempfile.gettempdir()) / \
        f"{SESSION_FOLDER}{harness}-{session}"


def held_folder(path: Path | None) -> bool:
    """Whether `path` is a folder the session may take as its own: a folder, not a link, and, where
    the system has owners, the person's. A name in a shared temporary folder can be taken by
    anyone first: a link put there by another would open the folder it points at."""
    if path is None:
        return False
    try:
        st = os.lstat(path)
    except OSError:
        return False
    if not stat.S_ISDIR(st.st_mode):
        return False
    uid = getattr(os, "getuid", None)
    return uid is None or st.st_uid == uid()


# THE GUARD'S MARK IN CODEX: a file for each session, `<state>/framework-data-ai/guardia/codex-<id>`,
# with the hour the guard last ran there; `<state>` as the witness reads it (`hooks/witness.py`,
# `state_folder`). One for each session, never removed: each is a few bytes.
MARKS = "guardia"
MARK_WINDOW = 5 * 60            # seconds: a mark older than this says nothing
MARK_SKEW = 5                   # seconds: a mark that much ahead of the clock still counts
# What the refusal tells the session (the owner's answer after G-13, 4.23.0): in Codex 0.179.0
# `/hooks` in a session already open shows the hooks «Trusted» and does not clear their failure
# after an update; a new session trusted at its start does. Running the command again is the
# remedy of one case alone, a yes that came after the mark expired (G-13, point 4). Its window,
# «Hooks need review», is read first (after the review of the final diff, 4.23.0): «Trust all and
# continue» trusts every hook new or changed -- another plugin's, a project's `.codex/` -- and
# they run outside the sandbox; «Review hooks» lists each with its Source.
SEE_HOOKS = ("Codex runs the framework's hooks only once the person trusts them, and asks again "
             "after every update of the plugin; `/hooks` in a session already open does not "
             "trust them again (Codex 0.179.0). After an update of the plugin, or where this "
             "session started without trusting them, ask the person to close this session of "
             "Codex, open a new one and choose «Review hooks» at its start: «Trust all and "
             "continue» only where every hook listed is the framework's (Source `Plugin - "
             "framework-data-ai@…`) or one they have looked at. Run the "
             "command again only where this session started with the hooks trusted and the "
             "person's yes came more than 5 minutes after the command was asked, which lets the "
             "mark expire. A command the person runs by hand goes in a normal terminal, outside "
             "Codex -- but `exchange.py code`, which launches nothing from a terminal with no "
             "declaration of the harness.")
# Codex declared with no CODEX_THREAD_ID is a terminal or a script that exports the declaration,
# not a session of Codex: a new session would not give it the variable it lacks (4.23.0).
BY_HAND = ("A command the person runs by hand goes in a normal terminal, without the declaration "
           "of Codex -- but `exchange.py code`, which launches nothing from a terminal with no "
           "declaration of the harness.")


def state_folder(env: Mapping[str, str] | None = None) -> Path:
    """The person's state folder for the framework, as `hooks/witness.py` computes it."""
    env = os.environ if env is None else env
    state = env.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(state) / "framework-data-ai"


def mark_path(session: object, env: Mapping[str, str] | None = None) -> Path | None:
    """The mark of a session of Codex; `None` where its id is no plain name."""
    return state_folder(env) / MARKS / f"codex-{session}" if plain(session) else None


def leave_mark(session: object, env: Mapping[str, str] | None = None,
               now: float | None = None) -> Path:
    """The guard's mark for `session`, with the hour, written whole: the file replaced, never
    half-written. Raises where it cannot be written; the guard judges all the same."""
    path = mark_path(session, env)
    if path is None:
        raise ValueError(f"{str(session)[:40]!r} is no id of a session")
    path.parent.mkdir(parents=True, exist_ok=True)
    hour = datetime.fromtimestamp(time.time() if now is None else now, timezone.utc).isoformat()
    temporary = path.with_name(f".{path.name}.{os.getpid()}")
    try:
        temporary.write_text(hour + "\n", encoding="utf-8")
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except OSError:
            pass
    return path


def mark_age(session: object, env: Mapping[str, str] | None = None,
             now: float | None = None) -> float | None:
    """How many seconds ago the guard last ran in `session`, read from its mark; `None` where
    there is none that reads."""
    path = mark_path(session, env)
    if path is None:
        return None
    try:
        hour = datetime.fromisoformat(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None
    if hour.tzinfo is None:
        return None
    return (time.time() if now is None else now) - hour.timestamp()


# THE RECORD OF A SESSION'S START, in Codex and in pi (4.23.0): a file for each session,
# `<state>/framework-data-ai/avvii/<harness>-<id>.json`, which the start of the session
# (`hooks/session_start.py`) writes whole each time it runs there -- a resumption, a reload, a
# fork rewrite it --, wherever the session started; `work.py doctor` and `status` read it. It says
# that the framework's hooks ran in that session -- in Codex, that the person trusts them --, with
# which plugin and where. Its fields, every one written each time: `harness` and `session`, as in
# its name; `version`, the plugin's, from its `plugin.json`, `null` where it does not read; `at`,
# the hour of the start, ISO 8601 in UTC; `source`, the input's `source` as the harness gave it,
# `null` where it gave none; `plugin_root`, the folder of the plugin that ran; `started_in`, the
# folder the session started in; `project`, the folder of the framework's documentation it started
# in, `null` where it started outside one. One for each session, never removed: each is a few
# hundred bytes.
STARTS = "avvii"


def start_record_path(harness: object, session: object,
                      env: Mapping[str, str] | None = None) -> Path | None:
    """The record of the start of a session; `None` where the harness or the id is no plain
    name."""
    if not plain(harness) or not plain(session):
        return None
    return state_folder(env) / STARTS / f"{harness}-{session}.json"


def leave_start_record(harness: str, session: str, fields: Mapping[str, object],
                       env: Mapping[str, str] | None = None) -> Path:
    """The record of the start of a session, written whole, as `leave_mark` writes a mark: the
    fields given, with `harness` and `session`. Raises where it cannot be written."""
    import json
    path = start_record_path(harness, session, env)
    if path is None:
        raise ValueError(f"{str(harness)[:40]!r}, {str(session)[:40]!r} name no record")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}")
    try:
        temporary.write_text(json.dumps({"harness": harness, "session": session, **fields})
                             + "\n", encoding="utf-8")
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except OSError:
            pass
    return path


def start_record(harness: object, session: object,
                 env: Mapping[str, str] | None = None) -> dict | None:
    """The record of the start of a session, as written; `None` where there is none that reads
    as an object."""
    import json
    path = start_record_path(harness, session, env)
    if path is None:
        return None
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return record if isinstance(record, dict) else None


def mark_refusal(env: Mapping[str, str], action: str, now: float | None = None) -> str | None:
    """Why `action`, a command of the framework that writes, refuses here; `None` where it may
    write. Wherever Codex shows -- its `CODEX_THREAD_ID`, or the declaration `codex` --, whatever
    else the environment holds: with `CODEX_THREAD_ID`, where its session has a mark of the guard
    from the last five minutes; Codex told by the declaration alone has no session to look in,
    and refuses. Decided on the signs, not on the profile's name: a declaration the framework
    does not know beside Codex's thread makes the profile `sconosciuto`, and the check holds all
    the same; a declaration of pi or of Claude Code never takes Codex away. Not where pi's own
    sign is: there the guard is pi's extension. Claude Code has no such check: there the guard
    is the hook that runs."""
    env = env or {}
    thread = (env.get("CODEX_THREAD_ID") or "").strip()
    if _pi_signs(env) or not (thread or (env.get(DECLARATION) or "").strip() == "codex"):
        return None
    if not thread:
        return (f"{action} writes, and this session declares Codex ({DECLARATION}=codex) with no "
                "CODEX_THREAD_ID, the variable Codex gives the commands of its sessions: there is "
                "no session in which to look for the mark of the framework's guard, and in Codex "
                "a command of the framework that writes runs only once the guard has run in its "
                f"session. {BY_HAND} Nothing was written.")
    age = mark_age(thread, env, now)
    if age is not None and -MARK_SKEW <= age <= MARK_WINDOW:
        return None
    return (f"{action} writes, and in Codex a command of the framework that writes runs only once "
            "the framework's guard has run in its session: there is no mark of the guard from "
            f"the last {MARK_WINDOW // 60} minutes for this session (CODEX_THREAD_ID). "
            f"{SEE_HOOKS} Nothing was written.")
