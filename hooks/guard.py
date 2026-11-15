#!/usr/bin/env python3
"""The write guard: a `PreToolUse` hook on Write, Edit and NotebookEdit that stops an agent
writing outside the place it works in -- and, since 4.14.0, on Bash, where it judges the
commands of the code session `exchange.py code` launched alone.

THE RULE. An agent writes in the repository its session started in and in that repository's
worktrees, in the exchange between sessions, in what Claude Code itself has a session keep --
its scratchpad, the project's memory, the plans -- and in the folders the person lists in the
plugin's `allowed_dirs` option. For anything else it asks the person. Never, since 4.14.0, in a
repository's git folder -- a `.git` on the way, or the folder the repository's worktrees share
--, wherever it is: git runs its hooks and reads its configuration with the person's whole
access, outside any sandbox, and the documentation session runs git in the code session's
worktree. Permission rules cannot
say this: an exception to a rule on what lies outside the project holds only against rules
relative to the current folder.

WHERE IT HOLDS. In the working folder only: a repository with `.framework/`, and the
repositories beside it in the same parent folder -- the code repositories, the worktrees
`work.py open` creates there. Anywhere else it lets every write through and says nothing: a
plugin's hooks run in every session of everyone who has the plugin enabled, and a session
that has nothing to do with the framework is not the framework's to fence. Inside, it holds
for every project, whatever version it pins and whatever its mode: it follows the plugin.

HOW IT ANSWERS. Exit 0 lets the call through; exit 2 stops it, and what it writes on stderr
is what the agent reads. Any other exit lets the call through as well, which is why the
guard uses the standard library alone, and why, once it knows it is in the working folder,
an error of its own stops the call instead of letting it pass. It sees the shell of one
session alone, since 4.14.0: the code session `exchange.py code` launches, which carries its
mark, and there only a command that writes a file through an option of a read -- git's
`--output`, the validator's `--emit-index` --; it stops that session's Write and Edit on Claude
Code's settings files, which it reads at its next run. For the rest `references/workstation.md`
says what limits Bash.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EXCHANGE = "_scambio"       # beside the repositories, the name references/workstation.md fixes
SESSIONS = Path(".framework") / "sessions.yaml"
# The mark `exchange.py code` puts in the environment of the code session it launches, which its
# hooks inherit: only a launched code session carries it (4.14.0).
LAUNCHED = "FRAMEWORK_DATA_AI_TRANCHE"
# What Claude Code reads at the next run of a session started in a folder -- its settings, with
# their sandbox and hooks, its instructions, its servers --: never the launched code session's
# to write, since `exchange.py code` resumes it under them.
CLAUDE_FILES = ("CLAUDE.md", "CLAUDE.local.md", ".mcp.json")
# git's own options that take a value after a space, skipped to find its command.
GIT_VALUED = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path",
              "--config-env")


def real(path: Path | str) -> Path:
    """The path with every link resolved, so that a link inside the repository pointing
    outside is outside. A file not written yet resolves through the folders that exist."""
    return Path(os.path.realpath(os.path.expanduser(str(path))))


def repository(start: Path) -> Path | None:
    """The working tree that holds `start`: the nearest folder with a `.git`, file or folder."""
    for folder in (start, *start.parents):
        if (folder / ".git").exists():
            return folder
    return None


def in_working_folder(repo: Path) -> bool:
    """A repository with `.framework/`, or one beside such a repository. A folder beside it
    this user cannot look into is not one, rather than an error that would turn the guard off
    for every repository there; a parent folder nobody may list says nothing either way, and
    is taken as not a working folder."""
    def framework(folder: Path) -> bool:
        try:
            return (folder / ".framework").is_dir()
        except OSError:
            return False
    if framework(repo):
        return True
    try:
        siblings = sorted(repo.parent.iterdir())
    except OSError:
        return False
    return any(framework(s) for s in siblings)


def worktrees(repo: Path) -> list[Path]:
    """The repository's working trees, the main checkout among them, as git lists them; the
    repository alone when git cannot say."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "worktree", "list", "--porcelain"],
                           capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return [repo]
    found = [Path(line[len("worktree "):]) for line in r.stdout.splitlines()
             if line.startswith("worktree ")] if r.returncode == 0 else []
    return found or [repo]


def exchanges(repo: Path) -> list[Path]:
    """`_scambio` beside the repository, and the place `.framework/sessions.yaml` declares, if
    another, each only as a folder beside the repository that is not a repository itself, once
    links are followed: `..`, a path further out, a repository beside, or a link to any of
    them would open what the guard closes. The declaration is read from the last commit of the
    session's branch, not from the file on disk, which the session may write with these very
    tools; a commit, which the shell makes, can still move it, as far as a folder beside: the
    shell is outside the guard anyway. Read with a pattern rather than a YAML parser, which
    the standard library does not have."""
    names = [EXCHANGE]
    try:
        r = subprocess.run(["git", "-C", str(repo), "show", f"HEAD:{SESSIONS.as_posix()}"],
                           capture_output=True, text=True, timeout=5)
        m = re.search(r"^exchange:[ \t]*(['\"]?)([^'\"#\n]+?)\1[ \t]*(?:#.*)?$", r.stdout, re.M)
        value = m.group(2).strip().rstrip("/") if r.returncode == 0 and m else ""
        if value.startswith("../") and re.fullmatch(r"[^/\\]+", value[3:]) \
                and value[3:] not in (".", ".."):
            names.append(value[3:])
    except (OSError, subprocess.SubprocessError):
        pass
    def repository_or_closed(place: Path) -> bool:
        try:
            return (place / ".git").exists()
        except OSError:     # one this user cannot look into is not taken for the exchange
            return True
    places = [real(repo.parent / name) for name in dict.fromkeys(names)]
    return [p for p in places if p.parent == real(repo.parent) and not repository_or_closed(p)]


def personal(raw: str | None, base: Path) -> list[Path]:
    """The folders of the plugin's `allowed_dirs` option, relative ones against the folder that
    holds the repositories. How Claude Code puts a list into one variable is not documented: a
    JSON list is read as one, anything else as one path per line, comma or path separator."""
    if not raw or not raw.strip():
        return []
    try:
        value = json.loads(raw)
    except ValueError:
        value = None
    items = value if isinstance(value, list) else re.split(f"[\n,{re.escape(os.pathsep)}]", raw)
    paths = [Path(os.path.expanduser(str(i).strip())) for i in items if str(i).strip()]
    return [p if p.is_absolute() else base / p for p in paths]


def slug(folder: str | Path) -> str:
    """How Claude Code names a project's folders: every character not a letter or a digit
    becomes `-`."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(folder))


def claude_writes(path: Path, data: dict, start: str, main: Path) -> bool:
    """What Claude Code itself has a session write with these tools: its scratchpad, the memory
    of its project and the plans. The scratchpad is the one the hook is given; when it is not
    given -- the session of the one live test, started with `-p`, was not given one -- it is
    where Claude Code's documentation says it goes on Linux and macOS, `claude-<uid>/<folder
    of the session>/<session>/scratchpad` in the temporary folder, and where
    `CLAUDE_CODE_TMPDIR` moves it, with or without `claude-<uid>`, which the documentation
    does not say. Windows has no uid: there only the scratchpad given counts. The memory is
    the project's, named after the main checkout, which the worktrees share, or after the
    folder the session started in: not the memory other projects load when they start."""
    scratch = [data.get("scratchpad_dir")]
    uid = getattr(os, "getuid", None)
    if data.get("session_id") and uid:
        tail = Path(slug(start), str(data["session_id"]), "scratchpad")
        moved = os.environ.get("CLAUDE_CODE_TMPDIR")
        scratch += ([Path(moved, f"claude-{uid()}", tail), Path(moved, tail)] if moved
                    else [Path(tempfile.gettempdir(), f"claude-{uid()}", tail)])
    if any(s and inside(path, real(s)) for s in scratch):
        return True
    config = real(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    if inside(path, config / "plans"):
        return True
    return any(inside(path, config / "projects" / slug(p) / "memory") for p in {main, start})


def inside(path: Path, folder: Path) -> bool:
    return path == folder or folder in path.parents


def git_folder(repo: Path) -> Path | None:
    """The git folder the repository's worktrees share, as `git rev-parse --git-common-dir`
    names it: its hooks, its configuration, its `worktrees/`."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--path-format=absolute",
                            "--git-common-dir"], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return real(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None


def in_git(path: Path, repo: Path) -> Path | None:
    """The git folder a path is in: any `.git` on its way -- a folder, or the file a worktree
    holds --, or the repository's shared one, wherever it is."""
    for folder in (path, *path.parents):
        if folder.name == ".git":
            return folder
    common = git_folder(repo)
    return common if common is not None and inside(path, common) else None


def claude_setting(path: Path) -> bool:
    """A file of Claude Code's that a session started in its folder reads at its next run."""
    return path.name in CLAUDE_FILES or (path.parent.name == ".claude"
                                         and path.name.startswith("settings")
                                         and path.name.endswith(".json"))


def _commands(text: str) -> list[list[str]]:
    """The simple commands of a shell line, each the list of its words as the shell reads
    them: quotes and backslashes taken off, and the pieces of one word joined -- `--o""utput`
    and `--outpu\\t` are `--output` --; the line cut at `;`, `&`, `|`, `(`, `)`, a backtick and
    a new line, never inside quotes, and never at the `&` of a redirection, `2>&1`. A quote
    left open runs to the end of the line, as the body of a heredoc may leave one."""
    commands: list[list[str]] = []
    words: list[str] = []
    word: list[str] = []
    quoted = False

    def end_word() -> None:
        nonlocal word, quoted
        if word or quoted:
            words.append("".join(word))
        word, quoted = [], False

    def end_command() -> None:
        nonlocal words
        end_word()
        if words:
            commands.append(words)
        words = []

    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "\\":
            if i + 1 < n and text[i + 1] != "\n":
                word.append(text[i + 1])
            i += 2
        elif c == "'":
            end = text.find("'", i + 1)
            end = n if end < 0 else end
            word.append(text[i + 1:end])
            quoted = True
            i = end + 1
        elif c == '"':
            i += 1
            while i < n and text[i] != '"':
                if text[i] == "\\" and i + 1 < n:
                    i += 1
                word.append(text[i])
                i += 1
            quoted = True
            i += 1
        elif c in " \t\r":
            end_word()
            i += 1
        elif c in ";|()`\n" or (c == "&" and not "".join(word).endswith(("<", ">"))
                                 and text[i + 1:i + 2] != ">"):
            end_command()
            i += 1
        else:
            word.append(c)
            i += 1
    end_command()
    return commands


def writes_a_file(command: str, depth: int = 0) -> str | None:
    """The option by which a command of the launched code session writes a file where the
    guard would not let Write reach: git's `--output` -- `log`, `diff`, `show` take it -- and
    `--output-directory`, under any prefix git takes for them, and `-o` for `format-patch` and
    `archive`, alone or among other short options; the validator's `--emit-index` under any
    prefix argparse takes for it, `--e` the shortest. A word that holds a space -- a quoted
    one, `bash -c "..."` -- is read again as a command. The line is read as written: an option
    a variable, an alias or `eval` builds is not seen. The rules the launch grants would let
    them through, and a rule that denies them, alone, was not tried. `None` where there is
    none."""
    for words in _commands(command):
        for i, word in enumerate(words):
            if depth < 3 and re.search(r"\s", word):
                found = writes_a_file(word, depth + 1)
                if found:
                    return found
            name = word.rsplit("/", 1)[-1]
            if name == "git":
                rest, j = words[i + 1:], 0
                while j < len(rest) and rest[j].startswith("-"):
                    j += 2 if rest[j] in GIT_VALUED else 1
                sub = rest[j] if j < len(rest) else ""
                for arg in rest[j + 1:]:
                    option = arg.split("=", 1)[0]
                    # git takes a long option under any prefix no other option shares: for
                    # `log`, `diff`, `show` `--output-indicator-*` leaves `--output` whole, and
                    # a shorter prefix git refuses anyway.
                    if len(option) >= 3 and "--output-directory".startswith(option):
                        return f"git {sub} {option}"
                    if sub in ("format-patch", "archive") and re.match(r"-[^-]*o", arg):
                        return f"git {sub} -o"
            elif name == "validate.py":
                for arg in words[i + 1:]:
                    option = arg.split("=", 1)[0]
                    if len(option) >= 3 and "--emit-index".startswith(option):
                        return f"validate.py {option}"
    return None


def decide_bash(data: dict) -> int:
    """A command of the launched code session: one that writes a file through an option of a
    read is stopped. Any other session's commands, and the other commands, pass: what limits
    Bash is the sandbox (`references/workstation.md`)."""
    if not os.environ.get(LAUNCHED):
        return 0
    found = writes_a_file(str((data.get("tool_input") or {}).get("command") or ""))
    if found is None:
        return 0
    print(f"The framework's write guard stops this command: `{found}` writes a file, which the "
          "launch of a code session never grants -- it would write outside what the guard lets "
          "Write reach. Run the command without that option, and read its output instead; do "
          "not write the file another way.", file=sys.stderr)
    return 2


def decide(data: dict, start: str, repo: Path) -> int:
    given = data.get("tool_input") or {}
    target = given.get("file_path") or given.get("notebook_path")
    if not target:
        print("The framework's write guard found no path in this call, and stops it: ask the "
              "person.", file=sys.stderr)
        return 2
    path = real(Path(start, os.path.expanduser(str(target))))
    # Never, for the launched code session, a file of Claude Code's it reads at its next run
    # (4.14.0): `exchange.py code` resumes it under them.
    if os.environ.get(LAUNCHED) and claude_setting(path):
        print(f"The framework's write guard stops this write: {path} is a file of Claude Code's "
              "that the launched code session reads at its next run -- its settings, its "
              "sandbox and hooks, its instructions --, which the code session does not write. "
              "Say what you would change in your final answer: the documentation session asks "
              "the person.", file=sys.stderr)
        return 2
    # Never a repository's git folder, for any session (4.14.0): its hooks, its configuration
    # and the files that point a worktree at it are run and read by git, outside a sandbox too,
    # with the person's whole access. No skill writes there with these tools.
    held = in_git(path, repo)
    if held is not None:
        print(f"The framework's write guard stops this write: {path} is in a repository's git "
              f"folder ({held}), whose hooks, configuration and worktree files git runs and "
              "reads with the person's whole access, outside any sandbox. No skill writes there "
              "with these tools. Do not write it another way -- through the shell, a copy or a "
              "script --: ask the person.", file=sys.stderr)
        return 2
    trees, exchange = worktrees(repo), exchanges(repo)
    places = [*trees, *exchange,
              *personal(os.environ.get("CLAUDE_PLUGIN_OPTION_ALLOWED_DIRS"), repo.parent)]
    if claude_writes(path, data, start, trees[0]) or any(inside(path, real(p)) for p in places):
        return 0
    print(f"The framework's write guard stops this write: {path} is outside what this session "
          f"may write. It may write in {repo} and its worktrees, in the exchange "
          f"({', '.join(map(str, exchange)) or 'none here'}), in what Claude Code keeps for the "
          "session and in the folders of the plugin option `allowed_dirs`. Do not write it "
          f"another way -- through the shell, a copy, or a change to `{SESSIONS.as_posix()}` "
          "-- ask the person, who can open a session in that folder or add it to "
          "`allowed_dirs`.",
          file=sys.stderr)
    return 2


def main() -> int:
    try:
        data = json.load(sys.stdin)
        if data.get("tool_name") == "Bash":
            # Only the launched code session's, and before anything else: `hooks/hooks.json`
            # returns in the shell where the mark is not set, and the guard run by hand, or
            # through another hook, still lets every other session's commands through.
            if not os.environ.get(LAUNCHED):
                return 0
    except Exception:       # not knowing what it is, it is not the guard's place to stop
        return 0
    if data.get("tool_name") == "Bash":
        try:
            return decide_bash(data)
        except Exception as e:  # a command of the launched code session nobody judged
            print(f"The framework's write guard could not judge this command "
                  f"({type(e).__name__}: {e}), and stops it: run it again, one command alone.",
                  file=sys.stderr)
            return 2
    try:
        start = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
        repo = repository(real(start))
        if repo is None or not in_working_folder(repo):
            return 0
    except Exception:       # not knowing where it is, it is not the guard's place to stop
        return 0
    try:
        return decide(data, start, repo)
    except Exception as e:  # inside the working folder, a write nobody judged is not let through
        print(f"The framework's write guard could not judge this write "
              f"({type(e).__name__}: {e}), and stops it: ask the person.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
