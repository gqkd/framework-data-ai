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
worktree. Permission rules cannot say this: an exception to a rule on what lies outside the
project holds only against rules relative to the current folder. The repository and its
worktrees are read from their files, not asked of git (4.16.0): a main checkout is a folder
whose `.git` is a folder, not a link, with no `commondir`; a worktree is a folder whose `.git`
file points at `<main>/.git/worktrees/<name>`, and that entry points back at it. Anything else
is the folder alone: a `.git` or an entry of `.git/worktrees/` rewritten widens nothing.
`.claude/skills/` and `.claude/rules/`, which Claude Code loads as instructions, only in the
session's own repository and its worktrees (4.16.0).

THE LAUNCHED CODE SESSION (4.16.0). The code session `exchange.py code` launches carries its
mark, and the launch puts beside it the folders it writes: its worktree, its folder in the
exchange, and the person's `allowed_dirs` the launch grants, absolute and filtered there. With
the mark the guard reads its place from those alone, wherever the session started and whatever
git says: Write, Edit and NotebookEdit reach them and the session's scratchpad, nothing else --
not Claude Code's memory nor its plans, not the main checkout of the code repository, not a
file a link brings into the worktree, never a folder named `.claude` nor a file Claude Code
reads as instructions --, and without them nothing. It runs no git.

WHERE IT HOLDS. In the working folder only: a repository with `.framework/`, and the
repositories beside it in the same parent folder -- the code repositories, the worktrees
`work.py open` creates there. Anywhere else it lets every write through and says nothing: a
plugin's hooks run in every session of everyone who has the plugin enabled, and a session
that has nothing to do with the framework is not the framework's to fence. Inside, it holds
for every project, whatever version it pins and whatever its mode: it follows the plugin. The
launched code session it judges wherever it is.

HOW IT ANSWERS. Exit 0 lets the call through; exit 2 stops it, and what it writes on stderr
is what the agent reads. Any other exit lets the call through as well, which is why the
guard uses the standard library alone, and why, once it knows it is in the working folder,
an error of its own stops the call instead of letting it pass. It sees the shell of one
session alone, since 4.14.0: the launched code session, and there only a command that writes a
file through an option of a read -- git's `--output`, the validator's `--emit-index` --, and,
since 4.16.0, a command written with what the shell expands before it runs -- `$'...'`,
`$"..."`, brace expansion --, which it does not read and asks to be written again; since 4.17.0
a commit while a merge or a rebase is in progress in its worktree -- the launch grants the
commit, not the one of such a step, which stays the documentation session's --, a git command
the launch does not grant -- another command or an alias, an option of git's before its command,
a `GIT_...=`, `--continue` with no step in progress, a commit that rewrites the one before,
passes by the hooks or has git read a file outside its worktree and its folder --, the validator
with a word the shell builds, and every command whose output the shell sends to a file but to
`/dev/null` or a descriptor. Names are
compared, on the side of what it refuses, without regard to case: a file system that ignores
it would let `.GIT/config` through. For the rest `references/workstation.md` says what limits
Bash.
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
# hooks inherit: only a launched code session carries it (4.14.0). Beside it, with the same
# prefix, the folders the launch gives the session (4.16.0): its worktree, its folder in the
# exchange, and the `allowed_dirs` it grants, a JSON list of absolute paths.
LAUNCHED = "FRAMEWORK_DATA_AI_TRANCHE"
LAUNCH_TREE = f"{LAUNCHED}_COPIA"
LAUNCH_FOLDER = f"{LAUNCHED}_SCAMBIO"
LAUNCH_DIRS = f"{LAUNCHED}_CARTELLE"
# Files Claude Code reads, as instructions or servers, at the next run of a session started in
# a folder -- or beneath it --: never the launched code session's to write, nor anything in a
# folder named `.claude`, whatever Claude Code keeps there -- settings, skills, rules, agents,
# commands, the scripts of hooks -- since `exchange.py code` resumes it under them (4.16.0).
CLAUDE_FILES = ("CLAUDE.md", "CLAUDE.local.md", ".mcp.json", "AGENTS.md")
CLAUDE_FOLDER = ".claude"
# The folders of `.claude` that Claude Code loads as instructions, which a session not launched
# writes only in its own repository and its worktrees (4.16.0).
INSTRUCTIONS = ("skills", "rules")
# git's own options that take a value after a space, skipped to find its command.
GIT_VALUED = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path",
              "--config-env")
# git as `exchange.py` runs it (`SAFE_GIT`), copied, since the guard imports nothing of the
# framework: no hook, no fsmonitor, no `ext` protocol.
SAFE_GIT = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")
# How the guard asks the launched code session to write a command again (4.16.0): not a denied
# action, and `exchange.py` reads it apart (`GUARD_ASKS_A_REWRITE`), never as a stop.
REWRITE = "The framework's guard cannot read this command as written"
# How the guard stops a commit of the launched code session while a merge or a rebase is in
# progress in its worktree (4.17.0): the launch grants the commit, and the commit that concludes
# a merge of the base, or a step of a rebase, stays the documentation session's, on the person's
# yes. `exchange.py` reads it apart (`GUARD_STOPS_A_COMMIT`), as the stop on that commit.
STEP = "The framework's guard stops this commit"
# What git leaves in a worktree's git folder while a merge or a rebase is in progress there.
IN_PROGRESS = ("MERGE_HEAD", "rebase-merge", "rebase-apply")
# How the guard stops a git command of the launched code session in a form the launch does not
# grant (4.17.0): a git command but those `GRANTED_GIT` names -- an alias among them, which the
# guard cannot tell from one of git's own --, an option of git's before its command, a `GIT_*=`
# on the line, `--continue` of a merge or a rebase with none in progress, and a commit that
# rewrites one, passes by the hooks, or has git read a file elsewhere. `exchange.py` reads it
# apart (`GUARD_STOPS_A_FORM`), a stop with no rule.
FORM = "The framework's guard stops this git command"
# The git commands the launch grants (`exchange.py`, `granted`): to read the worktree, to add, to
# commit.
GRANTED_GIT = ("status", "diff", "log", "show", "add", "commit")
# What may stand before a command and run it -- a word of the shell's, a command that runs the
# next one --: a git after them, their options and a number, is read as the command.
WRAPPERS = ("env", "command", "exec", "nohup", "time", "nice", "sudo", "doas", "xargs",
            "timeout", "stdbuf", "setsid", "builtin", "if", "then", "else", "elif", "do",
            "while", "until", "!", "{")
# The shells that run a quoted word as a command: a redirection inside it is read too.
SHELLS = ("bash", "sh", "zsh", "dash", "ksh", "eval")
# What the stop on a git command not granted says it grants (4.17.0).
GIT_GRANTED = ("The launch grants git to read your worktree from it -- `git status`, `diff`, "
               "`log`, `show` --, `git add`, and the commit as the first prompt writes it, "
               "`git commit -F` with the file of your folder it names: never another git command "
               "or an alias, an option of git's before its command (`-c`, `-C`, `--git-dir`, "
               "`--work-tree`), a `GIT_...=` on the line, `--continue` of a merge or a rebase, "
               "nor a commit that rewrites one (`--amend`), passes by the hooks (`--no-verify`, "
               "`-n`) or has git read a file outside your worktree and your folder. A fix goes "
               "in a commit of its own. Do not do it another way: stop, and say in your final "
               "answer what you needed.")
# `git commit`'s options that take a value (`git commit -h`): a short one the rest of its word or
# the word after, a long one after `=` or the word after -- skipped, so that a message `-m "-n"`
# is no option. Of these, the ones whose value is a file git reads.
COMMIT_SHORT_VALUED = "FmcCtU"
COMMIT_LONG_VALUED = ("file", "message", "author", "date", "reedit-message", "reuse-message",
                      "fixup", "squash", "trailer", "template", "cleanup", "unified",
                      "inter-hunk-context", "pathspec-from-file")
COMMIT_SHORT_FILES = "Ft"
COMMIT_LONG_FILES = ("file", "template", "pathspec-from-file")
# How the guard stops a command of the launched code session whose output the shell sends to a
# file (4.17.0): every command -- the launch grants none to write with the shell, and Claude Code
# checks the target of a redirection apart from the rule that grants the command --, but to
# `/dev/null` or another descriptor, `2>&1`. `exchange.py` reads it apart
# (`GUARD_STOPS_A_REDIRECT`).
REDIRECT = "The framework's write guard stops this redirection"


def real(path: Path | str) -> Path:
    """The path with every link resolved, so that a link inside the repository pointing
    outside is outside. A file not written yet resolves through the folders that exist."""
    return Path(os.path.realpath(os.path.expanduser(str(path))))


def folded(path: Path | str) -> str:
    """A path as a file system that ignores case reads it: compared so on the side of what the
    guard refuses, never on the side of what it lets through."""
    return os.path.normcase(str(path)).casefold()


def inside(path: Path, folder: Path) -> bool:
    return path == folder or folder in path.parents


def inside_folded(path: Path, folder: Path) -> bool:
    """`inside`, without regard to case, and the same file where both exist."""
    p, f = folded(path), folded(folder).rstrip(os.sep)
    if p == f or p.startswith(f + os.sep):
        return True
    for step in (path, *path.parents):
        try:
            if step.exists() and folder.exists() and os.path.samefile(step, folder):
                return True
        except OSError:
            pass
    return False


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


def _text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _pointed(text: str | None, base: Path, prefix: str = "") -> Path | None:
    """The path a git file names -- a `.git` file's `gitdir: `, a worktree entry's `gitdir` or
    `commondir` --, relative ones against `base`, resolved."""
    line = (text or "").splitlines()[0].strip() if (text or "").strip() else ""
    if not line.startswith(prefix):
        return None
    value = line[len(prefix):].strip()
    return real(Path(value) if os.path.isabs(value) else base / value) if value else None


def _same(a: Path | None, b: Path | None) -> bool:
    if a is None or b is None:
        return False
    if a == b:
        return True
    try:
        return a.exists() and b.exists() and os.path.samefile(a, b)
    except OSError:
        return False


def main_git(folder: Path) -> Path | None:
    """The git folder of a main checkout: its `.git`, a folder, not a link, with no `commondir`
    -- the definition `exchange.py` holds the code repository to (4.16.0)."""
    git = folder / ".git"
    try:
        if git.is_symlink() or not git.is_dir() or (git / "commondir").exists():
            return None
    except OSError:
        return None
    return real(git)


def true_worktree(folder: Path) -> tuple[Path, Path] | None:
    """The main checkout and the git folder it shares, for a worktree whose `.git` file points at
    `<main>/.git/worktrees/<name>`, whose entry's `commondir` names that same folder and whose
    `gitdir` points back at the worktree's `.git`; `None` for anything else."""
    git = folder / ".git"
    try:
        if git.is_symlink() or not git.is_file():
            return None
    except OSError:
        return None
    entry = _pointed(_text(git), folder, "gitdir:")
    if entry is None or entry.parent.name != "worktrees":
        return None
    common = entry.parent.parent
    if not _same(_pointed(_text(entry / "commondir"), entry), common) \
            or not _same(main_git(common.parent), common) \
            or not _same(_pointed(_text(entry / "gitdir"), entry), real(git)):
        return None
    return common.parent, common


def shape(repo: Path) -> tuple[Path, Path] | None:
    """The main checkout and the git folder of the repository whose working tree is `repo`, read
    from its files; `None` where its `.git` is neither a main checkout's nor a true worktree's."""
    common = main_git(repo)
    return (real(repo), common) if common is not None else true_worktree(repo)


def worktrees(repo: Path) -> list[Path]:
    """The repository's working trees, the main checkout first, read from files: the folders the
    entries of its `.git/worktrees/` name that are true worktrees of it. The folder alone where
    its `.git` is neither a main checkout's nor a true worktree's."""
    found = shape(repo)
    if found is None:
        return [repo]
    main, common = found
    trees = [main]
    try:
        entries = sorted((common / "worktrees").iterdir())
    except OSError:
        entries = []
    for entry in entries:
        back = _pointed(_text(entry / "gitdir"), entry)
        if back is None or back.name != ".git":
            continue
        tree = true_worktree(back.parent)
        if tree is not None and _same(tree[1], common) and back.parent not in trees:
            trees.append(back.parent)
    return trees


def git_folders(repo: Path) -> list[Path]:
    """The git folders the repository's `.git` names, read from files, for what the guard
    refuses: the `.git` folder and its `commondir`, or the folder a `.git` file points at and its
    `commondir`, whatever their shape -- refusing more there opens nothing."""
    git, found = repo / ".git", []
    try:
        if git.is_dir():
            found.append(real(git))
            base = real(git)
        elif git.is_file():
            base = _pointed(_text(git), repo, "gitdir:")
            if base is not None:
                found.append(base)
        else:
            base = None
    except OSError:
        base = None
    if base is not None:
        common = _pointed(_text(base / "commondir"), base)
        if common is not None:
            found.append(common)
    return found


def exchanges(repo: Path) -> list[Path]:
    """`_scambio` beside the repository, and the place `.framework/sessions.yaml` declares, if
    another, each only as a folder beside the repository that is not a repository itself, once
    links are followed: `..`, a path further out, a repository beside, or a link to any of
    them would open what the guard closes. The declaration is read from the last commit of the
    session's branch, not from the file on disk, which the session may write with these very
    tools, and only where the repository is a main checkout or a true worktree, with git's
    hooks, fsmonitor and text conversion off; a commit, which the shell makes, can still move
    it, as far as a folder beside: the shell is outside the guard anyway. Read with a pattern
    rather than a YAML parser, which the standard library does not have."""
    names = [EXCHANGE]
    try:
        r = subprocess.run(["git", *SAFE_GIT, "-C", str(repo), "show", "--no-textconv",
                            f"HEAD:{SESSIONS.as_posix()}"],
                           capture_output=True, text=True, timeout=5) \
            if shape(repo) is not None else None
        m = re.search(r"^exchange:[ \t]*(['\"]?)([^'\"#\n]+?)\1[ \t]*(?:#.*)?$", r.stdout, re.M) \
            if r is not None else None
        value = m.group(2).strip().rstrip("/") if r is not None and r.returncode == 0 and m \
            else ""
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


def scratchpad(path: Path, data: dict, start: str) -> bool:
    """The session's scratchpad: the one the hook is given; when it is not given -- the session
    of the one live test, started with `-p`, was not given one -- where Claude Code's
    documentation says it goes on Linux and macOS, `claude-<uid>/<folder of the
    session>/<session>/scratchpad` in the temporary folder, and where `CLAUDE_CODE_TMPDIR` moves
    it, with or without `claude-<uid>`, which the documentation does not say. Windows has no
    uid: there only the scratchpad given counts."""
    scratch = [data.get("scratchpad_dir")]
    uid = getattr(os, "getuid", None)
    if data.get("session_id") and uid:
        tail = Path(slug(start), str(data["session_id"]), "scratchpad")
        moved = os.environ.get("CLAUDE_CODE_TMPDIR")
        scratch += ([Path(moved, f"claude-{uid()}", tail), Path(moved, tail)] if moved
                    else [Path(tempfile.gettempdir(), f"claude-{uid()}", tail)])
    return any(s and inside(path, real(s)) for s in scratch)


def claude_config() -> Path:
    return real(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def memory_or_plans(path: Path, start: str, main: Path) -> bool:
    """The memory of the session's project, named after the main checkout, which the worktrees
    share, or after the folder the session started in -- not the memory other projects load
    when they start --, and the plans."""
    config = claude_config()
    if inside(path, config / "plans"):
        return True
    return any(inside(path, config / "projects" / slug(p) / "memory") for p in {main, start})


def claude_writes(path: Path, data: dict, start: str, main: Path) -> bool:
    """What Claude Code itself has a session not launched write with these tools: its
    scratchpad, the memory of its project and the plans."""
    return scratchpad(path, data, start) or memory_or_plans(path, start, main)


def in_git(path: Path, repo: Path) -> Path | None:
    """The git folder a path is in: any `.git` on its way -- a folder, or the file a worktree
    holds --, or a git folder the repository's `.git` names, wherever it is; without regard to
    case."""
    for folder in (path, *path.parents):
        if folded(folder.name) == ".git":
            return folder
    for common in git_folders(repo):
        if inside_folded(path, common):
            return common
    return None


def claude_setting(path: Path, given: Path | None = None) -> bool:
    """For the launched code session: a file Claude Code reads at the next run of a session
    started in its folder, or beneath it -- anything in a folder named `.claude`, at any depth,
    and the files of `CLAUDE_FILES` -- in the path as the call gives it, made absolute with its
    links kept, or once they are resolved: a `.claude` swapped for a link leaves the second."""
    names = {folded(n) for n in CLAUDE_FILES}
    for p in (path, given):
        if p is None:
            continue
        if folded(p.name) in names or any(folded(part) == CLAUDE_FOLDER for part in p.parts[:-1]):
            return True
    return False


def instructions(path: Path) -> bool:
    """A file in `.claude/skills/` or `.claude/rules/`, without regard to case."""
    parts = [folded(p) for p in path.parts[:-1]]
    return any(a == CLAUDE_FOLDER and b in INSTRUCTIONS for a, b in zip(parts, parts[1:]))


def expanded(command: str) -> str | None:
    """The first spelling of a shell line that the shell expands before the command runs and
    `_commands` does not read: `$'...'`, `$"..."`, and brace expansion -- a word with `{a,b}` or
    `{1..3}` outside quotes. Read with `_commands`' rules for quotes and backslashes: `${VAR}`,
    a brace inside quotes (`awk '{print $1}'`, `"{a,b}"`) and an escaped one pass. `None` where
    there is none. Decoding every expansion of the shell would be fragile: a line that holds one
    is written again without it."""
    plain: list[str] = []           # the line, with what quotes and backslashes hold blanked
    i, n = 0, len(command)
    while i < n:
        c = command[i]
        if c == "\\":
            plain.append("\0")
            i += 2
        elif c == "$" and i + 1 < n and command[i + 1] in "'\"":
            return f"${command[i + 1]}...{command[i + 1]}"
        elif c == "'":
            end = command.find("'", i + 1)
            end = n if end < 0 else end
            plain.append("\0")
            i = end + 1
        elif c == '"':
            i += 1
            while i < n and command[i] != '"':
                i += 2 if command[i] == "\\" else 1
            plain.append("\0")
            i += 1
        else:
            plain.append(c)
            i += 1
    word = r"[^\s;&|()<>`{}]"
    m = re.search(rf"(?<!\$)\{{{word}*?(?:,|\.\.){word}*?\}}", "".join(plain))
    return m.group(0).replace("\0", "...") if m else None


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


def spelled(command: str, depth: int = 0) -> str | None:
    """What `expanded` finds in a command, or in a word of it that holds a space -- a quoted
    one, `bash -c "..."`, read again as a command, as `writes_a_file` reads it --: the shell
    that runs that word expands it too. A quoted text no shell runs, `git commit -m "{a,b}"`,
    is asked to be written again as well: the guard does not know which words a shell runs."""
    found = expanded(command)
    if found is not None or depth >= 3:
        return found
    for words in _commands(command):
        for word in words:
            if re.search(r"\s", word):
                found = spelled(word, depth + 1)
                if found is not None:
                    return found
    return None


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
                if "`" in command:
                    return "validate.py with a backtick on the line, which the shell replaces"
                for arg in words[i + 1:]:
                    if "$" in arg:
                        # What the shell builds as it runs -- `"$(printf -)-e"` -- may become
                        # `--emit-index` (4.17.0): the rule the commit has.
                        return f"validate.py {arg}, a word the shell builds as it runs"
                    option = arg.split("=", 1)[0]
                    if len(option) >= 3 and "--emit-index".startswith(option):
                        return f"validate.py {option}"
    return None


def commits(command: str) -> str | None:
    """A git command of the line that commits: `git commit`, `git merge --continue`, `git rebase
    --continue`, read as `writes_a_file` reads git, a word that holds a space read again as a
    command. `None` where there is none."""
    for words in _commands(command):
        for i, word in enumerate(words):
            if re.search(r"\s", word) and commits(word):
                return commits(word)
            if word.rsplit("/", 1)[-1] != "git":
                continue
            rest, j = words[i + 1:], 0
            while j < len(rest) and rest[j].startswith("-"):
                j += 2 if rest[j] in GIT_VALUED else 1
            sub = rest[j] if j < len(rest) else ""
            if sub == "commit" or (sub in ("merge", "rebase") and continues(rest[j + 1:])):
                return f"git {sub}"
    return None


def continues(args: list[str]) -> bool:
    """`--continue` among the words of a merge or a rebase, under any prefix git may take for it,
    one it refuses as ambiguous included: on the side of what the guard stops."""
    return any(len(a) > 2 and "--continue".startswith(a) for a in args)


def _git_at(words: list[str]) -> int | None:
    """Where git stands as the command of a simple command: the first word, or the first after
    assignments, `WRAPPERS`, their options and a number. `None` where git is not the command."""
    for i, word in enumerate(words):
        if word.rsplit("/", 1)[-1] == "git":
            return i
        if not (re.match(r"[A-Za-z_]\w*=", word) or word in WRAPPERS
                or word.rsplit("/", 1)[-1] in WRAPPERS or word.startswith("-")
                or re.fullmatch(r"\d+(?:\.\d+)?[smhd]?", word)):
            return None
    return None


def git_form(command: str, depth: int = 0) -> str | None:
    """A git command of the line in a form the launch does not grant (4.17.0): a `GIT_*=` --
    `GIT_DIR`, `GIT_CONFIG_*`, which point git at another repository or set what it runs --
    anywhere on the line; git as a command with one of its own options before its command --
    `-c`, `--config-env`, `-C`, `--git-dir`, `--work-tree`, any --; and a command not among
    `GRANTED_GIT`, an alias as `git ci` included -- but `--continue` of a merge or a rebase,
    which `decide_bash` reads against the worktree. A word that holds a space is read again as
    a command, as `writes_a_file` reads it: a false stop is a stop. `None` where there is
    none."""
    for words in _commands(command):
        for word in words:
            if re.match(r"GIT_\w*=", word):
                return f"`{word.split('=', 1)[0]}=` on the line, which points git elsewhere"
            if depth < 3 and re.search(r"\s", word):
                found = git_form(word, depth + 1)
                if found:
                    return found
        at = _git_at(words)
        if at is None:
            continue
        rest = words[at + 1:]
        if rest and rest[0].startswith("-"):
            return f"`git {rest[0]}`, an option of git's before its command"
        sub = rest[0] if rest else ""
        if sub in ("merge", "rebase") and continues(rest[1:]):
            continue
        if sub not in GRANTED_GIT:
            return f"`git {sub}`, which the launch does not grant" if sub else "`git` alone"
    return None


def names_git(command: str, depth: int = 0) -> bool:
    """Whether a word of the line is git, wherever it stands, a word that holds a space read
    again: what `exchange.py` proposes no rule for beyond those the launch grants (4.17.0)."""
    for words in _commands(command):
        for word in words:
            if word.rsplit("/", 1)[-1] == "git":
                return True
            if depth < 3 and re.search(r"\s", word) and names_git(word, depth + 1):
                return True
    return False


def commit_form(command: str, places: tuple[Path, ...], depth: int = 0) -> str | None:
    """The first `git commit` of the line, read as `commits` reads it, in a form the launch does
    not grant (4.17.0): one that rewrites the commit before, `--amend`; one that passes by the
    hooks, `--no-verify` or `-n`, alone or among other short options; one that has git read a
    file -- the message of `-F`/`--file`, the template of `-t`/`--template`, the paths of
    `--pathspec-from-file` -- not named in full inside one of `places`, the worktree and the
    folder in the exchange, with links and `..` resolved. A long option is read under any prefix
    of it, one git refuses as ambiguous included: on the side of what the guard stops. A value it
    cannot tell -- standard input, `-`, or one with `$`, `*`, `?` or `[` --, a word the shell
    builds as it runs, which may become an option -- one with `$` that is not the value of an
    option, a value with `$X` or an unquoted `$(...)` --, and a backtick on the line are stopped
    too. A quoted `"$(...)"` passes as the value of an option, one word whatever it prints, the
    message of `-m "$(cat <<'EOF' ...)"`. `None` where there is none."""
    if depth == 0 and "`" in command and commits(command) is not None:
        return "a backtick on the line of a commit"
    for words in _commands(command):
        for i, word in enumerate(words):
            if depth < 3 and re.search(r"\s", word):
                found = commit_form(word, places, depth + 1)
                if found:
                    return found
            if word.rsplit("/", 1)[-1] != "git":
                continue
            rest, j = words[i + 1:], 0
            while j < len(rest) and rest[j].startswith("-"):
                j += 2 if rest[j] in GIT_VALUED else 1
            if j < len(rest) and rest[j] == "commit":
                if j:
                    return f"`git {rest[0]}`, an option of git's before `commit`"
                found = _commit_options(rest[j + 1:], places)
                if found:
                    return found
    return None


def _commit_options(args: list[str], places: tuple[Path, ...]) -> str | None:
    k = 0
    while k < len(args):
        arg, k = args[k], k + 1
        if arg == "--":
            return None
        if arg.startswith("--"):
            name, eq, value = arg[2:].partition("=")
            if "$" in name or (eq and _built(value)):
                return f"git commit {arg}, which the shell builds as it runs"
            if "amend".startswith(name) or "no-verify".startswith(name):
                return f"git commit --{name}"
            files = any(f.startswith(name) for f in COMMIT_LONG_FILES)
            if files or name in COMMIT_LONG_VALUED:
                if not eq:
                    value, k = (args[k] if k < len(args) else ""), k + 1
                    if _built(value):
                        return f"git commit --{name} {value}, which the shell builds as it runs"
                if files and _elsewhere(value, places):
                    return f"git commit --{name} {value or '(no file)'}"
        elif arg.startswith("-") and len(arg) > 1:
            for m, c in enumerate(arg[1:], 2):
                if c == "n":
                    return "git commit -n"
                if c == "$":
                    return f"git commit {arg}, which the shell builds as it runs"
                if c in COMMIT_SHORT_VALUED:
                    value = arg[m:]
                    if not value:
                        value, k = (args[k] if k < len(args) else ""), k + 1
                    if _built(value):
                        return f"git commit -{c} {value}, which the shell builds as it runs"
                    if c in COMMIT_SHORT_FILES and _elsewhere(value, places):
                        return f"git commit -{c} {value or '(no file)'}"
                    break
                if c in "Su":       # a value of their own only joined to them
                    break
        elif "$" in arg:
            return f"git commit {arg}, which the shell builds as it runs"
    return None


def _built(word: str) -> bool:
    """A word of a commit with what the shell replaces as it runs, `$X` or an unquoted `$(...)`
    -- which `_commands` cuts at its parenthesis --, and may split into words of their own, an
    option among them. A whole `$(...)`, which only quotes keep in one word, is one value."""
    return "$" in word and "$(" not in word


def _elsewhere(value: str, places: tuple[Path, ...]) -> bool:
    """A file named on a commit that is not, named in full, inside one of `places`."""
    if not value or not os.path.isabs(value) or re.search(r"[$*?\[]", value):
        return True
    path = real(value)
    return not any(inside(path, place) for place in places)


def step_in_progress(tree: Path) -> str | None:
    """What says a merge or a rebase is in progress in the worktree, read from files, with no
    git: in the git folder its `.git` names -- the file of a worktree, or the folder of a main
    checkout --, one of `IN_PROGRESS`. Where that folder cannot be read, it cannot be told, and
    that is said too."""
    git = tree / ".git"
    try:
        folder = git if git.is_dir() and not git.is_symlink() else \
            _pointed(_text(git), tree, "gitdir:") if git.is_file() else None
    except OSError:
        folder = None
    if folder is None or not folder.is_dir():
        return f"the git folder of {tree} cannot be read"
    for name in IN_PROGRESS:
        if (folder / name).exists():
            return f"{folder / name} says a {'merge' if name == 'MERGE_HEAD' else 'rebase'} " \
                   "is in progress"
    return None


def _unquoted(command: str) -> str:
    """The line with what quotes and backslashes hold blanked, character for character: what is
    left is what the shell reads as operators."""
    out, i, n = list(command), 0, len(command)
    while i < n:
        c = command[i]
        if c == "\\":
            out[i:i + 2] = "_" * len(out[i:i + 2])
            i += 2
        elif c == "'":
            end = command.find("'", i + 1)
            end = n - 1 if end < 0 else end
            out[i:end + 1] = "_" * (end + 1 - i)
            i = end + 1
        elif c == '"':
            j = i + 1
            while j < n and command[j] != '"':
                j += 2 if command[j] == "\\" else 1
            j = min(j, n - 1)
            out[i:j + 1] = "_" * (j + 1 - i)
            i = j + 1
        else:
            i += 1
    return "".join(out)


def read_redirected(command: str, depth: int = 0) -> str | None:
    """A command whose output the shell sends to a file (4.17.0): `>`, `>>`, `>|`, `&>`, `&>>`,
    `>&<file>`, `<>`, outside quotes, wherever it stands on the command -- `>f cat x` too --, to
    anything but `/dev/null`; a descriptor, `2>&1`, `>&2`, is no file. Read again inside what the
    shell runs as it reads the line -- `$(...)`, a backtick, quoted or not -- and in the quoted
    words of a shell that runs them, `bash -c "..."`. The rules the launch grants match the
    command, and Claude Code checks the target apart; what it does with it under `dontAsk` and
    the sandbox was not tried. `None` where there is none."""
    plain = _unquoted(command)
    for m in re.finditer(r"(?<![<>&])(?:\d*|&)(>>|>\||>&|>|<>)\s*(\S*)", plain):
        op, target = m.group(1), command[m.start(2):m.end(2)].strip("'\"")
        if op == ">&" and re.fullmatch(r"\d*-?", target):
            continue
        if target == "/dev/null" and op != ">&":
            continue
        return f"{op}{' ' + target if target else ''}"
    if depth >= 3:
        return None
    for inner in _substituted(command):
        found = read_redirected(inner, depth + 1)
        if found:
            return found
    for words in _commands(command):
        if words and words[0].rsplit("/", 1)[-1] in SHELLS:
            for word in words[1:]:
                if re.search(r"\s", word):
                    found = read_redirected(word, depth + 1)
                    if found:
                        return found
    return None


def _substituted(command: str) -> list[str]:
    """What the shell runs inside a line as it reads it: the body of each `$(...)` and of each
    pair of backticks, in quotes or not -- a single-quoted one is read too, on the side of what
    is stopped."""
    found, i, n = [], 0, len(command)
    while i < n:
        if command.startswith("$(", i):
            depth, j = 1, i + 2
            while j < n and depth:
                depth += {"(": 1, ")": -1}.get(command[j], 0)
                j += 1
            found.append(command[i + 2:j - 1 if depth == 0 else j])
            i = j
        elif command[i] == "`":
            j = command.find("`", i + 1)
            j = n if j < 0 else j
            found.append(command[i + 1:j])
            i = j + 1
        else:
            i += 1
    return found


def decide_bash(data: dict) -> int:
    """A command of the launched code session: one written with what the shell expands before it
    runs is asked to be written again (4.16.0), one that writes a file through an option of a
    read is stopped. Any other session's commands, and the other commands, pass: what limits
    Bash is the sandbox (`references/workstation.md`)."""
    if not os.environ.get(LAUNCHED):
        return 0
    command = str((data.get("tool_input") or {}).get("command") or "")
    found = spelled(command)
    if found is not None:
        print(f"{REWRITE}: `{found}` is expanded by the shell before the command runs, and the "
              "guard does not read what it becomes. Write the same command without `$'...'`, "
              "`$\"...\"` or brace expansion (`{a,b}`, `{1..3}`) outside quotes, nor in a quoted "
              "command another shell runs -- each word in full, quoted where it holds them -- and go on: this is not a denied action, and "
              "writing it so is not doing it another way.", file=sys.stderr)
        return 2
    found = git_form(command)
    if found is not None:
        print(f"{FORM}: {found}. {GIT_GRANTED}", file=sys.stderr)
        return 2
    committing = commits(command)
    if committing is not None:
        # The launch grants the commit (4.17.0): not the one of a step of a merge or a rebase.
        folders = launch_folders()
        if folders is None:
            print(f"The framework's write guard stops this commit: the launch did not give this "
                  f"code session the folders it writes ({LAUNCH_TREE}, {LAUNCH_FOLDER}), or one "
                  "is no longer the folder it named -- a plugin updated during the run does that "
                  "too. Stop, and say so in your final answer: the documentation session resumes "
                  "you.", file=sys.stderr)
            return 2
        found = commit_form(command, (folders[0], folders[1]))
        if found is not None:
            print(f"{FORM}: {found}. {GIT_GRANTED}", file=sys.stderr)
            return 2
        held = step_in_progress(folders[0])
        if held is not None:
            print(f"{STEP}: {held}. With a merge or a rebase in progress in your worktree, the "
                  "commit that concludes it, or a step of it, is not yours: the documentation "
                  "session makes it, on your person's yes. Do not commit another way: stop, and "
                  "say in your final answer what you resolved.", file=sys.stderr)
            return 2
        if committing != "git commit":
            print(f"{FORM}: `{committing} --continue` with no merge nor rebase in progress in "
                  f"your worktree. {GIT_GRANTED}", file=sys.stderr)
            return 2
    found = read_redirected(command)
    if found is not None:
        print(f"{REDIRECT}: `{found}` sends the output of a command to a file, which the launch "
              "never grants -- Claude Code checks its target apart from the rule that grants "
              "the command. Run it without the redirection and read its output, or with it to "
              "`/dev/null`; a file you need, write it with Write.", file=sys.stderr)
        return 2
    found = writes_a_file(command)
    if found is None:
        return 0
    print(f"The framework's write guard stops this command: `{found}` writes a file, which the "
          "launch of a code session never grants -- it would write outside what the guard lets "
          "Write reach. Run the command without that option, and read its output instead; do "
          "not write the file another way.", file=sys.stderr)
    return 2


def target_of(data: dict, start: str) -> tuple[Path, Path] | None:
    """The path of a Write, Edit or NotebookEdit: made absolute with its links kept, and
    resolved."""
    given = data.get("tool_input") or {}
    target = given.get("file_path") or given.get("notebook_path")
    if not target:
        return None
    raw = Path(os.path.abspath(Path(start, os.path.expanduser(str(target)))))
    return raw, real(raw)


def launch_folders() -> tuple[Path, Path, list[Path]] | None:
    """The worktree, the folder in the exchange and the folders the launch gave the launched
    code session, as it gave them: absolute, resolved, and resolved again the same -- a link put
    later in place of one, or of a folder on its way, would take it elsewhere. `None` where the
    worktree or the folder is missing; the folders granted, a JSON list, none where it does not
    read as one, each kept only as it was given."""
    def given(name: str) -> Path | None:
        raw = os.environ.get(name) or ""
        if not raw or not os.path.isabs(raw):
            return None
        path = Path(raw)
        try:
            return path if real(path) == path and path.is_dir() else None
        except OSError:
            return None
    tree, folder = given(LAUNCH_TREE), given(LAUNCH_FOLDER)
    if tree is None or folder is None:
        return None
    try:
        listed = json.loads(os.environ.get(LAUNCH_DIRS) or "[]")
    except ValueError:
        listed = []
    dirs = [Path(d) for d in listed if isinstance(d, str) and os.path.isabs(d)
            and real(d) == Path(d)] if isinstance(listed, list) else []
    return tree, folder, dirs


def decide_launched(data: dict, start: str) -> int:
    """A Write, Edit or NotebookEdit of the code session `exchange.py code` launched (4.16.0): in
    its worktree, its folder in the exchange, the folders the launch granted and its
    scratchpad, never in a git folder, a folder named `.claude` or a file of `CLAUDE_FILES`."""
    paths = target_of(data, start)
    if paths is None:
        print("The framework's write guard found no path in this call, and stops it: say in "
              "your final answer what you would write.", file=sys.stderr)
        return 2
    given, path = paths
    folders = launch_folders()
    if folders is None:
        print(f"The framework's write guard stops this write: the launch did not give this code "
              f"session the folders it writes ({LAUNCH_TREE}, {LAUNCH_FOLDER}), or one is no "
              "longer the folder it named -- a plugin updated during the run does that too. "
              "Stop, and say so in your final answer: the documentation session resumes you.",
              file=sys.stderr)
        return 2
    tree, folder, dirs = folders
    # Never a file Claude Code reads at the session's next run (4.14.0; the whole `.claude`
    # since 4.16.0): `exchange.py code` resumes it under them.
    if claude_setting(path, given):
        print(f"The framework's write guard stops this write: {path} is in a folder named "
              "`.claude` or is a file of Claude Code's that the launched code session reads at "
              "its next run -- its settings, its sandbox and hooks, its skills, rules, agents and "
              "commands, its instructions --, which the code session does not write. Say what "
              "you would change in your final answer: the documentation session asks the "
              "person.", file=sys.stderr)
        return 2
    held = in_git(path, tree)
    if held is not None:
        print(f"The framework's write guard stops this write: {path} is in a repository's git "
              f"folder ({held}), whose hooks, configuration and worktree files git runs and "
              "reads with the person's whole access, outside any sandbox. No skill writes there "
              "with these tools. Do not write it another way -- through the shell, a copy or a "
              "script --: say in your final answer what you need.", file=sys.stderr)
        return 2
    if any(inside(path, p) for p in (tree, folder, *dirs)) or scratchpad(path, data, start):
        return 0
    if inside(given, tree):
        print(f"The framework's write guard stops this write: {given} is in your worktree, but "
              f"it is a link to {path}, outside it -- a file the brief links is read, never "
              "written. Say in your final answer what you would change in it.", file=sys.stderr)
        return 2
    config = claude_config()
    if inside(path, config / "projects") or inside(path, config / "plans"):
        print(f"The framework's write guard stops this write: {path} is Claude Code's memory or "
              "a plan, which the launched code session does not write -- the person's sessions "
              f"load them. What you would keep goes in your delivery, under {folder / 'evidenze'}, "
              "which the documentation session reads when it brings it in.", file=sys.stderr)
        return 2
    granted = "".join(f", in {d}" for d in dirs)
    print(f"The framework's write guard stops this write: {path} is outside what the launch "
          f"gives this code session. With Write, Edit and NotebookEdit it writes in {tree}, in "
          f"{folder}{granted} and in its scratchpad, nowhere else. Do not write it another way "
          "-- through the shell, a copy or a script --: say in your final answer what you "
          "need.", file=sys.stderr)
    return 2


def decide(data: dict, start: str, repo: Path) -> int:
    paths = target_of(data, start)
    if paths is None:
        print("The framework's write guard found no path in this call, and stops it: ask the "
              "person.", file=sys.stderr)
        return 2
    path = paths[1]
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
    trees = worktrees(repo)
    # Skills and rules, which Claude Code loads as instructions, in the session's own repository
    # and its worktrees alone (4.16.0): `--adopt` writes them on the branch of a join, in one.
    if instructions(path) and not any(inside(path, real(t)) for t in trees):
        print(f"The framework's write guard stops this write: {path} is a skill or a rule of "
              "Claude Code's outside this session's repository and its worktrees, which a "
              "session started there would load as instructions: ask the person, who can open "
              "a session in that folder.", file=sys.stderr)
        return 2
    exchange = exchanges(repo)
    places = [*trees, *exchange,
              *personal(os.environ.get("CLAUDE_PLUGIN_OPTION_ALLOWED_DIRS"), repo.parent)]
    if claude_writes(path, data, start, trees[0]) or any(inside(path, real(p)) for p in places):
        return 0
    # Of Claude Code's folders, named, those `claude_writes` lets it write and no other (4.16.1):
    # "what Claude Code keeps for the session" read as a promise wider than what it lets write.
    print(f"The framework's write guard stops this write: {path} is outside what this session "
          f"may write. It may write in {repo} and its worktrees, in the exchange "
          f"({', '.join(map(str, exchange)) or 'none here'}), "
          f"{kept_by_claude(data, start, trees[0])}, and in the folders of the plugin option "
          "`allowed_dirs`. Do not write it "
          f"another way -- through the shell, a copy, or a change to `{SESSIONS.as_posix()}` "
          "-- ask the person, who can open a session in that folder or add it to "
          "`allowed_dirs`.",
          file=sys.stderr)
    return 2


def kept_by_claude(data: dict, start: str, main: Path) -> str:
    """The folders of Claude Code's that `claude_writes` lets a session write, named as the
    guard's message says them: the session's scratchpad, the memory of its project, the plans;
    of Claude Code's folders these alone -- not its settings, another project's memory, nor
    another session's scratchpad."""
    config = claude_config()
    given = data.get("scratchpad_dir")
    uid = getattr(os, "getuid", None)
    if not given and data.get("session_id") and uid:
        # Where `scratchpad` looks first for one not given.
        moved = os.environ.get("CLAUDE_CODE_TMPDIR")
        given = Path(moved or tempfile.gettempdir(), f"claude-{uid()}", slug(start),
                     str(data["session_id"]), "scratchpad")
    memory = sorted({str(config / "projects" / slug(p) / "memory") for p in (main, start)})
    return (f"in this session's scratchpad ({given or 'where Claude Code puts it'}), in the "
            f"memory of this project ({', '.join(memory)}) and in the plans ({config / 'plans'})"
            " -- of Claude Code's folders, those alone")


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
    if os.environ.get(LAUNCHED):
        # The launched code session is judged wherever it started, from what its launch gave it,
        # with no git (4.16.0).
        try:
            start = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
            return decide_launched(data, start)
        except Exception as e:
            print(f"The framework's write guard could not judge this write "
                  f"({type(e).__name__}: {e}), and stops it: say in your final answer what you "
                  "would write.", file=sys.stderr)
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
