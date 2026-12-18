"""A YAML text read by its lines, so that a piece of it is rewritten and every other line --
comments, blank lines, the order and the quoting of keys -- stays as it was written.

THE ONE READING (4.22.0). `migrate.py` wrote it to move the rows of a register from one file to
another (`--split`) and the expected findings of a project; `join --effects` rewrites with it
the row of an entry of a register, the `Campi` of an effect (`effects.py`). Both read here.
Block style only: a collection written in flow style, `{...}` or `[...]`, is not read, and the
caller says so rather than guess.
"""
from __future__ import annotations

import re


def lead(line: str) -> int:
    """The spaces a line begins with."""
    return len(line) - len(line.lstrip(" "))


def is_text(line: str) -> bool:
    """A line that is neither blank nor a comment."""
    return bool(line.strip()) and not line.lstrip().startswith("#")


def children(lines: list[str], start: int, end: int, above: bool):
    """The children of a YAML collection in block style whose lines are `lines[start:end]`:
    `(head, begin, stop)` for each -- its first line, where its block begins, the comments right
    above it among them with `above`, and where it stops: the lines indented under it, blanks
    inside -- and their indentation. None where they are not written so."""
    body = [n for n in range(start, end) if is_text(lines[n])]
    if not body:
        return [], None
    indent = lead(lines[body[0]])
    if any(lead(lines[n]) < indent for n in body):
        return None
    heads = [n for n in body if lead(lines[n]) == indent]
    out: list[tuple[int, int, int]] = []
    for k, head in enumerate(heads):
        nxt = heads[k + 1] if k + 1 < len(heads) else end
        stop = head + 1
        for n in range(head + 1, nxt):
            if not lines[n].strip():
                continue
            if lead(lines[n]) <= indent:
                break
            stop = n + 1
        begin = head
        floor = out[-1][2] if out else start
        while above and begin - 1 >= floor and lines[begin - 1].lstrip().startswith("#"):
            begin -= 1
        out.append((head, begin, stop))
    return out, indent


def key_span(lines: list[str], key: str, start: int, end: int):
    """Where the top-level `key:` of a YAML text is, between `start` and `end`, and the end of
    what is indented under it: `(line, stop)`, or None."""
    rx = re.compile(rf"^{re.escape(key)}:(\s.*)?$")
    for n in range(start, end):
        if rx.match(lines[n]):
            stop = next((m for m in range(n + 1, end)
                         if is_text(lines[m]) and lead(lines[m]) == 0), end)
            return n, stop
    return None


def key_of(line: str) -> str:
    """The key a line of a mapping in block style opens, its quotes taken off."""
    key = line.strip().split(":", 1)[0].strip()
    return key[1:-1] if len(key) > 1 and key[0] == key[-1] and key[0] in "'\"" else key


KEY_HEAD = re.compile(r"""^(?P<head>\s*(?:'[^']*'|"[^"]*"|[^\s#'"][^:#]*?)\s*:)(?:\s|$)""")


def key_head(line: str) -> str | None:
    """The key of a line of a mapping with its indentation and its colon, as written -- `  OD-012:`
    out of `  OD-012: {status: open}  # a note` --, or None where the line opens no key."""
    m = KEY_HEAD.match(line)
    return m.group("head") if m else None
