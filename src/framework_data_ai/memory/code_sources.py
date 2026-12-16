"""Bounded, explicit Git reads. Never execute code, filters, hooks or checkout.

The capture of a worktree that lived here (up to 4.19.x) served the code graph alone, which
could not run and nothing called (4.20.0).
"""
from __future__ import annotations

import os
from pathlib import Path

from ..workspace import MemoryInputError

MAX_FILE = 2_000_000
MAX_TOTAL = 20_000_000
MAX_FILES = 5000


def safe_path(value: str) -> str:
    if (not isinstance(value, str) or not value or "\\" in value or ":" in value
            or "\0" in value or value.startswith("/") or "//" in value
            or any(part in ("", ".", "..") for part in value.split("/"))):
        raise MemoryInputError("code path is not a safe repository-relative path")
    return value


def git(root: Path, *args, limit=MAX_TOTAL) -> bytes:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0",
               GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1")
    # Stream into bounded memory; neither commands nor stderr can inject local paths into output.
    from .providers.process import bounded_run
    result, output = bounded_run(["git", "--no-pager", "-c", "core.fsmonitor=false", "-C", str(root), *args],
                                 env=env, timeout=15, limit=limit)
    if result:
        raise MemoryInputError("code Git source is unavailable or the selected revision is invalid")
    return output
