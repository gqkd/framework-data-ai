"""The framework's temporary folders: named so that a command can find its own, and swept.

A command of the framework makes its folders in the system's temporary folder -- a detached
worktree to run the validator on a branch, the blobs of a commit, a copy of the annotations --
and removes each when it is done with it. One interrupted, or killed, leaves them there: on the
machine of the sessions they filled `/tmp` (4.16.1). From 4.16.1 each carries the framework's
prefix, what it is for and the process that made it, `framework-data-ai-<kind>-<pid>-<random>`,
and every command sweeps at its start what it finds of them older than a day whose process no
longer runs -- never what the framework leaves on purpose (`KEPT`), never a link, never another
person's. A folder that held a worktree leaves git a record of it in its repository, removed by
`git worktree prune` there once the folder is gone.

Standard library only: the hooks and the scripts load it before anything else is installed.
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
            kernel = ctypes.windll.kernel32
            handle = kernel.OpenProcess(0x1000, False, pid)     # PROCESS_QUERY_LIMITED_INFORMATION
            if not handle:
                return False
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
    except OSError:
        return True             # another user's: it runs
    return True


def _worktree_repositories(folder: Path) -> set[Path]:
    """The git folders of the repositories whose worktree `folder` holds, at its first level --
    where the framework's commands put one, `<folder>/tree` --, read from each worktree's
    `.git` file, `gitdir: <repository's git folder>/worktrees/<name>`."""
    found = set()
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
                found.add(admin.parent.parent)
    return found


def sweep(older: float = DAY, where: str | os.PathLike | None = None,
          now: float | None = None) -> list[Path]:
    """Remove the framework's temporary folders older than `older` seconds whose process no
    longer runs, in `where` -- the system's temporary folder by default --, and the records git
    keeps of the worktrees they held. What was removed. Never fails: a folder another command
    removes meanwhile, or that cannot be removed, is left."""
    base = Path(where if where is not None else tempfile.gettempdir())
    now = time.time() if now is None else now
    uid = getattr(os, "getuid", None)
    removed, repositories = [], set()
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
        held = _worktree_repositories(folder)
        shutil.rmtree(folder, ignore_errors=True)
        if not folder.exists():
            removed.append(folder)
            repositories |= held
    for git_dir in sorted(repositories):
        # Only the worktrees whose files are gone and whose index is a day old: a person's
        # worktree on a disk not mounted, used within the day, is not pruned.
        try:
            subprocess.run(["git", *SAFE_GIT, f"--git-dir={git_dir}", "worktree", "prune",
                            "--expire", "1.day.ago"], capture_output=True, timeout=60,
                           env={**os.environ, "LC_ALL": "C", "GIT_TERMINAL_PROMPT": "0"})
        except (OSError, subprocess.SubprocessError):
            pass
    return removed
