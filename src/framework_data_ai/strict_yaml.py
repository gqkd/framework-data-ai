"""The framework's YAML reader, and the one that refuses a key written twice in one mapping.

`yaml.safe_load` folds two rows with one key into the last of them without a word, which is
how two branches that each added `OD-042` to `entries:` would become one entry once merged.
Whatever has to tell "both keys are there" from "one of them was lost" reads with `load`. One
loader for the framework: the memory contracts were the first to need it.

ONE READER, IN C WHERE IT GIVES WHAT PYTHON GIVES (4.22.1). Every reading of YAML on the path of
a command goes through `safe_load` (what `yaml.safe_load` gave) or `load` (the same, a key written
twice refused). They parse with libyaml (`yaml.CSafeLoader`) where PyYAML has it, some ten to
forty times faster, and the values are built by the same Python constructors as before. The
outcome is always the pure Python reader's -- value, exception, message --: where the two could
differ, the Python reader decides.

- Straight to the Python reader goes a text with a form the two read apart (`_risky`): a tab
  (libyaml takes `k: a<tab>b` and `k:<tab>a`), a line break other than `\\n`, a BOM anywhere
  (libyaml refuses one that does not open the text), a line that opens with `%`, a character
  the Python reader refuses as not printable, a tag (`a: !` is `None` in Python and `''` in
  libyaml; `[!!str,a]` reads in libyaml alone), a `?` that opens a token (`[?]]` reads in
  libyaml alone, `[?]` in Python alone), a merge key `<<`, and a text whose brackets or line
  indentation could nest it some hundreds of levels deep. Also a text that is not a `str`, and
  every text where `FRAMEWORK_DATA_AI_YAML=python`, or where PyYAML has no libyaml or one other
  than 0.2.5, the version the two were proven the same on (`LIBYAML`).
- Read by libyaml, its nodes are looked at before a value is built from them (`_doubtful`):
  nested `DEPTH` levels deep, where the Python reader may run out of recursion -- it raises
  `RecursionError` on some hundreds of brackets libyaml reads --, or a plain scalar inside a
  flow collection holding a `?`, where the Python reader ends the scalar or reads a key
  (`[perché?]`): then the Python reader reads the text.
- Any exception of libyaml or of the values built from its nodes -- a `DuplicateKey`, a date
  that does not exist, a scanner error worded otherwise -- has the Python reader read the text
  again, and its outcome stands: its own exception with its whole message, or the value where
  it reads the text.

`tests/memory/test_yaml_reader.py` holds the two readers to one outcome on every YAML file and
front matter of the repository and of the fixtures, on the forms above and on thousands of
texts mutated at random. The Python reader alone: `load_pure`, for the strict profiles' readers
of the texts of a pull request and where a value read back decides whether `join --effects`
writes (`effects._still_reads`, `effects._on_row`), and `yaml.safe_load` where it decides how a
value is written (`exchange._plain`, `digest.rewrite_waits`); `render.py` too, which a copy of
the script alone must run with PyYAML and nothing else. The standard library and
PyYAML alone, here: `memory/models.py` loads this file by its path outside the package.
"""
from __future__ import annotations

import os
import pickle
import re
from pathlib import Path

import yaml
from yaml.nodes import ScalarNode


class DuplicateKey(ValueError):
    """A key written twice in one mapping."""


class _Unique(yaml.SafeLoader):
    pass


def _mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise DuplicateKey(f"`{key}` twice in one mapping, line {key_node.start_mark.line + 1}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


_Unique.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)



def _libyaml() -> tuple | None:
    """The version of the libyaml PyYAML was built with, or None where it has none."""
    try:
        from yaml import _yaml
        return tuple(_yaml.get_version())
    except Exception:                # noqa: BLE001  (no libyaml, or one that does not say)
        return None


# The libyaml twin of each Python loader: the same constructors over the C parser. Only with the
# libyaml the two readers were proven the same on, `LIBYAML`; with any other the Python reader
# reads everything, and says nothing.
LIBYAML = (0, 2, 5)
_IN_C: dict = {}
if getattr(yaml, "__with_libyaml__", False) and _libyaml() == LIBYAML:
    class _CUnique(yaml.CSafeLoader):
        pass

    _CUnique.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)
    _IN_C = {yaml.SafeLoader: yaml.CSafeLoader, _Unique: _CUnique}

FORCE = "FRAMEWORK_DATA_AI_YAML"
DEPTH = 100
# What could nest a text so deep that libyaml should not be the one to try it: brackets, or a
# line opened by as many spaces, dashes and indicators. Far above `DEPTH`, which `_doubtful`
# reads on the nodes: the registry alone has more than two hundred brackets.
DEEP = 500
# A character the two read apart: a tab, a line break other than `\n`, a BOM, and every one the
# Python reader refuses as not printable (`yaml.reader.Reader.NON_PRINTABLE`) -- all but these.
_ODD = re.compile("[^\n\x20-\x7e\xa0-\u2027\u202a-\ud7ff\ue000-\ufefe\uff00-\ufffd"
                  "\U00010000-\U0010ffff]")
# A tag, and a `?` that may be a key's, open a token: at the start of a line, or after a blank,
# an indicator, a quote -- and a `?` after an anchor or an alias. One after anything else -- a
# letter, the `<` of `<!--` -- is inside a plain scalar, where a `?` inside brackets is for
# `_doubtful` to see, or inside a token both readers refuse.
_TAG = re.compile(r"(?:^|[ \[\]{},:?\"'&*|>-])!", re.M)
_KEY = re.compile(r"(?:^|[ \[\]{},:\"'|>])\?|[&*][\w-]+\?", re.M)
_DIRECTIVE = re.compile(r"^%", re.M)
_INDENTED = re.compile(r"^[ ?:-]{%d}" % DEEP, re.M)
_AGAIN = object()


def _risky(text: str) -> bool:
    """Whether the text has a form the Python reader is to read straight away. A context only
    where its character is there: most texts hold none of them, and are scanned once."""
    return (_ODD.search(text) is not None
            or text.count("[") + text.count("{") >= DEEP
            or "<<" in text
            or ("!" in text and _TAG.search(text) is not None)
            or ("?" in text and _KEY.search(text) is not None)
            or ("%" in text and _DIRECTIVE.search(text) is not None)
            or (len(text) >= DEEP and _INDENTED.search(text) is not None))


def safe_load(text):
    """`yaml.safe_load(text)`, read by libyaml where it reads it as the Python reader does."""
    return _read(text, yaml.SafeLoader)


def load(text):
    """Like `safe_load`, and `DuplicateKey` for a key written twice in one mapping."""
    return _read(text, _Unique)


def load_pure(text):
    """`load` by the Python reader alone: the strict profiles, which read the texts of a pull
    request, keep the parser they had."""
    return yaml.load(text, Loader=_Unique)


def _read(text, loader):
    twin = _IN_C.get(loader)
    if twin is not None and type(text) is str and os.environ.get(FORCE) != "python" \
            and not _risky(text):
        value = _in_c(text, twin)
        if value is not _AGAIN:
            return value
    # Outside any `except`: an exception of the Python reader is its own, with nothing chained.
    return yaml.load(text, Loader=loader)


def _in_c(text, twin):
    """The value built from libyaml's nodes, or `_AGAIN` where the Python reader is to read the
    text: on any exception, and on nodes it may read otherwise (`_doubtful`)."""
    try:
        reader = twin(text)
        try:
            node = reader.get_single_node()
            if node is None:
                return None
            if _doubtful(node):
                return _AGAIN
            return reader.construct_document(node)
        finally:
            reader.dispose()
    except Exception:                # noqa: BLE001  (whatever it is, the Python reader decides)
        return _AGAIN


def _doubtful(node) -> bool:
    """Whether the nodes nest `DEPTH` levels deep, or hold a plain scalar with a `?` inside a
    flow collection. Level by level, a node once a level and context: an alias reaches its
    anchor's node again, and a node that reaches itself never ends -- it nests too deep."""
    level, depth = [(node, False)], 0
    while level:
        depth += 1
        if depth >= DEPTH:
            return True
        below, seen = [], set()
        for parent, flow in level:
            if type(parent) is ScalarNode:
                continue
            flow = flow or bool(parent.flow_style)
            pairs = parent.value if parent.id == "mapping" else ((n,) for n in parent.value)
            for pair in pairs:
                for child in pair:
                    if type(child) is ScalarNode:
                        if flow and not child.style and "?" in child.value:
                            return True
                    elif (id(child), flow) not in seen:
                        seen.add((id(child), flow))
                        below.append((child, flow))
        level = below
    return False


# A FILE OF THE FRAMEWORK IS READ ONCE A PROCESS (4.22.1): the type registry and `checks.yaml`
# were parsed at every call of the validator, twenty times in a join, and the to-do read the
# registry three times. Keyed by the path, the modification time and the size; every caller gets
# a copy of its own, from the pickle, as `artifacts._PARSED` gives it. A file that cannot be
# read or parsed is not kept, and raises as it did.
_FILES: dict[str, tuple[int, int, bytes]] = {}


def load_file(path):
    """`safe_load` of the file at `path`, read as UTF-8, once a process while it stays the same."""
    path = Path(path)
    try:
        stat = os.stat(path)
    except OSError:
        return safe_load(path.read_text(encoding="utf-8"))
    key = str(path)
    hit = _FILES.get(key)
    if hit is not None and hit[0] == stat.st_mtime_ns and hit[1] == stat.st_size:
        return pickle.loads(hit[2])
    value = safe_load(path.read_text(encoding="utf-8"))
    try:
        _FILES[key] = (stat.st_mtime_ns, stat.st_size,
                       pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL))
    except Exception:                # noqa: BLE001  (whatever does not pickle is read again)
        pass
    return value
