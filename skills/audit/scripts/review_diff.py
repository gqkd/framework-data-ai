#!/usr/bin/env python3
"""The diff a launched code session gives its reviser, written in a file (4.17.0).

    python3 <framework>/skills/audit/scripts/review_diff.py

The reviser runs no command and reads the diff from a file. Run by the code session that
`exchange.py code` launched, from its worktree, with no argument: it writes what `git diff
--no-ext-diff --no-textconv --cached` says there -- the files added by name, new ones included --
into `.revisione.diff` of the code session's folder in the exchange, and says the path to give the
reviser. Both places come from the environment the launch gives the run, `FRAMEWORK_DATA_AI_
TRANCHE_COPIA` and `_SCAMBIO`, never from an argument: the launch grants this command whole, and a
path chosen on its line would be a write the guard does not see. Outside a run of a launch, from
another folder than the worktree, with an argument, or where a folder of the launch is not the
folder it named, it refuses, exit 2, and writes nothing.

WHY NOT A REDIRECTION. `git diff ... > file` is a write of the shell: Claude Code checks its target
apart from the rule that grants the command, and whether it lets it through under `dontAsk` and
the sandbox was not tried. A command granted whole, which writes one file of the code session's
own folder, is what the launch can promise.

The name begins with a dot, which the readers of the exchange pass over since 4.6.0: no finding at
any version pinned, and no delivery. git runs as `exchange.py` runs it -- no hook, no fsmonitor, no
`ext` protocol --, and with none of the `GIT_*` variables that would point it at another
repository, nor colour, whatever the person's configuration says. The file is written through the
folder's descriptor, opened not through a link, in place of the one before -- taken away, never
written through a link nor a second name of another file. Standard
library alone.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

MARK = "FRAMEWORK_DATA_AI_TRANCHE"
TREE, FOLDER = f"{MARK}_COPIA", f"{MARK}_SCAMBIO"
NAME = ".revisione.diff"
SAFE_GIT = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")


def refuse(message: str) -> None:
    print(f"review_diff.py: {message} Nothing is written.", file=sys.stderr)
    sys.exit(2)


def given(name: str) -> Path:
    """A folder the launch gave, as it gave it: absolute, a folder, and the same resolved -- a
    link put since in its place, or on its way, would take the write elsewhere."""
    raw = os.environ.get(name) or ""
    path = Path(raw)
    if not raw or not path.is_absolute() or not path.is_dir() \
            or Path(os.path.realpath(path)) != path:
        refuse(f"`{name}` does not name the folder the launch gave this run: it runs inside a run "
               "of a code session `exchange.py code` launched, and nowhere else.")
    return path


def main(argv: list[str]) -> int:
    if argv:
        refuse("it takes no argument: the worktree and the file come from the launch.")
    if not os.environ.get(MARK):
        refuse("it runs inside a run of a code session `exchange.py code` launched, and nowhere "
               "else.")
    tree, folder = given(TREE), given(FOLDER)
    here = Path(os.path.realpath(os.getcwd()))
    if here != tree and tree not in here.parents:
        refuse(f"run it from your worktree, {tree}: here is {here}.")
    env = {k: val for k, val in os.environ.items() if not k.startswith("GIT_")}
    env.update({"LC_ALL": "C", "LANG": "C", "GIT_TERMINAL_PROMPT": "0"})
    r = subprocess.run(["git", *SAFE_GIT, "diff", "--no-ext-diff", "--no-textconv", "--no-color",
                        "--cached"],
                       cwd=tree, capture_output=True, env=env)
    if r.returncode != 0:
        refuse(f"git diff failed in {tree}: "
               f"{r.stderr.decode('utf-8', 'replace').strip()[:300]}")
    # Through the folder's descriptor, never a path checked and then opened: the folder opened
    # not through a link, and the same the path names; the file before taken away and made new,
    # never written through a link nor a second name of another file.
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    try:
        top = os.open(folder, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | nofollow)
    except OSError as e:
        refuse(f"{folder} cannot be opened as a folder ({e.strerror}).")
    try:
        held, named = os.fstat(top), os.stat(folder, follow_symlinks=False)
        if (held.st_dev, held.st_ino) != (named.st_dev, named.st_ino):
            refuse(f"{folder} is no longer the folder the launch gave.")
        try:
            os.unlink(NAME, dir_fd=top)
        except FileNotFoundError:
            pass
        except OSError as e:
            refuse(f"{folder / NAME} cannot be replaced ({e.strerror}).")
        fd = os.open(NAME, os.O_WRONLY | os.O_CREAT | os.O_EXCL | nofollow, 0o600, dir_fd=top)
        with os.fdopen(fd, "wb") as f:
            f.write(r.stdout)
    finally:
        os.close(top)
    target = folder / NAME
    lines = r.stdout.count(b"\n")
    print(f"{target}: the diff of what is added in {tree}, {lines} line(s)"
          + (" -- nothing is added: add the files you changed by name, new ones included, and "
             "run it again." if not r.stdout else ". Give the reviser this path."))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
