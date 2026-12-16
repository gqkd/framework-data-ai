"""The bound on what a document's metadata may expand to before it becomes JSON.

What is left of the documentary snapshots (4.20.0): the capture and the publication that
lived here asked for files the framework never shipped on its main line -- `memory.py`,
`providers.lock.json` --, could not run, and nothing called them.
"""
from __future__ import annotations

from .artifacts import jsonify
from .memory.models import contract


def bounded_metadata(value):
    """Bound alias expansion/cycles before JSON conversion; reuse the shared leaf conversion."""
    limits = contract()["metadata_limits"]
    visited = 0

    def convert(item, depth=0):
        nonlocal visited
        visited += 1
        if visited > limits["items"] or depth > limits["depth"]:
            raise ValueError("metadata expansion limit exceeded")
        if isinstance(item, dict):
            if any(not isinstance(key, str) for key in item):
                raise ValueError("metadata keys must be strings")
            return {key: convert(child, depth + 1) for key, child in item.items()}
        if isinstance(item, list):
            return [convert(child, depth + 1) for child in item]
        return jsonify(item)

    return convert(value)
