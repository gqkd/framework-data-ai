"""The framework's temporary folders: named so that a command can find its own, and swept.

A command of the framework makes its folders in the system's temporary folder -- a detached
worktree to run the validator on a branch, the blobs of a commit, a copy of the annotations --
and removes each when it is done with it. One interrupted, or killed, leaves them there: on the
machine of the sessions they filled `/tmp` (4.16.1). From 4.16.1 each carries the framework's
prefix, what it is for and the process that made it, `framework-data-ai-<kind>-<pid>-<random>`,
and the commands that write already -- `work.py` but for `doctor`, `list` and `check`, and
`migrate.py` with `--adopt` or `--apply` -- sweep at their start what they find of them older than
a day whose process no longer runs: never what the framework leaves on purpose (`KEPT`), never a
link, never another person's, and never in the code session `exchange.py code` launches, which
writes nothing outside its places. The commands that only read, `validate.py`, `todo.py` and with
it the hook at the start of a session, `digest.py`, `doctor`, `list` and `check`, sweep nothing. A
folder that held a worktree has it removed by git first, `git worktree remove --force` on that
worktree alone, so that its repository keeps no record of it; no other record of the repository is
touched.

Standard library only: the scripts load it before anything else is installed.
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import subprocess
import tempfile
import time
from pathlib import Path

PREFIX = "framework-data-ai-"
# The diffs of the commits a merge request brought after its delivery, which `work.py join`
# writes for the review of the join, and the review reads even a day later.
KEPT = ("join-commits",)
DAY = 24 * 60 * 60
NAME = re.compile(rf"^{re.escape(PREFIX)}([a-z]+(?:-[a-z]+)*)-(\d+)-[^/\\]*$")
# The mark of the code session `exchange.py code` launches (`exchange.MARK_VAR`), which sweeps
# nothing: what it may write is its worktree and its folder in the exchange.
LAUNCHED = "FRAMEWORK_DATA_AI_TRANCHE"
# git as the framework runs it outside a repository's trust: no hook, no fsmonitor, no `ext`.
SAFE_GIT = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")


def prefix(kind: str) -> str:
    """The prefix of a folder of `kind` this process makes: `tempfile`'s `prefix=`."""
    return f"{PREFIX}{kind}-{os.getpid()}-"


def running(pid: int) -> bool:
    """Whether a process `pid` runs: where it cannot be told, it does -- a folder is kept."""
    if pid <= 0:
        return True
    if os.name == "nt":
        # Never `os.kill(pid, 0)` there, which ends the process it asks about.
        try:
            import ctypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            handle = kernel.OpenProcess(0x1000, False, pid)     # PROCESS_QUERY_LIMITED_INFORMATION
            if not handle:
                return ctypes.get_last_error() == 5             # ERROR_ACCESS_DENIED: it runs
            try:
                code = ctypes.c_ulong()
                return not kernel.GetExitCodeProcess(handle, ctypes.byref(code)) \
                    or code.value == 259                        # STILL_ACTIVE
            finally:
                kernel.CloseHandle(handle)
        except Exception:
            return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (OSError, OverflowError, ValueError):
        return True             # another user's, or a number no process has: kept
    return True


def _worktrees(folder: Path) -> list[tuple[Path, Path]]:
    """The worktrees `folder` holds at its first level -- where the framework's commands put
    one, `<folder>/tree` --, each with the git folder of its repository, read from its `.git`
    file, `gitdir: <repository's git folder>/worktrees/<name>`."""
    found = []
    try:
        children = list(folder.iterdir())
    except OSError:
        return found
    for child in children:
        marker = child / ".git"
        try:
            if child.is_symlink() or not marker.is_file() or marker.is_symlink():
                continue
            text = marker.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            continue
        if text.startswith("gitdir:"):
            admin = Path(text[len("gitdir:"):].strip())
            if admin.parent.name == "worktrees" and admin.is_absolute():
                found.append((child, admin.parent.parent))
    return found


def _remove_worktree(tree: Path, git_dir: Path) -> None:
    """The framework's own worktree `tree` removed by git, files and record, and no other:
    never `git worktree prune`, which would take the record of every worktree of the repository
    whose folder is missing -- a person's on a disk not mounted, one moved by hand. Where git
    cannot, the folder goes with the rest, and the record stays, as git leaves it."""
    where = ["-C", str(git_dir.parent)] if git_dir.name == ".git" else [f"--git-dir={git_dir}"]
    try:
        subprocess.run(["git", *SAFE_GIT, *where, "worktree", "remove", "--force", str(tree)],
                       capture_output=True, timeout=60,
                       env={**os.environ, "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.SubprocessError):
        pass


def sweep(older: float = DAY, where: str | os.PathLike | None = None,
          now: float | None = None) -> list[Path]:
    """Remove the framework's temporary folders older than `older` seconds whose process no
    longer runs, in `where` -- the system's temporary folder by default --, each worktree they
    held removed by git first. What was removed. Nothing in the code session the launch marks.
    Never fails: a folder another command removes meanwhile, or that cannot be removed, is
    left."""
    if os.environ.get(LAUNCHED):
        return []
    base = Path(where if where is not None else tempfile.gettempdir())
    now = time.time() if now is None else now
    uid = getattr(os, "getuid", None)
    removed = []
    try:
        entries = list(os.scandir(base))
    except OSError:
        return removed
    for entry in entries:
        m = NAME.match(entry.name)
        if not m or m.group(1) in KEPT:
            continue
        try:
            st = entry.stat(follow_symlinks=False)
        except OSError:
            continue
        if not stat.S_ISDIR(st.st_mode) or (uid is not None and st.st_uid != uid()):
            continue
        if now - st.st_mtime < older or running(int(m.group(2))):
            continue
        folder = Path(entry.path)
        for tree, git_dir in _worktrees(folder):
            _remove_worktree(tree, git_dir)
        shutil.rmtree(folder, ignore_errors=True)
        if not folder.exists():
            removed.append(folder)
    return removed
