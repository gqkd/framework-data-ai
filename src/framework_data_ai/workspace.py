"""The failure the strict profiles raise, and the check that a path crosses no symbolic link.

What is left of the read-only workspace (4.20.0): its selection of documents served the
documentary snapshots alone, which could not run and nothing called.
"""
from __future__ import annotations

from pathlib import Path


class MemoryInputError(ValueError):
    """A bounded, user-facing failure, without personal paths or source contents."""


def no_symlink_ancestors(root: Path, relative: Path) -> None:
    current = root
    for part in relative.parts:
        if part in ("", ".", ".."):
            raise MemoryInputError("unsafe output/configuration path")
        current = current / part
        if current.is_symlink():
            raise MemoryInputError("symbolic links are not followed in output/configuration paths")
