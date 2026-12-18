"""What a thread says a living document should say, waiting for the join that writes it.

In the additive mode no session rewrites a living document while a thread is open: it writes
new files, new entries, parking lines and states, and for everything else a pending effect in
`_filoni/<slug>/effetti.md` on the thread's branch. The join writes the documents from the
effects; the to-do lists them per document, so that whoever reads a living document between
two joins sees what is waiting on it. All of them read this format, so it is fixed:

    ## products/beta/ARC.md#current
    - Da: DEC-110, CHG-031
    - Tipo: sostituisce
    - Quando: dopo il merge di CHG-031
    - Testo:
      ```markdown
      ### Catalogo
      Il catalogo si legge dal servizio X (DEC-110).
      ```
    - Perché: DEC-110 §2; atlas-svc@abc1234 src/catalog/

One heading per target: the path of the document from the root of the documentation, and
after `#` the anchor -- the key of an entry in a register that is a map, or the id of a
`<!-- section: ... -->` marker that labels a heading -- or no anchor, where the effect is on the
whole document. Under it, each line once: where it comes from (`Da`), why (`Perché`), and what
the document will say. The labels are Italian, as the fixed names of the exchange are.

WRITTEN, FROM 4.22.0 PINNED (`EFFECT_TEXT_SINCE` in `validate.py`): `Tipo` -- `aggiunge`,
`sostituisce` or `toglie` -- and `Testo`, a fenced block indented under its line, word for word
what the document will say, which `join --effects` writes byte for byte (`apply`). Two forms.

A PASSAGE, `Prima`, a fenced block of whole lines of the document as the thread read them,
word for word -- of its body, of its front matter, of a `.yaml` -- found once in the document, or
within what the anchor holds where there is one (`regions`): not there, or there more than once,
and the join stops (`ABSENT`, with why), writing nothing. `sostituisce` writes `Testo` in its
place, `toglie` takes it off and carries no `Testo`, `aggiunge` writes `Testo` right after it,
with no blank line between -- a row of a table after the row it follows, an entry after the one
before it. Nothing else around them moves: the blank lines are those `Prima` and `Testo` hold.
Every new entry, every closing -- the row of the front matter, the body taken off, the line of
its index --, every row of `RSK` and `STACK`, a line in the middle of a long section are
passages, two to five of them from one thread on one document, applied in the order of its file.

AN ANCHOR, as before: on a section `aggiunge` writes the text at the end of the section's own
lines, before its first section inside -- a text opening with `|` right under a section ending
with a row of a table, with no blank line, so that the table goes on --, `sostituisce` the lines
under its heading -- the sections inside it among them -- and `toglie` the section with its
marker; with no anchor only `aggiunge`, at the end of the document, since a living document is
taken off by an act. On an entry of a register whose entry is a section of its body -- `OPEN`,
`COMMITMENTS`, a roadmap, the glossary: `### <key> ...`, the heading of the highest level where
a closed entry keeps its body under a `####` of the same key -- only `sostituisce`: `Testo` the
section from its heading to the next heading of its level or higher, or a rule (`---`), and
`Campi`, a fenced `yaml` block, the row of the map as it will be, one or both. A `sostituisce` or
a `toglie` on an anchor is held to what the thread read there (`seen` in `outcome`): changed
since, on the main line or by another thread, and the join stops (`BEHIND`) rather than take it
back.

`Quando`, optional: `dopo il merge di CHG-<n>`, or `dopo l'atto su <ID>` for a `DEC`, a `CHG` or an
`ICG` -- one condition: two are two effects. With none, an effect whose `Da` names an act the
join means and the main line has not taken waits for that act (`implied` in `outcome`), so that
an act taken off does not leave its effects written; naming two, it stops until `Quando` says
which. An effect whose condition does not hold yet waits, in `_in-attesa/<area>/effetti.md`, for
the join at which it does. DESCRIBED, AS BEFORE: `Diventa vero`, a sentence, not the text; read
at every version, an `EFF004` from 4.22.0 pinned, and a stop at the join (`DESCRIBED`) where
the person approves the text the agent proposes in its place -- but on `RSK` and `STACK`, where
whoever runs the join writes it, as a row was written before, with or without an anchor. An
effect is written or described, never both. A line indented under `Diventa vero` or `Perché`
continues it; `Da`, `Tipo`, `Quando` and `Visto` are one line each.

`Visto`, written by `join --finish` and never by a thread: beside a `sostituisce` or a `toglie` on
an anchor it keeps waiting in `_in-attesa/`, the fingerprint of what the anchor held as its thread
read it (`fingerprint`), which a later join holds it to as it holds a thread's effect to what its
thread read (`behind`). One kept before it has none, and is held to nothing, as then.

Each effect of a file once: two with one key (`Effect.key`) -- an anchor twice, or two passages
with one `Tipo` and one `Prima` -- are one too many, since the join tells what it settled by the
key (`read`).
"""
from __future__ import annotations

import hashlib
import pickle
import re
from dataclasses import dataclass, field
from typing import Callable

from . import strict_yaml
from .artifacts import as_map, locate_sections, fenced_lines, split_front_matter
from . import yaml_lines

THREADS = "_filoni"
EFFECTS = "effetti.md"
CHOICES = "scelte.md"
DECISIONS = "decisioni.md"
REVIEW = "revisione.md"
DELIVERIES = "consegne"
# From 4.22.0 pinned: the effects a join left waiting for their condition, one file for each area,
# `_in-attesa/<area>/effetti.md`, the area as its lock names it under `ricongiungimento/` --
# `prodotto/<folder>`, `piattaforma`, `radice` -- (`branches.pending_folder`). Outside `_filoni/`,
# so that `--finish` does not take it off with the threads' folders, a plugin before 4.22.0 does
# not either, and the readers of a thread's branch do not take it for the thread's own.
PENDING = "_in-attesa"
# The source of a pending effect, at a join that applies it and in `join --effects --take`.
WAITING = "in-attesa"

LABELS = {"Da": "sources", "Tipo": "kind", "Quando": "when", "Prima": "before", "Testo": "text",
          "Campi": "fields", "Diventa vero": "becomes", "Perché": "why", "Visto": "seen_as"}
# The three lines of an effect below 4.22.0 pinned: every other label is a line that does not
# read, as it was.
BEFORE = ("Da", "Diventa vero", "Perché")
FENCED = ("before", "text", "fields")
ADD, REPLACE, REMOVE = "aggiunge", "sostituisce", "toglie"
KINDS = (ADD, REPLACE, REMOVE)
WHEN = re.compile(r"^dopo\s+(?:il\s+merge\s+di\s+(?P<merge>(?:[\w.-]+/)?CHG-\d+)"
                  r"|l['’]atto\s+su\s+(?P<act>(?:[\w.-]+/)?(?:DEC|CHG|ICG)-\d+))\s*\.?\s*$")
# An act a `Da` may name, whose effect with no `Quando` waits for it where the join means it.
ACT = re.compile(r"^(?:[\w.-]+/)?(?P<id>(?:DEC|CHG|ICG)-\d+)$")
HEADING = re.compile(r"^##\s+(?P<target>\S.*?)\s*$")
FIELD = re.compile(r"^-\s+(?P<label>[^:]+):\s*(?P<value>.*)$")
FENCE = re.compile(r"^(?P<indent>[ \t]+)(?P<run>`{3,}|~{3,})(?P<info>.*)$")

# The registers that are maps, and the maps whose keys an effect can be anchored to. The other
# maps of a front matter -- `code` of a platform or a product, `verified_code` of an
# architecture -- name things that are not written one per effect. An entry of the first four is
# a section of the body, `### <key> ...`, which an effect writes; a row of the last two is a row
# of a table, which an effect describes (4.22.0).
ENTRY_MAPS = {"open-register": ("entries",), "commitments": ("commitments",),
              "glossary": ("terms",), "roadmap": ("increments", "delivery_stages")}
ROW_MAPS = {"risk-register": ("risks",), "operational-stack": ("stack",)}
ANCHOR_MAPS = {**ENTRY_MAPS, **ROW_MAPS}
# What an anchor names, for what an effect may do there (`fit`).
WHOLE, SECTION, ENTRY, ROW = "whole", "section", "entry", "row"


@dataclass
class Effect:
    path: str
    anchor: str | None
    line: int
    sources: list[str] = field(default_factory=list)
    becomes: str = ""
    why: str = ""
    kind: str = ""
    when: str = ""
    before: str | None = None      # `Prima`, the passage, word for word, each line with its newline
    text: str | None = None        # `Testo`, word for word, each line with its newline
    fields: str | None = None      # `Campi`, the YAML text as written
    seen_as: str = ""              # `Visto`, written by `--finish` (`fingerprint`)
    end: int = 0                   # its last line in the file
    home: str = ""                 # the file it was read from, where the caller says it
    # Written at the join, by a correction of its text there, where the caller says it: read
    # against the join's copy by whoever wrote it, and not held to what its thread read (`seen`).
    fresh: bool = False

    @property
    def target(self) -> str:
        return f"{self.path}#{self.anchor}" if self.anchor else self.path

    @property
    def written(self) -> bool:
        """Written (`Tipo`), as `join --effects` applies it; else described."""
        return bool(self.kind)

    @property
    def key(self) -> str:
        """What the commits of a join name it by, `effect: <source> <key>`: its target, and for a
        passage `~` and the first ten digits of the SHA-1 of its `Tipo` and its `Prima`, so that
        the passages of one thread on one document -- the three of a closing, one waiting and two
        written, a line replaced and a line added after it -- are told apart, and a correction of
        its `Testo` after it was written does not write it again."""
        if self.before is None:
            return self.target
        said = f"{self.kind}\n{self.before}".encode("utf-8")
        return f"{self.target} ~{hashlib.sha1(said).hexdigest()[:10]}"

    @property
    def condition(self) -> tuple[str, str] | None:
        """Its `Quando` read (`condition_of`); None with none, or one that does not read, which
        `read` says. What a `Da` implies with no `Quando` is the join's to say (`outcome`,
        `implied`)."""
        return condition_of(self.when)


def condition_of(text: str | None) -> tuple[str, str] | None:
    """A condition of the grammar of `Quando` read: `("merge", "CHG-031")`, `("act", "DEC-110")`
    -- or a `CHG`, or an `ICG` --, or None where `text` is none. The one reader, for an effect's
    `Quando` and for a known issue's `closes_when`, which the validator holds to the part of it
    a known issue may wait for (`REG023`)."""
    m = WHEN.match(text or "")
    if not m:
        return None
    return ("merge", m.group("merge")) if m.group("merge") else ("act", m.group("act"))


def read(text: str, full: bool = True) -> tuple[list[Effect], list[tuple[int, str]]]:
    """The effects in the text, and what in it cannot be read, by line. `full`, the format of
    4.22.0 pinned, `Tipo`, `Quando`, `Testo` and `Campi` beside the three lines; without it the
    three alone, and any other label a line that does not read, as below that version."""
    effects: list[Effect] = []
    problems: list[tuple[int, str]] = []
    labels = LABELS if full else {k: LABELS[k] for k in BEFORE}
    seen: set[str] = set()
    last: str | None = None
    fence: dict | None = None          # the block being read: its field, indent, run, lines
    expect: str | None = None          # a fenced field whose block has not opened yet
    lines = text.splitlines()
    for n, line in enumerate(lines, 1):
        if fence is not None:
            current = effects[-1]
            stripped = line.strip()
            if stripped and set(stripped) == {fence["run"][0]} \
                    and len(stripped) >= len(fence["run"]):
                body = fence["lines"]
                setattr(current, fence["attr"], "".join(x + "\n" for x in body))
                current.end = n
                fence = None
                continue
            if line.strip() and yaml_lines.lead(line.expandtabs(4)) < fence["indent"]:
                problems.append((n, f"under {current.target or 'an effect'}, a line of "
                                    f"`{fence['label']}` indented less than its fence: the block "
                                    "is written under its line, every line as far in."))
            fence["lines"].append(_unindent(line, fence["indent"]))
            continue
        if expect is not None:
            if not line.strip():
                continue
            opening = FENCE.match(line)
            if opening:
                fence = {"attr": expect, "label": next(k for k, v in LABELS.items() if v == expect),
                         "indent": len(opening.group("indent").expandtabs(4)),
                         "run": opening.group("run"), "lines": []}
                expect = None
                continue
            problems.append((n, f"`{next(k for k, v in LABELS.items() if v == expect)}` under "
                                f"{effects[-1].target or 'an effect'} is a fenced block on the "
                                "lines under it, indented: ```` ``` ```` then the text, word for "
                                "word, then ```` ``` ````."))
            expect = None
        heading = HEADING.match(line)
        if heading:
            # The path has no spaces; the anchor may, as a term of a glossary does.
            path, _, anchor = heading.group("target").partition("#")
            if not path.strip() or re.search(r"\s", path.strip()):
                problems.append((n, f"`{line.strip()}` names no document: `## <path>#<anchor>`."))
                effects.append(Effect("", None, n, end=n))
            else:
                effects.append(Effect(path.strip().strip("/"), anchor.strip() or None, n, end=n))
            seen, last = set(), None
            continue
        if not line.strip() or (line.startswith("# ") and not effects):
            continue                       # blank, or the title of the file
        if not effects:
            problems.append((n, "a line before the first effect: the file is a title and "
                                "effects, each under `## <path>#<anchor>`."))
            continue
        current = effects[-1]
        name = current.target or f"the heading at line {current.line}"
        fld = FIELD.match(line)
        if fld:
            label = fld.group("label").strip()
            if label not in labels:
                problems.append((n, f"`{label}` is not one of the "
                                    f"{'lines' if full else 'three lines'} of an effect: "
                                    f"{', '.join(labels)}."))
                last = None
                continue
            if label in seen:
                problems.append((n, f"`{label}` twice under {name}."))
            seen.add(label)
            last = labels[label]
            value = fld.group("value").strip()
            current.end = n
            if last in FENCED:
                if value:
                    problems.append((n, f"`{label}` under {name} is a fenced block on the lines "
                                        "under it, nothing after the colon."))
                expect, last = last, None
            elif last == "sources":
                current.sources = [s.strip() for s in re.split(r"[,;]", value) if s.strip()]
            else:
                setattr(current, last, value)
        elif line.startswith((" ", "\t")) and last \
                and last not in ("sources", "kind", "when", "seen_as"):
            setattr(current, last, f"{getattr(current, last)} {line.strip()}".strip())
            current.end = n
        else:
            problems.append((n, f"under {name}, a line that is none "
                                f"{'of those of an effect' if full else 'of the three'}: "
                                + ", ".join(f"`- {k}:`" for k in labels) + "."))
    if fence is not None:
        problems.append((len(lines), f"the fence of `{fence['label']}` under "
                                     f"{effects[-1].target} is never closed."))
    if expect is not None:
        problems.append((len(lines), f"`{next(k for k, v in LABELS.items() if v == expect)}` "
                                     f"under {effects[-1].target} has no block under it."))
    first: dict[str, int] = {}
    for e in effects:
        if not e.path:
            continue
        if full and e.key in first:
            problems.append((e.line, f"{e.target} is said again, as at line {first[e.key]}: the "
                                     "join tells what it settled by the target -- a passage by its "
                                     "`Tipo` and its `Prima` too --, so two would be one. One "
                                     "effect with the two texts, or a passage each, with a "
                                     "`Prima` of its own."))
        first.setdefault(e.key, e.line)
        if not full:
            missing = [label for label in BEFORE if not getattr(e, LABELS[label])]
            if missing:
                problems.append((e.line, f"{e.target} has no "
                                         f"{', '.join(f'`{m}`' for m in missing)}."))
            continue
        problems += [(e.line, f"{e.target} {p}") for p in _format_problems(e)]
    return [e for e in effects if e.path], problems


def _unindent(line: str, columns: int) -> str:
    """A line of a fenced block without the `columns` of its indentation, a tab to the next stop
    of four, and the rest byte for byte -- a tab inside the text, the spaces of a line of spaces
    beyond the indentation (4.22.0, after the gate G-E1): what the document will say is exact. A
    tab that crosses the indentation leaves its columns past it as spaces."""
    col, i = 0, 0
    while i < len(line) and col < columns and line[i] in " \t":
        col = col + 1 if line[i] == " " else (col // 4 + 1) * 4
        i += 1
    return " " * max(col - columns, 0) + line[i:]


def _format_problems(e: Effect) -> list[str]:
    """What an effect of the format of 4.22.0 lacks or holds twice, by itself: whether its kind
    fits where it is anchored is `fit`'s, which reads the document."""
    out = [f"has no `{label}`." for label in ("Da", "Perché") if not getattr(e, LABELS[label])]
    written = bool(e.kind) or e.text is not None or e.fields is not None or e.before is not None
    if e.becomes and written:
        out.append("is written -- `Tipo`, `Prima`, `Testo`, `Campi` -- and described -- `Diventa "
                   "vero` --: one or the other.")
    elif not e.becomes and not e.kind:
        out.append("has neither `Tipo`, with its `Testo`, nor `Diventa vero`.")
    if e.kind and e.kind not in KINDS:
        out.append(f"has `Tipo: {e.kind}`: it is {', '.join(f'`{k}`' for k in KINDS)}.")
    if not e.kind and (e.text is not None or e.fields is not None or e.before is not None):
        out.append("has `Prima`, `Testo` or `Campi` and no `Tipo`, which says what they do.")
    if e.before is not None and not e.before.strip():
        out.append("has an empty `Prima`: the passage is lines of the document, word for word as "
                   "they are there.")
    if e.before is not None and e.fields is not None:
        out.append("has `Prima` and `Campi`: a passage becomes a `Testo`, the row of an entry its "
                   "`Campi` -- one or the other, in two effects.")
    if e.kind == REMOVE and (e.text is not None or e.fields is not None):
        out.append("takes something off (`toglie`) and carries a `Testo` or `Campi`: nothing.")
    if e.kind == ADD and e.text is None:
        out.append("adds (`aggiunge`) after its `Prima` and has no `Testo`." if e.before is not None
                   else "adds (`aggiunge`) and has no `Testo`.")
    if e.kind == ADD and e.fields is not None:
        out.append("adds (`aggiunge`) with `Campi`: a row is replaced (`sostituisce`), on an "
                   "entry of a register; a new entry is written directly.")
    if e.kind == REPLACE and e.text is None and e.fields is None:
        out.append("replaces (`sostituisce`) and has no `Testo`, nor `Campi` on an entry.")
    if e.text is not None and not e.text.strip():
        out.append("has an empty `Testo`.")
    if e.seen_as and (e.kind not in (REPLACE, REMOVE) or not e.anchor or e.before is not None
                      or not re.fullmatch(r"[0-9a-f]{12}", e.seen_as)):
        out.append(f"has `Visto: {e.seen_as}`: what `join --finish` writes beside a `sostituisce` "
                   "or a `toglie` on an anchor it keeps waiting, twelve hexadecimal digits -- "
                   "on another effect, or another value, it is not its.")
    if e.kind in (REPLACE, REMOVE) and not e.anchor and e.before is None:
        out.append(f"is on the whole document and `{e.kind}`: there only `aggiunge`, at its end, or a "
                   "passage, `Prima` -- a living document is taken off by an act, not by an "
                   "effect.")
    if e.when and not WHEN.match(e.when):
        if len(re.findall(r"\bdopo\b", e.when)) > 1:
            out.append(f"has two conditions, `Quando: {e.when}`: an effect waits for one -- two "
                       "effects, one for each.")
        else:
            out.append(f"has `Quando: {e.when}`: it is `dopo il merge di CHG-<n>`, or `dopo l'atto "
                       "su <ID>` for a `DEC`, a `CHG` or an `ICG`.")
    if e.fields is not None:
        try:
            row = strict_yaml.load(e.fields)
        except Exception as err:   # noqa: BLE001  (any YAML error is a line that does not read)
            out.append(f"has `Campi` that are not YAML: {str(err).splitlines()[0]}.")
        else:
            if not isinstance(row, dict):
                out.append("has `Campi` that are not a mapping: the row of the entry as it "
                           "will be.")
    return out


def anchor_class(text: str | None, anchor: str | None) -> str | None:
    """What `anchor` names in a document's text: `WHOLE` with no anchor; `ENTRY` or `ROW`, the key
    of a map of its type (`ENTRY_MAPS`, `ROW_MAPS`); `SECTION`, a marker that labels a heading;
    None, nothing -- or no document."""
    if text is None:
        return None
    if not anchor:
        return WHOLE
    meta = _meta(text)
    found = key_class(str((meta or {}).get("artifact_type") or ""), meta or {}, anchor)
    if found:
        return found
    _, body, first = _split(text)
    if any(s.marker == anchor for s in locate_sections(body, first_line=first)):
        return SECTION
    return None


def key_class(kind: str | None, meta: dict, anchor: str | None) -> str | None:
    """`WHOLE` with no anchor; `ENTRY` or `ROW` where `anchor` is a key of a map of a document of
    type `kind` (`ENTRY_MAPS`, `ROW_MAPS`) whose front matter is `meta`; None otherwise."""
    if not anchor:
        return WHOLE
    keys = lambda maps: {str(k) for m in maps.get(kind or "", ()) for k in as_map(meta.get(m))}
    if anchor in keys(ENTRY_MAPS):
        return ENTRY
    if anchor in keys(ROW_MAPS):
        return ROW
    return None


def fit(e: Effect, where: str | None) -> str | None:
    """Why an effect cannot be written where it is anchored -- `where`, `anchor_class` of its
    target --, or None. A described effect fits anywhere; a passage wherever its lines are, which
    `write` finds; one written on its anchor, as the anchor allows."""
    if not e.written or where is None or e.before is not None:
        return None
    if where == ROW:
        return ("is written on a row of a table -- a risk, a component of the stack -- with no "
                "`Prima`: there the script writes a passage, `Prima` the lines as they are and "
                "`Testo` what they become, or the effect is described (`Diventa vero`) and whoever "
                "runs the join writes the row, and for a risk the row of its `§events`.")
    if e.fields is not None and where != ENTRY:
        return "has `Campi`, which go on an entry of a register alone, the row of its map."
    if where == ENTRY and e.kind != REPLACE:
        return (f"is `{e.kind}` on an entry of a register: there only `sostituisce`, its section "
                "and its row -- a new entry, and the closing of one, are passages, `Prima`.")
    if where == WHOLE and e.kind != ADD:
        return f"is `{e.kind}` on the whole document: there only `aggiunge`."
    return None


# ── where two effects meet ────────────────────────────────────────────────────────────────


def meet(a: set[str], b: set[str], nest: str = "both", flat=frozenset()) -> list[str]:
    """The anchors two forecasts share: one `<path>#<anchor>`; two of one document one of which
    is inside the other by name, `#delta` and `#delta-inc-17`; one document when either names
    it whole; a code prefix within another in one repository; a documents prefix with a
    document under it.

    INSIDE BY NAME, SINCE 4.10.0, `<id>-<rest>` within `<id>`, and not by the headings. A name
    does not move when a thread adds lines, and a heading's reach does: a line between a marker
    and its heading, a second marker, a heading of the same level, and two threads on a
    section and on one inside it would stop meeting without anybody seeing it. A name the
    headings contradict would err both ways -- in the threads one meeting too many, at the
    join an effect taken as within a forecast it is not within --, and `AFF001` and `EFF001`
    hold the name to the headings, both ways, wherever an anchor is in use. Keys of a map stay flat --
    nothing in a body says for sure which section holds one, and a key of `STACK` or of
    `GLOSSARY` is written with hyphens --: `flat` holds the anchors that are keys
    (`Tree.keys`).

    `nest="inside"` reads the second set inside the first and not the reverse: the join asks
    whether an effect is within what its thread forecast, and one on `#delta` is not within a
    forecast on `#delta-inc-17`, nor one on the whole document within a forecast on a section.

    One reading, here since 4.22.0: the to-do's threads, the join's forecast and `join --effects`
    read it (`todo.meet` is this)."""
    def doc(x: str) -> str | None:
        return x[4:] if x.startswith("doc:") else None
    out = []
    for x in a:
        for y in b:
            if x == y:
                out.append(x)
            elif "#" in x and "#" in y and not x.startswith(("code:", "doc:")) \
                    and x.split("#", 1)[0] == y.split("#", 1)[0] and x not in flat and y not in flat:
                ax, ay = x.split("#", 1)[1], y.split("#", 1)[1]
                if ay.startswith(ax + "-"):
                    out.append(x)
                elif nest == "both" and ax.startswith(ay + "-"):
                    out.append(y)
            elif x.startswith("code:") and y.startswith("code:"):
                rx, _, px = x[5:].rpartition(":")
                ry, _, py = y[5:].rpartition(":")
                if rx == ry and (px == py or px.startswith(py + "/") or py.startswith(px + "/")):
                    out.append(f"{rx}:{min(px, py, key=len)}")
            elif doc(x) is not None or doc(y) is not None:
                pre, other = (doc(x), y) if doc(x) is not None else (doc(y), x)
                path = doc(other) if doc(other) is not None else other.split("#", 1)[0]
                if not other.startswith("code:") and (path == pre or path.startswith(pre + "/")
                                                     or pre.startswith(path + "/")):
                    out.append(pre)
            elif "#" not in x and y.split("#", 1)[0] == x or \
                    nest == "both" and "#" not in y and x.split("#", 1)[0] == y:
                out.append(x if "#" not in x else y)
    return sorted(set(out))


def keys_of(path: str, text: str | None) -> set[str]:
    """`<path>#<key>` for each key of a map an anchor can name in a document's text: the anchors
    `meet` keeps flat."""
    meta = _meta(text) if text is not None else None
    kind = str((meta or {}).get("artifact_type") or "")
    return {f"{path}#{k}" for m in ANCHOR_MAPS.get(kind, ()) for k in as_map((meta or {}).get(m))}


# ── applying them ─────────────────────────────────────────────────────────────────────────
#
# `join --effects` is this, with git around it: the texts of the documents as the join's copy
# holds them, the effects of the join in the order it applies them -- those waiting from an
# earlier join first, then each thread in the order the join merged it, each in the order of its
# file --, and what it writes is what comes out. Nothing here reads a repository or writes a
# file, so that the same function can be run on any texts (the gate G-E1 of 4.22.0 runs it on the
# history of joins already made).

MEETING, ABSENT, DESCRIBED, UNFIT, TAKE = "meeting", "absent", "described", "unfit", "take"
# From the correction after the gate G-E1 (4.22.0): a `sostituisce` or a `toglie` on an anchor whose
# lines changed after its thread read them, and an effect with no `Quando` whose `Da` names two acts
# the join means.
BEHIND, CONDITION = "behind", "condition"


class Absent(ValueError):
    """What `write` raises where what an effect names is not there, or is there more than once: a
    passage, the heading of an entry. A stop `ABSENT`, not `UNFIT`: the document moved, not the
    effect."""


@dataclass(frozen=True)
class Stop:
    """Why `join --effects` writes nothing: `kind` one of `MEETING` -- effects of two sources that
    meet: anchors by name, the whole document and a section of it among them, or the lines of a
    passage and those of another effect, on the texts before any effect is applied --, `ABSENT`
    -- no such document, no such anchor in it now, a passage not there or there twice --,
    `DESCRIBED` -- an effect with no text, but on `RSK` and `STACK` --, `UNFIT` -- a text that
    cannot go where it is anchored --, `TAKE` -- a choice that names nothing --, `BEHIND` -- what
    a `sostituisce` or a `toglie` on an anchor would write over changed after its thread read it
    -- and `CONDITION` -- no `Quando`, and two acts the join means in `Da` --; the targets, the
    sources and why, in words."""
    kind: str
    targets: tuple[str, ...]
    sources: tuple[str, ...]
    why: str


@dataclass
class Outcome:
    """What `outcome` did: the texts after it, what stops it, each effect applied, each settled
    without being written -- described on `RSK` or `STACK`, left to whoever runs the join; an
    effect not taken -- with why and the source taken in its place (None for one left to whoever
    runs the join), and each whose condition does not hold, which waits."""
    texts: dict[str, str]
    stops: list[Stop]
    applied: list[tuple[str, Effect]]
    left: list[tuple[str, Effect, str, str | None]]
    waiting: list[tuple[str, Effect]]
    # For each effect not taken by a `--take`, by `id`, the effect of the source chosen that took
    # its place: the choice is committed with it (`join --effects`), and taken off with it.
    taken_by: dict[int, tuple[str, Effect]] = field(default_factory=dict)


def apply(texts: dict[str, str], effects: list[tuple[str, Effect]], *,
          holds: Callable[[Effect], bool] | None = None,
          take: dict[str, str] | None = None,
          seen: dict[str, dict[str, str]] | None = None,
          implied: Callable[[Effect], list[str]] | None = None) -> tuple[dict[str, str], list[Stop]]:
    """`texts` -- each document's path, as an effect names it, and its text -- with `effects`
    applied, each `(source, effect)`: the texts after, and what stops the join (`Stop`). The
    command writes nothing where there is a stop; the texts returned have applied every effect
    that does not stop. `holds`, whether an effect's condition holds, asked of every effect, with
    a condition or none (None: every effect given applies); `take`, the choices of `--take`, a
    target and the source taken there; `seen`, for each source, the texts of the documents as its
    thread read them, against which a `sostituisce` or a `toglie` on an anchor is held (`behind`;
    a source not there, or None, is held to nothing); `implied`, for an effect with no `Quando`,
    the acts its `Da` names that the join means -- one is its condition, which `holds` reads; two
    stop it (`CONDITION`). `outcome` gives the rest of what happened."""
    done = outcome(texts, effects, holds=holds, take=take, seen=seen, implied=implied)
    return done.texts, done.stops


def outcome(texts: dict[str, str], effects: list[tuple[str, Effect]], *,
            holds: Callable[[Effect], bool] | None = None,
            take: dict[str, str] | None = None,
            seen: dict[str, dict[str, str]] | None = None,
            implied: Callable[[Effect], list[str]] | None = None) -> Outcome:
    """`apply`, with each effect's fate (`Outcome`)."""
    texts = dict(texts)
    base = dict(texts)
    flat = set().union(*(keys_of(e.path, texts.get(e.path)) for _, e in effects)) \
        if effects else set()
    stops: list[Stop] = []
    left: list[tuple[str, Effect, str, str | None]] = []
    taken_by: dict[int, tuple[str, Effect]] = {}
    live = list(range(len(effects)))
    held: dict[int, list[tuple[int, int]] | None] = {}

    def lines_of(i: int) -> list[tuple[int, int]] | None:
        # On the texts before any effect is applied: two threads on one paragraph meet, rather
        # than the second finding it gone.
        if i not in held:
            held[i] = spans(base.get(effects[i][1].path), effects[i][1])
        return held[i]

    def meets(i: int, j: int) -> bool:
        a, b = effects[i][1], effects[j][1]
        if a.before is None and b.before is None:
            return bool(meet({a.target}, {b.target}, flat=flat))
        if a.path != b.path:
            return False
        x, y = lines_of(i), lines_of(j)
        return bool(x and y and any(p <= t and s <= q for p, q in x for s, t in y))

    def named(i: int) -> str:
        e, at = effects[i][1], (lines_of(i) if effects[i][1].before is not None else None)
        return f"`{e.target}`" + ((f" (the passage at lines {at[0][0]}-{at[0][1]})"
                                   if at[0][1] != at[0][0] else f" (the passage at line {at[0][0]})")
                                  if at else "")
    # The choices first: an effect of another source that meets one of the source chosen, on what
    # the choice names, is not taken, and its place goes to the source chosen.
    for target, chosen in sorted((take or {}).items()):
        on = [i for i in live if meet({target}, {effects[i][1].target}, flat=flat)]
        mine = [i for i in on if effects[i][0] == chosen]
        if not mine:
            stops.append(Stop(TAKE, (target,), (chosen,),
                              f"`--take {target}={chosen}`: {chosen} has no effect on {target} or "
                              "on what meets it"
                              + (f" -- the effects there are of {', '.join(sorted({effects[i][0] for i in on}))}"
                                 if on else "") + "."))
            continue
        out = [i for i in on if effects[i][0] != chosen and any(meets(i, j) for j in mine)]
        for i in out:
            left.append((effects[i][0], effects[i][1], f"not taken: {chosen} taken on {target}",
                         chosen))
            taken_by[id(effects[i][1])] = effects[next(j for j in mine if meets(i, j))]
        live = [i for i in live if i not in out]
    # Two sources on what meets: whichever went last would write over the other.
    parent = {i: i for i in live}

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for k, i in enumerate(live):
        for j in live[k + 1:]:
            if effects[i][0] != effects[j][0] and meets(i, j):
                parent[find(i)] = find(j)
    groups: dict[int, list[int]] = {}
    for i in live:
        groups.setdefault(find(i), []).append(i)
    stopped: set[int] = set()
    for members in groups.values():
        sources = {effects[i][0] for i in members}
        if len(sources) < 2:
            continue
        stopped |= set(members)
        targets = tuple(sorted({effects[i][1].target for i in members}))
        whole = any(not effects[i][1].anchor and effects[i][1].before is None for i in members) \
            and any(effects[i][1].anchor for i in members)
        stops.append(Stop(MEETING, targets, tuple(sorted(sources)),
                          ("the whole document and a section of it, " if whole else "")
                          + "effects of " + ", ".join(sorted(sources)) + " on "
                          + ", ".join(dict.fromkeys(named(i) for i in members))
                          + ": one would write over the other. Choose with `--take <target>=<source>`, "
                          "one for each target, or make them one text in one of them."))
    applied: list[tuple[str, Effect]] = []
    waiting: list[tuple[str, Effect]] = []
    for i in live:
        if i in stopped:
            continue
        source, e = effects[i]
        if implied is not None and e.condition is None:
            acts = implied(e)
            if len(acts) > 1:
                stops.append(Stop(CONDITION, (e.target,), (source,),
                                  f"{e.target}, an effect of {source}, has no `Quando`, and its "
                                  f"`Da` names {', '.join(acts)}, acts this join means and the "
                                  "main line has not taken: which one it waits for is not known. "
                                  "`Quando: dopo l'atto su <ID>`, one, written in its file -- "
                                  "its thread's, or `_in-attesa/` -- or the effect split in two, "
                                  "one for each."))
                continue
        if holds is not None and not holds(e):
            waiting.append((source, e))
            continue
        where = anchor_class(texts.get(e.path), e.anchor)
        if where is None:
            stops.append(Stop(ABSENT, (e.target,), (source,),
                              f"{e.target}, an effect of {source}: "
                              + (f"{e.path} is not there, or is no living document"
                                 if e.path not in texts else
                                 f"`#{e.anchor}` is neither a key of its maps nor a section marker "
                                 "that labels a heading there now")
                              + ". Rewrite the effect on an anchor there is, or take it off, "
                              "in its file -- its thread's, or `_in-attesa/`."))
            continue
        if not e.written:
            # On `RSK` and `STACK` whoever runs the join writes what is described, as a row was
            # written before 4.22.0 -- with an anchor or none, on a row or on `#events`.
            if described_row(texts.get(e.path), e):
                left.append((source, e, "described on `RSK` or `STACK`: written by whoever runs "
                                        "the join", None))
            else:
                stops.append(Stop(DESCRIBED, (e.target,), (source,),
                                  f"{e.target}, an effect of {source}, is described (`Diventa "
                                  f"vero: {e.becomes[:120]}`): it has no text to write. Its text, "
                                  "written in its place with `Tipo` and `Testo` in its file -- "
                                  "its thread's, or `_in-attesa/` --, on the person's yes, "
                                  "committed by `join --corrections` before `join --effects` "
                                  "runs again."))
            continue
        problem = fit(e, where) or "; ".join(_format_problems(e)) or None
        if problem:
            stops.append(Stop(UNFIT, (e.target,), (source,), f"{e.target}, an effect of {source}, "
                                                             f"{problem}"))
            continue
        late = behind(base.get(e.path), (seen or {}).get(source, {}).get(e.path), e) \
            if seen is not None and not e.fresh else None
        if late:
            stops.append(Stop(BEHIND, (e.target,), (source,), f"{e.target}, an effect of {source}: "
                                                              f"{late}"))
            continue
        try:
            texts[e.path] = write(texts[e.path], e, where)
        except Absent as why:
            stops.append(Stop(ABSENT, (e.target,), (source,), f"{e.target}, an effect of {source}: "
                                                              f"{why}"))
            continue
        except ValueError as why:
            stops.append(Stop(UNFIT, (e.target,), (source,), f"{e.target}, an effect of {source}: "
                                                             f"{why}"))
            continue
        applied.append((source, e))
    return Outcome(texts, stops, applied, left, waiting, taken_by)


def described_row(text: str | None, e: Effect) -> bool:
    """Whether whoever runs the join writes an effect: described, on `RSK` or `STACK` -- on a row
    of theirs, or anywhere in them (4.22.0, after the gate G-E1)."""
    if e.written or text is None:
        return False
    where = anchor_class(text, e.anchor)
    return where is not None and (where == ROW or doc_type(text) in ROW_MAPS)


def rows_left(texts: dict[str, str], left: list[tuple[str, Effect, str, str | None]]
              ) -> list[tuple[str, Effect, str | None]]:
    """What `outcome` left for whoever runs the join to write: each effect described on `RSK` or
    `STACK`, one a `--take` did not take among them -- the choice settles the meeting, and what is
    described there is the person's to write either way, with what was taken --, `(source,
    effect, the source taken or None)`."""
    return [(s, e, chosen) for s, e, _, chosen in left if described_row(texts.get(e.path), e)]


def doc_type(text: str | None) -> str:
    """The `artifact_type` of a document's text, or `""`: no front matter that reads, a `.yaml`."""
    return str(((_meta(text) if text is not None else None) or {}).get("artifact_type") or "")


# ── the acts an effect waits for ──────────────────────────────────────────────────────────
#
# By the type of their record, the states in which an act is taken on the main line -- its
# condition holds already -- and those in which the join's branch may bring it, for the join to
# take. Read by `join --effects`, the to-do and the validator alike (4.22.0, after the gate G-E1).
ACT_TYPES = {"decision-record": "DEC", "change-contract": "CHG", "impact-classification": "ICG"}
TAKEN = {"DEC": ("accepted",), "CHG": ("approved", "implemented", "verified"),
         "ICG": ("accepted",)}
MEANT = {"DEC": ("proposed", "accepted"), "CHG": ("draft", "approved", "implemented", "verified"),
         "ICG": ("proposed", "accepted")}


def family(ident: str) -> str:
    """`DEC` out of `beta/DEC-110`."""
    return ident.rsplit("/", 1)[-1].split("-", 1)[0]


HOLDS, DEAD = "holds", "dead"


def standing(cond: tuple[str, str] | None, state: str | None) -> str | None:
    """Where a condition stands by the state on the main line of what it names: `HOLDS` -- the
    merge of a change `implemented` or `verified`; the act on a decision or a classification
    `accepted`, on a change `approved` or after (`TAKEN`) --; `DEAD`, it can no longer hold -- a
    change withdrawn or rolled back, its merge or its act; a decision or a classification
    superseded --; None, not yet, or no condition. The one reading of it, for `join --effects`,
    `EFF005`, the to-do's effects that can no longer hold and a known issue's `closes_when`
    (`REG022`, `REG023`)."""
    if cond is None or not state:
        return None
    kind = family(cond[1])
    if cond[0] == "merge" or kind == "CHG":
        if state in ("withdrawn", "rolled-back"):
            return DEAD
        held = ("implemented", "verified") if cond[0] == "merge" else TAKEN["CHG"]
        return HOLDS if state in held else None
    if state == "superseded":
        return DEAD
    return HOLDS if state in TAKEN.get(kind, ()) else None


def acts_named(e: Effect) -> list[str]:
    """The acts an effect's `Da` names, bare -- `DEC-110` out of `beta/DEC-110` --, in its order."""
    out = []
    for s in e.sources:
        m = ACT.match(s.strip())
        if m and m.group("id") not in out:
            out.append(m.group("id"))
    return out


# ── where an effect is ────────────────────────────────────────────────────────────────────


def _lines(plain: str) -> list[str]:
    """The lines of a text with `\\n`, the last newline taken off."""
    lines = plain.split("\n")
    return lines[:-1] if plain.endswith("\n") else lines


def _rows(block: str | None) -> list[str]:
    """The lines of a fenced block, every one, the blank ones included: a passage, and the text of
    a passage, are exact."""
    if not block:
        return []
    return block[:-1].split("\n") if block.endswith("\n") else block.split("\n")


def _find(lines: list[str], rows: list[str], regs: list[tuple[int, int]]) -> list[int]:
    """Where `rows` start in `lines`, zero-based, each run whole within one of `regs`."""
    if not rows:
        return []
    k, out = len(rows), set()
    for a, b in regs:
        for s in range(max(a - 1, 0), min(b, len(lines)) - k + 1):
            if lines[s] == rows[0] and lines[s:s + k] == rows:
                out.add(s)
    return sorted(out)


def _section(plain: str, anchor: str):
    _, body, first = _split(plain)
    own = next((s for s in locate_sections(body, first_line=first) if s.marker == anchor), None)
    if own is None:
        raise Absent(f"no section `#{anchor}` here.")
    return own


def _kind_of(lines: list[str]) -> str:
    """The `artifact_type` of a front matter, from its line, with no YAML parsed."""
    if not lines or lines[0].strip() != "---":
        return ""
    for line in lines[1:]:
        if line.startswith("---"):
            break
        m = re.match(r"""^artifact_type:\s*['"]?([\w-]+)""", line)
        if m:
            return m.group(1)
    return ""


def _map_rows(lines: list[str], kind: str) -> list[tuple[int, int, str]]:
    """The rows of the maps an anchor can name in a document of type `kind`, from the lines of its
    front matter, one under another: each one's first line and last, one-based, and its key. None
    of a map written otherwise."""
    if not lines or lines[0].strip() != "---":
        return []
    close = next((n for n in range(1, len(lines)) if lines[n].startswith("---")), None)
    if close is None:
        return []
    out: list[tuple[int, int, str]] = []
    for m in ANCHOR_MAPS.get(kind, ()):
        span = yaml_lines.key_span(lines, m, 1, close)
        read = yaml_lines.children(lines, span[0] + 1, span[1], False) if span else None
        if read:
            out += [(h + 1, stop, yaml_lines.key_of(lines[h])) for h, _, stop in read[0]]
    return out


def regions(text: str, anchor: str | None) -> list[tuple[int, int]] | None:
    """Where a passage anchored on `anchor` is looked for in a document's text, one-based and
    inclusive, each run apart: with no anchor, the whole text; a section, from its marker to its
    end; an entry of a register or a row of a table, its row in the map of the front matter, the
    section of an entry, and every other line of the body that names its key as a word -- the line
    of an index, of a table, of `§events`. None where the anchor names nothing."""
    plain = text.replace("\r\n", "\n")
    lines = _lines(plain)
    if not anchor:
        return [(1, len(lines))] if lines else []
    # Read from the lines, with no YAML parsed: a thread's text of a register, different at each
    # thread, is not parsed once for each (the front matter of a register of ten thousand lines
    # takes seconds). The parsed front matter only for a map not written one row under another.
    kind = _kind_of(lines)
    rows = [(a, b) for a, b, k in _map_rows(lines, kind) if k == anchor]
    _, body, first = _split(plain)
    own = next((s for s in locate_sections(body, first_line=first) if s.marker == anchor), None)
    if rows:
        where = ENTRY if kind in ENTRY_MAPS else ROW
    elif own is not None:
        return [(own.start_line, own.end_line)]
    else:
        where = anchor_class(plain, anchor)
        if where is None or where == SECTION:
            return None
    out: list[tuple[int, int]] = rows[:1]
    if where == ENTRY:
        try:
            found = _entry_section(lines, plain, anchor)
        except ValueError:
            found = None
        if found:
            out.append((found[0].start_line, found[1]))
    word = re.compile(rf"(?<![\w-]){re.escape(anchor)}(?![\w-])")
    for n in range(max(first, 1), len(lines) + 1):
        if word.search(lines[n - 1]) and not any(a <= n <= b for a, b in out):
            out.append((n, n))
    return out


def spans(text: str | None, e: Effect) -> list[tuple[int, int]] | None:
    """The lines an effect holds in a document's text, one-based and inclusive, each run apart,
    for where two effects meet: a passage, where it is found once (`regions`); with no anchor, the
    whole text; a section, from its marker to its end; an entry, its row in the map and its
    section, which it writes; a row of a table, as `regions`. None where it is not there."""
    if text is None:
        return None
    plain = text.replace("\r\n", "\n")
    lines = _lines(plain)
    if e.before is not None:
        rows = _rows(e.before)
        regs = regions(plain, e.anchor)
        found = _find(lines, rows, regs or [])
        return [(found[0] + 1, found[0] + len(rows))] if len(found) == 1 else None
    where = anchor_class(plain, e.anchor)
    if where is None:
        return None
    if where == WHOLE:
        return [(1, max(len(lines), 1))]
    if where == ENTRY:
        out = [(a, b) for a, b, k in _map_rows(lines, _kind_of(lines)) if k == e.anchor][:1]
        try:
            found = _entry_section(lines, plain, e.anchor)
        except ValueError:
            found = None
        if found:
            out.append((found[0].start_line, found[1]))
        return out or None
    return regions(plain, e.anchor)


def located(text: str | None, e: Effect) -> str:
    """Where a passage is, for what reads anchors by name -- the forecast of its thread at the
    join, the to-do --: the finest anchor of its document whose lines hold all of its own, an
    entry -- its row and its section --, a row of a table, a marked section; else the document.
    Any other effect, or a passage not found once, its target. Each map and the headings read
    once, from the lines, with no YAML parsed: a register of ten thousand lines is read in one
    pass, not once for each key, and a thread's text of it is not parsed for each thread."""
    if e.before is None or text is None:
        return e.target
    at = spans(text, e)
    if not at:
        return e.target
    a, b = at[0]
    plain = text.replace("\r\n", "\n")
    lines = _lines(plain)
    kind = _kind_of(lines)
    found = _map_rows(lines, kind)
    keys = {k for _, _, k in found}
    _, body, first = _split(plain)
    for s in locate_sections(body, first_line=first):
        if s.marker:
            found.append((s.start_line, s.end_line, s.marker))
        head = s.title.split()[0] if s.title.split() else ""
        if kind in ENTRY_MAPS and head in keys and _entry_heading(head, s.title):
            found.append((s.start_line, s.end_line, head))
    inside = [(t - f, anchor) for f, t, anchor in found if f <= a and b <= t]
    return f"{e.path}#{min(inside)[1]}" if inside else e.path

def _replaced(text: str, e: Effect, where: str | None, kind: str) -> str | None:
    """The lines of `text` a `sostituisce` or a `toglie` on its anchor writes over -- `where`, what
    the anchor names, and `kind`, the document's type, as the join's text reads them --, or None
    where the anchor is not there: a section, from its marker to its end; an entry, its section
    where `Testo` writes it and its row where `Campi` does, read from the lines, with no YAML
    parsed, so that a thread's text of a register is not parsed for each thread."""
    plain = text.replace("\r\n", "\n")
    lines = _lines(plain)
    try:
        if where == SECTION:
            own = _section(plain, e.anchor)
            return "\n".join(lines[own.start_line - 1:own.end_line])
        if where == ENTRY:
            parts = []
            if e.fields is not None:
                row = next(((a, b) for a, b, k in _map_rows(lines, kind) if k == e.anchor), None)
                if row is None:
                    return None
                parts.append("\n".join(lines[row[0] - 1:row[1]]))
            if e.text is not None:
                found = _entry_section(lines, plain, e.anchor)
                if found is None:
                    return None
                parts.append("\n".join(lines[found[0].start_line - 1:found[1]]))
            return "\n\x00\n".join(parts)
    except ValueError:
        return None
    return None


def fingerprint(text: str | None, e: Effect) -> str | None:
    """What a `sostituisce` or a `toglie` on an anchor writes over in `text` (`_replaced`), as
    twelve digits of its SHA-1, `Visto` beside one `--finish` keeps waiting; None for another
    effect, or where the anchor is not there."""
    if text is None or e.before is not None or e.kind not in (REPLACE, REMOVE) or not e.anchor:
        return None
    held = _replaced(text, e, anchor_class(text, e.anchor), doc_type(text))
    return None if held is None else hashlib.sha1(held.encode("utf-8")).hexdigest()[:12]


def behind(now: str | None, then: str | None, e: Effect) -> str | None:
    """Why a `sostituisce` or a `toglie` on an anchor would take back what changed after its
    thread read it -- what it writes over in `now`, the text of the join before any effect is
    applied, is not what it was in `then`, the text its thread read, or, waiting since an earlier
    join, its `fingerprint` is not its `Visto` --, or None: a passage, which is found or not
    (`ABSENT`); an `aggiunge`, which writes over nothing; a document or an anchor its thread did
    not have, which it did not read; one waiting with no `Visto`, kept before 4.22.0 or by hand,
    held to nothing, as then."""
    if e.before is not None or e.kind not in (REPLACE, REMOVE) or not e.anchor or now is None:
        return None
    if then is None:
        held = fingerprint(now, e) if e.seen_as else None
        if held is None or held == e.seen_as:
            return None
    else:
        where, kind = anchor_class(now, e.anchor), doc_type(now)
        a, b = _replaced(now, e, where, kind), _replaced(then, e, where, kind)
        if a is None or b is None or a == b:
            return None
    if then is None:
        return (f"what it {'replaces' if e.kind == REPLACE else 'takes off'} at `#{e.anchor}` "
                "changed after its thread read it, while it waited (`Visto`) -- on the main line, "
                "or by another thread of this join --, and writing it would take that back. The "
                "effect rewritten on the text there is now, in `_in-attesa/`, by a correction of "
                "the join (`join --corrections`), on the join's copy.")
    return (f"what it {'replaces' if e.kind == REPLACE else 'takes off'} at `#{e.anchor}` changed "
            "after its thread read it -- on the main line, or by another thread of this join --, "
            "and writing it would take that back. The thread synced (`sync`) and the effect "
            "rewritten on the text there is now, or rewritten here by a correction of the join "
            "(`join --corrections`), on the join's copy.")


# ── writing one ───────────────────────────────────────────────────────────────────────────


def write(text: str, e: Effect, where: str) -> str:
    """`text` with the written effect `e` applied where it is anchored (`where`, `anchor_class`);
    `Absent`, with why, where what it names is not there or is there twice; ValueError, with why,
    where it cannot be written."""
    crlf = "\r\n" in text
    plain = text.replace("\r\n", "\n")
    final = plain.endswith("\n")
    lines = _lines(plain)
    new = _text_lines(e.text) if e.text is not None else []
    if e.before is not None:
        lines = _on_passage(lines, plain, e)
    elif where == WHOLE:
        lines = _put(lines, len(lines), new)
    elif where == SECTION:
        lines = _on_section(lines, plain, e, new)
    elif where == ENTRY:
        if e.fields is not None:
            lines = _on_row(lines, plain, e)
        if e.text is not None:
            lines = _on_entry(lines, "\n".join(lines) + "\n", e, new)
    else:
        raise ValueError("a row of a table is written as a passage, `Prima` and `Testo`.")
    out = "\n".join(lines) + ("\n" if final or not lines else "")
    # A region the validator generates -- the union of the registers, a view -- is its own:
    # written by an effect, it is overwritten at the next regeneration, or its markers lost.
    if GENERATED.findall(out) != GENERATED.findall(plain):
        raise ValueError("it would change a region the validator generates (`<!-- generated: "
                         "... -->`), which is regenerated and never written by hand.")
    if e.before is not None:
        _still_reads(plain, out, e.path)
    return out.replace("\n", "\r\n") if crlf else out


GENERATED = re.compile(r"^<!-- generated: ?(\S+?) ?-->\n(.*?)^<!-- /generated -->$", re.M | re.S)


def _on_passage(lines: list[str], plain: str, e: Effect) -> list[str]:
    """The passage, found once where its anchor holds (`regions`), replaced by `Testo`, taken off,
    or followed by `Testo`, each line as written: nothing around it moves."""
    rows = _rows(e.before)
    regs = regions(plain, e.anchor)
    if regs is None:
        raise Absent(f"`#{e.anchor}` is not there.")
    found = _find(lines, rows, regs)
    within = f"`#{e.anchor}`" if e.anchor else "the document"
    if not found and _find([x.expandtabs(4) for x in lines], [x.expandtabs(4) for x in rows], regs):
        raise Absent(f"its `Prima` is in {within} with a tab where the document has spaces, or "
                     "spaces where it has a tab: a passage is read byte for byte. The effect "
                     "rewritten with the lines as the document has them, in its file -- its "
                     "thread's, or `_in-attesa/`.")
    if not found:
        raise Absent(f"its `Prima` is not in {within} as the join holds it: its lines changed after "
                     "the thread read them -- on the main line, by another thread, or by an effect "
                     "written before it --, or it rests on an effect of its thread written after "
                     "it, in another commit -- the cascade of an act. The effect rewritten on the "
                     "text there is now, or taken off, in its file -- its thread's, or "
                     "`_in-attesa/`.")
    if len(found) > 1:
        raise Absent(f"its `Prima` is in {within} {len(found)} times, at lines "
                     + ", ".join(str(n + 1) for n in found) + ": which one is meant is not known. "
                     "A longer `Prima`, or an anchor that holds one of them.")
    s, t = found[0], found[0] + len(rows)
    new = _rows(e.text)
    if e.kind == REPLACE:
        return lines[:s] + new + lines[t:]
    if e.kind == REMOVE:
        return lines[:s] + lines[t:]
    return lines[:t] + new + lines[t:]


def _still_reads(old: str, new: str, path: str) -> None:
    """A passage leaves the front matter, or a `.yaml`, reading as it read: the views and every
    check read them, and a passage is not read back as `Campi` is. ValueError where it would not."""
    if path.endswith((".yaml", ".yml")):
        # Read by the Python reader alone (4.22.1): whether `join --effects` writes or stops
        # turns on this reading.
        try:
            strict_yaml.load_pure(old)
        except Exception:   # noqa: BLE001  (it did not read before: nothing to keep)
            return
        try:
            strict_yaml.load_pure(new)
        except Exception as err:   # noqa: BLE001
            raise ValueError(f"the YAML would no longer read -- {str(err).splitlines()[0]}: the "
                             "passage and its text are whole lines, as they read.") from None
        return
    if _split(old)[0] == _split(new)[0]:
        return
    if _meta(old) is not None and _meta(new) is None:
        raise ValueError("the front matter would no longer read, or no longer close: the passage "
                         "and its text are whole lines of it, as they read.")


def front_matter(text: str) -> str | None:
    """The raw front matter of a document's text, for whether an effect changed it: a `.yaml` is
    all of it."""
    return _split(text)[0]


def _text_lines(text: str) -> list[str]:
    """The lines of a `Testo` on an anchor, the blank ones at its two ends taken off: the script
    puts one blank line between it and what is around it."""
    rows = text.split("\n")
    if rows and rows[-1] == "":
        rows = rows[:-1]
    while rows and not rows[0].strip():
        rows = rows[1:]
    while rows and not rows[-1].strip():
        rows = rows[:-1]
    return rows


def _table_row(line: str) -> bool:
    return line.lstrip().startswith("|")


def _put(lines: list[str], at: int, new: list[str], end: int | None = None) -> list[str]:
    """`lines` with `lines[at:end]` -- nothing, with no `end` -- replaced by `new`, the blank
    lines at the two ends of the place left where they are, and one blank line between `new` and
    a line of text just above or below it -- none between a row of a table and a text added
    under it that opens with `|`, which would end the table."""
    end = at if end is None else end
    while at < end and not lines[at].strip():
        at += 1
    while end > at and not lines[end - 1].strip():
        end -= 1
    inserting = at == end
    if inserting:                      # an insertion: after the text above, before the blanks
        while at > 0 and not lines[at - 1].strip():
            at -= 1
        end = at
    above = [""] if new and at > 0 and lines[at - 1].strip() and not (
        inserting and _table_row(lines[at - 1]) and _table_row(new[0])) else []
    below = [""] if new and end < len(lines) and lines[end].strip() else []
    return lines[:at] + above + new + below + lines[end:]


def _split(text: str) -> tuple[str | None, str, int]:
    """The raw front matter, the body, and the line of the file the body's first line is."""
    raw, body, error = split_front_matter(text.replace("\r\n", "\n"))
    if error:
        return None, text.replace("\r\n", "\n"), 1
    whole = text.replace("\r\n", "\n")
    return raw, body, whole[:len(whole) - len(body)].count("\n") + 1


# The front matter read once for one text of it (4.22.0, step 9): an effect on a register's body
# leaves it as it was, and `join --effects` writing forty threads' effects on a register of
# 10,000 lines read it again for each, most of the command's time. Keyed by the front matter's
# own text, so that nothing can make an entry stale; a copy of its own at every call, as
# `artifacts.parse_front_matter` gives; emptied past a few texts, which is all a join holds.
_METAS: dict[str, bytes | None] = {}
_METAS_MAX = 64


def _meta(text: str) -> dict | None:
    raw, _, _ = _split(text)
    if raw is None:
        return None
    if raw in _METAS:
        kept = _METAS[raw]
        return None if kept is None else pickle.loads(kept)
    try:
        meta = strict_yaml.load(raw)
    except Exception:   # noqa: BLE001  (a front matter that does not read has no key)
        meta = None
    meta = meta if isinstance(meta, dict) else None
    try:
        kept = None if meta is None else pickle.dumps(meta, protocol=pickle.HIGHEST_PROTOCOL)
    except Exception:   # noqa: BLE001  (whatever does not pickle is read again)
        return meta
    if len(_METAS) >= _METAS_MAX:
        _METAS.clear()
    _METAS[raw] = kept
    return meta


def _on_section(lines: list[str], plain: str, e: Effect, new: list[str]) -> list[str]:
    _, body, first = _split(plain)
    spans = locate_sections(body, first_line=first)
    own = next((s for s in spans if s.marker == e.anchor), None)
    if own is None:
        raise ValueError(f"no section `#{e.anchor}` here.")
    if e.kind == REPLACE:
        # Under its heading, to the end of its span: the sections inside it are its lines.
        return _put(lines, own.heading_line, new, own.end_line)
    if e.kind == REMOVE:
        out = lines[:own.start_line - 1] + lines[own.end_line:]
        at = own.start_line - 1
        # Two blank lines left side by side where it was become one; at the end, none.
        while 0 < at < len(out) and not out[at].strip() and not out[at - 1].strip():
            del out[at]
        while out and not out[-1].strip():
            out.pop()
        return out
    # Added at the end of its own lines: above the first section inside it, its marker included,
    # so that the text is the section's and not that section's.
    inner = [s for s in spans if s is not own and own.heading_line < s.start_line <= own.end_line]
    stop = min(s.start_line for s in inner) - 1 if inner else own.end_line
    return _put(lines, stop, new)


RULE = re.compile(r"^ {0,3}(?:-{3,}|\*{3,}|_{3,})\s*$")


def _entry_heading(key: str, title: str) -> bool:
    """Whether a heading's title opens the entry `key`: the key alone, or the key and its title
    after `·` or `:`, or after a dash with a space on each side -- `cliente-attivo` is no title of
    `cliente`."""
    return re.fullmatch(rf"{re.escape(key)}(?:\s*[·:]\s*.*|\s+[-–—]\s+.*)?",
                        title.strip()) is not None


def _entry_section(lines: list[str], plain: str, key: str):
    """The section of an entry, `### <key> ...`, and the line it ends at: from its heading to the
    next heading of its level or higher, or to a rule, whichever comes first -- the paragraph
    under a `##` that opens the next group, and the rule and `# §2` after the last entry of §1,
    stay out. Its heading is the one of the highest level that opens the key: a closed entry
    keeps its body under a `####` of the same key, inside it. None with no such heading;
    `Absent` with two of that level."""
    _, body, first = _split(plain)
    found = [s for s in locate_sections(body, first_line=first) if _entry_heading(key, s.title)]
    if not found:
        return None
    top = min(s.level for s in found)
    own = [s for s in found if s.level == top]
    if len(own) > 1:
        raise Absent(f"the body has {len(own)} headings of the entry {key} of level {top}, at "
                     "lines " + ", ".join(str(s.heading_line) for s in own) + ": which one is its "
                     "section is not known.")
    stop = own[0].end_line
    fenced = dict(enumerate((f for _, f in fenced_lines(plain)), 1))
    for n in range(own[0].heading_line + 1, own[0].end_line + 1):
        if not fenced.get(n) and RULE.match(lines[n - 1]):
            stop = n - 1
            break
    return own[0], stop


def _on_entry(lines: list[str], plain: str, e: Effect, new: list[str]) -> list[str]:
    """The section of an entry (`_entry_section`) replaced, from its heading."""
    found = _entry_section(lines, plain, e.anchor)
    if found is None:
        raise ValueError(f"the body has no heading of the entry, `### {e.anchor} ...`: its row is "
                         "replaced with `Campi` alone, and its section written by whoever runs "
                         "the join.")
    own, stop = found
    head = next((x for x in new if x.strip()), "")
    m = re.match(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t#]*$", head)
    if not m or len(m.group(1)) != own.level or not _entry_heading(e.anchor, m.group(2)):
        raise ValueError(f"the text of an entry is its section, from its heading: it opens with "
                         f"`{'#' * own.level} {e.anchor} ...`, the level of the heading there.")
    return _put(lines, own.heading_line - 1, new, stop)


def _row_at(lines: list[str], plain: str, key: str, maps: dict) -> tuple[dict, str, int, int, int]:
    """Where the row of `key` is in the front matter, in a map of `maps` for the document's type:
    the front matter read, the map's name, the row's first line and the line after its last,
    zero-based, and the indentation of the map's keys. ValueError where it is not written so that
    one row can be rewritten alone."""
    if not lines or lines[0].strip() != "---":
        raise ValueError("the document has no front matter, `---` on its first line.")
    close = next((n for n in range(1, len(lines)) if lines[n].startswith("---")), None)
    if close is None:
        raise ValueError("the front matter is never closed.")
    meta = _meta(plain) or {}
    kind = str(meta.get("artifact_type") or "")
    name = next((m for m in maps.get(kind, ()) if key in {str(k) for k in as_map(meta.get(m))}),
                None)
    if name is None:
        raise ValueError(f"{key} is no key of the maps of the document.")
    span = yaml_lines.key_span(lines, name, 1, close)
    read = yaml_lines.children(lines, span[0] + 1, span[1], False) if span else None
    inline = lines[span[0]].split(":", 1)[1].split("#", 1)[0].strip() if span else ""
    if not span or read is None or inline:
        raise ValueError(f"`{name}:` is not written in block style, one key under another: its "
                         "row is not rewritten without rewriting the rest.")
    heads, indent = read
    hit = [(h, s) for h, _, s in heads if yaml_lines.key_of(lines[h]) == key]
    if len(hit) != 1:
        raise ValueError(f"{key} is written {len(hit)} times under `{name}:`.")
    return meta, name, hit[0][0], hit[0][1], indent


def _on_row(lines: list[str], plain: str, e: Effect) -> list[str]:
    """The row of an entry in its map, the lines of its key replaced by `Campi`, every other line
    of the front matter -- its comments among them -- as written."""
    meta, name, head, stop, indent = _row_at(lines, plain, e.anchor, ENTRY_MAPS)
    key = yaml_lines.key_head(lines[head])
    if key is None:
        raise ValueError(f"the line of {e.anchor} under `{name}:` does not read as a key.")
    row = [((" " * (indent + 2)) + x) if x.strip() else "" for x in _text_lines(e.fields or "")]
    out = lines[:head] + [key.rstrip()] + row + lines[stop:]
    # What was meant, and nothing else: the row as `Campi` says it, every other key as it was.
    after = _meta("\n".join(out) + "\n")
    want = strict_yaml.load_pure(e.fields or "")    # the Python reader alone, as `_still_reads`
    rows = lambda m: {str(k): v for k, v in as_map(m.get(name)).items()}
    if after is None or rows(after).get(e.anchor) != want \
            or {k: v for k, v in after.items() if k != name} != {k: v for k, v in meta.items() if k != name} \
            or {k: v for k, v in rows(after).items() if k != e.anchor} != \
            {k: v for k, v in rows(meta).items() if k != e.anchor}:
        raise ValueError(f"the row of {e.anchor} rewritten does not read back as `Campi` with the "
                         "rest of the front matter as it was.")
    return out


# THE CHOICES OF FORM, FROM 4.12.0. On a thread no session asks what is placement, form or the
# classification of an `ICG`: it takes the default, writes it, and notes it in
# `_filoni/<slug>/scelte.md`, one row per choice of one table, for whoever runs the join to
# confirm or change there, where it shows them:
#
#     | Scelta | Preso | Alternative | Perché |
#     |---|---|---|---|
#     | l'incremento di CHG-031 | INC-004 | INC-005; nessuno | le sue decisioni vengono da INC-004 |
#
# The labels are Italian, as those of the effects are; a `|` inside a cell is written `\|`.
CHOICE_COLUMNS = ("Scelta", "Preso", "Alternative", "Perché")
_SEPARATOR = re.compile(r"^:?-{3,}:?$")


@dataclass
class Choice:
    line: int
    what: str
    taken: str
    alternatives: str
    why: str


def _cells(line: str) -> list[str] | None:
    r"""The cells of a table row, `\|` kept as a `|` inside one, or None when the line is not
    a row: it begins and ends with `|`."""
    text = line.strip()
    if len(text) < 2 or not text.startswith("|") or not text.endswith("|") or text.endswith("\\|"):
        return None
    cells, cell, i = [], "", 1
    while i < len(text) - 1:
        if text[i] == "\\" and text[i + 1] == "|":
            cell, i = cell + "|", i + 2
            continue
        if text[i] == "|":
            cells.append(cell.strip())
            cell = ""
        else:
            cell += text[i]
        i += 1
    return cells + [cell.strip()]


def read_choices(text: str) -> tuple[list[Choice], list[tuple[int, str]]]:
    """The choices in the text, and what in it cannot be read, by line: a title, blank lines
    and one table with the four columns, each cell of a row written."""
    choices: list[Choice] = []
    problems: list[tuple[int, str]] = []
    state = "before"                       # before the header, after it, in the rows
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or (line.startswith("# ") and state == "before"):
            continue
        cells = _cells(line)
        if state == "before":
            if cells is not None and tuple(cells) == CHOICE_COLUMNS:
                state = "header"
            else:
                problems.append((n, "before the table, a line that is not its header: the file "
                                    "is a title and one table, `| "
                                    + " | ".join(CHOICE_COLUMNS) + " |`."))
            continue
        if state == "header":
            if cells is not None and len(cells) == 4 and all(_SEPARATOR.match(c) for c in cells):
                state = "rows"
            else:
                problems.append((n, "the header is not followed by `|---|---|---|---|`."))
                state = "rows"
            continue
        if cells is None:
            problems.append((n, "a line outside the table: one row per choice, `| "
                                + " | ".join(CHOICE_COLUMNS) + " |`."))
            continue
        if tuple(cells) == CHOICE_COLUMNS or (cells and all(_SEPARATOR.match(c) for c in cells)):
            problems.append((n, "a header again: the file holds one table."))
            continue
        if len(cells) != 4:
            problems.append((n, f"{len(cells)} cells, not the four `"
                                + "`, `".join(CHOICE_COLUMNS) + "`: a `|` inside a cell is "
                                "written `\\|`."))
            continue
        empty = [label for label, cell in zip(CHOICE_COLUMNS, cells) if not cell]
        if empty:
            problems.append((n, f"no {', '.join(f'`{e}`' for e in empty)}" + (
                "; `nessuna` is what is written where there is no alternative"
                if "Alternative" in empty else "") + "."))
            continue
        choices.append(Choice(n, *cells))
    return choices, problems


# THE DECISIONS A MANDATE'S CODE RESTS ON, FROM 4.14.0. The brief of a mandate may cite a `DEC`
# taken for it on the branch of another thread -- an open decision its review asked, decided at
# once by whoever may (`decide`), in the thread that holds it. The code then rests on a decision
# no join has brought yet, and the thread of the mandate says so in
# `_filoni/<slug>/decisioni.md`, one line per decision, the name of the thread that holds it
# after the colon:
#
#     - DEC-110: atlas-od-004
#
# The to-do says the two threads go together, and the join brings the mandate's in only with
# that thread, or after it landed -- only after, where its code lands before the join's review
# --; a thread no longer open, the decision not accepted, is a decision to take again. `join
# --finish` and `--merge` read the ties again, and `--finish` drops the file with `_filoni/`. A title,
# `# ...`, before the first line, and blank lines anywhere, may stand; nothing else. A line
# naming the thread whose file it is ties nothing: the reader of the file says it (`EFF003`).
DECISION_LINE = re.compile(r"^-\s+(?P<dec>DEC-\d+):\s+(?P<thread>[a-z0-9][a-z0-9-]*)\s*$")


def read_decisions(text: str) -> tuple[list[tuple[str, str]], list[tuple[int, str]]]:
    """The decisions in the text, each `(DEC, thread)`, and what in it cannot be read, by line."""
    found: list[tuple[str, str]] = []
    problems: list[tuple[int, str]] = []
    seen: dict[str, int] = {}
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or (line.startswith("# ") and not found):
            continue
        m = DECISION_LINE.match(line.strip())
        if m is None:
            problems.append((n, "a line that is not `- DEC-<number>: <thread>`, the decision and "
                                "the name of the thread that holds it, as the to-do names it."))
            continue
        if m.group("dec") in seen:
            problems.append((n, f"{m.group('dec')} again, already at line {seen[m.group('dec')]}: "
                                "one line per decision."))
            continue
        seen[m.group("dec")] = n
        found.append((m.group("dec"), m.group("thread")))
    return found, problems
