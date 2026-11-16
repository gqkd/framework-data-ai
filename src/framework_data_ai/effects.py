"""What a thread says a living document should say, waiting for the join that rewrites it.

In the additive mode no session rewrites a living document while a thread is open: it writes
new files, new entries, parking lines and states, and for everything else a pending effect in
`_filoni/<slug>/effetti.md` on the thread's branch. The join reads the effects and rewrites the
documents; the to-do lists them per document, so that whoever reads a living document between
two joins sees what is waiting on it. Both read this format, so it is fixed:

    ## products/beta/ARC.md#current
    - Da: DEC-110, CHG-031
    - Diventa vero: il catalogo si legge dal servizio X, non più dal file Y.
    - Perché: DEC-110 §2; atlas-svc@abc1234 src/catalog/

One heading per target: the path of the document from the root of the documentation, and
after `#` the anchor -- the key of an entry in a register that is a map, or the id of a
`<!-- section: ... -->` marker that labels a heading -- or no anchor, where the effect is on the
whole document.
Three lines under it, each once: where it comes from, what becomes true, and why. A line
indented under one of them continues it. The labels are Italian, as the fixed names of the
exchange are.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

THREADS = "_filoni"
EFFECTS = "effetti.md"
CHOICES = "scelte.md"
DECISIONS = "decisioni.md"
REVIEW = "revisione.md"
DELIVERIES = "consegne"

LABELS = {"Da": "sources", "Diventa vero": "becomes", "Perché": "why"}
HEADING = re.compile(r"^##\s+(?P<target>\S.*?)\s*$")
FIELD = re.compile(r"^-\s+(?P<label>[^:]+):\s*(?P<value>.*)$")

# The registers that are maps, and the maps whose keys an effect can be anchored to. The other
# maps of a front matter -- `code` of a platform or a product, `verified_code` of an
# architecture -- name things that are not written one per effect.
ANCHOR_MAPS = {"open-register": ("entries",), "commitments": ("commitments",),
               "glossary": ("terms",), "risk-register": ("risks",),
               "operational-stack": ("stack",), "roadmap": ("increments", "delivery_stages")}


@dataclass
class Effect:
    path: str
    anchor: str | None
    line: int
    sources: list[str] = field(default_factory=list)
    becomes: str = ""
    why: str = ""

    @property
    def target(self) -> str:
        return f"{self.path}#{self.anchor}" if self.anchor else self.path


def read(text: str) -> tuple[list[Effect], list[tuple[int, str]]]:
    """The effects in the text, and what in it cannot be read, by line."""
    effects: list[Effect] = []
    problems: list[tuple[int, str]] = []
    seen: set[str] = set()
    last: str | None = None
    for n, line in enumerate(text.splitlines(), 1):
        heading = HEADING.match(line)
        if heading:
            # The path has no spaces; the anchor may, as a term of a glossary does.
            path, _, anchor = heading.group("target").partition("#")
            if not path.strip() or re.search(r"\s", path.strip()):
                problems.append((n, f"`{line.strip()}` names no document: `## <path>#<anchor>`."))
                effects.append(Effect("", None, n))
            else:
                effects.append(Effect(path.strip().strip("/"), anchor.strip() or None, n))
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
            if label not in LABELS:
                problems.append((n, f"`{label}` is not one of the three lines of an effect: "
                                    f"{', '.join(LABELS)}."))
                last = None
                continue
            if label in seen:
                problems.append((n, f"`{label}` twice under {name}."))
            seen.add(label)
            last = LABELS[label]
            value = fld.group("value").strip()
            if last == "sources":
                current.sources = [s.strip() for s in re.split(r"[,;]", value) if s.strip()]
            else:
                setattr(current, last, value)
        elif line.startswith((" ", "\t")) and last and last != "sources":
            setattr(current, last, f"{getattr(current, last)} {line.strip()}".strip())
        else:
            problems.append((n, f"under {name}, a line that is none of the three: "
                                "`- Da:`, `- Diventa vero:`, `- Perché:`."))
    for e in effects:
        missing = [label for label, attr in LABELS.items() if not getattr(e, attr)]
        if missing and e.path:
            problems.append((e.line, f"{e.target} has no {', '.join(f'`{m}`' for m in missing)}."))
    return [e for e in effects if e.path], problems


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
