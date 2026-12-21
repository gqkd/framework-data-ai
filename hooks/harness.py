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
  - `CLAUDECODE=1`, Claude Code's, in its commands (2.1.353; its hooks not looked at);
  - `PI_CODING_AGENT=true`, or `AI_AGENT=pi`, pi's (1.5.2, documented). `AI_AGENT` is compared
    with its value, never read by its presence: Claude Code 2.1.353 sets
    `AI_AGENT=claude-code_<version>_agent`;
  - `CODEX_THREAD_ID`, Codex's, in its commands (0.150.1 and 0.179.0), the same as the
    `session_id` of its hooks; not in the hooks, where Codex is told by the declaration.
- By the declaration `FRAMEWORK_DATA_AI_HARNESS` -- `claude-code`, `codex` or `pi` --, which
  Codex's hook file and pi's extension write in their commands, and which the person writes in
  Codex's configuration for its commands (`shell_environment_policy.set`). Claude Code's
  `hooks/hooks.json` writes none: Claude Code is told by its sign.
A declaration adds a harness and never takes one away: pi declared `codex` stays pi. With the
signs of more than one harness -- a `codex` started from a shell of Claude Code inherits
`CLAUDECODE=1` -- the profile holds only the capabilities they all have, and takes the name of
the most prudent of them. A declaration of a harness the framework does not know counts as one
it does not recognise. With no sign and no declaration the harness is `sconosciuto`, the most
prudent profile.

A RULE AGAINST A MISTAKE, NOT A BOUNDARY. Whoever starts a process sets its environment, and a
variable can be written by hand: the profile keeps a session from doing by mistake what its
harness cannot hold, and the boundary stays the sandbox.

The standard library alone: the hooks beside it and the scripts of `skills/audit/scripts/` load
it by its path with `importlib`, never from `sys.path`, and without registering it as a module --
which is why `Profilo` is a `NamedTuple`, not a dataclass.
"""
from __future__ import annotations

from typing import Mapping, NamedTuple

# The declaration of the harness, where no sign tells it.
DECLARATION = "FRAMEWORK_DATA_AI_HARNESS"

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
                         "approves; never from `codex exec`",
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


def detect(env: Mapping[str, str], payload: object = None) -> Profilo:
    """The profile of the harness whose process has `env`; `payload`, a hook's input, where a
    hook asks."""
    env = env or {}
    found: list[str] = []
    how: list[str] = []
    if env.get("CLAUDECODE") == "1":
        found.append("claude-code")
        how.append("CLAUDECODE=1, Claude Code's sign")
    if _set(env.get("PI_CODING_AGENT")):
        found.append("pi")
        how.append("PI_CODING_AGENT, pi's sign")
    agent = (env.get("AI_AGENT") or "").strip()
    # `pi`, or the shape Claude Code gives its own, `<name>_<version>_...`, should pi take it.
    if agent == "pi" or agent.startswith("pi_"):
        found.append("pi")
        how.append("AI_AGENT=pi, pi's sign")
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
