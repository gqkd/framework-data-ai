#!/usr/bin/env python3
"""The SessionStart hook: in a project of the framework, the plugin's version against the latest
release and the version the project pins; in one in the additive mode, also the to-do in a few
lines.

A plugin's hooks run in every session of everyone who has the plugin enabled, so this one first
looks -- outside Claude Code once it has left the session's folder and the record of its start,
below --, with the standard library alone, above the folder the session started in, for a
`framework.yaml` with a `framework_version:` line or for `.framework/work.yaml`, and leaves at once,
saying nothing, where there is neither: a missing dependency of the scripts must not print a line
in every session of every project, nor a `framework.yaml` of another tool bring the plugin's
versions, and a question about them, into a project that is not the framework's. Nor where the
folder's repository is of another shape than a main checkout -- its `.git` a folder, not a link,
with no `commondir` -- or a true worktree of a main checkout that is itself the framework's, read
from the files as the write guard reads them (4.16.0): a code worktree where a session wrote those
files, or rewrote the entry of `.git/worktrees/` it points at, is not a project of the framework,
and nothing of the documentation runs there. A folder with them and no `.git` above it is one, as
before. Nor in the code session `exchange.py code` launches, which carries its mark: it needs
neither the versions nor the to-do, and the hook runs nothing there.

Three harnesses (the plugin's 4.23.0). Which harness runs the hook its file says
(`hooks/harness.py`, `detect_hook`): Codex's hook file and pi's extension declare theirs as the
argument of the hook's command, `--harness codex` or `--harness pi`, and only so -- never the
variable `FRAMEWORK_DATA_AI_HARNESS` the hook inherits, which a `claude` started from a shell of
Codex carries --; Claude Code's `hooks/hooks.json` declares none, and with none the hook is Claude
Code's and does what it did, whatever the variables it inherits say -- where `hooks/harness.py`
does not load too. Each harness its own:
- where the session started: `CLAUDE_PROJECT_DIR` in Claude Code; anywhere else the input's
  `cwd`, never a `CLAUDE_PROJECT_DIR` a `codex` inherited from a shell of Claude Code;
- who attends it: Claude Code's `CLAUDE_CODE_SESSION_ATTENDED=0`; in pi the extension's
  `FRAMEWORK_DATA_AI_ATTENDED=0`, with no interface; Codex says nothing, and its session counts as
  attended;
- the `source` of a start that asks: Codex's are Claude Code's; pi's `reload`, `resume` and
  `fork` put the versions back without asking, `startup` and `new` ask;
- where the plugin comes from, the latest release and the road to it: Claude Code's records;
  Codex's copy in its cache,
  `<CODEX_HOME>/plugins/cache/<marketplace>/framework-data-ai/<version>/`, and the marketplace's
  source in its `config.toml`; pi's packages in the `settings.json` of its
  folder -- a checkout read in place, or a git source at a tag --; never a file of credentials;
- the data folder that keeps the latest release: `CLAUDE_PLUGIN_DATA`; Codex's `PLUGIN_DATA`, or
  its `CLAUDE_PLUGIN_DATA`; pi's `<state>/framework-data-ai/dati-plugin/`.
Outside Claude Code it says, in a project of the framework, a few lines more, only where they
are needed: the framework's root in clear where the commands are not given `CLAUDE_PLUGIN_ROOT`
-- in Codex read from `shell_environment_policy.set` of its `config.toml`, which goes stale with
every update, Codex's cache having a folder for each version, with the line to put there --; the
session's folder (`hooks/harness.py`, `session_folder`), created, and the folders of the same
harness last used more than seven days before taken away, only the person's own, never a link;
in Codex, the trust of the hooks, which Codex 0.179.0 asks again after every update and gives
only at the start of a new session (G-13). The session's folder, and in Codex and in pi the record of the start (`hooks/harness.py`,
`start_record_path`), which `work.py doctor` and `status` read, it leaves wherever the session
started, a project of the framework or not, saying nothing outside one: the write guard lets the
session write its folder wherever it works, and `doctor` tells a session whose hooks did not run
from one started elsewhere. In Codex what it says stays under
the 2,500 tokens or so Codex puts in the context: the to-do, said last, is cut where it would go
over, and says so.

The three versions. The plugin's is its `plugin.json`. The latest release is the highest
`v<x>.<y>.<z>` tag where the plugin comes from, read with `git ls-remote --tags` at most once a
day -- the day it was tried and the last answer kept in `CLAUDE_PLUGIN_DATA`, and nothing read
where there is no such folder -- with a short time limit, no terminal, and git's and ssh's prompts
turned off; a credential helper that is another system's program, as Git Credential Manager from
Windows under WSL, does not see those variables and may still open a window for a private source
with no password in its URL. When it cannot be read it says so and uses the last answer kept.
From 4.16.0 the git the hook runs itself has no hook, fsmonitor or `ext` protocol (`SAFE_GIT`, as
`exchange.py` runs it), and `ls-remote` with a URL in the data folder, made first, git climbing to
no repository above it, so that no repository's configuration says what it runs; `todo.py` runs
its own. From 4.23.0 a token in the URL of the source is never among the arguments of a process:
`ls-remote` is given the source without its user part, and git the user and the token of an http
or https URL through a credential helper of its environment, which takes the place of those of
its configuration, a user with no token through its configuration from its environment, the
person's helpers asked for the password; a source whose URL has a query or a fragment is not read,
and the start says so (`url_tags`). The mode and the pin
are read as the to-do reads them: the main line's `.framework/work.yaml` and, in the mode, its
`framework.yaml` -- `origin/main`, or `main` where there is none --; the checkout's where the main
line does not read, and the checkout's pin outside the mode. A plugin older than the latest
release, or than the pin -- said more strongly, since there the problems are certain --, is said
first, with the commands of the way it was installed: from a marketplace added by URL, copied into
the cache; from a local folder that is a git checkout, read in place, and from one that is not, as
from a URL; for one session with `--plugin-dir`, no commands. The person is asked to accept it
when the session starts -- `source` `startup`, none that reads, or any value but the four that
follow --: on a resumption, a `/clear`, a compaction or a fork the versions are put back in the
context without asking. Where Claude Code says nobody is there to answer -- as under `claude -p`
--, nobody is asked: the agent says it at the top of its final answer.

The versions a plugin supports (4.19.0). Its texts carry the rules of the two latest minor
versions, its own and the one before -- a plugin 4.19.x those of 4.18.0 and later --: the branches
of older pins are dropped where a text is written again. A project that pins a version older than
that floor is told so, as a plugin behind is, asked the same way: adopt a recent version, or use the
plugin at the tag of the version pinned, a checkout of its own read in place. A pin that does not
read is not older than anything: the texts read it as the newest.

The pin, read as every other reader reads it (4.20.0). The scripts read `framework_version` with
YAML and take it for a version where it is a string of three numbers and nothing else
(`src/framework_data_ai/pin.py`); this hook, on the standard library alone, reads the line. Up to
4.19.x it took the three numbers a value began with, so that `4.19.0-rc1` was 4.19.0 here and no
version for the validator, which gave the project every rule while this hook compared it as 4.19.0.
Now the line has to hold the three numbers and nothing after them but a comment -- between
quotes or not, with spaces around --, and where the file says the key twice the last line is the
one read, as YAML reads it. What does not read is no version, and the line on the versions says
what is written and that it is read so. A line is not YAML: a file that does not parse somewhere
else stops the scripts and still reads here, and a pin written in a form of YAML that is not this
line -- the key between quotes, a block scalar, a tag -- reads there and is no version here.

Where the mode is declared and the pin is the version that brought it or later, or none, it runs
`todo.py --summary` and prints what it says; where that fails it prints one line saying so, and
where to look, and where the versions cannot be compared it says so in one line and goes on to the
to-do. Whatever it prints Claude Code puts in the session's context. It never stops a session: it
always exits 0. Its time limits -- the release, the main line, the to-do -- add up to less than
the 120 seconds `hooks.json` gives it.
"""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import time
import types
from datetime import date, datetime, timezone
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

PLUGIN = "framework-data-ai"
MODE = re.compile(r"^mode:[ \t]*['\"]?additive['\"]?[ \t]*(?:#.*)?$", re.M)
# The whole line, as YAML and then `pin.triple` read it (4.20.0): three numbers and nothing else,
# between quotes of one kind -- spaces or tabs inside them left out, a comment right after them --
# or bare, where a comment needs a space before it. A tab outside the quotes is not YAML.
PIN = re.compile(r"^framework_version: +(?:(['\"])[ \t]*(\d+)\.(\d+)\.(\d+)[ \t]*\1 *(?:#.*)?"
                 r"|(\d+)\.(\d+)\.(\d+)(?: +#.*)? *)\r?$")
# What makes a `framework.yaml` the framework's: the line `start` always writes, whatever its value.
MARK = re.compile(r"^framework_version:", re.M)
RELEASE = re.compile(r"\trefs/tags/v(\d+)\.(\d+)\.(\d+)(?:\^\{\})?$", re.M)
# The first version that knows the mode: a project pinned below it is not in it, whatever its
# `work.yaml` says, and a plugin updated before the adoption must not speak for it.
SINCE = (4, 9, 0)
MAIN_LINE = ("origin/main", "main")   # as `todo.py` reads it, by its defaults
# The mark of the code session `exchange.py code` launches (4.14.0), where the hook does nothing.
LAUNCHED = "FRAMEWORK_DATA_AI_TRANCHE"
# git as `exchange.py` runs it (`SAFE_GIT`): no hook, no fsmonitor, no `ext` protocol (4.16.0).
SAFE_GIT = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")
AGAIN = ("resume", "clear", "compact", "fork")
# Set by Claude Code to `0` in a session nobody attends, as under `claude -p` (seen with 2.1.317;
# its documentation does not name it). Missing, or with another value, the session counts as
# attended and the person is asked: a change of name brings the question back, not silence.
ALONE = ("CLAUDE_CODE_SESSION_ATTENDED", "0")
# THE OTHER HARNESSES (4.23.0). pi's `source`s that put the versions back without asking -- its
# others, `startup` and `new`, ask --, and the sign pi's extension gives a session with no
# interface (`-p`, json, rpc). Codex gives none, and its `source`s are Claude Code's.
AGAIN_PI = ("reload", "resume", "fork")
ATTENDED = ("FRAMEWORK_DATA_AI_ATTENDED", "0")
# Codex puts about 2,500 tokens of a SessionStart hook's text in the context (its documentation):
# what this hook says there stays under this many characters, a token of it -- English, paths,
# ids -- being three characters or more.
CODEX_BUDGET = 7000
# The session's folders outside Claude Code last used more than this many days before are taken
# away at a start of the same harness.
SWEEP_DAYS = 7
RELEASE_TAG = re.compile(r"v\d+\.\d+\.\d+")
RELEASE_SECONDS = 8
MAIN_SECONDS = 5                      # the main line's two files, together
TODO_SECONDS = 90
KEPT = "latest-release.json"          # in CLAUDE_PLUGIN_DATA
# The prompts turned off: git's terminal and askpass, ssh's askpass, Git Credential Manager's
# window where it reads these variables. With no terminal either (`start_new_session`), ssh cannot
# ask for a passphrase or a host key, and fails instead.
QUIET = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "", "SSH_ASKPASS": "",
         "SSH_ASKPASS_REQUIRE": "never", "GCM_INTERACTIVE": "never"}


def marked(folder: Path) -> bool:
    """A folder with `.framework/work.yaml`, or with a `framework.yaml` that has a
    `framework_version:` line."""
    return (folder / ".framework" / "work.yaml").is_file() \
        or bool(MARK.search(read(folder / "framework.yaml")))


_LOADED: dict = {}


def _beside(name: str):
    """A file of the hooks beside this one, loaded by its path, once, never from `sys.path`."""
    if name not in _LOADED:
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"framework_data_ai_{name}",
                                                      Path(__file__).with_name(f"{name}.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _LOADED[name] = module
    return _LOADED[name]


def shapes():
    """The write guard, beside this hook, for how it reads a repository's shape from its files:
    one function decides for both, and the guard, like this hook, uses the standard library
    alone."""
    return _beside("guard")


def _harness():
    """The profile of the harness, `hooks/harness.py`, beside this hook (4.23.0)."""
    return _beside("harness")


def documentation(start: Path) -> Path | None:
    """The folder with a `framework.yaml` that has a `framework_version:` line, or with
    `.framework/work.yaml`, up to the top of the repository that holds `start`; and only where
    that repository is a main checkout, or a true worktree whose main checkout holds the same
    folder marked so -- a documentation may sit in a folder of its repository --, read from the
    files (4.16.0). A folder marked so with no `.git` above it is one."""
    for folder in (start, *start.parents):
        if marked(folder):
            break
        if (folder / ".git").exists():
            return None
    else:
        return None
    repo = next((r for r in (folder, *folder.parents) if (r / ".git").exists()), None)
    if repo is None:
        return folder
    guard = shapes()
    if guard.main_git(repo) is not None:
        return folder
    tree = guard.true_worktree(repo)
    return folder if tree is not None and marked(tree[0] / folder.relative_to(repo)) else None


def read(path: Path) -> str:
    """The file's text, a byte order mark dropped -- an editor may save one, and YAML ignores
    it --; `""` where it does not read."""
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return ""


def pin_line(text: str) -> str | None:
    """The last line of the file that begins with `framework_version:`, which is the one YAML
    keeps where the key is written twice; None where there is none."""
    lines = [line for line in text.split("\n") if MARK.match(line)]
    return lines[-1] if lines else None


def version(text: str) -> tuple[int, ...] | None:
    """The version that line pins: three numbers and nothing after them, or None -- no version
    that reads, as for every other reader of the pin (4.20.0)."""
    line = pin_line(text)
    m = PIN.match(line) if line is not None else None
    return tuple(int(n) for n in m.groups()[1:] if n is not None) if m else None


def written(text: str) -> str:
    """What the line says where it does not read as a version, to be shown: `""` where there is
    no line, or it reads."""
    line = pin_line(text)
    if line is None or PIN.match(line):
        return ""
    return line.partition(":")[2].strip()[:40]


def shown(v: tuple[int, ...] | None) -> str:
    return ".".join(map(str, v)) if v else "?"


def main_line(root: Path) -> tuple[str, str, str] | None:
    """The main line, and its `.framework/work.yaml` and `framework.yaml` beside `root`, each `""`
    where it holds no such file; None where there is no main line here, or it does not read in
    time."""
    until = time.monotonic() + MAIN_SECONDS

    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *SAFE_GIT, "-C", str(root), *args], capture_output=True,
                              text=True,
                              stdin=subprocess.DEVNULL,
                              timeout=max(0.1, until - time.monotonic()))
    try:
        base = next((b for b in MAIN_LINE
                     if git("rev-parse", "--verify", "-q", f"{b}^{{commit}}").returncode == 0),
                    None)
        if base is None:
            return None
        work, pinned = (git("show", f"{base}:./{f}") for f in (".framework/work.yaml",
                                                                 "framework.yaml"))
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None
    return (base, work.stdout.lstrip(chr(0xFEFF)) if work.returncode == 0 else "",
            pinned.stdout.lstrip(chr(0xFEFF)) if pinned.returncode == 0 else "")


def project(root: Path) -> tuple[bool, tuple[int, ...] | None, str, str]:
    """Whether the project is in the additive mode, the version it pins, where that was read --
    as the to-do reads them --, and what is written there where it does not read as a version."""
    line = main_line(root)
    if line is not None and MODE.search(line[1]):
        return True, version(line[2]), f"on {line[0]}", written(line[2])
    mode = line is None and bool(MODE.search(read(root / ".framework" / "work.yaml")))
    text = read(root / "framework.yaml")
    return mode, version(text), "in this checkout", written(text)


def plugins_root() -> Path:
    """Where Claude Code keeps its records of plugins and marketplaces."""
    if os.environ.get("CLAUDE_CODE_PLUGIN_CACHE_DIR"):
        return Path(os.environ["CLAUDE_CODE_PLUGIN_CACHE_DIR"])
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "plugins"


def installed(here: Path) -> tuple[str, str, dict]:
    """How this copy was loaded -- `inline`, `folder`, `remote` or `unknown` --, the name of its
    marketplace, and the marketplace's record. Not by the kind of source the record writes
    alone: by where this copy sits against it. Read in place, it is `folder` when its folder is
    the top of a git checkout, and `remote` otherwise."""
    data = os.environ.get("CLAUDE_PLUGIN_DATA") or ""
    if data and Path(data).name.endswith("-inline"):
        return "inline", "", {}
    try:
        known = json.loads((plugins_root() / "known_marketplaces.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        known = {}
    for name, record in (known.items() if isinstance(known, dict) else ()):
        if not isinstance(record, dict) or not isinstance(record.get("installLocation"), str):
            continue
        try:
            place = Path(record["installLocation"]).expanduser().resolve()
            if place.is_file():
                place = place.parent
            if (place == here or place in here.parents) and not (
                    plugins_root().resolve() in place.parents):
                return ("folder" if (here / ".git").exists() else "remote"), name, record
            if (plugins_root() / "cache" / name).resolve() in here.parents:
                return "remote", name, record
        except (OSError, RuntimeError):
            continue
    return "unknown", "", {}


def git_env(outside: Path | None = None, config: tuple[tuple[str, str], ...] = (),
            secret: tuple[tuple[str, str], ...] = ()) -> dict[str, str]:
    """The environment `quiet` runs git with: the prompts of `QUIET` turned off; `outside`, git
    climbing to no repository above its parent; `config`, the keys and values git takes through
    its environment, and `secret`, the variables the credential helper of `url_tags` reads, given
    to that git alone (4.23.0)."""
    env = {**os.environ, **QUIET}
    if outside is not None:
        env["GIT_CEILING_DIRECTORIES"] = str(outside.parent)
    env.update(config_env(env, config))
    env.update(secret)
    return env


def quiet(call: list[str], outside: Path | None = None,
          config: tuple[tuple[str, str], ...] = (),
          secret: tuple[tuple[str, str], ...] = ()) -> str:
    """What `call` writes, run with no terminal and the prompts of `QUIET` turned off, its whole
    process group stopped at the time limit; `""` where it fails. `outside`: the folder it runs
    in, and git climbs to no repository above it -- a call that names no repository of its own
    reads no repository's configuration, whose `url.*.insteadOf`, `core.sshCommand` or
    `protocol.*.allow` would run a command (4.16.0). `config` and `secret`: what git is given
    through its environment (4.23.0, `url_tags`, `git_env`)."""
    env = git_env(outside, config, secret)
    with subprocess.Popen(call, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True, start_new_session=True,
                          cwd=outside, env=env) as p:
        try:
            out, _ = p.communicate(timeout=RELEASE_SECONDS)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (OSError, AttributeError):
                p.kill()
            return ""
    return out if p.returncode == 0 else ""


def latest_release(kind: str, record: dict, here: Path) -> tuple[tuple[int, ...] | None, str]:
    """The highest release where the plugin comes from, and what to add about it: nothing when
    read today, the day of the last answer when it could not be read today. Read at most once a
    day, failed or not, and not at all where there is no data folder to keep that day in."""
    source = record.get("source") if isinstance(record.get("source"), dict) else {}
    if kind == "folder" or (kind == "inline" and (here / ".git").exists()):
        # The checkout the plugin's own files are the top of, read on its remote: its tags move
        # only after a pull.
        tags = Tags(["git", *SAFE_GIT, "-C", str(here), "ls-remote", "--tags"], str(here))
    elif kind == "remote" and source.get("source") == "github" and source.get("repo"):
        tags = url_tags(f"https://github.com/{source['repo']}.git")
    # Not tried: how `known_marketplaces.json` writes a git URL the documentation does not say,
    # and a record of another shape reads as "does not say".
    elif kind == "remote" and source.get("source") == "git" and source.get("url"):
        tags = url_tags(str(source["url"]))
    else:
        return None, "where the plugin comes from does not say"
    return released(tags, os.environ.get("CLAUDE_PLUGIN_DATA"))


# A marketplace's source as the start prints it and keeps it (4.23.0): of a URL its scheme, host
# and path alone -- never its user part, which may carry a token (`user:token@`), nor a query or a
# fragment --; of git's `user@host:path`, `host:path`; a folder, or `owner/repo`, as it is. The
# call that reads the tags takes it so too, and git the user part from its environment, a source
# with a query or a fragment not read (`url_tags`).
URL_SOURCE = re.compile(r"([A-Za-z][A-Za-z0-9+.-]*)://([^/?#]*)([^?#]*)")
SCP_SOURCE = re.compile(r"[^@/\s]+@([^:/\s]+):(.*)")


def public_source(source: object) -> str:
    s = str(source or "").strip()
    m = URL_SOURCE.match(s)
    if m:
        scheme, authority, path = m.groups()
        return f"{scheme}://{authority.rpartition('@')[2]}{path}"
    m = SCP_SOURCE.fullmatch(s)
    return f"{m.group(1)}:{m.group(2)}" if m else s


# NO TOKEN AMONG THE ARGUMENTS OF A PROCESS (after the review of the final diff, 4.23.0). The
# arguments of a process are read by any process of the machine, its environment by its own user
# alone; and the URL git works on, rewritten by `url.<source>.insteadOf` or not, its helper for
# https, `git remote-https`, receives among its arguments (seen with git 2.53). So `ls-remote` is
# given the source as `public_source` shows it, and:
# - http or https with `user:token@`: the user and the token, decoded from the URL's
#   percent-encoding, go to git through a credential helper of its environment --
#   `credential.helper` empty first, which takes away the helpers of git's configuration, Git
#   Credential Manager too, which under WSL opened a window; then, for the source's scheme and
#   host alone, so that a redirection to another host is not given them, a function of git's
#   shell that prints the two variables `GIT_USER` and `GIT_TOKEN` at `get`, set for that git
#   alone. Neither the function nor any argument of any process holds the token, `printf` being
#   a builtin of the shell git runs a helper with (seen in dash and bash);
# - http or https with `user@` and no password, as Azure DevOps gives `org@dev.azure.com`: the
#   user, decoded, goes to git as `credential.<scheme>://<host>.username` from its environment
#   alone, and the helpers of the person's configuration are asked for the password, as they were
#   before: a name that is a token is in git's environment and on its helpers' stdin, never among
#   any process's arguments. A value with a line break or a NUL, which git refuses in a URL, is
#   not read;
# - ssh's `user@host:path` and `ssh://user@host/...` with no password: git takes the source as
#   written through `url.<source>.insteadOf <shown>`, and ssh is given `user@host`, a user of ssh
#   being no secret;
# - a query or a fragment, of any scheme, which may carry a token that any rewriting would put
#   among `remote-https`'s arguments, a user part with a password, or one of any other scheme:
#   not read, and the start says why.
# The keys go in `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_<n>` and `GIT_CONFIG_VALUE_<n>`, numbered after
# those the environment holds already, which git 2.31 brought: an older git reads the source
# without its user part, a private repository's tags do not read, and the start says the latest
# release could not be read, as where `ls-remote` fails. A checkout read in place with `-C` gives
# git no URL: the remote its configuration names is read as written (a known issue of the note).
GIT_USER = "FRAMEWORK_DATA_AI_GIT_USERNAME"
GIT_TOKEN = "FRAMEWORK_DATA_AI_GIT_PASSWORD"
CREDENTIAL_HELPER = ("!f() { test \"$1\" = get && printf 'username=%s\\npassword=%s\\n' "
                     f"\"${GIT_USER}\" \"${GIT_TOKEN}\"; }}; f")
SSH_SCHEMES = ("ssh", "git+ssh", "ssh+git")
UNREAD_QUERY = ("it is not read for a source whose URL has a query or a fragment, which may carry "
                "a token")
UNREAD_USER = ("it is not read for a source whose URL has a password outside http and https, or "
               "a user part outside them and ssh")
UNREAD_BREAK = "it is not read for a source whose URL has a line break or a NUL in its user part"


class Tags(NamedTuple):
    """How the start reads the tags of a source: the call, the key the answer is kept under, the
    configuration git takes through its environment, the variables it takes there besides -- a
    source's user and token --, and why the source is not read, `""` where it is (4.23.0)."""
    call: list
    key: str
    config: tuple = ()
    secret: tuple = ()
    why: str = ""


def url_tags(url: str) -> Tags:
    """How the tags of `url` are read: `ls-remote` given the source as `public_source` shows it,
    and what git takes through its environment, nothing where there is nothing to hide; or why
    they are not read."""
    s = url.strip()
    shown = public_source(s)
    if re.search(r"[?#]", s):
        return Tags([], url, why=UNREAD_QUERY)
    call = ["git", *SAFE_GIT, "ls-remote", "--tags", shown]
    if shown == s:
        return Tags(call, url)
    m = URL_SOURCE.match(s)
    if m:
        scheme = m.group(1).lower()
        user, _, host = m.group(2).rpartition("@")
    else:                               # `user@host:path`, as `SCP_SOURCE` reads it
        scheme, (user, _, host) = "ssh", s.partition("@")
    name, colon, token = user.partition(":")
    if scheme in ("http", "https"):
        name, token = unquote(name), unquote(token)
        if re.search(r"[\0\r\n]", name + token):
            return Tags([], url, why=UNREAD_BREAK)
        if not colon:
            return Tags(call, url, ((f"credential.{scheme}://{host}.username", name),))
        return Tags(call, url, (("credential.helper", ""),
                                (f"credential.{scheme}://{host}.helper", CREDENTIAL_HELPER)),
                    ((GIT_USER, name), (GIT_TOKEN, token)))
    if scheme in SSH_SCHEMES and not colon:
        return Tags(call, url, ((f"url.{s}.insteadOf", shown),))
    return Tags([], url, why=UNREAD_USER)


def config_env(env: dict[str, str], config: tuple[tuple[str, str], ...]) -> dict[str, str]:
    """`config` as git reads it from its environment, after the entries `env` holds: a count
    that does not read as a number of entries is git's to refuse, and is replaced."""
    if not config:
        return {}
    try:
        n = max(0, int(env.get("GIT_CONFIG_COUNT") or 0))
    except ValueError:
        n = 0
    out = {"GIT_CONFIG_COUNT": str(n + len(config))}
    for i, (name, value) in enumerate(config, n):
        out[f"GIT_CONFIG_KEY_{i}"], out[f"GIT_CONFIG_VALUE_{i}"] = name, value
    return out


def released(tags: Tags, data: str | os.PathLike | None) -> tuple[tuple[int, ...] | None, str]:
    """The highest release `tags.call` lists, read at most once a day for `tags.key` and kept in
    `data`, the plugin's data folder of its harness; nothing read where there is none, nor for a
    source `url_tags` does not read, whose answer kept is not said either. The key is kept as
    `public_source` shows it (4.23.0); `tags.config` and `tags.secret` are given to git through
    its environment (`url_tags`)."""
    if tags.why:
        return None, tags.why
    if not data:
        return None, "no data folder to keep it in, so it is not read"
    call, key = tags.call, public_source(tags.key)
    kept_at = Path(data) / KEPT
    try:
        kept = json.loads(kept_at.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        kept = {}
    if not isinstance(kept, dict) or kept.get("source") != key:
        kept = {}
    today = date.today().isoformat()
    if today not in (kept.get("checked"), kept.get("tried")):
        # A call with a URL runs in the data folder, made first, outside any repository; the one
        # on the plugin's checkout names it with `-C`.
        named = "-C" in call
        try:
            Path(data).mkdir(parents=True, exist_ok=True)
            out = quiet(call, None if named else Path(data).resolve(), tags.config,
                        tags.secret)
            found = sorted({tuple(map(int, m)) for m in RELEASE.findall(out)})
        except (OSError, UnicodeError, subprocess.SubprocessError):
            found = []
        kept = {**kept, "source": key, "tried": today}
        if found:
            kept.update(checked=today, latest=shown(found[-1]))
        try:
            kept_at.parent.mkdir(parents=True, exist_ok=True)
            kept_at.write_text(json.dumps(kept) + "\n", encoding="utf-8")
        except OSError:
            pass
    latest = (version("framework_version: " + kept["latest"])
              if isinstance(kept.get("latest"), str) else None)
    if latest and kept.get("checked") == today:
        return latest, ""
    if latest:
        return latest, f"as read on {kept.get('checked', '?')}: it could not be read today"
    return None, "it could not be read today"


def update_road(kind: str, market: str, here: Path,
                latest: tuple[int, ...] | None = None) -> str:
    if kind == "folder" and not quiet(["git", *SAFE_GIT, "-C", str(here), "symbolic-ref", "-q",
                                       "HEAD"]).strip():
        # A checkout of its own at a release's tag, as `references/workstation.md` recommends
        # from 4.16.1, follows no branch: `git pull` there fails, and the next tag is checked
        # out. A HEAD detached at any other commit reads the same, and the same road leads it
        # to the latest release.
        tag = f"v{shown(latest)}" if latest else "<the tag of the latest release>"
        return (f"It is read in place from {here}, following no branch -- at a tag, as "
                "recommended, or at another commit --: to update, the person runs "
                f"`git -C {here} fetch --tags`, then `git -C {here} checkout {tag}`, then starts "
                "a new session or runs `/reload-plugins`; no reinstalling.")
    if kind == "remote":
        return (f"To update, the person runs `claude plugin marketplace update {market}`, then "
                f"`claude plugin update {PLUGIN}@{market}`, then starts a new session or runs "
                "`/reload-plugins`.")
    if kind == "folder":
        return (f"It is read in place from {here}: to update, the person runs "
                f"`git -C {here} pull`, then starts a new session or runs `/reload-plugins`; "
                "no reinstalling.")
    if kind == "inline":
        return ("It was loaded for this session alone, with `--plugin-dir`: no update command "
                "touches it, and the folder it was loaded from is the one the person brings "
                "forward.")
    return ("How it was installed could not be read. From a marketplace added by URL, the person "
            f"runs `claude plugin marketplace update {PLUGIN}`, then `claude plugin update "
            f"{PLUGIN}@{PLUGIN}`; from a marketplace added from a local folder, `git pull` in "
            "that folder; then a new session or `/reload-plugins`.")


def versions(here: Path, pin: tuple[int, ...] | None, where: str, how: str,
             said: str = "", harness: str = "claude-code", env=None) -> list[str]:
    """The lines on the three versions; `how` is `ask` at the start of an attended session,
    `again` when it did not just start, `alone` when nobody attends it; `said`, what the
    project's `framework_version` holds where it does not read as a version; `harness`, the
    one that runs the hook, whose records say where the plugin comes from (4.23.0)."""
    env = os.environ if env is None else env
    try:
        meta = json.loads((here / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        mine = version("framework_version: " + str(meta.get("version", "")))
    except (OSError, UnicodeError, ValueError, AttributeError):
        mine = None
    held = ""
    if harness == "claude-code":
        kind, market, record = installed(here)
        latest, note = latest_release(kind, record, here)
        road = lambda: update_road(kind, market, here, latest)
    elif harness == "codex":
        kind, market, record, why = codex_origin(here, env)
        latest, note = codex_release(kind, record, env)
        road = lambda: codex_road(kind, market, record, latest, why)
        if kind == "local":
            # Codex 0.150.1 copies a local marketplace into its cache, in a folder named by the
            # version (gate G-5): a commit there that keeps the version is not taken by itself.
            held = (f" Codex runs the copy of {public_source(record.get('source'))} it took at "
                    f"the last `codex plugin add`, in a folder named by the version: a later "
                    f"commit there with "
                    f"the same version is taken only by a new `codex plugin add {PLUGIN}@"
                    f"{market}`.")
    elif harness == "pi":
        kind, record = pi_origin(here, env)
        latest, note = pi_release(kind, record, here, env)
        road = lambda: pi_road(kind, record, here, latest)
    else:
        latest, note = None, "where the plugin comes from does not say"
        road = lambda: ("How it was installed could not be read in this harness, which the "
                        "framework does not know: the person updates the plugin where it was "
                        "installed from, then starts a new session.")
    release = (shown(latest) + (f" ({note})" if note else "")) if latest else f"unknown ({note})"
    out = [f"{PLUGIN}: this plugin is {shown(mine)}; the latest release is {release}; the "
           f"project pins {shown(pin) if pin else 'no version that reads'} {where}." + held]
    if said and not pin:
        # 4.20.0: three numbers and nothing after them, as the validator reads it. Up to 4.19.x
        # this hook read `4.19.0-rc1` as 4.19.0 and compared it; the scripts gave it every rule.
        out[0] += (f" Its `framework_version` says `{said}`, which is not three numbers "
                   "separated by dots and nothing else: it is read as no version, so every rule "
                   "of this plugin holds for the project, as for the validator (`FW004`).")
    behind_pin = bool(mine and pin and mine < pin)
    behind = bool(mine and latest and mine < latest)
    floor = floor_of(mine)
    too_old = bool(mine and pin and floor and pin < floor)
    if not (behind_pin or behind or too_old):
        return out
    if behind_pin:
        out.append(f"This plugin is older than the version the project pins: its skills, its "
                   f"validator and its scripts do not know what came up to {shown(pin)}, so "
                   "problems here are certain, not possible.")
    elif behind:
        out.append("This plugin is older than the latest release: an older version can give "
                   "problems a newer one has fixed.")
    if too_old:
        out.append(f"The project pins {shown(pin)}, older than {shown(floor)}: this plugin "
                   f"supports the two latest minor versions, and its texts -- the skills, the "
                   f"reviewer's rules -- no longer carry the rules of {shown(pin)}, so they can "
                   "contradict what the project's documents follow. Adopt a recent version "
                   "(`audit`: \"aggiorniamo il framework\"), or use the plugin at the tag of the "
                   f"version pinned, `v{shown(pin)}`: a checkout of its own at that tag, read in "
                   "place (`references/workstation.md`).")
    out.append({"ask": "Before anything else, tell the person so and ask them to accept going on "
                       "with it as it is, or to " +
                       ("update, adopt or change plugin first" if (behind or behind_pin) and too_old
                        else "update first" if behind or behind_pin
                        else "adopt or change plugin first") +
                       "; the answer is recorded nowhere, it is a fact of their machine.",
                "again": "This session did not just start -- it was " +
                         ("reloaded, resumed or forked" if harness == "pi"
                          else "resumed, cleared, compacted or forked") +
                         " --: do not ask the person to accept it.",
                "alone": "Nobody attends this session -- " +
                         ("the framework's extension of pi says so, as under `pi -p`"
                          if harness == "pi" else "Claude Code says so, as under `claude -p`") +
                         " --, so nobody can answer: do not ask; say it, with the three "
                         "versions, at the top of your final answer."}[how])
    if behind or behind_pin:
        out.append(road())
    return out


# CODEX (4.23.0). Codex's folder as `exchange.py` reads it (`codex_config`): `CODEX_HOME`, or
# `~/.codex` without it. What the hook reads there is its `config.toml` -- the marketplaces and
# `shell_environment_policy.set` -- and where the copy of the plugin sits: never a file of
# credentials. A key a profile of Codex's, or `-c` on its command line, sets is not read.
CODEX_CONFIG = "config.toml"
# After an update (the owner's answer after G-13, 4.23.0): `codex plugin add` of a new version takes
# the old one's folder away, so `CLAUDE_PLUGIN_ROOT` of `set` goes to the new folder before the
# new session -- left on the old one, the skills' commands fail with «can't open file» --; and
# the trust is given at the start of a new session, since `/hooks` in a session already open
# does not clear the failure of Codex 0.179.0: after «Review hooks», «Trust all and continue»
# trusting every hook new or changed, another plugin's or a project's too (`SEE_HOOKS`).
TRUST_AGAIN = ("then sets `CLAUDE_PLUGIN_ROOT` in `shell_environment_policy.set` of Codex's "
               "`config.toml` to the new version's folder, since `codex plugin add` takes the old "
               "one away, closes this session of Codex, opens a new one and chooses «Review "
               "hooks» at its start, «Trust all and continue» only where every hook listed is the "
               "framework's (Source `Plugin - framework-data-ai@…`) or one they have looked at: "
               "Codex 0.179.0 asks the trust of the framework's hooks again after every update, "
               "and `/hooks` in a session already open does not give it")


def codex_home(env) -> Path:
    home = (env.get("CODEX_HOME") or "").strip()
    return Path(home) if home else Path.home() / ".codex"


def read_codex_config(env) -> tuple[dict | None, str]:
    """Codex's `config.toml`, read with `tomllib` (Python 3.11 and later): the table, `{}` where
    there is no file; `None` and why where it does not read."""
    path = codex_home(env) / CODEX_CONFIG
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return {}, ""
    except OSError as e:
        return None, f"{path} does not read ({e.strerror or e})"
    try:
        import tomllib
    except ImportError:
        return None, (f"this Python, {sys.version.split()[0]}, has no `tomllib` to read {path}, "
                      "which Python 3.11 brings")
    try:
        return tomllib.loads(data.decode("utf-8")), ""
    except (ValueError, RecursionError) as e:
        return None, f"{path} does not read as TOML ({' '.join(str(e).split())[:120]})"


def codex_origin(here: Path, env) -> tuple[str, str, dict, str]:
    """How Codex holds this copy: from a marketplace whose source is `git` or `local`, where the
    copy sits in Codex's cache -- `<CODEX_HOME>/plugins/cache/<marketplace>/framework-data-ai/
    <version>/` -- and `config.toml` names the marketplace's source; `cache` where it sits there
    and the source does not read; `unknown` anywhere else. With the marketplace's name, its
    record in `config.toml`, and why the file did not read."""
    try:
        parts = here.relative_to((codex_home(env) / "plugins" / "cache").resolve()).parts
    except (ValueError, OSError, RuntimeError):
        return "unknown", "", {}, ""
    if len(parts) != 3 or parts[1] != PLUGIN:
        return "unknown", "", {}, ""
    config, why = read_codex_config(env)
    markets = config.get("marketplaces") if isinstance(config, dict) else None
    record = markets.get(parts[0]) if isinstance(markets, dict) else None
    if not isinstance(record, dict) or not isinstance(record.get("source"), str):
        return "cache", parts[0], {}, why
    kind = record.get("source_type")
    return (kind if kind in ("git", "local") else "cache"), parts[0], record, why


def git_url(source: str) -> str | None:
    """The URL of a marketplace's git source, as `codex plugin marketplace add` takes it: `owner/
    repo` on GitHub, an HTTPS or an SSH URL; None for anything else. Not seen in a gate: what
    `config.toml` keeps for a git source -- read here in the forms the command takes."""
    s = source.strip()
    if re.fullmatch(r"[A-Za-z0-9][\w.-]*/[A-Za-z0-9][\w.-]*", s):
        return f"https://github.com/{s if s.endswith('.git') else s + '.git'}"
    if re.fullmatch(r"(?:https|ssh)://[A-Za-z0-9]\S*|[A-Za-z0-9][\w.-]*@[A-Za-z0-9][\w.-]*:\S+", s):
        return s
    return None


def codex_release(kind: str, record: dict, env) -> tuple[tuple[int, ...] | None, str]:
    """The latest release where Codex's marketplace takes the plugin from: a git source's tags,
    or those of the remote of a local checkout; kept in Codex's data folder of the plugin."""
    source = record.get("source") if isinstance(record.get("source"), str) else ""
    url = git_url(source) if kind == "git" else None
    if url:
        tags = url_tags(url)
    elif kind == "local" and Path(source).is_absolute() and (Path(source) / ".git").exists():
        place = str(Path(source).resolve())
        tags = Tags(["git", *SAFE_GIT, "-C", place, "ls-remote", "--tags"], place)
    else:
        return None, "where the plugin comes from does not say"
    return released(tags, env.get("PLUGIN_DATA") or env.get("CLAUDE_PLUGIN_DATA"))


def codex_road(kind: str, market: str, record: dict, latest: tuple[int, ...] | None,
               why: str = "") -> str:
    tag = f"v{shown(latest)}" if latest else "<the tag of the latest release>"
    add = f"`codex plugin add {PLUGIN}@{market or '<marketplace>'}`"
    given = str(record.get("source") or "")
    source = public_source(given)
    if kind == "git":
        ref = record.get("ref")
        if isinstance(ref, str) and RELEASE_TAG.fullmatch(ref.strip()):
            # Not tried: an upgrade of a marketplace added at a tag fetches the same tag.
            return (f"Codex took it from the marketplace {market}, added at the tag `{ref}`, "
                    "which an upgrade fetches again: to update, the person runs `codex plugin "
                    f"marketplace remove {market}`, then `codex plugin marketplace add {source} "
                    f"--ref {tag}`" + (", the source written as they first wrote it, with what "
                                       "this line leaves out of it" if source != given.strip()
                                       else "") + f", then {add}, {TRUST_AGAIN}.")
        return (f"To update, the person runs `codex plugin marketplace upgrade {market}`, then "
                f"{add}, {TRUST_AGAIN}.")
    if kind == "local":
        move = (f"`git -C {source} pull`" if quiet(
            ["git", *SAFE_GIT, "-C", given, "symbolic-ref", "-q", "HEAD"]).strip()
                else f"`git -C {source} fetch --tags`, then `git -C {source} checkout {tag}`")
        return (f"Codex copied it from the checkout {source}: to update, the person runs {move}, "
                f"then {add}, {TRUST_AGAIN}.")
    return ("How it was installed could not be read" + (f" ({why})" if why else "") + ". From a "
            "marketplace on git, the person runs `codex plugin marketplace upgrade "
            f"{market or '<marketplace>'}`, then {add}; from a local checkout, moves the "
            f"checkout to {tag}, then {add}; {TRUST_AGAIN[5:]}.")


# PI (4.23.0). pi's folder, `PI_CODING_AGENT_DIR`, or `~/.pi/agent` without it; its packages in
# the `settings.json` there -- a checkout read in place, written relative to that folder (gate
# G-6), or a git source, `git:<host>/<owner>/<repo>@<ref>` --: never its `auth.json`. Where pi
# keeps the clone of a git source is not read: the copy that runs is that source where its folder
# ends with `<owner>/<repo>`, or, failing that, where a git source names the framework's
# repository.
PI_GIT = re.compile(r"git:([A-Za-z0-9][\w.-]*)/([A-Za-z0-9][\w.-]*)/([A-Za-z0-9][\w.-]*?)"
                    r"(?:\.git)?(?:@(\S+))?")
PI_RELOAD = "then runs `/reload` or starts a new session"


def pi_folder(env) -> Path:
    given = (env.get("PI_CODING_AGENT_DIR") or "").strip()
    return Path(given).expanduser() if given else Path.home() / ".pi" / "agent"


def pi_origin(here: Path, env) -> tuple[str, dict]:
    """How pi holds this copy: `folder`, a checkout read in place; `git`, from a git source, with
    its host, owner, repository and ref; `unknown` where its packages do not say."""
    folder = pi_folder(env)
    try:
        settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        settings = {}
    packages = settings.get("packages") if isinstance(settings, dict) else None
    named = []
    for entry in packages if isinstance(packages, list) else ():
        source = entry.get("source") if isinstance(entry, dict) else entry
        if not isinstance(source, str) or not source.strip():
            continue
        m = PI_GIT.fullmatch(source.strip())
        if m:
            git = dict(zip(("host", "owner", "repo", "ref"), m.groups()))
            if here.parts[-2:] == (git["owner"], git["repo"]):
                return "git", git
            if git["repo"] == PLUGIN:
                named.append(git)
            continue
        if ":" in source.split("/")[0]:
            continue                    # `npm:` and any other kind of source pi has
        try:
            if (folder / Path(source).expanduser()).resolve() == here:
                return "folder", {"source": source}
        except (OSError, RuntimeError):
            continue
    return ("git", named[0]) if len(named) == 1 else ("unknown", {})


def pi_release(kind: str, record: dict, here: Path, env) -> tuple[tuple[int, ...] | None, str]:
    if kind == "folder" and (here / ".git").exists():
        tags = Tags(["git", *SAFE_GIT, "-C", str(here), "ls-remote", "--tags"], str(here))
    elif kind == "git":
        tags = url_tags(f"https://{record['host']}/{record['owner']}/{record['repo']}.git")
    else:
        return None, "where the plugin comes from does not say"
    return released(tags, _harness().state_folder(env) / "dati-plugin")


def pi_road(kind: str, record: dict, here: Path, latest: tuple[int, ...] | None) -> str:
    tag = f"v{shown(latest)}" if latest else "<the tag of the latest release>"
    if kind == "git":
        return (f"To update, the person runs `pi install git:{record['host']}/{record['owner']}/"
                f"{record['repo']}@{tag}`, {PI_RELOAD}.")
    if kind == "folder":
        move = (f"`git -C {here} pull`" if quiet(
            ["git", *SAFE_GIT, "-C", str(here), "symbolic-ref", "-q", "HEAD"]).strip()
                else f"`git -C {here} fetch --tags`, then `git -C {here} checkout {tag}`")
        return f"It is read in place from {here}: to update, the person runs {move}, {PI_RELOAD}."
    return ("How it was installed could not be read. From git, the person runs `pi install "
            f"git:github.com/<owner>/{PLUGIN}@{tag}`; from a checkout read in place, moves it to "
            f"{tag}; {PI_RELOAD[5:]}.")


def floor_of(mine: tuple[int, ...] | None) -> tuple[int, ...] | None:
    """The oldest version whose rules this plugin's texts still carry (4.19.0): the minor before
    its own, `x.(y-1).0`; for the first minor of a major, `x.0.0`, since a new major asks a
    migration anyway."""
    if not mine or len(mine) < 2:
        return None
    return (mine[0], mine[1] - 1, 0) if mine[1] > 0 else (mine[0], 0, 0)


def reason(lines: list[str], code: int) -> str:
    """The line that names what is missing -- the validator's own `Needs <module>`, or
    Python's -- where there is one; the last one otherwise; the exit code when nothing was said."""
    named = next((l for l in lines if l.startswith("Needs ") or "No module named" in l), None)
    return named or (lines[-1] if lines else f"exit {code}, with no message")


# How a harness is declared to this hook (4.23.0): as the argument of its command, `--harness
# codex` in `hooks/codex.json`, `--harness pi` from pi's extension, and only so. The variable's
# name copied from `hooks/harness.py`, read before it loads: one the hook inherits is taken out.
DECLARATION = "FRAMEWORK_DATA_AI_HARNESS"
HARNESS_ARGUMENT = "--harness"


def declared(argv: list[str]) -> tuple[dict, str | None]:
    """The environment the hook reads, and whether a harness is declared to it, by the argument
    `--harness <name>` (or `--harness=<name>`): the last name given, `None` where there is none --
    used only to tell a hook with a declaration from one without; the profile reads the
    declaration with `hook_declared`, where two names that differ are a harness it does not know.
    A `FRAMEWORK_DATA_AI_HARNESS` the hook inherits -- from a shell of Codex, where the person
    sets it for Codex's commands -- is taken out: it would make Claude Code's hook another's."""
    env = {k: v for k, v in os.environ.items() if k != DECLARATION}
    given = None
    for i, word in enumerate(argv):
        if word == HARNESS_ARGUMENT and i + 1 < len(argv):
            given = argv[i + 1].strip()
        elif word.startswith(HARNESS_ARGUMENT + "="):
            given = word.split("=", 1)[1].strip()
    return env, given or None


def harness_of(argv: list[str], given: dict):
    """The environment, with no declaration inherited, and the profile of the harness
    that runs it, told by the hook's file (`hooks/harness.py`, `detect_hook`; 4.23.0): Codex's
    and pi's declare theirs, by the argument alone (`declared`); Claude Code's none. Where
    `hooks/harness.py` does not load, a hook with no declaration is Claude Code's, as before; one
    with a declaration has no profile, and the error is given."""
    env, named = declared(argv)
    try:
        h = _harness()
        # The declaration as the profile reads a hook's argument, two names that differ the most
        # prudent: `detect_hook` never reads it from the environment.
        return env, h.detect_hook(env, given, h.hook_declared(argv)[0]), None
    except Exception as e:
        if not named:
            return env, types.SimpleNamespace(nome="claude-code", id_sessione=None), None
        return env, None, e


def start_of(env, given: dict, profile) -> str:
    """Where the session started: Claude Code's `CLAUDE_PROJECT_DIR`; anywhere else the input's
    `cwd`, never a `CLAUDE_PROJECT_DIR` a `codex` inherited from a shell of Claude Code."""
    if profile is not None and profile.nome == "claude-code":
        return env.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    cwd = given.get("cwd")
    return cwd if isinstance(cwd, str) and cwd else os.getcwd()


def attendance(harness: str, env, source) -> str:
    """`alone`, `again` or `ask`, as `versions` takes it, by the harness's own signs (4.23.0):
    Claude Code's variable in Claude Code, the extension's in pi; Codex gives none, and its
    session counts as attended, as one of a harness the framework does not know."""
    if harness == "claude-code":
        alone, again = env.get(ALONE[0]) == ALONE[1], source in AGAIN
    elif harness == "pi":
        alone, again = env.get(ATTENDED[0]) == ATTENDED[1], source in AGAIN_PI
    else:
        alone, again = False, source in AGAIN
    return "alone" if alone else "again" if again else "ask"


def plugin_version(here: Path) -> str | None:
    try:
        meta = json.loads((here / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return None
    found = meta.get("version") if isinstance(meta, dict) else None
    return found if isinstance(found, str) else None


def sweep(harness: str, keep: Path, now: float | None = None) -> list[Path]:
    """The session's folders of `harness` beside `keep` last used more than `SWEEP_DAYS` days
    before, taken away: only folders of the person's own, never a link, never `keep`; last used,
    the newest time of the folder and of what it holds at its top -- each start touches its own.
    Where `shutil.rmtree` cannot hold against a link put inside while it runs, none."""
    import shutil
    h = _harness()
    if not shutil.rmtree.avoids_symlink_attacks:
        return []
    prefix = f"{h.SESSION_FOLDER}{harness}-"
    limit = (time.time() if now is None else now) - SWEEP_DAYS * 86400
    gone = []
    try:
        entries = list(os.scandir(keep.parent))
    except OSError:
        return []
    for entry in entries:
        path = Path(entry.path)
        if not entry.name.startswith(prefix) or not h.plain(entry.name[len(prefix):]) \
                or path == keep or not h.held_folder(path):
            continue
        try:
            newest = os.lstat(path).st_mtime
            with os.scandir(path) as inside:
                for item in inside:
                    newest = max(newest, item.stat(follow_symlinks=False).st_mtime)
        except OSError:
            continue
        if newest < limit:
            shutil.rmtree(path, ignore_errors=True)
            gone.append(path)
    return gone


def session_line(profile) -> str:
    """The session's folder outside Claude Code (`hooks/harness.py`, `session_folder`), created
    as a folder of the person's own, and the line that says it; the old ones of the same harness
    taken away (4.23.0)."""
    h = _harness()
    folder = h.session_folder(profile.nome, profile.id_sessione)
    recorded = profile.nome in ("codex", "pi")
    if folder is None:
        return (f"{PLUGIN}: the start of this session was given no id of the session, so the "
                "session has no folder of its own -- the framework's write guard lets it write "
                "no temporary file outside the project --" +
                (" and no record that the framework's hooks ran in it, which `work.py doctor` "
                 "reads" if recorded else "") + ".")
    try:
        os.mkdir(folder, 0o700)
    except FileExistsError:
        pass
    except OSError as e:
        return (f"{PLUGIN}: this session's folder, {folder}, could not be created "
                f"({e.strerror or e}): the framework's write guard lets the session write no "
                "temporary file outside the project.")
    if not h.held_folder(folder):
        return (f"{PLUGIN}: {folder}, the name of this session's folder, is taken by something "
                "that is not a folder of the person's own -- a link, a file, or another user's "
                "folder --: the framework's write guard lets the session write nothing there. "
                "Tell the person.")
    try:
        os.utime(folder)
    except OSError:
        pass
    sweep(profile.nome, folder)
    return (f"{PLUGIN}: this session's folder, for its temporary files, is {folder}: the "
            "framework's write guard lets the session write there; it is taken away "
            f"{SWEEP_DAYS} days after the session last used it.")


def codex_root_line(here: Path, env) -> str | None:
    """Where Codex does not give its commands this copy's root (4.23.0): the root in clear, and
    the line to put in `shell_environment_policy.set` of Codex's `config.toml`. Codex's cache has
    a folder for each version, so a `CLAUDE_PLUGIN_ROOT` written there goes stale with every
    update, and the scripts would run from the copy of the version before; what `set` gives the
    commands Codex does not give its hooks (gate G-1), and it is read from the file. None where
    `set` names this copy's root and declares Codex."""
    h = _harness()
    path = codex_home(env) / CODEX_CONFIG
    config, why = read_codex_config(env)
    want = f'set = {{ {h.DECLARATION} = "codex", CLAUDE_PLUGIN_ROOT = {json.dumps(str(here))} }}'
    put = (f"For the next sessions the person puts under `[shell_environment_policy]` of {path}, "
           f"keeping any other key of `set`: `{want}`.")
    use = f"Where a skill writes `${{CLAUDE_PLUGIN_ROOT}}`, use {here}."
    if config is None:
        return (f"{PLUGIN}: the framework's root is {here}. Whether Codex gives it to this "
                f"session's commands could not be read: {why}. {use} {put}")
    policy = config.get("shell_environment_policy")
    given = policy.get("set") if isinstance(policy, dict) else None
    given = given if isinstance(given, dict) else {}
    root, declared = given.get("CLAUDE_PLUGIN_ROOT"), given.get(h.DECLARATION)
    try:
        right = isinstance(root, str) and bool(root.strip()) \
            and Path(root).expanduser().resolve() == here
    except (OSError, RuntimeError, ValueError):
        right = False
    wrong = []
    if not isinstance(root, str) or not root.strip():
        wrong.append("no `CLAUDE_PLUGIN_ROOT`")
    elif not right:
        wrong.append(f"`CLAUDE_PLUGIN_ROOT` naming {root[:200]}, another folder -- after an "
                     "update, the copy of the version before, whose scripts would run, or, "
                     "where `codex plugin add` took its folder away, no script --")
    if declared != "codex":
        wrong.append(f"no `{h.DECLARATION} = \"codex\"`")
    if not wrong:
        return None
    return (f"{PLUGIN}: the framework's root is {here}; `shell_environment_policy.set` in "
            f"{path}, which Codex gives this session's commands, has {' and '.join(wrong)}. "
            + ("" if right else use + " ") + put)


def traces(here: Path, start: Path, root: Path | None, profile, env, source
           ) -> tuple[list[str], str]:
    """What the start leaves outside Claude Code wherever the session started, a project of the
    framework or not (4.23.0, decision of 21/12): the record of the start, in Codex and in pi, and
    the session's folder, which the write guard lets the session write wherever it works -- so
    that `work.py doctor` tells a session whose hooks did not run from one started elsewhere. The
    lines that say them -- the record's where it was not written, the folder's --, which the
    start prints in a project of the framework alone."""
    h = _harness()
    lines = []
    if profile.nome in ("codex", "pi") and h.plain(profile.id_sessione):
        try:
            h.leave_start_record(profile.nome, profile.id_sessione, {
                "version": plugin_version(here),
                "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "source": source if isinstance(source, str) else None,
                "plugin_root": str(here), "started_in": str(start),
                "project": str(root) if root is not None else None}, env)
        except Exception as e:
            lines.append(f"{PLUGIN}: the record that the framework's hooks ran in this session "
                         f"could not be written ({type(e).__name__}: {e}"[:240] + "): `work.py "
                         "doctor` will not find it.")
    return lines, session_line(profile)


def harness_lines(here: Path, profile, env, left: tuple[list[str], str]) -> list[str]:
    """What the start says outside Claude Code beside the versions (4.23.0): what `traces` left
    -- the record, where it was not written, and the session's folder --; the root, where the
    commands are not given it; in Codex, the trust of the hooks."""
    lines = list(left[0])
    if profile.nome == "codex":
        said = codex_root_line(here, env)
        if said:
            lines.append(said)
    elif profile.nome != "pi":          # pi's extension gives the commands the root
        lines.append(f"{PLUGIN}: the framework's root is {here}: where a skill writes "
                     f"`${{CLAUDE_PLUGIN_ROOT}}` and the command is not given it, use {here}.")
    lines.append(left[1])
    if profile.nome == "codex":
        lines.append(f"{PLUGIN}: in Codex the framework's hooks -- this start, its write guard, "
                     "its witness -- run only once the person trusts them, and Codex 0.179.0 "
                     "asks it again after every update of the plugin: until then they do not "
                     "run, a session starts without this line, and the framework's commands that "
                     "write refuse. After an update the person closes the session, opens a new "
                     "one and chooses «Review hooks» at its start, «Trust all and continue» only "
                     "where every hook listed is the framework's (Source `Plugin - "
                     "framework-data-ai@…`) or one they have looked at: `/hooks` in a session "
                     "already open does not trust them again.")
    return lines


def within(todo: str, room: int, here: Path, root: Path) -> str:
    """The to-do cut at a line, so that what the start says in Codex stays within its budget,
    with a line that says so (4.23.0)."""
    if len(todo) <= room:
        return todo
    script = here / "skills" / "audit" / "scripts" / "todo.py"
    note = (f"(The to-do is cut here: Codex puts about 2,500 tokens of what the start of a "
            f"session says in the context. `python3 \"{script}\" --root \"{root}\" --summary` "
            "gives it whole.)")
    keep = todo[:max(0, room - len(note) - 1)]
    keep = keep.rsplit("\n", 1)[0] if "\n" in keep else ""
    return f"{keep}\n{note}" if keep else note


def say(head: list[str], todo: str, harness: str, here: Path, root: Path) -> None:
    text = "\n".join(head)
    if todo and harness == "codex":
        todo = within(todo, CODEX_BUDGET - len(text) - 1, here, root)
    print("\n".join(part for part in (text, todo) if part))


def main(argv: list[str] | None = None) -> int:
    if os.environ.get(LAUNCHED):
        return 0
    try:
        raw = sys.stdin.read()
        try:
            given = json.loads(raw) if raw.strip() else {}
        except ValueError:
            given = {}
        given = given if isinstance(given, dict) else {}
        source = given.get("source")
        env, profile, unloaded = harness_of(sys.argv[1:] if argv is None else argv, given)
        start = Path(start_of(env, given, profile)).resolve()
        here = Path(__file__).resolve().parents[1]
    except Exception:
        return 0
    try:
        root = documentation(start)
    except Exception:
        root = None
    # Outside Claude Code, the record and the session's folder first, before anything slow, and
    # wherever the session started (decision of 21/12): said only in a project of the framework.
    left: tuple[list[str], str] | Exception = ([], "")
    if profile is not None and profile.nome != "claude-code":
        try:
            left = traces(here, start, root, profile, env, source)
        except Exception as e:
            left = e
    if root is None:
        return 0
    try:
        if profile is None:
            print(f"{PLUGIN}: the start of this session could not read which harness runs it "
                  f"(hooks/harness.py: {type(unloaded).__name__}: {unloaded}"[:300] + "), and "
                  "says nothing more here.")
            return 0
        mode, pin, where, said = project(root)
    except Exception:
        return 0
    harness = profile.nome
    own: list[str] = []
    if harness != "claude-code":
        try:
            if isinstance(left, Exception):
                raise left
            own = harness_lines(here, profile, env, left)
        except Exception as e:
            own = [f"{PLUGIN}: what the start of a session says in this harness could not be "
                   f"said: {type(e).__name__}: {e}"[:300]]
    # The versions apart: whatever fails in them leaves the to-do to be said.
    try:
        lines = versions(here, pin, where, attendance(harness, env, source), said, harness, env)
    except Exception as e:
        lines = [f"{PLUGIN}: the plugin's version could not be compared here: "
                 f"{type(e).__name__}: {e}"[:300]]
    lines += own
    if not mode or (pin is not None and pin < SINCE):
        say(lines, "", harness, here, root)
        return 0
    todo = here / "skills" / "audit" / "scripts" / "todo.py"
    try:
        r = subprocess.run([sys.executable, str(todo), "--root", str(root), "--summary"],
                           capture_output=True, text=True, timeout=TODO_SECONDS)
        out = r.stdout.strip() if r.returncode == 0 else ""
        why = ([reason((r.stderr or r.stdout).strip().splitlines(), r.returncode)]
               if r.returncode else [])
    except subprocess.TimeoutExpired:
        out, why = "", [f"it took more than {TODO_SECONDS} seconds"]
    except (OSError, subprocess.SubprocessError) as e:
        out, why = "", [f"{type(e).__name__}: {e}"]
    tail = out or (f"The to-do of the additive mode could not be computed here: {why[0][:200]} "
                   "(`references/workstation.md` says what the framework's scripts need)."
                   if why else "")
    say(lines, tail, harness, here, root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
