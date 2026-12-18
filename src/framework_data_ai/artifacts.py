"""Shared artifact reading; no policy decisions or graph construction.

The legacy validator re-exports this API. Discovery intentionally preserves the old
body-ID declaration semantics and scan exclusions, to which 4.11.0 adds the files git
ignores (`discover`); changing those is a separate policy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
import io
import os
import pickle
from pathlib import Path
import re
import subprocess
from typing import Protocol

import yaml

from . import strict_yaml

SECTION_MARK = re.compile(r"<!--\s*section:\s*([a-z0-9-]+)\s*-->")


class FindingSink(Protocol):
    def add(self, code: str, path: str, message: str) -> None: ...


@dataclass
class Artifact:
    path: Path
    rel: str
    meta: dict
    body: str
    ids: set[str] = field(default_factory=set)

    @property
    def id(self) -> str | None:
        return self.meta.get("id")

    @property
    def type(self) -> str | None:
        """The declared `artifact_type`, or None when it is not a plain name.

        Normalised here rather than at each use. `artifact_type: [a, b]` is one stray
        bracket away in a hand written front matter, and almost every use of it downstream
        is a dict or set lookup, which raises on an unhashable value: the validator died on
        the malformed document instead of reporting it, and said nothing about the two
        hundred it had not reached yet. The raw value stays in `meta` for whoever has to
        print it back.
        """
        t = self.meta.get("artifact_type")
        return t if isinstance(t, str) else None



def as_map(v) -> dict:
    """A front matter map, or an empty one when what is there is not a map.

    `terms: [Freshness, Tenant]` is one bracket away from `terms:` with two rows under it,
    and it killed the validator: `.items()` on a list raises, the process died on the
    malformed document, and nothing was said about the two hundred artifacts it had not
    reached. The schema already reports the shape -- that is what `FM002` is -- so the job
    here is only to let the run finish and report it.

    `entries:` has been guarded since the same thing happened to it. Three maps added in one
    week were not, because each was written by copying the line above it, which is how a
    lesson stays learned in one place.
    """
    return v if isinstance(v, dict) else {}


def as_list(v) -> list:
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def unique_pairs(items, error=ValueError, said="the key {key!r} twice"):
    """The `object_pairs_hook` of a JSON reader for which a key written twice is a file that
    does not read: Python's own keeps the last and says nothing. One implementation (4.20.0)
    for the reader of a contribution policy and the strict profiles' two, each with its own
    failure and words: `functools.partial(unique_pairs, error=..., said=...)`."""
    out = {}
    for key, value in items:
        if key in out:
            raise error(said.format(key=key))
        out[key] = value
    return out


def jsonify(o):
    """YAML gives back date and datetime objects; JSON Schema validates JSON.

    Without this every artifact fails on `created`, which is a correct field, and the
    validator spends its credibility on its own bug.
    """
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    if isinstance(o, dict):
        return {k: jsonify(v) for k, v in o.items()}
    if isinstance(o, list):
        return [jsonify(v) for v in o]
    return o


def is_bare_yaml(text: str) -> bool:
    """A `.yaml` artifact: the whole file is metadata.

    Leading comments and blank lines do not count. A manifest that opens by explaining
    what it is stays a manifest, and without this it would be reported as having no front
    matter at all.
    """
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        return line.startswith("schema:")
    return False


def split_front_matter(text: str) -> tuple[str | None, str, str | None]:
    """A document as the text of its metadata and its body: `(raw, body, error)`.

    THE ONE SPLIT (4.20.0). It was written three times -- here, in the validator's count of the
    front matter's lines and in the strict profiles --, and the third had a rule of its own: a
    file with a line `schema:` anywhere was a bare YAML artifact there, and only one whose first
    line that is neither blank nor a comment is `schema:` here. Between `---` and the next line
    that begins with `---`; or the whole file, for a bare YAML artifact (`is_bare_yaml`); `raw`
    is None, with why, where the block is opened and never closed or there is none."""
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end == -1:
            return None, text, "front matter opened and never closed"
        return text[4:end], text[end + 4:], None
    if is_bare_yaml(text):
        return text, "", None
    return None, text, "no front matter"


# A FRONT MATTER IS PARSED ONCE A PROCESS (4.20.0, gate G-V). The YAML parser is pure Python,
# and the readers of the branches read the same documents again and again: the to-do reads the
# main line and every thread open, each a whole tree that differs from the main line by a file
# or two, `list` a thread's head and its common base, a join both several times a thread. On the
# gate's project -- 2,000 documents, 40 threads -- the parse was four fifths of the to-do's time
# and of `list`'s. Keyed by the text itself: the result is a function of the text alone (the
# loader is `yaml.SafeLoader`, whose constructors nothing in the framework changes -- the strict
# reader subclasses it; from 4.22.1 `strict_yaml.safe_load`, which gives the same outcome and
# reads in C where it can), so no commit moving, no checkout changing and no other repository read
# by the same process can make an entry stale. Every hit gives a copy of the mapping of its own,
# from its pickle, never the one an earlier caller holds: a reader that writes into what it was
# given cannot reach another's, as it could not when each parsed its own. A mapping that does
# not pickle is not kept. Bounded, for a process that reads many repositories -- the selfcheck:
# emptied when it holds too many texts or too many characters, and refilled as they come.
_PARSED: dict[str, tuple[bytes | None, str, str | None]] = {}
_PARSED_SIZE = [0]
_PARSED_MAX_TEXTS = 20000
_PARSED_MAX_CHARS = 64_000_000


def parse_front_matter(text: str) -> tuple[dict | None, str, str | None]:
    """Returns (meta, body, error): parsed once a process for one text (`_PARSED`), and the
    mapping a copy of its own at every call."""
    hit = _PARSED.get(text)
    if hit is not None:
        kept, body, error = hit
        return (None if kept is None else pickle.loads(kept)), body, error
    meta, body, error = _parse_front_matter(text)
    try:
        kept = None if meta is None else pickle.dumps(meta, protocol=pickle.HIGHEST_PROTOCOL)
    except Exception:            # noqa: BLE001  (whatever does not pickle is parsed again)
        return meta, body, error
    if len(_PARSED) >= _PARSED_MAX_TEXTS or _PARSED_SIZE[0] + len(text) > _PARSED_MAX_CHARS:
        _PARSED.clear()
        _PARSED_SIZE[0] = 0
    _PARSED[text] = (kept, body, error)
    _PARSED_SIZE[0] += len(text)
    return meta, body, error


def _parse_front_matter(text: str) -> tuple[dict | None, str, str | None]:
    raw, body, error = split_front_matter(text)
    if error:
        return None, body, error
    try:
        meta = strict_yaml.safe_load(raw)
    except yaml.YAMLError as e:
        return None, body, f"invalid YAML: {str(e).splitlines()[0]}"
    if not isinstance(meta, dict):
        return None, body, "front matter is not a mapping"
    return meta, body, None



def skipped_dir(parts: tuple[str, ...], skip_dirs: set[str]) -> bool:
    """Whether a document sitting in these directories is excluded from the scan.

    An entry with no slash matches a directory of that name at any depth, which is what
    `corpus` and `node_modules` want: they mean the same thing wherever they turn up.

    An entry with a slash is a path from the root, and exists because a bare name is
    sometimes too blunt to be safe. `_meta/extract` is the extractor's output and holds no
    source document; `extract` on its own would silently exclude the extraction step of
    every ETL project that keeps one in a directory of that name. The registry already
    states the principle it took a mistake to learn -- an exclusion that protects the
    framework's convenience is paid for by everyone using it -- and until now it could only
    be honoured by choosing awkward names.
    """
    if any(part in skip_dirs for part in parts):
        return True
    rel = "/".join(parts)
    return any("/" in s and (rel == s or rel.startswith(s + "/")) for s in skip_dirs)


def load_scan(registry: dict, project: dict) -> dict:
    """Framework exclusions are a floor: project configuration can only extend them."""
    base = registry["scan"]
    scan = project.get("scan") or {}
    return {
        "skip_hidden": bool(scan.get("skip_hidden", base.get("skip_hidden"))),
        "skip_dirs": set(base["skip_dirs"]) | set(as_list(scan.get("skip_dirs"))),
        "skip_files": set(base["skip_files"]) | set(as_list(scan.get("skip_files"))),
    }


# The folder at the root where a project keeps the rules it moved out of `AGENTS.md`, plain text
# and no document (4.20.0): `validate.load_scan` leaves it out of the scan where the project pins
# that version or a later one, or no version that reads; the strict profile, which runs with the
# runtime of the version pinned, always.
RULES_FOLDER = "regole"


def document_selected(relative: Path, scan: dict) -> bool:
    """Whether the scan reads this file as a document. `skip_root`, where the caller sets it, are
    folders left out at the root alone: `validate.load_scan` puts `regole/` there from 4.20.0
    pinned, a name a project may well give a folder of documents further down. `skip_root_files`
    the same for files: `CLAUDE.md` from 4.22.0 pinned, Claude Code's instruction file, which
    `AG003` asks to import `AGENTS.md` and which has no front matter to give."""
    parts = relative.parts
    return (relative.suffix in {".md", ".yaml", ".yml"}
            and not (scan["skip_hidden"] and any(p.startswith(".") for p in parts))
            and not skipped_dir(parts[:-1], scan["skip_dirs"])
            and not (len(parts) > 1 and parts[0] in scan.get("skip_root", ()))
            and not (len(parts) == 1 and parts[0] in scan.get("skip_root_files", ()))
            and relative.name not in scan["skip_files"])


# What would point git at another repository than the one holding the root -- a hook exports
# them -- or change how it reads a name. Without them git finds the repository from the root.
GIT_REDIRECTS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
                 "GIT_LITERAL_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS",
                 "GIT_ICASE_PATHSPECS")


def git_ignored(root: Path, relative: list[str]) -> set[str]:
    """The paths of `relative`, written from `root`, that the repository holding `root` ignores.

    None outside a repository, none when the repository ignores `root` itself -- a folder of
    generated output somebody validates in place belongs to no repository's documentation --,
    and none when git cannot answer: there is nothing to ask, and every document is read as it
    always was, which is the safe side, since it hides nothing. A tracked file is never
    ignored, whatever the patterns say, which is git's own rule and the right one here: it is
    in every clone. A name git would read as a pattern rather than as a name -- `:` first, or
    `*`, `?`, `[`, `\\` anywhere -- is not asked about, and is read."""
    asked = [p for p in relative if not p.startswith(":") and not any(c in p for c in "*?[\\")]
    if not asked:
        return set()
    env = {k: v for k, v in os.environ.items() if k not in GIT_REDIRECTS}
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        r = subprocess.run(["git", "-C", str(root), "check-ignore", "-z", "--stdin"],
                           input=b"".join(os.fsencode(p) + b"\0" for p in [".", *asked]),
                           capture_output=True, timeout=60, env=env)
    except (OSError, subprocess.SubprocessError):
        return set()
    if r.returncode not in (0, 1):  # 128: not a repository, or one git cannot read
        return set()
    # The bytes of the file system both ways, not UTF-8: a name that is not valid UTF-8 comes
    # back as the same `str` that `rglob` gave, instead of stopping discovery.
    found = {os.fsdecode(p) for p in r.stdout.split(b"\0") if p}
    return set() if "." in found else found


def id_pattern(registry: dict) -> re.Pattern:
    """The identifiers `discover` collects from a body (`Artifact.ids`)."""
    return re.compile(r"\b((?:%s)-\d{3,})\b" % "|".join(registry["id_prefixes"]))


def discover(root: Path, scan: dict, registry: dict, report: FindingSink,
             gitignore: bool = True) -> list[Artifact]:
    id_re = id_pattern(registry)

    candidates = [p for p in sorted(root.rglob("*"))
                  if not p.is_dir() and document_selected(p.relative_to(root), scan)]
    # A file git ignores is never committed, so no clone and no CI ever reads it: an error on
    # it -- front matter that does not parse is `FM001`, at `error` -- would stop one machine
    # over a file nobody else has, and a review could do nothing about it. `gitignore=False`
    # is for a tree that is not a checkout -- a ref copied into a temporary folder holds only
    # what was committed, and whatever repository that folder sits in has nothing to say of it.
    ignored = git_ignored(root, [p.relative_to(root).as_posix() for p in candidates]) \
        if gitignore else set()
    artifacts = []
    for p in candidates:
        if p.relative_to(root).as_posix() in ignored:
            continue
        art = artifact_of(p, str(p.relative_to(root)),
                          p.read_text(encoding="utf-8", errors="replace"), id_re, report)
        if art is not None:
            artifacts.append(art)
    return artifacts


def text_of(data: bytes) -> str:
    """The bytes of a file as `discover` reads the file: `Path.read_text(encoding="utf-8",
    errors="replace")`, which decodes through a text wrapper with universal newlines -- `\r\n`
    and `\r` read as `\n` -- and is that wrapper, on the bytes instead of the disk."""
    return io.TextIOWrapper(io.BytesIO(data), encoding="utf-8", errors="replace").read()


def artifact_of(p: Path, rel: str, text: str, id_re: re.Pattern,
                report: FindingSink) -> Artifact | None:
    """One document as `discover` reads it, `p` and `rel` its paths and `text` its content:
    its artifact, or None with `FM001` said where its front matter does not read. Shared with
    the reader of a commit (`branches.snapshot`), which has the content without a file."""
    meta, body, err = parse_front_matter(text)
    if err:
        report.add("FM001", rel, err)
        return None
    art = Artifact(p, rel, meta, body)
    # Every identifier in the body, not only the ones in a declaring position. That is
    # looser than it looks like it should be, and the looseness is deliberate.
    #
    # A register does distinguish declaring an entry from citing one, but it does so in
    # prose, not in layout. `OPEN.md §4` closes an entry with
    # `- **2026-05-12 · OD-000** -> DEC-001`, and states a dependency with
    # `- **Depends on:** OD-011.` Both are list items carrying an identifier after some
    # text, and the only thing separating them is that one prefix is a date and the
    # other is a field label. Keying a check on that is a heuristic that will misfire,
    # and a check that misfires on correct documents gets switched off within a week,
    # which costs more than the hole it closed.
    #
    # The hole is therefore known and bounded: inside a register, an identifier of a
    # prefix that register declares is treated as existing even when it is only being
    # cited. `inline_id_declarations` keeps that from spreading to every other prefix,
    # which is where it did real damage. Closing the rest wants the registers to mark
    # their entries, not the validator to guess at them.
    art.ids = set(id_re.findall(body))
    return art



def fenced_lines(body: str, any_indent: bool = False):
    """Each line of a body, and whether it is inside a fenced block, the lines of the fence
    included: an opening run of three or more backticks or tildes, closed by a run of the same
    character at least as long, with nothing after it. A longer fence therefore holds a shorter
    one, and a fence of tildes one of backticks: the example of a fenced block inside a fenced
    block, which a reader that switches at every run reads inside out. A run of backticks with a
    backtick after it on its line is inline code, not a fence.

    THE ONE READING. There were three -- this one in `locate_sections`, a copy of it in the
    validator, and a switch at every line that starts with a run, twice, in the checks on the
    headings of a register and of a roadmap -- and the switch read a nested example as the end
    of the block: a comment line of the example became a heading, and a heading after it text.
    `any_indent`: a fence however far it is indented, as those two checks always read one -- a
    block inside a list item is indented with it --; without it, at most three spaces, beyond
    which Markdown has an indented block and not a fence.
    """
    lead = r"\s*" if any_indent else r" {0,3}"
    fence = None
    for line in body.splitlines():
        if fence:
            yield line, True
            if re.fullmatch(lead + re.escape(fence[0]) + "{" + str(fence[1]) + r",}\s*", line):
                fence = None
            continue
        opening = re.match(r"^" + lead + r"(`{3,}|~{3,})(.*)$", line)
        if opening and not (opening[1][0] == "`" and "`" in opening[2]):
            fence = (opening[1][0], len(opening[1]))
            yield line, True
            continue
        yield line, False


@dataclass(frozen=True)
class SectionSpan:
    """One ATX heading, with inclusive one-based source lines (including its marker)."""
    title: str
    level: int
    marker: str | None
    start_line: int
    heading_line: int
    end_line: int


def locate_sections(body: str, *, first_line: int = 1) -> tuple[SectionSpan, ...]:
    """Locate sections without paraphrasing them or conflating repeated headings.

    Input is the parsed body, not front matter. Nested headings remain inside their
    parent span. Fenced examples are not headings. Markers label the next heading
    only when separated by whitespace. Setext headings are not supported in this API;
    this does not change the validator's existing marker-presence check.
    """
    if first_line < 1:
        raise ValueError("first_line must be one-based")
    lines = body.splitlines()
    headings = []
    pending = None
    for offset, (line, fenced) in enumerate(fenced_lines(body)):
        number = first_line + offset
        if fenced:
            pending = None
            continue
        marker = SECTION_MARK.fullmatch(line.strip())
        if marker:
            pending = (marker[1], number)
            continue
        heading = re.match(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?)|[ \t]*)$", line)
        if heading:
            title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[2] or "").strip()
            headings.append((title, len(heading[1]), pending[0] if pending else None,
                             pending[1] if pending else number, number))
            pending = None
        elif line.strip():
            pending = None
    result = []
    last = first_line + len(lines) - 1
    for index, (title, level, marker, start, heading) in enumerate(headings):
        end = next((other[3] - 1 for other in headings[index + 1:] if other[1] <= level), last)
        result.append(SectionSpan(title, level, marker, start, heading, end))
    return tuple(result)


def body_first_line(text: str, body: str) -> int:
    """Source offset of the exact body returned by parse_front_matter."""
    if not text.endswith(body):
        raise ValueError("body is not the parsed suffix of this source")
    return text[:len(text) - len(body)].count("\n") + 1
