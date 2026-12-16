"""Bounded strict JSON inputs.

The reading and the sealing of published code bundles that lived here (up to 4.19.x) had no
caller, and nothing published a bundle to read (4.20.0).
"""
from functools import partial
from pathlib import Path
import json
import stat

from ..artifacts import unique_pairs
from ..workspace import MemoryInputError, no_symlink_ancestors


def read_json(path):
    path = Path(path).absolute()
    no_symlink_ancestors(Path(path.anchor), path.relative_to(path.anchor))
    if not stat.S_ISREG(path.stat().st_mode):
        raise MemoryInputError("operational input is not a regular file")
    with path.open("rb") as stream:
        data = stream.read(25_000_001)
    if len(data) > 25_000_000:
        raise MemoryInputError("operational input exceeds 25 MB")
    pairs = partial(unique_pairs, error=MemoryInputError,
                    said="duplicate JSON key in operational input")

    def invalid(_):
        raise MemoryInputError("non-finite JSON number in operational input")
    return json.loads(data, object_pairs_hook=pairs, parse_constant=invalid)
