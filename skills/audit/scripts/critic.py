#!/usr/bin/env python3
"""The critic outside Claude Code (4.23.0): one pass of `agents/critic.md`, run as a process
with an empty context in the session's own harness, Codex or pi, and kept in the witness's log.

    python3 <framework>/skills/audit/scripts/critic.py --root <repository> --request <file> \
        [--session <id>]
    python3 <framework>/skills/audit/scripts/critic.py --tree before --root <repository> \
        [--session <id>]
    python3 <framework>/skills/audit/scripts/critic.py --tree after <mark> --root <repository> \
        [--session <id>]

WHY. In Claude Code the critic is a subagent, `framework-data-ai:critic`, with Read, Grep and Glob
alone, and the witness's hooks keep its passes (`hooks/witness.py`). Codex and pi give no such
subagent, so outside Claude Code the session follows `agents/reviser.md` with this command in
place of the Agent tool: it launches the critic as a process of the session's harness -- on the
person's provider and model --, with nothing of the session's context, waits for it, and writes
its report in the person's state folder. The request, the file `--request` names, is what the
Agent tool's prompt would be: the plan or the diff, or the path of a file holding it, the root,
and the paths of the framework to read.

WHAT IT RUNS, by the profile of the harness (`hooks/harness.py`):
- Codex: `codex exec` in its read-only sandbox, which is the guarantee that the critic writes
  nothing; every rule of the person's ignored, since a rule `allow` runs a command outside the
  sandbox without asking (G-4); the person's plugins, hooks and apps off, no MCP server and no
  web search, as the critic of Claude Code has none; the approval policy fixed at `never`, so that
  no reviewer of approvals the person configured decides for the critic (decision 3 of 20/12);
  `--strict-config`, so that an option Codex does not know stops it before the model; the body
  of `agents/critic.md` as its developer instructions, a JSON string, which TOML reads as a basic
  string; the request on stdin; the report in the file of `-o`. Tried on Codex 0.150.1 and
  0.179.0, but `approval_policy="never"` under `--strict-config`, tried on 0.179.0 alone.
  `--ignore-user-config` is not given: the person's model and provider stay.
- pi: `pi -p` with the read tools alone, no session kept, no MCP, no extension, no skill, no
  file of the project trusted, the body of `agents/critic.md` appended to its system prompt from
  a file, `AGENTS.md` read as Claude Code's critic reads it; the request as its one message after
  `--`, the form G-6 tried on pi 1.5.2, and stdin closed -- with stdin open `pi -p` waits for ever.
  A request longer than one argument of the command line can hold is refused: the plan or the
  diff goes in a file, which the request names.
- Claude Code: not run -- the subagent is the critic there. A harness the framework does not
  recognise has no critic to launch: refused, and the review did not run.

FAILING CLOSED (decision 3 of 19/12). An option the harness refuses is never taken away, and the
critic never run again without it: `critic.py` exits with an error and says that the external
review did not run. So does a critic that exits with an error, answers nothing, or runs past 20
minutes -- then its whole process group is stopped. A failed run leaves no report.

A CRITIC THAT WRITES DOES NOT COUNT. Before the critic starts `critic.py` takes a fingerprint of
the tree under `--root` -- what `git status --porcelain=v2 -z --untracked-files=all` and `git diff
HEAD --binary` say there, the commit `HEAD` names, and the size and the time of each untracked
file --, and takes it again once the critic has ended, however it ended. Where the two differ the
report is not used: the run is a `failed` one, and the files that changed are said. Nothing is
undone: who changed them -- the critic, or the session meanwhile -- the person looks. The
sandbox in Codex and the read tools in pi are what keep the critic from writing; the fingerprint
is what tells, where they did not. A `--root` that is not a git repository is refused before
anything runs. git runs as `exchange.py` runs it -- no hook, no fsmonitor, no `ext` protocol, and
from 4.24.0 no content filter but git-lfs's own, whatever its driver's name, git-lfs and git never
found in the tree, the `PATH` without its empty and relative entries and those inside the root
or the top of its repository --, with none of the `GIT_*` variables that would point it at
another repository, and takes no optional lock. Ignored files are not in the fingerprint.

THE WITNESS. In the log `hooks/witness.py` keeps for the session, `revisioni/<session>.jsonl` of
the person's state folder, written by the witness's own code: a `launch` line before the critic
starts -- by the session, a critic, `async_launched`, a pass running --, then `done` with a report,
which the witness reads as a pass finished; on any other end -- an error, the limit, the run
interrupted -- a `failed` line, which it reads as a pass neither running nor finished. In Codex
the `Stop` hook sends back once a session that ends while a `critic.py` it started runs, a command
Codex may have left in the background (G-11). Of a run of the critic (`--request`) only a `SIGKILL`
of this command leaves its launch without an end; the launch of a `--tree before` ends with a
`--tree after` of its mark alone, and not with one refused. The session's id is the profile's -- `CODEX_THREAD_ID`, `PI_SESSION_ID` -- or
`--session`; never invented, and a `--session` that is not the id the harness gives this session
is refused.

WHERE IT CANNOT RUN IN CODEX (the owner's D2, A). Out of Codex's sandbox `critic.py` runs on the
request to leave it the person approves; in `codex exec` every such request is refused. There, and
where the person refuses it -- told first, in the TUI, that the review then runs on Codex's
subagent, less isolated --, the critic is a subagent of Codex's, read only by its instructions
alone, and `critic.py` holds its pass
to the tree's fingerprint, inside the sandbox: `--tree before` takes it -- the same fingerprint --,
keeps it in the temporary folder, which the sandbox lets write, never the state folder, and prints
a mark; `--tree after <mark>` takes it again and compares: the same, exit 0, the pass counts;
changed -- or not to be fingerprinted again --, exit 1, the files said, and the pass does not
count until the person has looked at them; nothing is undone. The witness keeps the pass, a kind
of its own, `subagent` -- a subagent, read only as declared --: finished where the tree is the
same, `failed` where it changed. Where the state folder cannot be written, as in `codex exec`, it
says so and goes on: there is no witness, and a pass that counts says it rests on the session's
word alone. The fallback is offered in two cases alone: the refusal before the launch where the
state folder cannot be written -- after the way out of the sandbox, asked of the person first and
`critic.py` run again on it, refused, or where none can be approved --, and an option Codex
refuses before the model; on any other end the review did not run, and `critic.py` is run again
or the person told.

WHAT IT PRINTS. With `--request`, the path of the report and how many objections of each class it
holds, read from the `[class]` marks of the critic's fixed output; its form is not checked, as the
witness does not check it -- a resumption may answer only that it found nothing, and that is a
pass. Exit 0 only with a report that is not empty; 1 where the critic ran and failed; 2 where
nothing was launched. With `--tree`, `before` prints the mark and exits 0; `after` exits 0 where
the tree is as before, 1 where it changed or no `before` kept the mark; 2 where either refused.

Standard library alone, with `hooks/harness.py` and `hooks/witness.py` loaded by their path;
never `exchange.py`, which imports the validator and so PyYAML. The environment of the critic is
the session's but for what `exchange.py` keeps from the code session -- copied below, held equal
by the checks -- less the provider's own, every `CLAUDE_*`, and Codex's mark of a sandbox, which
stays in the environment of a command that left it.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import hashlib
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

FRAMEWORK = Path(__file__).resolve().parents[3]
CRITIC = FRAMEWORK / "agents" / "critic.md"

# The programs to run, where the environment names them: the checks point them at fakes that
# record the call, as `exchange.py` points `claude` (`CLAUDE_VAR`). Else the `PATH`'s.
PROGRAM_VARS = {"codex": "FRAMEWORK_DATA_AI_CODEX", "pi": "FRAMEWORK_DATA_AI_PI"}
# How long a critic may run: then its process group is stopped, and the review did not run.
LIMIT = 20 * 60
# The checks' own, read only where the variable of a fake names the program, and only to shorten
# the limit: never a way to lengthen it.
LIMIT_VAR = "FRAMEWORK_DATA_AI_CRITIC_LIMIT"

# Of `exchange.py`, copied as the guard copies `SAFE_GIT`, since this command imports nothing of
# the framework but the two hooks; a check holds the copies equal. Never passed to the critic:
# the names of `DROPPED_ENV` but the provider's own (`PROVIDER_ENV`), on which the critic runs
# like the session, and the prefixes of the documentation session's messages and children.
DROPPED_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
               "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
               "CLAUDECODE", "CLAUDE_PROJECT_DIR", "CLAUDE_CODE_SESSION_ID", "CLAUDE_PID",
               "FRAMEWORK_TRACKER_KEY")
DROPPED_PREFIXES = ("CLAUDE_CODE_MESSAGING_", "CLAUDE_CODE_CHILD_")
PROVIDER_ENV = DROPPED_ENV[:6]
# And every `CLAUDE_*`: the critic is not Claude Code, and the names `exchange.py` keeps to start
# `claude` (`CLAUDE_KEPT`) are not its -- so the three `CLAUDE_CODE_USE_*` of the provider fall
# too, and of `PROVIDER_ENV` the three `ANTHROPIC_*` stay, which pi reads. And Codex's mark of a
# sandbox with no network, left in the environment of a command that went out of it (G-8): kept,
# the critic's own `codex` would believe the network off. `CODEX_HOME` and the provider's keys
# stay: the critic runs on the person's provider.
CLAUDE_PREFIX = "CLAUDE_"
SANDBOX_MARK = "CODEX_SANDBOX_NETWORK_DISABLED"

# git as `exchange.py` runs it (`SAFE_GIT`), copied, as the guard copies it: no hook, no
# fsmonitor -- a program the repository's configuration names, which `git status` would run --, no
# `ext` protocol. A check holds the copy equal.
SAFE_GIT = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")
# And no content filter but git-lfs's own (4.24.0), as `exchange.py` turns them off: the reader,
# `filters_off`, with its two constants, copied, and a check holds the copies equal. Here the keys
# go to git in its environment (`GIT_CONFIG_COUNT`, `filter_env`), which takes a driver of any
# name, where a command line could not hold one with a `=`; the fingerprint compares the tree
# with itself, so a file under a filter read raw before and after reads the same. And git-lfs,
# the one left on, never a file of the tree's: the `PATH` of its git without the empty and
# relative entries and those inside the root or the top of its repository (`clean_path`, copied
# too, after the review of the diff of 4.24.0).
FILTER_KEYS = r"^filter\..+\.(clean|smudge|process)$"
LFS_COMMANDS = {"clean": "git-lfs clean -- %f", "smudge": "git-lfs smudge -- %f",
                "process": "git-lfs filter-process"}


# The folders of a `PATH` read through their links once a process (`clean_path`), but those on a
# drive of Windows mounted in WSL -- `9p` or `drvfs` in the process's table of mounts, `/` aside
# (`SLOW_MOUNTS`) --, compared by their path alone: read through its links each costs tens of
# milliseconds there, half a second a command with the folders of Windows in the `PATH`
# (measured on 2026-12-22), and a link from there into a worktree is not made by chance.
REAL_FOLDERS: dict[str, str] = {}
SLOW_MOUNTS: list[tuple[str, ...]] = []


def slow_mounts() -> tuple[str, ...]:
    """Where the drives of Windows are mounted in WSL (`SLOW_MOUNTS`), read once a process from
    `/proc/self/mounts` (`mounts_of`); none where it does not read."""
    if not SLOW_MOUNTS:
        try:
            with open("/proc/self/mounts", encoding="utf-8", errors="replace") as f:
                SLOW_MOUNTS.append(mounts_of(f.read()))
        except OSError:
            SLOW_MOUNTS.append(())
    return SLOW_MOUNTS[0]


def mounts_of(table: str) -> tuple[str, ...]:
    """The places of a table of mounts whose file system is `9p` or `drvfs`, `/` never: a root on
    one is read through its links, as any."""
    found = []
    for line in table.splitlines():
        parts = line.split()
        if len(parts) > 2 and parts[2] in ("9p", "drvfs"):
            place = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), parts[1])
            if place != os.sep:
                found.append(place)
    return tuple(found)


def clean_path(value: str | None, *places) -> str:
    """`value`, a `PATH`, without its empty and relative entries, which git and Python read as
    the folder a program runs in, and without those that are, or are inside, one of `places`,
    each compared by its path and read through its links (`REAL_FOLDERS`), one on a drive of
    Windows by its path alone (`slow_mounts`); where none is left, the system's default,
    `os.defpath`, read the same way."""
    tops = ({os.path.realpath(p) for p in places}
            | {os.path.normpath(os.path.abspath(p)) for p in places})

    def inside(path: str, top: str) -> bool:
        return path == top or path.startswith(top.rstrip(os.sep) + os.sep)

    def kept(path: str) -> str:
        out = []
        for entry in path.split(os.pathsep):
            if not entry or not os.path.isabs(entry):
                continue
            plain = os.path.normpath(entry)
            if any(inside(plain, t) for t in tops):
                continue
            if not any(inside(plain, m) for m in slow_mounts()):
                if entry not in REAL_FOLDERS:
                    REAL_FOLDERS[entry] = os.path.realpath(entry)
                if any(inside(REAL_FOLDERS[entry], t) for t in tops):
                    continue
            out.append(entry)
        return os.pathsep.join(out)
    return kept(value or "") or kept(os.defpath)


def filters_off(cwd, env: dict) -> tuple[list[tuple[str, str]], str | None]:
    """The keys, each with its value, that turn off the content filters git would run in `cwd`
    with `env`: for each driver the configuration names in any scope -- the system's, the
    person's, the repository's, a worktree's, the environment's --, its three commands empty
    and `required` false, which a filter turned off and still required would make fail; none
    for a driver whose every command is git-lfs's own (`LFS_COMMANDS`), the last value of each
    key counting, as git reads it. Reading the configuration runs nothing. Or, where git does
    not read it, what git said: no key, and the git that follows is not run."""
    try:
        r = subprocess.run(["git", "-C", str(cwd), *SAFE_GIT, "config", "-z", "--get-regexp",
                            FILTER_KEYS], env=env, capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        return [], f"git does not read its configuration in {cwd}: {e}"
    # 1 with nothing printed: no key matches.
    if r.returncode and not (r.returncode == 1 and not r.stdout):
        said = r.stderr.decode("utf-8", "replace").strip()[:300]
        return [], f"git does not read its configuration in {cwd}: {said or r.returncode}"
    drivers: dict[str, dict[str, str]] = {}
    for entry in r.stdout.split(b"\0"):
        if entry:
            key, _, value = os.fsdecode(entry).partition("\n")
            name, _, command = key[len("filter."):].rpartition(".")
            drivers.setdefault(name, {})[command] = value
    off: list[tuple[str, str]] = []
    for name, commands in drivers.items():
        if any(LFS_COMMANDS[c] != value for c, value in commands.items()):
            off += [(f"filter.{name}.{c}", "") for c in ("clean", "smudge", "process")]
            off.append((f"filter.{name}.required", "false"))
    return off, None

# The command of each harness, before what each run adds.
CODEX = ("exec", "--strict-config", "--sandbox", "read-only", "--ephemeral", "--ignore-rules",
         "--disable", "plugins", "--disable", "hooks", "--disable", "apps",
         "-c", 'web_search="disabled"', "-c", "mcp_servers={}", "-c", 'approval_policy="never"')
PI = ("-p", "--no-session", "--tools", "read,grep,find,ls", "--no-mcp", "-ne", "-ns", "-na")
# The longest string one argument of a command line holds on Linux (`MAX_ARG_STRLEN`), its NUL
# counted: the request to pi, which goes on the command line.
ARGUMENT = 128 * 1024 - 1

# What of the critic's stderr a failed run keeps, the last of it: a diagnosis, never a report.
# Codex's stdout, which repeats the critic's last message, goes nowhere: the report is `-o`'s.
DIAGNOSIS = 48 * 1024
# The fingerprint `--tree before` keeps for `--tree after`, in the temporary folder: digests only,
# never the text of a diff.
TREE_FILE = "framework-data-ai-impronta-"
TREE_MARK = re.compile(r"[0-9a-f]{12}")

# The classes of the critic's fixed output, by the mark that opens an objection, in English and
# in Italian (`agents/critic.md`, *The output, fixed*).
CLASSES = {"substance": ("substance", "sostanza"), "proposal": ("proposal", "proposta"),
           "edge case": ("edge case", "caso limite"),
           "out of scope": ("out of scope", "fuori perimetro")}
MARK = re.compile(r"^\s*[-*]\s*\[([^\]\n]+)\]", re.M)
PREFIX = "critic.py: "
# What a session in Codex is told where `critic.py` cannot run: in Codex's sandbox the person's
# state folder cannot be written and the network is off, so the command runs out of it, on the
# request to leave it that the person approves in the window (G-8); where that cannot be -- in
# `codex exec` every such request is refused --, the critic is a subagent of Codex's (D2). Offered
# in two cases alone (D2 of the plan): the refusal before the launch where the state folder cannot
# be written -- Codex's sandbox --, and an option that protects refused by Codex before the model
# (`REFUSED_OPTION`). Any other end -- the limit, no answer, a signal, a `codex` that does not
# start, any other error -- is a review that did not run: `critic.py` again, or the person told.
# A critic that wrote stops the session.
FALLBACK = ("Where critic.py cannot run in Codex, the critic is a subagent of Codex's, read only "
            "by its instructions alone, held to the tree's fingerprint: `critic.py --tree before "
            "--root <repository>` before its pass, which prints a mark, and `critic.py --tree "
            "after <mark> --root <repository>` after it; where the tree changed the pass does not "
            "count until the person has looked.")
# The order, where the state folder cannot be written -- the session's sandbox, as in the TUI
# (G-13, point 8: run out of it on the person's yes, the critic ran and the tree stayed the same):
# first the way out, asked of the person, and critic.py again; the subagent only where the person
# refuses it -- and then they are told, before its pass, that the review runs on the subagent, less
# isolated (after the review of the final diff, 4.23.0) --, or where no way out can be approved.
OUT_OF_SANDBOX = (": in Codex critic.py runs out of the sandbox. First run it again asking the "
                  "person to leave the sandbox for this command alone (`require_escalated`), "
                  "which they approve in the window; only where they refuse it -- then tell them, "
                  "before the pass, that the review runs on Codex's subagent, less isolated --, "
                  "or where no such request can be approved -- under `codex exec`, or with "
                  "`approval_policy = \"never\"` --, the fallback. " + FALLBACK.rstrip("."))
# An option Codex refuses before the model, read in the stderr of a run with no report: under
# `--strict-config` a value or a field of `-c`, as seen -- on 0.150.1 «unknown configuration field
# `bogus_key_g4` in -c/--config override» and «unknown variant `nonsense`, expected one of
# `disabled`, `cached`, `indexed`, `live`» (G-4), on 0.179.0 «Error loading config.toml: unknown
# variant `nevr`, expected one of `untrusted`, `on-failure`, `on-request`, `granular`, `never`»
# (21/12) --; `unknown field`, the shorter form of the same reader, and clap's `unexpected
# argument`, for a flag a Codex does not know, were not seen in a run.
REFUSED_OPTION = re.compile(r"unknown configuration field|unknown variant|unknown field"
                            r"|unexpected argument")
# Before the model is what Codex says before the header of its session, «OpenAI Codex v<n>» and a
# line of eight dashes (in the strings of 0.179.0): after it the stderr holds the session, the
# commands the critic ran and what they printed -- a grep of this file, say --, never an option
# refused.
HEADER = re.compile(r"(?m)^(?:OpenAI Codex v|-{8}$)")
# Where the end is no option refused: no fallback -- in pi there is none to offer.
AGAIN = (" Run critic.py again, or tell the person that the external review did not run.")
NOT_FALLBACK = " The subagent's fallback is not for this end."


class Refused(Exception):
    """Nothing launched: the reason, said on stderr, exit 2."""


class Stopped(Exception):
    """A signal to stop, while the critic runs."""


class GitFailed(Exception):
    """git did not answer on the tree under review: what it said."""


def hook(name: str):
    """A hook of this checkout of the plugin, loaded by its path and never registered as a
    module, as the hooks load each other."""
    spec = importlib.util.spec_from_file_location(f"framework_data_ai_{name}",
                                                  FRAMEWORK / "hooks" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def child_env(environ) -> dict[str, str]:
    """The environment of the critic: the session's, less what it must not carry."""
    return {k: v for k, v in environ.items()
            if not (k in DROPPED_ENV and k not in PROVIDER_ENV)
            and not k.startswith(DROPPED_PREFIXES) and not k.startswith(CLAUDE_PREFIX)
            and k != SANDBOX_MARK}


def limit(environ, harness: str) -> float:
    """The seconds a critic may run: 20 minutes, shortened only by the checks' variable where a
    fake is named."""
    if not environ.get(PROGRAM_VARS[harness]):
        return LIMIT
    try:
        given = float(environ.get(LIMIT_VAR) or LIMIT)
    except ValueError:
        return LIMIT
    return min(given, LIMIT) if given > 0 else LIMIT


def toml_string(text: str) -> str:
    """`text` as a JSON string that TOML reads as a basic string with the same value: the
    characters outside ASCII kept as they are -- `\\u` escapes of a pair of surrogates are no TOML
    --, and DEL, which JSON leaves and TOML wants escaped, escaped."""
    return json.dumps(text, ensure_ascii=False).replace("\x7f", "\\u007f")


def critic_body() -> str:
    """The instructions of the critic: `agents/critic.md` without its front matter."""
    text = CRITIC.read_text(encoding="utf-8")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end < 0:
            raise Refused(f"{CRITIC} has a front matter that does not close")
        text = text[end + len("\n---\n"):]
    text = text.strip("\n")
    if not text.strip():
        raise Refused(f"{CRITIC} holds no instructions")
    return text + "\n"


def counts(report: str) -> dict[str, int]:
    """How many objections of each class the report holds, by their marks."""
    found = {name: 0 for name in CLASSES}
    for mark in MARK.findall(report):
        mark = " ".join(mark.lower().split())
        for name, words in CLASSES.items():
            if mark in words:
                found[name] += 1
    return found


def reserve(folder: Path) -> tuple[int, Path]:
    """The next number of a run of the session, taken by creating its report alone: past every
    file a run left -- a failed one leaves its output, never its report."""
    taken = [int(p.name.split(".", 1)[0]) for p in folder.iterdir()
             if p.name.split(".", 1)[0].isdigit()]
    n = max(taken, default=0)
    while True:
        n += 1
        path = folder / f"{n}.md"
        try:
            os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
        except FileExistsError:
            continue
        return n, path


def tail(path: Path, lines: int = 5) -> str:
    """The last lines with words of a file, for the message of a failure."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    kept = [x.strip() for x in text.splitlines() if x.strip()][-lines:]
    return " | ".join(kept)[-600:]


def stop_group(proc: subprocess.Popen) -> None:
    """Stop the critic's whole process group -- what it started too --: `SIGTERM`, a few seconds,
    then `SIGKILL`."""
    for sig, wait in ((signal.SIGTERM, 5), (signal.SIGKILL, None)):
        try:
            os.killpg(proc.pid, sig)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            proc.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            pass


def git_env(environ) -> dict[str, str]:
    """The environment of the git `critic.py` runs: no `GIT_*` of the session's, no lock taken
    where git may do without, no question, the C locale."""
    env = {k: v for k, v in environ.items() if not k.startswith("GIT_")}
    env.update({"LC_ALL": "C", "LANG": "C", "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"})
    return env


def filter_env(root: Path, env: dict) -> dict[str, str]:
    """`env`, which `git_env` gave, its `PATH` without the root (`clean_path`), with the keys of
    `filters_off` in git's numbered variables (`GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_<n>`,
    `GIT_CONFIG_VALUE_<n>`): read after the configuration's files, they come last, `git_env`
    having taken out any the session gave. Its configuration not read, `GitFailed`, as git's
    own."""
    env = {**env, "PATH": clean_path(env.get("PATH"), root)}
    off, problem = filters_off(root, env)
    if problem is not None:
        raise GitFailed(problem)
    if not off:
        return env
    env = {**env, "GIT_CONFIG_COUNT": str(len(off))}
    for n, (key, value) in enumerate(off):
        env[f"GIT_CONFIG_KEY_{n}"], env[f"GIT_CONFIG_VALUE_{n}"] = key, value
    return env


def git(root: Path, env: dict, *args: str) -> bytes:
    try:
        r = subprocess.run(["git", *SAFE_GIT, *args], cwd=root, env=env, capture_output=True,
                           stdin=subprocess.DEVNULL)
    except OSError as e:
        raise GitFailed(f"git does not run: {e.strerror or e}") from None
    if r.returncode:
        raise GitFailed(r.stderr.decode("utf-8", "replace").strip()[:300]
                        or f"git {args[0]} exited with {r.returncode}")
    return r.stdout


def fingerprint(root: Path, env: dict) -> dict[tuple[str, str], object]:
    """What the tree under `root` is, by file: its line of `git status`, its part of `git diff`
    against `HEAD` -- the empty tree where there is no commit --, the size and the time of an
    untracked file, and the commit `HEAD` names. With no content filter but git-lfs's own
    (`filter_env`, 4.24.0), read again at every fingerprint, and no folder of the tree's on the
    `PATH` (`clean_path`)."""
    env = filter_env(root, env)
    top = Path(os.fsdecode(git(root, env, "rev-parse", "--show-toplevel").strip()))
    # Nor the top of the repository, where the root is a folder of it: before `status` and
    # `diff`, which run the filters.
    env = {**env, "PATH": clean_path(env.get("PATH"), root, top)}
    try:
        head = git(root, env, "rev-parse", "--verify", "-q", "HEAD").strip()
    except GitFailed:
        head = b""
    base = head or git(root, env, "hash-object", "-t", "tree", "--stdin").strip()
    found: dict[tuple[str, str], object] = {("HEAD", ""): head}
    fields = git(root, env, "status", "--porcelain=v2", "-z", "--untracked-files=all",
                 "--", ".").split(b"\0")
    at = 0
    while at < len(fields):
        line, at = fields[at], at + 1
        if not line:
            continue
        kind = line[:1]
        # Before the path: 8 fields of a change, 9 of a rename -- whose source follows --, 10 of
        # a conflict, one of an untracked or ignored file.
        path = line.split(b" ", {b"1": 8, b"2": 9, b"u": 10}.get(kind, 1))[-1]
        if kind == b"2" and at < len(fields):
            line, at = line + b"\0" + fields[at], at + 1
        name = os.fsdecode(path)
        found[("status", name)] = line
        if kind == b"?":
            try:
                st = os.lstat(top / name)
                found[("untracked", name)] = (st.st_size, st.st_mtime_ns)
            except OSError:
                found[("untracked", name)] = None
    diff = git(root, env, "diff", "--no-ext-diff", "--no-textconv", "--no-color", "--binary",
               base.decode("ascii", "replace"), "--", ".")
    for part in re.split(rb"(?m)^(?=diff --git )", diff):
        if part:
            head_line = part.split(b"\n", 1)[0]
            named = re.match(rb"diff --git a/(.*) b/", head_line)
            found[("diff", os.fsdecode(named.group(1) if named else head_line))] = part
    return found


def digest(found: dict[tuple[str, str], object]) -> dict[str, str | None]:
    """A fingerprint as it is compared and kept: each entry's SHA-256, never a diff's text."""
    out: dict[str, str | None] = {}
    for (kind, name), value in found.items():
        raw = value if isinstance(value, bytes) else json.dumps(value).encode()
        out[f"{kind}\0{name}"] = None if value is None else hashlib.sha256(raw).hexdigest()
    return out


def changed(before: dict, root: Path, env: dict) -> list[str]:
    """The files under the root that changed since the fingerprint `before`, and `HEAD` where a
    commit was made; one line where the fingerprint cannot be taken again, which is a change."""
    try:
        after = digest(fingerprint(root, env))
    except GitFailed as e:
        return [f"(the tree's fingerprint could not be taken again: {e})"]
    return sorted({key.split("\0", 1)[1] or "HEAD" for key in set(before) | set(after)
                   if before.get(key) != after.get(key)})


def moved(job: dict) -> list[str]:
    """What changed under the root since the fingerprint taken before the critic."""
    return changed(job["tree"], job["root"], job["git_env"])


def trim(path: Path, keep: int = DIAGNOSIS) -> None:
    """Keep the last `keep` bytes of a file, from a line's start."""
    try:
        size = path.stat().st_size
        if size <= keep:
            return
        with open(path, "rb") as f:
            f.seek(size - keep)
            last = f.read()
        last = last[last.find(b"\n") + 1:] if b"\n" in last else last
        path.write_bytes(f"[the first {size - len(last)} bytes left out]\n".encode() + last)
    except OSError:
        pass


def parse(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="critic.py",
        description="One pass of the critic (agents/critic.md) as a process of the session's "
                    "harness, Codex or pi, outside Claude Code (4.23.0); the report in the "
                    "person's state folder, the pass in the witness's log.")
    p.add_argument("--root", required=True, help="the repository under review")
    p.add_argument("--request",
                   help="the file holding the request: what the Agent tool's prompt would be")
    p.add_argument("--session", help="the session's id; else the harness's variable")
    p.add_argument("--tree", nargs="+", metavar="WHEN",
                   help="`before`, or `after <mark>`: the fingerprint of the tree around a pass "
                        "of Codex's own subagent, where critic.py cannot run (4.23.0)")
    args = p.parse_args(argv)
    if args.tree is None and not args.request:
        p.error("--request is required, but with --tree")
    if args.tree is not None and (args.request or not (
            args.tree == ["before"] or (len(args.tree) == 2 and args.tree[0] == "after"))):
        p.error("--tree takes `before` or `after <mark>`, and no --request")
    return args


def session_of(args: argparse.Namespace, profile, harness, witness) -> tuple[str, Path]:
    """The session's id and its log: the harness's id, or `--session` where it gives none; a
    `--session` that is not the one the harness gives, no id, or one that is no plain name is
    refused -- for a run of the critic and for `--tree` alike."""
    own = profile.id_sessione
    if args.session and own and args.session != own:
        raise Refused(f"--session {args.session[:80]!r} is not this session's id, which "
                      f"{harness.SESSION_VARIABLE.get(profile.nome)} gives")
    session = args.session or own
    if not session:
        raise Refused(f"no id of this session: {harness.SESSION_VARIABLE.get(profile.nome)} "
                      "is not in the environment, and --session is not given")
    log = witness.log_path(session)
    if log is None:
        raise Refused(f"the session's id {session[:80]!r} is not a plain name")
    return session, log


def prepare(args: argparse.Namespace, environ) -> dict:
    """Everything a launch needs, or `Refused` before anything is written."""
    if os.name == "nt":
        raise Refused("on Windows outside WSL the critic's process group cannot be watched")
    try:
        harness, witness = hook("harness"), hook("witness")
    except (OSError, ImportError, SyntaxError) as e:
        raise Refused(f"hooks/harness.py or hooks/witness.py does not load from {FRAMEWORK} "
                      f"({e})") from None
    profile = harness.detect(environ)
    if profile.nome == "claude-code":
        raise Refused("in Claude Code the critic is the subagent framework-data-ai:critic, "
                      "launched with the Agent tool: critic.py runs it in Codex and in pi")
    if not profile.ha("critico") or profile.nome not in PROGRAM_VARS:
        raise Refused("this session runs in a harness the framework does not recognise, which "
                      "is given the most prudent profile, with no critic to launch"
                      if profile.nome == "sconosciuto" else
                      f"this session runs in {profile.nome}, whose profile has no critic to launch")
    session, log = session_of(args, profile, harness, witness)
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise Refused(f"--root {args.root} is not a folder")
    genv = git_env(environ)
    try:
        tree = digest(fingerprint(root, genv))
    except GitFailed as e:
        raise Refused(f"--root {root} is not in a git repository, or git cannot read it there "
                      f"({e}): the critic's pass is held to the tree's fingerprint") from None
    request = Path(args.request).expanduser()
    try:
        asked = request.read_bytes()
    except OSError as e:
        raise Refused(f"--request {args.request} does not read ({e.strerror or e})") from None
    if not asked.strip():
        raise Refused(f"--request {args.request} is empty")
    try:
        body = critic_body()
    except OSError as e:
        raise Refused(f"{CRITIC} does not read ({e.strerror or e})") from None
    text = None
    if profile.nome == "pi":
        try:
            text = asked.decode("utf-8")
        except UnicodeDecodeError:
            raise Refused(f"--request {args.request} is not UTF-8 text") from None
        if "\0" in text or len(asked) > ARGUMENT:
            raise Refused(f"--request {args.request} is longer than one argument of pi's "
                          f"command line holds ({ARGUMENT} bytes), or not text: write the plan "
                          "or the diff in a file of its own and name its path in the request, "
                          "which the critic reads")
    name = profile.nome
    program = environ.get(PROGRAM_VARS[name]) or shutil.which(name)
    if not program:
        raise Refused(f"`{name}` is not on the PATH")
    return {"harness": name, "session": session, "log": log, "root": root, "request": request,
            "text": text, "body": body, "program": program, "witness": witness,
            "limit": limit(environ, name), "env": child_env(environ), "tree": tree,
            "git_env": genv}


def run(job: dict) -> int:
    """Launch the critic, wait for it, and keep its end in the witness's log."""
    W, log, name = job["witness"], job["log"], job["harness"]
    folder = log.parent / job["session"]
    try:
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        n, report = reserve(folder)
    except OSError as e:
        raise Refused(f"the report's folder {folder} cannot be written ({e.strerror or e})"
                      + (OUT_OF_SANDBOX if name == "codex" else "")) from None
    output = folder / f"{n}.uscita.txt"
    appended = folder / f"{n}.critico.md"
    if name == "codex":
        argv = [job["program"], *CODEX, "-c", "developer_instructions=" + toml_string(job["body"]),
                "-C", str(job["root"]), "-o", str(report), "-"]
    else:
        argv = [job["program"], *PI, "--append-system-prompt", str(appended), "--", job["text"]]
    agent = f"critic-py-{n}-{secrets.token_hex(4)}"
    end = {"e": "failed", "agent": agent, "why": "error"}
    said = ""
    proc = None

    def on_signal(signum, frame):  # noqa: ARG001
        raise Stopped(signum)

    # Caught before the launch is written: from its line on, every way out writes its end.
    caught = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)

    def closing() -> None:
        """From here on a signal is ignored: the stop and the end line are written whole."""
        for s in caught:
            signal.signal(s, signal.SIG_IGN)

    def unchanged() -> bool:
        """Whether the tree under the root is as before the critic; else the end says what
        changed, and the report is not used."""
        nonlocal said
        files = moved(job)
        if not files:
            return True
        end.clear()
        end.update({"e": "failed", "agent": agent, "why": "wrote", "files": files[:50]})
        shown = ", ".join(files[:20]) + (f" and {len(files) - 20} more" if len(files) > 20 else "")
        said = ((f"{said}; and " if said else "")
                + f"the tree under {job['root']} changed while the critic ran: {shown}. Whoever "
                "changed it -- the critic, or the session meanwhile --, its report is not used "
                "and nothing is undone: the session stops here, and the review does not count "
                "until the person has looked at those files")
        return False

    before = {s: signal.signal(s, on_signal) for s in caught}
    code = None
    try:
        W.append(log, {"e": "launch", "use": agent, "by": "session", "kind": "critic",
                       "agent": agent, "status": "async_launched", "via": "critic.py",
                       "harness": name, "report": str(report)})
        if name == "pi":
            appended.write_text(job["body"], encoding="utf-8")
        with open(output, "wb") as out, \
                open(job["request"] if name == "codex" else os.devnull, "rb") as stdin, \
                open(report if name == "pi" else os.devnull, "wb") as answer:
            try:
                proc = subprocess.Popen(argv, cwd=job["root"], env=job["env"], stdin=stdin,
                                        stdout=answer, stderr=out, start_new_session=True)
            except OSError as e:
                end["why"], said = "start", f"`{name}` could not be started: {e}"
                return 1
            try:
                code = proc.wait(timeout=job["limit"])
            except subprocess.TimeoutExpired:
                closing()
                stop_group(proc)
                end["why"] = "limit"
                said = (f"the critic ran past its limit of {span(job['limit'])}, and its "
                        "process group was stopped")
        if not unchanged() or end["why"] == "limit":
            return 1
        text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else ""
        if code != 0:
            end.update(why="error", exit=code)
            said = f"`{name}` exited with {code}: {tail(output) or 'nothing said'}"
            seen = output.read_bytes()[:1 << 20].decode("utf-8", "replace") \
                if name == "codex" and not text.strip() and output.exists() else ""
            if REFUSED_OPTION.search(HEADER.split(seen, 1)[0]):
                end["why"] = "option"
                said = f"`codex` refused an option before the model: {tail(output)}"
            return 1
        if not text.strip():
            end["why"] = "empty"
            said = "the critic answered nothing"
            return 1
        end = {"e": "done", "agent": agent, "how": "critic.py"}
        print(f"{PREFIX}the critic's report is {report} -- "
              + ", ".join(f"{k} {v}" for k, v in counts(text).items()) + ".")
        return 0
    except Stopped as s:
        closing()
        if proc is not None and proc.poll() is None:
            stop_group(proc)
        end["why"] = "interrupted"
        said = (f"critic.py was stopped by signal {s.args[0]}, and the critic's process group "
                "with it")
        if proc is not None:
            unchanged()
        return 1
    except OSError as e:
        said = said or f"{e.strerror or e}: {getattr(e, 'filename', '') or ''}".rstrip(": ")
        return 1
    finally:
        closing()
        W.append(log, end)
        appended.unlink(missing_ok=True)
        if end["e"] == "done":
            output.unlink(missing_ok=True)
        else:
            # A failed run leaves no report: nothing is read as a pass.
            report.unlink(missing_ok=True)
            # Its output stays, empty too: it holds the run's number, never taken again.
            trim(output)
            where = (f" A diagnosis -- the end of {name}'s stderr, not a report -- is in "
                     f"{output}." if output.exists() and output.stat().st_size else "")
            why = end.get("why")
            print(f"{PREFIX}the external review did not run: {said}.{where} critic.py runs "
                  "nothing again by itself, and takes no option away."
                  + (f" {FALLBACK}" if why == "option" else "" if why == "wrote" else
                     AGAIN + (NOT_FALLBACK if name == "codex" else "")),
                  file=sys.stderr)
        for s, h in before.items():
            signal.signal(s, h)


def tree(args: argparse.Namespace, environ) -> int:
    """`--tree before` and `--tree after <mark>`: the fingerprint around a pass of Codex's own
    subagent, where `critic.py` cannot run (D2, A)."""
    if os.name == "nt":
        raise Refused("on Windows outside WSL --tree is not run")
    try:
        harness, W = hook("harness"), hook("witness")
    except (OSError, ImportError, SyntaxError) as e:
        raise Refused(f"hooks/harness.py or hooks/witness.py does not load from {FRAMEWORK} "
                      f"({e})") from None
    profile = harness.detect(environ)
    if profile.nome != "codex":
        raise Refused("--tree holds a pass of Codex's own subagent to the tree's fingerprint, "
                      f"in Codex alone: this session runs in {profile.nome}, where "
                      + ("the critic is the subagent framework-data-ai:critic"
                         if profile.nome == "claude-code" else "critic.py runs the critic"
                         if profile.nome == "pi" else "there is no critic to launch"))
    # The session's id, as for a run of the critic: the pass is the session's, in its log.
    session, log = session_of(args, profile, harness, W)
    root = Path(args.root).expanduser().resolve()
    genv = git_env(environ)
    try:
        keep = Path(tempfile.gettempdir()).resolve()
    except OSError as e:
        raise Refused(f"no temporary folder to keep the fingerprint in ({e})") from None

    def witness(rec: dict) -> bool:
        """The line in the session's log; False, said, where the state folder cannot be
        written."""
        if W.append(log, rec):
            return True
        print(f"{PREFIX}the witness keeps nothing of this pass: its log under "
              f"{W.state_folder()} cannot be written, as in `codex exec`.", file=sys.stderr)
        return False

    if args.tree == ["before"]:
        if not root.is_dir():
            raise Refused(f"--root {args.root} is not a folder")
        # `tempfile` falls back on the current folder where no other can be written: a file of
        # the fingerprint there would change the tree it is of.
        if keep == root or root in keep.parents:
            raise Refused(f"the temporary folder {keep} is inside the tree under review, {root}: "
                          "the fingerprint's file would change it. Give TMPDIR a folder outside "
                          "it")
        try:
            now = digest(fingerprint(root, genv))
        except GitFailed as e:
            raise Refused(f"--root {root} is not in a git repository, or git cannot read it "
                          f"there ({e}): the pass is held to the tree's fingerprint") from None
        mark = secrets.token_hex(6)
        agent = f"critic-subagent-{mark}"
        kept = keep / f"{TREE_FILE}{mark}.json"
        try:
            fd = os.open(kept, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except OSError as e:
            raise Refused(f"the fingerprint cannot be kept in the temporary folder {keep} "
                          f"({e.strerror or e})") from None
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"root": str(root), "session": session, "agent": agent, "tree": now}, f)
        except OSError as e:
            kept.unlink(missing_ok=True)
            raise Refused(f"the fingerprint cannot be kept in the temporary folder {keep} "
                          f"({e.strerror or e})") from None
        witness({"e": "launch", "use": agent, "by": "session", "kind": "subagent",
                 "agent": agent, "status": "async_launched", "via": "critic.py --tree",
                 "read": "declared"})
        print(mark)
        print(f"{PREFIX}the tree under {root} is fingerprinted, mark {mark}: after the "
              f"subagent's pass, `critic.py --tree after {mark} --root {root}`.", file=sys.stderr)
        return 0
    mark = args.tree[1]
    if not TREE_MARK.fullmatch(mark):
        raise Refused(f"{mark[:40]!r} is not a mark `--tree before` prints")
    agent, kept = f"critic-subagent-{mark}", keep / f"{TREE_FILE}{mark}.json"
    try:
        held = json.loads(kept.read_text(encoding="utf-8"))
        before, where, taken = held["tree"], Path(held["root"]), held.get("session")
    except (OSError, ValueError, KeyError, TypeError):
        witness({"e": "failed", "agent": agent, "why": "lost"})
        print(f"{PREFIX}the fingerprint taken before this pass, mark {mark}, is not in {keep}: "
              "the pass cannot be checked, and does not count.", file=sys.stderr)
        return 1
    # A mark of another tree, or of another session, is not this pass's: refused, and nothing
    # written -- never another session's log, as `--session` is never another session's id.
    if where != root:
        raise Refused(f"the mark {mark} is of the tree under {where}, not {root}")
    if taken != session:
        raise Refused(f"the mark {mark} was taken in the session {str(taken)[:80]!r}, not in this "
                      f"one, {session[:80]!r}")
    # The tree that cannot be fingerprinted again -- no folder any more, no repository -- is a
    # tree that changed, as for a run of the critic.
    if not root.is_dir():
        files = [f"(the root {root} is no folder any more)"]
    else:
        files = changed(before, root, genv)
    try:
        kept.unlink(missing_ok=True)
    except OSError:
        pass
    if files:
        witness({"e": "failed", "agent": agent, "why": "wrote", "files": files[:50]})
        shown = ", ".join(files[:20]) + (f" and {len(files) - 20} more" if len(files) > 20 else "")
        print(f"{PREFIX}the tree under {root} changed during the subagent's pass: {shown}. The "
              "pass does not count until the person has looked at those files, and nothing has "
              "been undone: the session stops here.", file=sys.stderr)
        return 1
    kept_by_witness = witness({"e": "done", "agent": agent, "how": "fingerprint"})
    print(f"{PREFIX}the tree under {root} is as before the subagent's pass: the pass counts, a "
          "subagent of Codex's, read only as declared."
          + ("" if kept_by_witness else " It rests on this session's word alone: the witness "
             "does not keep it, its state folder not written here."))
    return 0


def span(seconds: float) -> str:
    """A limit as the message says it."""
    return f"{seconds / 60:g} minutes" if seconds >= 60 else f"{seconds:g} seconds"


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    try:
        if args.tree is not None:
            return tree(args, os.environ)
        job = prepare(args, os.environ)
        return run(job)
    except Refused as e:
        print(f"{PREFIX}{e}. " + ("Nothing is launched: the external review did not run."
                                  if args.tree is None else
                                  "Nothing is compared: the subagent's pass does not count."),
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
