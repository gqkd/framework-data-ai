"""A bounded read of one regular file, through no symbolic link.

The capture of the adopted framework's rules that lived here (up to 4.19.x) had no caller
(4.20.0).
"""
from __future__ import annotations

from pathlib import Path
import stat

from ..workspace import MemoryInputError, no_symlink_ancestors

MAX_BYTES = 2_000_000


def local_bytes(root, relative):
    no_symlink_ancestors(root, Path(relative))
    path = root / relative
    if not stat.S_ISREG(path.stat().st_mode):
        raise MemoryInputError("framework source is not a regular file")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise MemoryInputError("framework source exceeds the read bound")
    return data
