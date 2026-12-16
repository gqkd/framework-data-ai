#!/usr/bin/env python3
"""The SessionStart hook: in a project of the framework, the plugin's version against the latest
release and the version the project pins; in one in the additive mode, also the to-do in a few
lines.

A plugin's hooks run in every session of everyone who has the plugin enabled, so this one first
looks, with the standard library alone, above the folder the session started in, for a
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

The three versions. The plugin's is its `plugin.json`. The latest release is the highest
`v<x>.<y>.<z>` tag where the plugin comes from, read with `git ls-remote --tags` at most once a
day -- the day it was tried and the last answer kept in `CLAUDE_PLUGIN_DATA`, and nothing read
where there is no such folder -- with a short time limit, no terminal, and git's and ssh's prompts
turned off; a credential helper that is another system's program, as Git Credential Manager from
Windows under WSL, does not see those variables and may still open a window for a private source.
When it cannot be read it says so and uses the last answer kept. From 4.16.0 the git the hook
runs itself has no hook, fsmonitor or `ext` protocol (`SAFE_GIT`, as `exchange.py` runs it), and
`ls-remote` with a URL in the data folder, made first, git climbing to no repository above it, so
that no repository's configuration says what it runs; `todo.py` runs its own. The mode and the pin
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
from datetime import date
from pathlib import Path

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


def shapes():
    """The write guard, beside this hook, for how it reads a repository's shape from its files:
    one function decides for both, and the guard, like this hook, uses the standard library
    alone."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("framework_data_ai_guard",
                                                  Path(__file__).with_name("guard.py"))
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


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


def quiet(call: list[str], outside: Path | None = None) -> str:
    """What `call` writes, run with no terminal and the prompts of `QUIET` turned off, its whole
    process group stopped at the time limit; `""` where it fails. `outside`: the folder it runs
    in, and git climbs to no repository above it -- a call that names no repository of its own
    reads no repository's configuration, whose `url.*.insteadOf`, `core.sshCommand` or
    `protocol.*.allow` would run a command (4.16.0)."""
    env = {**os.environ, **QUIET}
    if outside is not None:
        env["GIT_CEILING_DIRECTORIES"] = str(outside.parent)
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
        call, key = ["git", *SAFE_GIT, "-C", str(here), "ls-remote", "--tags"], str(here)
    elif kind == "remote" and source.get("source") == "github" and source.get("repo"):
        url = f"https://github.com/{source['repo']}.git"
        call, key = ["git", *SAFE_GIT, "ls-remote", "--tags", url], url
    # Not tried: how `known_marketplaces.json` writes a git URL the documentation does not say,
    # and a record of another shape reads as "does not say".
    elif kind == "remote" and source.get("source") == "git" and source.get("url"):
        call, key = ["git", *SAFE_GIT, "ls-remote", "--tags", str(source["url"])], \
            str(source["url"])
    else:
        return None, "where the plugin comes from does not say"
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    if not data:
        return None, "no data folder to keep it in, so it is not read"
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
            out = quiet(call, None if named else Path(data).resolve())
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
             said: str = "") -> list[str]:
    """The lines on the three versions; `how` is `ask` at the start of an attended session,
    `again` when it did not just start, `alone` when nobody attends it; `said`, what the
    project's `framework_version` holds where it does not read as a version."""
    try:
        meta = json.loads((here / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        mine = version("framework_version: " + str(meta.get("version", "")))
    except (OSError, UnicodeError, ValueError, AttributeError):
        mine = None
    kind, market, record = installed(here)
    latest, note = latest_release(kind, record, here)
    release = (shown(latest) + (f" ({note})" if note else "")) if latest else f"unknown ({note})"
    out = [f"{PLUGIN}: this plugin is {shown(mine)}; the latest release is {release}; the "
           f"project pins {shown(pin) if pin else 'no version that reads'} {where}."]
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
                "again": "This session did not just start -- it was resumed, cleared, compacted "
                         "or forked --: do not ask the person to accept it.",
                "alone": "Nobody attends this session -- Claude Code says so, as under `claude "
                         "-p` --, so nobody can answer: do not ask; say it, with the three "
                         "versions, at the top of your final answer."}[how])
    if behind or behind_pin:
        out.append(update_road(kind, market, here, latest))
    return out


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


def main() -> int:
    if os.environ.get(LAUNCHED):
        return 0
    try:
        raw = sys.stdin.read()
        try:
            given = json.loads(raw) if raw.strip() else {}
            source = given.get("source") if isinstance(given, dict) else None
        except ValueError:
            source = None
        start = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()
        root = documentation(start)
        if root is None:
            return 0
        mode, pin, where, said = project(root)
        here = Path(__file__).resolve().parents[1]
    except Exception:
        return 0
    # The versions apart: whatever fails in them leaves the to-do to be said.
    try:
        how = ("alone" if os.environ.get(ALONE[0]) == ALONE[1] else
               "again" if source in AGAIN else "ask")
        print("\n".join(versions(here, pin, where, how, said)))
    except Exception as e:
        print(f"{PLUGIN}: the plugin's version could not be compared here: "
              f"{type(e).__name__}: {e}"[:300])
    if not mode or (pin is not None and pin < SINCE):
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
    if out:
        print(out)
    elif why:
        print(f"The to-do of the additive mode could not be computed here: {why[0][:200]} "
              "(`references/workstation.md` says what the framework's scripts need).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
