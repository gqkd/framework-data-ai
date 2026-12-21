#!/usr/bin/env python3
"""Compute one product's daily status from the registers and the state file, as an Excel file.

    python3 digest.py --root <project> --product atlas --inventory [--who "<name>"]
    python3 digest.py --root <project> --product atlas --check
    python3 digest.py --root <project> --product atlas [--copy-to <dir>]
    python3 digest.py --root <project> --product atlas --baseline
    python3 digest.py --root <project> --product atlas --migrate
    python3 digest.py --root <project> --init-store git@github.com:<owner>/<name>.git

THE REGISTERS SAY WHAT EXISTS, THE STATE FILE SAYS WHAT A PERSON DECLARED, THE WORKBOOK IS WHAT
FOLLOWS FROM THE TWO. Hours, sizes, themes, the perimeter of a release, closing dates, waits on
other people, the plan of the next days and the milestones have no source among the artifacts
and must not acquire one there, so they live in a file the person fills through the `digest`
skill. This script computes every number the workbook shows and writes it beside the formula
that derives it, so the file reads the same in a preview that does not recalculate and in a
spreadsheet that does.

WHERE THINGS LIVE. `_meta/digest/` is a clone of a private repository, kept out of the
documentation repository by its `.gitignore`. It holds

    state-<product>.yaml                    what the person declared, one file per product
    DIG-NNN-<product>-YYYY-MM-DD/
        DIG-NNN-<product>-YYYY-MM-DD.xlsx   the workbook, as it is sent
        frozen.yaml                         what it was computed from, for the next one

NNN is one sequence across the products. A snapshot is never edited: each one carries the hash
of the one before it, and freezes every day up to the day before its date, both as declared and
as counted, so a classification changed today never rewrites the hours of a day already sent.
A day already sent and declared anew in the state file is a correction: it is counted again,
with today's classification, said in the conversation and recorded in the next snapshot.

THE STATE FILE, FORMAT 2:

    format: 2
    product: atlas
    release: {name: "1.0", delivery: 2026-10-13, start: 2026-09-22, commitment: null,
              owner: Direzione}
    items:                      # per identifier: title, what, theme, scope, size, seen,
      CHG-018: {...}            # closed_on, out_reason, hours_before, excluded, split_into, gone,
                                # owner
    order: {todo: [...], out: [...]}        # the rows of the two lists, in the order shown
    days:                       # per date: hours per item and per category outside the product,
      2026-10-08: {hours: {CHG-018: 4}, outside: {riunioni: 1}}
      2026-09-22: {themes: {sviluppo: 4}, outside: {riunioni: 2}}   # a day rebuilt in bulk
    waits: [{what, owner, asked, needed_by, without, missing, blocks, slows, resolved, ref}]
    plan: {2026-10-09: [{item: CHG-018, hours: 5}], 2026-10-12: [{item: CHG-018, hours: 2,
           closes: true}]}
    milestones: [{name: Demo al team funzionale, date: 2026-10-15}, {stage: t1, date: 2026-10-14}]
    gantt: {done: recent, from: window, owner: Team tecnico, requests: [team funzionale],
            outline: {t3: {from: 2026-11-02, to: 2026-11-27}}}     # every key optional

IN THE ADDITIVE MODE, where the main line's `.framework/work.yaml` declares it and the version
the main line pins is 4.12.0 or later, or none that reads: the registers are the main line's --
`origin/main`, or `main` where there is no remote --, as the to-do reads them, and not the
working tree, which nobody brings forward there; with neither, the digest refuses, as the to-do
does, and so does `--inventory` when a register's front matter does not parse there. The work
proposed for hours in the documents is that of the threads the person named by `--who` holds,
from when they took them, read from the claim tags, and, on each join they opened -- the
reservation of its number names them; from 4.16.0 pinned, possibly several --, its branch's own
commits: the main line's history is nobody's work, and the code repositories
are read as before. An item is closed when it lands, and the closing day proposed is the day the
main line's first-parent commit that brought it was made.
From the same version, in every mode, a change is an item of the product of its folder, and a
mention, without hours, in another its `products:` names -- in the inventory and in a list of
its own in the workbook --, unless that product's roadmap lists it in its `changes:`; the
increments it carries are its folder's. The workbook prints a mention only once its own
product's state file has a row for it that does not exclude it, and this product's can keep it
out too; the inventory says why one is not printed. Before `--inventory`, `--check`,
`--baseline` or the run that writes reads the store, it is brought up to date from its remote,
fast-forward only, with whatever other clones pushed; where it cannot be, the inventory says
why, the other runs say it on stderr, and the run goes on.

WITH A ROADMAP IN STAGES. When the product's `RMP.md` declares `delivery_stages`, the order of
«Da fare» is computed from them through the validator's `roadmap_plan`, so the two cannot
disagree: pinned items (`order.first`), then the stages, then items in no stage, which are
all `order.todo` still holds. An increment is a group worth the sum of what composes it, and
the milestone a stage names takes its date from `{stage, date}` in `milestones`.

WHAT IS REFUSED, BEFORE ANYTHING IS WRITTEN. `--check` lists every reason, and rendering runs it
first: an identifier the state file does not classify; a classified one gone from the registers
without closing; an open item whose title changed since it was confirmed; a field the workbook
prints and nobody declared; a working day of the period with no hours declared, or hours on a day
not yet over or before the project started; hours on an item of the perimeter with no theme; a
category that is not one of the five; a day already frozen that the state file no longer declares;
an earlier snapshot whose hash no longer matches; the days rebuilt in bulk not adding up, theme by
theme, to the hours declared on the items; a planned item closed, excluded, without hours or a
`CHG` in `draft`; the two lists not holding exactly the open items, or `order.first` naming one
that is not; the milestone of a stage of the roadmap without its date, or a date for a stage the
roadmap does not have; a stage in `gantt.outline` the roadmap does not have, with dates missing or
out of order, or with items to do; an `owner` that is not a name, or `gantt.requests` that is not a
list of them; a description with the register's jargon or more than two sentences; a long dash; a
status this file does not map; a date on a weekend. Fix the state file or the registers, never this
file to get past it.

THE WAITS AND THE TRACKER (4.18.0). `ref` in a wait, from that version pinned: the round of
questions it waits on, a text nothing here reads. `--wait-add JSON` and `--wait-resolve REF`
write one wait in the state file and resolve one, its comments kept, then commit that file and
push it; where the main line declares a tracker (`src/framework_data_ai/tracker.py`), the waits
go to the product's board after them, after a run that writes the workbook, and with
`--waits-send`. `--plan-json` prints the plan the board draws and writes nothing; `--plan-send`
sends it. An item excluded goes with its identifier alone, and a wait on one is not sent. From
4.21.0 pinned, or no version that reads (`PROJECT_START_SINCE`), the plan carries `projectStart`,
`project.start` of the state file, asked once (`--inventory` says it is missing); a tracker that
refuses it gets the plan once more without, in one line.

Exit codes: 0 done, 1 refused, 2 cannot run, 3 written and committed but not pushed.
Needs PyYAML, jsonschema (the registers are read through the validator), XlsxWriter and `git`;
`gh` only to verify that a GitHub remote is private.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

import yaml

FRAMEWORK = Path(__file__).resolve().parents[3]
VALIDATE = FRAMEWORK / "skills" / "audit" / "scripts" / "validate.py"
WORKBOOK = Path(__file__).resolve().parent / "workbook.py"
STORE = Path("_meta") / "digest"


def _core_module(name: str):
    """A module of this checkout's package, `src/framework_data_ai/<name>.py`, in the namespace
    `validate.py` gives the package, which it then finds made."""
    space = "_framework_data_ai_" + hashlib.sha256(str(FRAMEWORK).encode()).hexdigest()[:16]
    if space not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            space, FRAMEWORK / "src/framework_data_ai/__init__.py",
            submodule_search_locations=[str(FRAMEWORK / "src/framework_data_ai")])
        core = importlib.util.module_from_spec(spec)
        sys.modules[space] = core
        spec.loader.exec_module(core)
    return importlib.import_module(f"{space}.{name}")


def read_yaml(text):
    """The framework's one YAML reader (`strict_yaml.safe_load`, 4.22.1): `yaml.safe_load`'s
    outcome, read by libyaml where it reads the text as the Python reader does."""
    return _core_module("strict_yaml").safe_load(text)


def read_yaml_file(path: Path):
    """`read_yaml` of a file of the framework, read once a process (`strict_yaml.load_file`)."""
    return _core_module("strict_yaml").load_file(path)


def store_of(root: Path) -> Path:
    """The digest's private store for `root`: its own `_meta/digest`, or, from a thread's worktree,
    which has none, the main checkout's -- the first worktree git lists --, where the store is
    cloned (4.18.1). The same store, so that a plan sent from a thread's worktree reads the
    state as the main checkout does."""
    own = Path(root) / STORE
    if own.is_dir():
        return own
    try:
        r = subprocess.run(["git", "-C", str(root), "worktree", "list", "--porcelain"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=60)
    except (OSError, subprocess.SubprocessError):
        return own
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        if line.startswith("worktree "):
            main = Path(line[len("worktree "):]) / STORE
            return main if main.is_dir() else own
    return own
OUT = "out"
FORMAT = 2
# The main line of the additive mode, as the to-do reads it: the remote's, or `main` where the
# clone has no remote.
MAIN_LINE = ("origin/main", "main")
# Where the project pins 4.12.0 or later, or no version that reads (`rules_hold`), and declares
# the additive mode: the registers are the main line's, as the to-do reads them, the work
# proposed for hours is the threads' the person holds and the join's own, and a closing day is
# the day an item landed on the main line -- not the working tree and every reference.
FROM_MAIN_SINCE = "4.12.0"
# From the same version: a change is an item of the product of its folder, and a mention,
# without hours, in another its `products:` names, unless that product's roadmap lists it in
# its `changes:`. The increments it carries are always its folder's. A mention is printed once
# its own product's state file has a row for it that does not exclude it, and, since that file
# may have been written in another clone, every run that reads the store for a digest first
# brings it up to date from its remote (`refresh_store`), with or without a mention.
BY_FOLDER_SINCE = "4.12.0"
# From 4.21.0 pinned, or no version that reads: the plan sent to the tracker carries
# `projectStart`, the first day of the project -- `project.start` of the state file, asked once,
# which a new release does not move; never `release.start`, the first day whose hours the digest
# counts, later than the project's where the digest came to a project already under way. Without
# it nothing is sent, and the board chooses its own first day; `--inventory` says it is to ask.
# Below, the plan of before. A tracker that does not take the field refuses the whole plan, so one
# that refuses it, answering, gets it once more without (`plan_send`).
PROJECT_START_SINCE = "4.21.0"

THEMES = {"architettura": "Architettura", "sviluppo": "Sviluppo", "deploy": "Deploy"}
# What a snapshot written before 4.2.0 calls a theme, read as what it is called now.
OLD_THEMES = {"infrastruttura": "deploy"}
# A size is a range of hours, S 1 to 2, M 3 to 5, L 6 to 12, XL 13 to 40, and the estimate counts
# every item at the middle of its range: one number, the same in every cell and on the Gantt.
SIZES = {"S": Fraction(3, 2), "M": Fraction(4), "L": Fraction(9), "XL": Fraction(53, 2)}
# The hours outside the product, in five categories and in this order, which is the order of
# the columns of the day-by-day table. Their labels are the workbook's, in `workbook.py`.
CATEGORIES = ("supporto", "reportistica", "riunioni", "solleciti", "formazione")
# A day rebuilt in bulk declares its hours by column, not by item.
BULK_KEYS = {"architettura", "sviluppo", "deploy", OUT}

# WHAT EACH REGISTER STATUS MEANS FOR THE DIGEST. The registry declares which statuses exist
# and not which of them mean done, so the reading lives here, and `tests/selfcheck.py`
# asserts that every status the registry declares for these types is mapped: a status added
# there breaks the test, not the digest in silence. A `CHG` is closed at `verified` and not
# before, which is the Definition of Done of `templates/AGENTS.md`. An `INC` has no status of its
# own here -- the roadmap's `state` says only whether it is delivered, and a delivered one is
# done --: it is open until a `CHG` carries it, and then the `CHG` replaces it. A `CHG`
# carries what it derives from, and a `withdrawn` one hands that on along `withdrawn_by`, so an
# increment whose only change was withdrawn by a decision is open again: `read_registers` reads
# that once, with the validator's `carried_increments`, which the to-do reads too.
STATES = {
    "open-register": {"open": "open", "parked": "open", "decided": "closed",
                      "superseded": "gone"},
    "decision-record": {"proposed": "open", "accepted": "closed", "superseded": "closed"},
    "change-contract": {"draft": "open", "approved": "open", "implemented": "open",
                        "verified": "closed", "rolled-back": "gone", "withdrawn": "gone"},
    "evaluation-report": {"active": "closed"},
}

STATE_KEYS = {"format", "product", "project", "release", "items", "order", "days", "waits",
              "plan", "milestones", "gantt"}
RELEASE_KEYS = {"name", "delivery", "start", "commitment", "owner"}
# `project.start` (4.21.0): the first day of the project, asked once and no later than
# `release.start`, the first day whose hours the digest counts -- the same day where the hours
# were rebuilt from the project's start; earlier where the digest came to a project already under
# way, whose days between have no hours, and need none. Read for the plan's `projectStart` alone.
PROJECT_KEYS = {"start"}
ITEM_KEYS = {"title", "what", "theme", "scope", "size", "seen", "closed_on", "out_reason",
             "hours_before", "excluded", "split_into", "gone", "owner"}
WAIT_KEYS = {"what", "owner", "asked", "needed_by", "without", "missing", "blocks", "slows",
             "resolved"}
DAY_KEYS = {"hours", "outside", "themes"}
PLAN_KEYS = {"item", "hours", "closes"}
MILESTONE_KEYS = {"name", "stage", "date", "owner"}
ORDER_KEYS = {"todo", "out", "first"}
# The preferences of the Gantt, all optional: without them it shows the items closed too, from
# the week the project started, and no request to others.
GANTT_KEYS = {"done", "from", "owner", "outline", "requests"}
# The pace of the estimate is the average of the last working days, a week of them: the hours
# outside the product come in weekly amounts, and three days catch an arbitrary part of a week.
PACE_DAYS = 5
# The Gantt shows day by day the weeks around the digest's, this many before and after it.
WINDOW_WEEKS = 4

SNAPSHOT = re.compile(r"^DIG-(\d{3,})-(.+)-(\d{4}-\d{2}-\d{2})$")
HEADING_ID = re.compile(r"^#{1,6}\s+\**([A-Z]{2,4}-\d{3,})\**\s*[·:\-–—]?\s*(.*?)\s*$")
GENERATED = re.compile(r"<!-- generated:.*?-->.*?<!-- /generated -->", re.S)
# The register's jargon, in a sentence written for somebody who will never open it.
JARGON = [(re.compile(r"\b[A-Z]{2,4}-\d{2,}\b"), "an identifier"),
          (re.compile(r"§"), "a section anchor"),
          (re.compile(r"`"), "a backtick"),
          (re.compile(r"#[a-z]"), "an anchor"),
          (re.compile(r"\b[a-z]+_[a-z_]+\b"), "a field name")]
DASHES = re.compile(r"[—–]")
SENTENCE_END = re.compile(r"[.!?](?:\s|$)")


class Refusal(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


# ─────────────────────────────────────────────────────────────────────────────
# Numbers and dates, with the spreadsheet's own rules

def num(v) -> Fraction:
    """A number of hours as declared: 5, 1.5, "1,5". Never a float, so 76/9,5 stays exact."""
    if isinstance(v, bool) or v is None:
        raise ValueError(f"{v!r} is not a number of hours")
    if isinstance(v, (int, float)):
        return Fraction(str(v))
    return Fraction(str(v).strip().replace(",", "."))


def dec(x: Fraction) -> Decimal:
    return Decimal(x.numerator) / Decimal(x.denominator)


def plain(x: Fraction) -> str:
    """For frozen.yaml: exact, with a dot."""
    return format(dec(x).normalize(), "f")


def hours(x: Fraction) -> str:
    """For a sentence: a decimal comma, and decimals only when there are some."""
    return plain(x).replace(".", ",")


def ore(x: Fraction, past: str = "") -> str:
    """«5 ore», «1 ora», «1,5 ore»; with `past`, «1 ora già lavorata»."""
    if x == 1:
        return "1 ora" + (f" già {past}a" if past else "")
    return f"{hours(x)} ore" + (f" già {past}e" if past else "")


def excel_round(x: Fraction, digits: int) -> Fraction:
    """ROUND as a spreadsheet does it: half away from zero, on the decimal value."""
    q = Decimal(1).scaleb(-digits)
    return Fraction(dec(x).quantize(q, rounding=ROUND_HALF_UP))




def as_date(v) -> date | None:
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    if isinstance(v, str):
        try:
            return date.fromisoformat(v.strip())
        except ValueError:
            return None
    return None


def lowered(text: str) -> str:
    """A phrase as it reads inside a sentence: its first letter small, unless it opens an
    acronym."""
    return text[:1].lower() + text[1:] if text[1:2].islower() else text


def named_text(v) -> bool:
    """A name or a team, as a cell prints it: text, and not blank."""
    return isinstance(v, str) and bool(v.strip())


def dm(d: date) -> str:
    return d.strftime("%d/%m")


def dmy(d: date) -> str:
    return d.strftime("%d/%m/%Y")




def working_day(d: date) -> bool:
    return d.weekday() < 5


def next_working(d: date) -> date:
    d += timedelta(days=1)
    while not working_day(d):
        d += timedelta(days=1)
    return d


def workday(start: date, n: int) -> date:
    """WORKDAY(start, n): the n-th working day after `start`, or before it when n < 0."""
    d, step, left = start, (1 if n >= 0 else -1), abs(n)
    while left:
        d += timedelta(days=step)
        if working_day(d):
            left -= 1
    return d


def networkdays(a: date, b: date) -> int:
    """NETWORKDAYS(a, b): working days from a to b, both included, negative when b < a."""
    if b < a:
        return -networkdays(b, a)
    return sum(1 for i in range((b - a).days + 1) if working_day(a + timedelta(days=i)))




def sort_id(i: str) -> tuple[str, int]:
    prefix, _, n = i.partition("-")
    return prefix, int(n) if n.isdigit() else 0




# ─────────────────────────────────────────────────────────────────────────────
# The registers

def load_validator():
    """`validate.py` as a module: one discovery, one scan, one rule for what binds a product."""
    name = "_framework_digest_validate"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, VALIDATE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # before it runs: @dataclass resolves through sys.modules
    spec.loader.exec_module(mod)
    return mod


@dataclass
class Entry:
    id: str
    kind: str
    type: str
    status: str | None
    title: str | None
    file: str
    closed_by: str | None = None
    derives_from: list = field(default_factory=list)
    withdrawn_by: list = field(default_factory=list)


@dataclass
class Voce:
    id: str
    kind: str
    state: str                       # open, closed, gone, replaced
    status: str | None
    title: str | None                # the register's, when it still has one
    file: str | None
    closer: str | None = None        # the record that closed it, printed beside it
    aliases: list = field(default_factory=list)
    children: list = field(default_factory=list)
    derives_from: list = field(default_factory=list)


def heading_titles(body: str) -> dict[str, str]:
    out = {}
    for line in GENERATED.sub("", body).splitlines():
        m = HEADING_ID.match(line)
        if m and m.group(1) not in out:
            out[m.group(1)] = m.group(2).strip().strip("*").strip()
    return out


def bare(ref) -> str:
    return str(ref).split(":", 1)[-1].strip()


@dataclass
class Registers:
    entries: dict
    broken: list
    duplicated: list
    manifest: object
    arts: list
    product_name: str
    mentions: list = field(default_factory=list)   # changes of another folder naming this one


def discover(root: Path, v, ref: str | None = None) -> tuple[list, list]:
    """Every artifact the validator would look at, and the files whose front matter is broken:
    in the working tree, or as `ref` holds them, read with the working tree's `scan`, as the
    to-do reads the main line."""
    registry = read_yaml_file(v.REGISTRY)
    try:
        project = v.load_project(root)
    except SystemExit as e:          # an unknown key or bad YAML in framework.yaml
        raise Refusal([str(e.code)])
    report = v.Report({})
    scan = v.load_scan(registry, project)
    if ref is None:
        arts = v.discover(root, scan, registry, report)
    else:
        try:
            arts = v._branches.snapshot(root, ref, registry, scan, report)
        except v._branches.BranchError as e:
            raise Refusal([f"{ref} could not be read: {e}"])
    on = f" on {ref}" if ref else ""     # a file of the main line, not of the checkout
    return arts, [f"{f.path}{on}: {f.message}" for f in report.findings if f.code == "FM001"]


def main_line(root: Path, v) -> tuple[str, dict, dict] | None:
    """The main line as the to-do reads it -- `origin/main`, or `main` where there is none --,
    its `.framework/work.yaml` and its `framework.yaml`. None where neither is a commit here:
    the to-do refuses there, and so does the digest where the checkout declares the additive
    mode at a version that reads the main line (`refuse_without_main_line`); elsewhere it reads
    the working tree and the checkout's pin, as outside the additive mode."""
    B = v._branches
    base = next((b for b in MAIN_LINE if git("rev-parse", "--verify", "-q", f"{b}^{{commit}}",
                                             cwd=root).returncode == 0), None)
    if base is None:
        return None
    try:
        where = B.prefix(root)
    except B.BranchError:
        return None
    # The pin, by the one reader of it (`pin.read`, 4.20.0).
    return base, B.work_at(root, base), v._pin.read(root, base).project


def refuse_without_main_line(root: Path, v) -> None:
    """Where neither main line is a commit here, and the checkout declares the additive mode
    and pins a version where the registers are the main line's: refused, as the to-do refuses,
    rather than the working tree read in silence."""
    try:
        work = read_yaml((root / v._branches.WORK).read_text(encoding="utf-8-sig")) or {}
    except (OSError, yaml.YAMLError):
        return
    if not (isinstance(work, dict) and work.get("mode") == "additive"):
        return
    try:
        pinned = v.load_project(root)
    except SystemExit as e:
        raise Refusal([str(e.code)])
    if v.rules_hold(pinned, FROM_MAIN_SINCE):
        raise Refusal([f"neither {MAIN_LINE[0]} nor {MAIN_LINE[1]} is a commit here: in the "
                       "additive mode the digest reads the main line, as the to-do does. Fetch "
                       "it, then run again."])


def folder_of(rel: str) -> str | None:
    """The product whose folder holds a document, as the to-do reads it."""
    parts = Path(rel).parts
    return parts[1] if parts[:1] == ("products",) and len(parts) > 2 else None


def read_registers(arts: list, broken: list, product: str, v,
                   by_folder: bool = False) -> Registers:
    dirs = v.product_dirs(arts)
    manifest = next((a for a in arts if a.type == "product-manifest"
                     and product in v.as_list(a.meta.get("products"))), None)
    entries: dict[str, Entry] = {}
    duplicated = []
    mentions = []
    # The changes this product's roadmap lists in its `changes:`: a declaration of the project,
    # which keeps a change of another folder that names this product an item here.
    listed = {str(c) for a in arts if a.type == "roadmap"
              and product in v.as_list(a.meta.get("products"))
              for row in v.as_map(a.meta.get("increments")).values() if isinstance(row, dict)
              for c in v.as_list(row.get("changes"))}

    def add(e: Entry):
        if e.id in entries:
            duplicated.append(f"{e.id} is declared in {entries[e.id].file} and in {e.file}")
        entries[e.id] = e

    for a in arts:
        mine = product in v.as_list(a.meta.get("products"))
        if a.type == "open-register":
            scope = dirs.get(a.path.parent, (None, None))[0]
            titles = heading_titles(a.body)
            for key, row in v.as_map(a.meta.get("entries")).items():
                if isinstance(row, dict) and v.binds(product, row, scope):
                    add(Entry(str(key), str(key).split("-")[0], a.type, row.get("status"),
                              titles.get(key), a.rel, closed_by=row.get("closed_by")))
        elif a.type in ("decision-record", "change-contract", "evaluation-report") and a.id:
            title = next((m.group(2) for line in a.body.splitlines()
                          if line.startswith("# ") and (m := HEADING_ID.match(line))), None)
            if a.type == "change-contract" and by_folder:
                home = folder_of(a.rel)
                if not ((home == product) if home else mine) and not (mine and a.id in listed):
                    if mine:
                        mentions.append({"id": a.id, "product": home,
                                         "status": a.meta.get("status"), "title": title})
                    continue
            elif not (mine or (a.type == "decision-record"
                               and "all" in v.as_list(a.meta.get("products")))):
                continue
            add(Entry(a.id, a.id.split("-")[0], a.type, a.meta.get("status"), title, a.rel,
                      derives_from=[bare(r) for r in v.as_list(a.meta.get("derives_from"))],
                      withdrawn_by=[bare(r) for r in v.as_list(a.meta.get("withdrawn_by"))]))
        elif a.type == "roadmap" and mine:
            for key, title in heading_titles(a.body).items():
                if key.startswith("INC-"):
                    add(Entry(key, "INC", a.type, None, title, a.rel))
    # The increments a change takes the place of are the ones it carries, not the ones it
    # names: written back into `derives_from` here, every reading below -- the item an `INC`
    # becomes, the stage it is counted in -- follows. The chain of withdrawals follows the
    # folder of each change, as the to-do reads it. Which changes are this product's is read
    # from the folder where `by_folder` holds, as the to-do reads it, and from `products:`
    # below that version; the increments a change of another folder carries are that folder's,
    # numbered there, and none of this product's.
    chgs = {k: e for k, e in entries.items() if e.kind == "CHG"}
    folder = {k: folder_of(e.file) for k, e in chgs.items()}
    carried = v.carried_increments({k: {"status": e.status, "derives_from": e.derives_from,
                                        "withdrawn_by": e.withdrawn_by, "product": folder[k]}
                                    for k, e in chgs.items()})
    for k, e in chgs.items():
        foreign = by_folder and folder[k] not in (None, product)
        e.derives_from = ([x for x in e.derives_from if not x.startswith("INC-")]
                          + ([] if foreign else sorted(carried.get(k, set()))))
    name = str(manifest.meta.get("name") or product) if manifest else product
    return Registers(entries, broken, duplicated, manifest, arts, name,
                     sorted(mentions, key=lambda m: sort_id(m["id"])))


def build_voci(reg: Registers, known: set[str]) -> tuple[dict[str, Voce], dict[str, str], list, list]:
    """The items of the digest, and the identifiers that are another name for one of them.

    An `OD` decided by a `DEC` is one item, not two: the hours spent deciding are counted once,
    the activity names it by the entry worked on, and what is done names it by the decision.
    The link is `closed_by` on the entry, which is how the register closes one, and the
    `derives_from` of the `DEC` when that is all there is. `known` holds the identifiers an
    earlier snapshot or the state file still names, so an entry whose row the register dropped
    after deciding it keeps its decision.
    """
    E = reg.entries
    decs = {k: e for k, e in E.items() if e.kind == "DEC"}
    alias: dict[str, str] = {}
    voci: dict[str, Voce] = {}
    unknown, disagree = [], []

    def state_of(e: Entry) -> str | None:
        return STATES[e.type].get(e.status) if e.type in STATES else None

    ods = {k for k, e in E.items() if e.kind == "OD"}
    ods |= {r for d in decs.values() for r in d.derives_from
            if r.startswith("OD-") and r in known}
    for od in sorted(ods, key=sort_id):
        e = E.get(od)
        closer = e.closed_by if e and e.closed_by in decs else None
        if closer is None:
            named = sorted((d for d in decs.values() if od in d.derives_from),
                           key=lambda d: (state_of(d) != "closed", sort_id(d.id)))
            closer = named[0].id if named else None
        if e is None and closer is None:
            continue
        if e is not None and state_of(e) is None:
            unknown.append(f"{od} has status {e.status!r} in {e.file}")
            continue
        row = state_of(e) if e else None
        dec_state = state_of(decs[closer]) if closer else None
        if row == "gone":
            state = "gone"
        elif closer is None:
            state = row
        elif e is None:
            state = "closed" if dec_state == "closed" else "open"
        else:
            # Both say closed, or it is not closed: the more cautious of two sources decides.
            state = "closed" if row == "closed" and dec_state == "closed" else "open"
            if row != dec_state and not (row == "open" and dec_state == "open"):
                disagree.append(f"{od} is {e.status} in {e.file} and {closer} is "
                                f"{decs[closer].status}: counted as {state}")
        voci[od] = Voce(od, "OD", state, e.status if e else None, e.title if e else None,
                        e.file if e else None, closer=closer)
        if closer:
            alias.setdefault(closer, od)
            voci[od].aliases.append(closer)

    for k, e in E.items():
        if e.kind == "OD" or (e.kind == "DEC" and k in alias):
            continue
        if e.kind == "INC":
            kids = sorted((c.id for c in E.values() if c.kind == "CHG" and k in c.derives_from),
                          key=sort_id)
            voci[k] = Voce(k, "INC", "replaced" if kids else "open", None, e.title, e.file,
                           children=kids)
            continue
        st = state_of(e)
        if st is None:
            unknown.append(f"{k} has status {e.status!r} in {e.file}")
            continue
        closer = e.closed_by if e.kind == "KI" and e.closed_by in E else None
        voci[k] = Voce(k, e.kind, st, e.status, e.title, e.file, closer=closer,
                       derives_from=list(e.derives_from))
    return voci, alias, unknown, disagree



# ─────────────────────────────────────────────────────────────────────────────
# The store: the state file and the snapshots

@dataclass
class Snap:
    number: int
    product: str
    date: date
    path: Path
    _frozen: dict | None = None

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def frozen(self) -> dict:
        if self._frozen is None:
            self._frozen = read_yaml(
                (self.path / "frozen.yaml").read_text(encoding="utf-8")) or {}
        return self._frozen

    def sent(self) -> list[Path]:
        """The file that was sent: a text before 4.2.0, a workbook after."""
        return [p for p in (self.path / f"{self.name}.txt", self.path / f"{self.name}.xlsx")
                if p.exists()]

    def digest(self) -> str:
        h = hashlib.sha256((self.path / "frozen.yaml").read_bytes())
        h.update(b"\n\0\n")
        for p in self.sent():
            h.update(p.read_bytes())
        return h.hexdigest()


def snapshots(store: Path) -> list[Snap]:
    out = []
    if store.is_dir():
        for p in store.iterdir():
            m = SNAPSHOT.match(p.name)
            if p.is_dir() and m and (p / "frozen.yaml").exists():
                out.append(Snap(int(m.group(1)), m.group(2), date.fromisoformat(m.group(3)), p))
    return sorted(out, key=lambda s: (s.date, s.number))


def previous_of(snaps: list[Snap], product: str, when: date) -> Snap | None:
    """The snapshot of the latest earlier day: a later number on one date replaces an earlier."""
    mine = [s for s in snaps if s.product == product and s.date < when]
    return max(mine, key=lambda s: (s.date, s.number)) if mine else None


def chain(snaps: list[Snap], start: Snap | None) -> list[Snap]:
    by_name = {s.name: s for s in snaps}
    out, s = [], start
    while s is not None and s not in out:
        out.append(s)
        prev = (s.frozen.get("previous") or {}).get("dir")
        s = by_name.get(prev) if prev else None
    return out


def frozen_theme(v: dict) -> str | None:
    t = v.get("theme")
    return OLD_THEMES.get(t, t)


def read_state(store: Path, product: str) -> tuple[dict | None, str | None]:
    path = store / f"state-{product}.yaml"
    if not path.exists():
        return None, f"{path} does not exist: the first run declares it, with --baseline"
    try:
        data = read_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        return None, f"{path} does not parse: {str(e).splitlines()[0]}"
    if not isinstance(data, dict):
        return None, f"{path}: the top level is not a mapping"
    return data, None


def dated(mapping) -> dict:
    return {as_date(k): v for k, v in (mapping or {}).items() if as_date(k) is not None}


def canonical_day(entry) -> dict:
    """A day as declared, in one spelling, so a frozen day and a declared one compare."""
    out = {}
    for k in ("hours", "outside", "themes"):
        m = (entry or {}).get(k) or {}
        if m:
            out[k] = {str(i): plain(num(h)) for i, h in sorted(m.items(), key=lambda x: str(x[0]))}
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The items, as of the digest's date

@dataclass
class Item:
    id: str
    kind: str
    state: str
    scope: str | None
    theme: str | None
    size: str | None
    title: str | None
    what: str | None
    excluded: bool
    closer: str | None
    children: list
    aliases: list
    closed_on: date | None = None
    out_reason: str | None = None
    hours: Fraction = Fraction(0)        # all declared: before the detail and in every day
    before: Fraction = Fraction(0)
    first_day: date | None = None
    derives_from: list = field(default_factory=list)
    group: bool = False                  # an increment of the roadmap's stages: not work
    owner: str | None = None             # who follows it, as the person declared: the Gantt

    def estimate(self) -> Fraction:
        """The hours the estimate counts for this item: the middle of its size."""
        return SIZES[self.size]

    @property
    def shown_id(self) -> str:
        return self.closer if self.kind == "OD" and self.closer and self.state == "closed" \
            else self.id


def _item(i, kind, st, row, closer, children, aliases, derives_from=()) -> Item:
    return Item(i, kind, st, None if row.get("scope") is None else str(row.get("scope")),
                row.get("theme"), row.get("size"), row.get("title"), row.get("what"),
                bool(row.get("excluded")), closer,
                list(children) + list(row.get("split_into") or []), list(aliases),
                closed_on=as_date(row.get("closed_on")), out_reason=row.get("out_reason"),
                derives_from=[bare(x) for x in derives_from],
                owner=str(row["owner"]) if isinstance(row.get("owner"), str) else None)


def split_parent(it: Item) -> bool:
    """An item that other items took the place of: an `INC` a `CHG` derives from, or an entry
    split in two, whether the register still has it open or already superseded it."""
    return it.state == "replaced" or bool(it.children and it.state in ("open", "gone"))


@dataclass
class Context:
    root: Path
    product: str
    when: date
    name: str
    reg: Registers
    voci: dict
    alias: dict
    state: dict | None
    snaps: list
    prev: Snap | None
    baseline: bool
    problems: list = field(default_factory=list)
    notes: list = field(default_factory=list)      # disagreements between sources
    corrected: list = field(default_factory=list)  # days already sent, declared anew
    items: dict = field(default_factory=dict)
    days: dict = field(default_factory=dict)
    now: datetime | None = None
    roadmap: dict | None = None          # the plan of the roadmap's stages, when it has them
    roadmap_frozen: dict | None = None   # its path and the hash of its bytes, for the snapshot
    staging: "Staging | None" = None
    base: str | None = None              # the main line the registers were read from
    who: str | None = None               # the person, for the threads they hold
    prefix: str = "work/"                # the main line's `branch_prefix`, where `base` is set
    people: set = field(default_factory=set)   # the main line's `people`, where it names any
    refreshed: dict | None = None        # whether the store was brought up to date, and why not
    joins_by_area: bool = False          # the main line pins `AREA_LOCKS_SINCE`: several joins
    wait_ref: bool = False               # the project pins `WAIT_REF_SINCE`: a wait may hold `ref`
    project_start: bool = False          # the project pins `PROJECT_START_SINCE`: the plan carries
                                         # `projectStart`


def prepare(root: Path, product: str | None, when: date, baseline: bool,
            who: str | None = None, refresh: bool | None = None) -> Context:
    v = load_validator()
    root = root.resolve()
    # In the additive mode, read as the to-do reads it, the version the main line pins decides
    # the rules; elsewhere the checkout's.
    line = main_line(root, v)
    if line is None:
        refuse_without_main_line(root, v)
    additive = line is not None and line[1].get("mode") == "additive"
    try:
        pinned = line[2] if additive else v.load_project(root)
    except SystemExit as e:
        raise Refusal([str(e.code)])
    from_main = additive and v.rules_hold(pinned, FROM_MAIN_SINCE)
    arts, broken = discover(root, v, line[0] if from_main else None)
    products = sorted({p for p, _ in v.product_dirs(arts).values()})
    if product is None:
        if len(products) != 1:
            raise Refusal([f"say which product with --product: {', '.join(products) or 'none'}"])
        product = products[0]
    elif product not in products:
        raise Refusal([f"{product!r} has no products/<p>/product.yaml "
                       f"{'on ' + line[0] if from_main else 'here'}; "
                       f"the products are {', '.join(products) or 'none'}"])
    reg = read_registers(arts, broken, product, v, v.rules_hold(pinned, BY_FOLDER_SINCE))
    store = store_of(root)
    # From the version that reads a change by its folder, the state file of another product
    # says whether a mention of it is printed here, and it may have been written in another
    # clone of the store: bring it up to date before reading any.
    # `refresh`: True before a run that writes the state file (`--wait-add`), False for one that
    # reads it and must touch nothing (`--plan-json`); by the version otherwise.
    if refresh is None:
        refresh = v.rules_hold(pinned, BY_FOLDER_SINCE)
    refreshed = refresh_store(store) if refresh else None
    state, err = read_state(store, product)
    snaps = snapshots(store)
    prev = previous_of(snaps, product, when)
    known = set((state or {}).get("items") or {})
    if prev:
        known |= set(prev.frozen.get("voci") or {})
    voci, alias, unknown, disagree = build_voci(reg, known)
    ctx = Context(root, product, when, reg.product_name, reg, voci, alias, state, snaps, prev,
                  baseline, notes=disagree)
    ctx.refreshed = refreshed
    ctx.wait_ref = v.rules_hold(pinned, v.WAIT_REF_SINCE)
    ctx.project_start = v.rules_hold(pinned, PROJECT_START_SINCE)
    if from_main:
        ctx.base = line[0]
        ctx.people = v._branches.names(line[1].get("people"))
        ctx.prefix = str(line[1].get("branch_prefix") or "work/")
        ctx.joins_by_area = v.rules_hold(pinned, v.AREA_LOCKS_SINCE)
    ctx.who = (who or "").strip() or None
    if ctx.who and ctx.people and ctx.who not in ctx.people:
        raise Refusal([f"`--who {ctx.who}` is not among the people .framework/work.yaml names "
                       f"on {ctx.base}: {', '.join(sorted(ctx.people))}"])
    # The roadmap of the product, when it orders its increments in stages. The one beside the
    # product first, which is where the registry puts it.
    roadmaps = sorted((a for a in arts if a.type == "roadmap"
                       and product in v.as_list(a.meta.get("products"))),
                      key=lambda a: (a.path.parent.name != product, a.rel))
    if roadmaps and roadmaps[0].meta.get("delivery_stages"):
        ctx.roadmap = v.roadmap_plan(roadmaps[0].meta)
        rel = Path(roadmaps[0].rel).as_posix()
        # Read where the registers were: the snapshot's files are gone once it is taken.
        data = (v._branches.git(root, "show", f"{ctx.base}:{v._branches.prefix(root)}{rel}",
                                binary=True) if ctx.base else roadmaps[0].path.read_bytes())
        ctx.roadmap_frozen = {"file": rel, "sha256": hashlib.sha256(data).hexdigest()}
    ctx.problems += [f"front matter that does not parse, so its entries cannot be read: {b}"
                     for b in reg.broken]
    ctx.problems += reg.duplicated
    ctx.problems += [f"{u}, which the digest does not map to open or closed" for u in unknown]
    if err:
        ctx.problems.append(err)
    return ctx


@dataclass
class Staging:
    """The roadmap's stages read against the items of the digest.

    An increment is a group and not a piece of work: it is worth the sum of what composes it,
    the `OD` and `KI` it requires, which come first, and the `CHG` that realise it. Each item
    belongs to the first increment that names it in the order of the stages, so it is
    scheduled and counted once.
    """
    stages: list                 # [(id, name, milestone, [increment ids])]
    components: dict             # increment -> [item ids], requires first, then changes
    groups: set                  # the increments of the stages that are items here
    pinned: list                 # open items the person put before everything
    placed: list                 # the open items of the perimeter, in the order of the stages
    owner: dict                  # item id -> (stage id, increment id)
    states: dict                 # increment -> the state the roadmap gives it
    titles: dict                 # increment -> its title, as the state file confirmed it
    leads: dict = field(default_factory=dict)  # increment -> who follows it, when declared


def staging(ctx: Context, items: dict, todo: set, pinned: list, waits: list) -> Staging:
    plan = ctx.roadmap
    rows = plan["increments"]
    blocked = {str(i) for w in waits if isinstance(w, dict) and not w.get("resolved")
               for i in w.get("blocks") or []}

    def expand(i: str, seen: set) -> list[str]:
        """An entry decided by a `DEC` is the entry; one split is the entries it became."""
        i = ctx.alias.get(i, i)
        it = items.get(i)
        if it is None or i in seen:
            return []
        seen.add(i)
        if split_parent(it) and it.children:
            return [x for c in it.children for x in expand(str(c), seen)]
        return [i]

    stages, components, owner = [], {}, {}
    groups = {i for i in (set(rows) | set(plan["stage_of"])) if i in items}
    for sid in plan["order"]:
        row = plan["stages"][sid]
        stages.append((sid, str(row.get("name") or sid),
                       str(row["milestone"]) if row.get("milestone") else None,
                       plan["per_stage"][sid]))
        for inc in plan["per_stage"][sid]:
            spec = rows.get(inc) or {}
            mine: list[str] = []
            for r in spec.get("requires") or []:
                mine += expand(str(r), set())
            # `derives_from` holds what a change carries; a change listed in `changes`, as those
            # written before 4.3.0 are, is a component unless it was withdrawn.
            chgs = {i for i, it in items.items() if it.kind == "CHG" and inc in it.derives_from}
            chgs |= {str(c) for c in spec.get("changes") or [] if str(c) in items
                     and (ctx.reg.entries.get(str(c)) is None
                          or ctx.reg.entries[str(c)].status != "withdrawn")}
            mine += sorted(chgs, key=sort_id)
            components[inc] = []
            for i in mine:
                if i not in owner and i not in groups:
                    owner[i] = (sid, inc)
                    components[inc].append(i)
    pinned = [i for i in pinned if i in todo]
    placed = list(pinned)
    for sid, _, _, incs in stages:
        for inc in incs:
            free = [i for i in components.get(inc, []) if i in todo and i not in placed]
            placed += [i for i in free if i not in blocked] + [i for i in free if i in blocked]
    return Staging(stages, components, groups, pinned, placed, owner,
                   {i: (rows.get(i) or {}).get("state") for i in components},
                   {i: (items[i].title if i in items else None) or i for i in components},
                   {i: items[i].owner for i in components if i in items and items[i].owner})


def check(ctx: Context) -> list[str]:
    """Every reason not to write the workbook. Empty means it can be computed and written."""
    P = ctx.problems
    when = ctx.when
    if not working_day(when):
        P.append(f"{when} is a {when.strftime('%A')}: a digest is of a working day")
    state = ctx.state
    if state is None:
        return P
    if state.get("format") != FORMAT:
        P.append("the state file is in the format of 4.1.0: run --migrate, then declare what "
                 "it lists")
        return P
    for k in sorted(set(state) - STATE_KEYS):
        P.append(f"unknown key {k!r} at the top of the state file: nothing reads it")
    if state.get("product") not in (None, ctx.product):
        P.append(f"the state file says product {state.get('product')!r}, this is {ctx.product!r}")
    release = state.get("release") or {}
    if not isinstance(release, dict) or not release.get("name"):
        P.append("`release.name` is the release the perimeter is measured against")
        release = {}
    for k in sorted(set(release) - RELEASE_KEYS):
        P.append(f"unknown key {k!r} under `release`")
    if "owner" in release and not named_text(release["owner"]):
        P.append("`release.owner` is who answers for the agreed delivery, a name or a team")
    if as_date(release.get("delivery")) is None:
        P.append("`release.delivery` is the agreed delivery date, YYYY-MM-DD")
    start = as_date(release.get("start"))
    if start is None:
        P.append("`release.start` is the first day of the project, YYYY-MM-DD")
    elif start >= when:
        P.append(f"`release.start` is {start}: the project starts before the digest's date")
    project = state.get("project")
    if project is not None:
        first = as_date(project.get("start")) if isinstance(project, dict) else None
        if not isinstance(project, dict) or set(project) - PROJECT_KEYS or first is None:
            P.append("`project` holds `start` alone, the first day of the project, YYYY-MM-DD, "
                     "where it came before `release.start`")
        elif start is not None and first > start:
            P.append(f"`project.start` is {first}, after `release.start` {start}: the project "
                     "starts no later than the first day the digest counts; leave it out")
    rel = str(release.get("name", ""))
    gantt = state.get("gantt")
    if gantt is not None and not isinstance(gantt, dict):
        P.append("`gantt` holds the preferences of the Gantt: `done`, `from`, `owner`, "
                 "`outline`, `requests`")
    elif gantt:
        for k in sorted(set(gantt) - GANTT_KEYS):
            P.append(f"unknown key {k!r} under `gantt`: nothing reads it")
        if "done" in gantt and gantt["done"] not in (True, False, "recent"):
            P.append(f"`gantt.done` is {gantt['done']!r}: true shows the items closed, false "
                     "leaves them out, `recent` shows those closed since the first day shown "
                     "day by day")
        if "from" in gantt and gantt["from"] not in ("start", "week", "window"):
            P.append(f"`gantt.from` is {gantt['from']!r}: `start`, the week the project "
                     "started, `window`, the first day shown day by day, "
                     f"{WINDOW_WEEKS} weeks before the digest's, or `week`, the Monday of the "
                     "digest's week")
        if "owner" in gantt and not named_text(gantt["owner"]):
            P.append("`gantt.owner` is the name the column Owner shows for an item that "
                     "declares none, a name or a team")
        asked_of = gantt.get("requests")
        if "requests" in gantt and (not isinstance(asked_of, list)
                                    or not all(named_text(x) for x in asked_of)):
            P.append("`gantt.requests` is a list of names: the `owner` of the requests to "
                     "others the Gantt shows")
        outline = gantt.get("outline")
        if "outline" in gantt and not isinstance(outline, dict):
            P.append("`gantt.outline` maps a phase not yet broken down to {from, to}, the "
                     "first and the last day the plan gives it")
        for sid, span in (outline if isinstance(outline, dict) else {}).items():
            a, b = ((as_date(span.get("from")), as_date(span.get("to")))
                    if isinstance(span, dict) else (None, None))
            if not isinstance(span, dict) or set(span) - {"from", "to"} or not a or not b:
                P.append(f"`gantt.outline.{sid}` is {{from, to}}, two dates YYYY-MM-DD")
            elif b < a:
                P.append(f"`gantt.outline.{sid}` ends on {b}, before it starts on {a}")

    mine = [s for s in ctx.snaps if s.product == ctx.product]
    later = [s for s in mine if s.date > when]
    if later:
        P.append(f"{later[-1].name} is later than {when}: a digest cannot go back in time")
    if ctx.baseline and ctx.prev:
        P.append(f"there is already {ctx.prev.name}: the baseline is the first run, once")
    if not ctx.baseline and not ctx.prev:
        P.append("no earlier digest for this product: the first run is --baseline")
    first_snapshot = min((s.date for s in mine), default=when)

    rows = state.get("items") or {}
    if not isinstance(rows, dict):
        P.append("`items` is a mapping from identifier to what was declared about it")
        rows = {}
    for i, row in rows.items():
        if not isinstance(row, dict):
            P.append(f"{i}: its row is not a mapping")
            continue
        for k in sorted(set(row) - ITEM_KEYS):
            P.append(f"{i}: unknown key {k!r}")

    prev_voci = (ctx.prev.frozen.get("voci") or {}) if ctx.prev else {}
    # The items, as of today. A row that names an identifier the registers no longer carry is
    # history when the earlier snapshot already had it closed, and a declared exit when the
    # row says `gone`; otherwise it is an item leaving in silence, which is refused.
    items: dict[str, Item] = {}
    for vid, vo in ctx.voci.items():
        row = rows.get(vid)
        if row is None:
            title = f" ({vo.title})" if vo.title else ""
            P.append(f"{vid}{title}, in {vo.file}, has no row in the state file: classify it")
            continue
        if not isinstance(row, dict):
            continue
        items[vid] = _item(vid, vo.kind, vo.state, row, vo.closer, vo.children, vo.aliases,
                           vo.derives_from)
    for i, row in rows.items():
        if i in ctx.voci or i in ctx.alias or not isinstance(row, dict):
            continue
        before = prev_voci.get(i) or {}
        if before.get("state") in ("closed", "gone", "replaced"):
            items[i] = _item(i, before.get("kind", i.split("-")[0]), before["state"], row,
                             before.get("closer"), before.get("children") or [], [])
        elif excludes_a_mention(ctx, i, row):
            continue                    # a mention kept out of the workbook, not an item here
        elif i in {m["id"] for m in ctx.reg.mentions} and i not in prev_voci:
            # Never an item here, so it cannot leave: `gone` is refused like any other key.
            P.append(f"{i} is a mention here, an item of another product's digest: its row in "
                     "this state file takes `excluded` alone, with the reason, or none")
        elif row.get("gone"):
            items[i] = _item(i, i.split("-")[0], "gone", row, None, [], [])
        else:
            P.append(f"{i} is in the state file and no longer in the registers, and nothing says "
                     "it was closed: write `gone` with the reason, or restore the entry")
    for m in ctx.reg.mentions:
        # Its own product's state file says whether a mention is printed. A missing one is a
        # digest not run there yet, which keeps the mention out and says so (`unprinted`); one
        # that does not read is an error in the store, refused rather than read as that.
        path = store_of(ctx.root) / f"state-{m['product']}.yaml"
        home, why = read_state(store_of(ctx.root), m["product"])
        if home is not None and not isinstance(home.get("items") or {}, dict):
            why = f"{path}: `items` is not a mapping"
        if path.exists() and why:
            P.append(f"{m['id']} is a mention here, and whether its own product excludes it "
                     f"cannot be read: {why}")
    for i, before in prev_voci.items():
        if i not in items and i not in rows and before.get("state") not in (
                "closed", "gone", "replaced"):
            P.append(f"{i} was in {ctx.prev.name} and is now in neither the registers nor the "
                     "state file: an item cannot leave in silence")
    for a in ctx.alias:
        if a in rows and isinstance(rows[a], dict) and set(rows[a]) - {"hours_before"}:
            ctx.notes.append(f"{a} decides {ctx.alias[a]}: they are one item, and the row of "
                             f"{a} counts only for its hours")
    for vid, vo in ctx.voci.items():
        it = items.get(vid)
        if it and vo.title and it.state == "open" and not it.excluded:
            seen = (rows[vid].get("seen") or "").strip()
            if seen != vo.title.strip():
                P.append(f"{vid} is titled {vo.title!r} in {vo.file} and was confirmed as "
                         f"{seen!r}: confirm its classification again")

    # Hours, day by day. A day is either rebuilt in bulk, by column, or declared by item.
    raw_days = state.get("days") or {}
    if not isinstance(raw_days, dict):
        P.append("`days` is a mapping from date to the hours of that day")
        raw_days = {}
    for k in raw_days:
        if as_date(k) is None:
            P.append(f"day {k!r}: the key is a date, YYYY-MM-DD")
    days = dated(raw_days)
    per_item: dict[str, Fraction] = {}
    first_day: dict[str, date] = {}
    bulk = {k: Fraction(0) for k in BULK_KEYS}
    any_bulk = False
    for d in sorted(days):
        entry = days[d] if days[d] is not None else {}
        if not isinstance(entry, dict) or set(entry) - DAY_KEYS:
            P.append(f"day {d}: it holds `hours` and `outside`, or `themes` and `outside` for a "
                     "day rebuilt in bulk")
            continue
        if d >= when:
            P.append(f"day {d}: hours on a day that is not over yet")
        if start and d < start:
            P.append(f"day {d}: before `release.start`, so no table of the workbook has it")
        if entry.get("themes") and entry.get("hours"):
            P.append(f"day {d}: rebuilt in bulk and declared by item at once; one or the other")
        if entry.get("themes") and d >= first_snapshot:
            P.append(f"day {d}: only the days before the first digest are rebuilt in bulk; "
                     "after it, the hours are declared by item")
        try:
            hm = {str(k): num(h) for k, h in (entry.get("hours") or {}).items()}
            om = {str(k): num(h) for k, h in (entry.get("outside") or {}).items()}
            tm = {str(k): num(h) for k, h in (entry.get("themes") or {}).items()}
        except (ValueError, ZeroDivisionError) as e:
            P.append(f"day {d}: {e}")
            continue
        for k, h in list(hm.items()) + list(om.items()) + list(tm.items()):
            if h < 0:
                P.append(f"day {d}: {k} has {h} hours")
        for k in om:
            if k not in CATEGORIES:
                P.append(f"day {d}: {k!r} is not a category outside the product; the categories "
                         f"are {', '.join(CATEGORIES)}")
        for k, h in tm.items():
            if k not in BULK_KEYS:
                P.append(f"day {d}: {k!r} is not a column of a day rebuilt in bulk; they are "
                         f"{', '.join(sorted(BULK_KEYS))}")
            else:
                bulk[k] += h
                any_bulk = True
        for k, h in hm.items():
            target = ctx.alias.get(k, k)
            if target not in items:
                P.append(f"day {d}: hours on {k}, which is not an item of {ctx.product}")
                continue
            per_item[target] = per_item.get(target, Fraction(0)) + h
            if h and target not in first_day:
                first_day[target] = d
    ctx.days = days

    for i, it in items.items():
        row = rows.get(i) if isinstance(rows.get(i), dict) else {}
        before = Fraction(0)
        for r in [row] + [rows.get(a) for a in it.aliases if isinstance(rows.get(a), dict)]:
            if r.get("hours_before") is not None:
                try:
                    before += num(r["hours_before"])
                except (ValueError, ZeroDivisionError):
                    P.append(f"{i}: `hours_before` is a number of hours")
        it.before = before
        it.hours = before + per_item.get(i, Fraction(0))
        it.first_day = first_day.get(i)
        if it.hours and not it.excluded and it.scope != OUT and it.theme not in THEMES:
            P.append(f"{i}: hours declared on it and no `theme`, so no column of the "
                     "workbook counts them")
    ctx.items = items

    # The days rebuilt in bulk and the hours declared on the items must tell the same story.
    if any_bulk or any(it.before for it in items.values()):
        declared = {k: Fraction(0) for k in BULK_KEYS}
        for it in items.values():
            if it.before:
                col = OUT if (it.excluded or it.scope == OUT) else it.theme
                if col in declared:
                    declared[col] += it.before
        for k in sorted(BULK_KEYS):
            if declared[k] != bulk[k]:
                P.append(f"the days rebuilt in bulk give {hours(bulk[k])} h to {k} and the items "
                         f"declare {hours(declared[k])} h before the detail: the two have to "
                         "agree")

    # Every working day of the period is declared, an empty day included.
    if start:
        lo = ctx.prev.date if ctx.prev and not ctx.baseline else start
        d = lo
        while d < when:
            if working_day(d) and d >= start and d not in days:
                P.append(f"no hours declared for {d}: declare them, `{{}}` if nothing was "
                         "worked")
            d += timedelta(days=1)

    for s in chain(ctx.snaps, ctx.prev):
        prev_ref = s.frozen.get("previous") or {}
        if prev_ref.get("dir"):
            target = next((x for x in ctx.snaps if x.name == prev_ref["dir"]), None)
            if target is None or target.digest() != prev_ref.get("sha256"):
                P.append(f"{prev_ref['dir']} no longer matches the hash {s.name} recorded for "
                         "it: a snapshot is never edited")
    if ctx.prev and ctx.prev.frozen.get("format") == FORMAT:
        frozen_days = dated(ctx.prev.frozen.get("days"))
        for d in sorted(set(frozen_days) | {d for d in days if d < ctx.prev.date}):
            try:
                same = canonical_day(days.get(d)) == (frozen_days.get(d) or {})
            except (ValueError, ZeroDivisionError):
                same = False
            if frozen_days.get(d) and d not in days:
                P.append(f"day {d} was sent with {ctx.prev.name}, and the state file no longer "
                         "declares it: declare it again, `{}` if nothing was worked")
            elif not same:
                # A day already sent can be corrected: it is counted again, with the
                # classification of today, and the conversation says so, since the file
                # changes from one sending to the next.
                ctx.corrected.append(d)

    others = [p for p in store_of(ctx.root).glob("state-*.yaml")
              if p.name != f"state-{ctx.product}.yaml"]
    for p in others:
        try:
            other = read_yaml(p.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        for d, entry in dated(other.get("days")).items():
            mine_day = days.get(d)
            if not isinstance(entry, dict) or not isinstance(mine_day, dict):
                continue
            for i in sorted(set(entry.get("hours") or {}) & set(mine_day.get("hours") or {})):
                P.append(f"day {d}: hours on {i} in this state file and in {p.name}; the hours "
                         "of one item on one day are declared once")

    # The increments of the roadmap's stages are groups: worth what composes them, and not a
    # piece of work with a theme, a scope and a size of its own.
    if ctx.roadmap:
        for i in set(ctx.roadmap["increments"]) | set(ctx.roadmap["stage_of"]):
            if i in items:
                items[i].group = True

    # What every item needs, for what the workbook prints about it.
    for i, it in items.items():
        row = rows.get(i) if isinstance(rows.get(i), dict) else {}
        if it.excluded:
            continue
        if "owner" in row and not named_text(row["owner"]):
            P.append(f"{i}: `owner` is who follows it, a name or a team, as the Gantt prints it")
        elif row.get("owner") and DASHES.search(row["owner"]):
            P.append(f"{i}: a long dash in `owner`")
        if it.group:
            if not row.get("title"):
                P.append(f"{i}: no `title`, and the Gantt prints it above what composes it")
            elif DASHES.search(str(row["title"])):
                P.append(f"{i}: a long dash in `title`; use a comma")
            continue
        if row.get("theme") is not None and row.get("theme") not in THEMES:
            P.append(f"{i}: theme {row.get('theme')!r} is one of {', '.join(THEMES)}")
        if row.get("size") is not None and row.get("size") not in SIZES:
            P.append(f"{i}: size {row.get('size')!r} is one of {', '.join(SIZES)}")
        if it.scope is None:
            P.append(f"{i}: no `scope`, the release name ({rel}) or `{OUT}`")
            continue
        in_scope = it.scope == rel
        if it.state == "open" and it.scope not in (rel, OUT):
            P.append(f"{i} is open and scoped to {it.scope!r}, not to the current release "
                     f"{rel!r}: assign it to {rel!r} or to `{OUT}`")
        shown = it.state == "open" or (it.state == "closed" and in_scope)
        if shown:
            for k in ("title", "what", "theme"):
                if not row.get(k):
                    P.append(f"{i}: no `{k}`, and the workbook prints it")
        if in_scope and it.state in ("open", "closed") and not row.get("size"):
            P.append(f"{i}: in the perimeter with no `size`, and the workbook prints its "
                     "estimated hours")
        if it.state == "closed" and in_scope:
            if it.closed_on is None:
                P.append(f"{i}: closed in the perimeter with no `closed_on`")
            elif it.closed_on > when:
                P.append(f"{i}: closed on {it.closed_on}, after the digest's date")
        if it.state == "open" and it.scope == OUT and not row.get("out_reason"):
            P.append(f"{i}: outside the perimeter with no `out_reason`, which the workbook "
                     "prints as why")
        for k in ("title", "what", "out_reason"):
            if row.get(k) and DASHES.search(str(row[k])):
                P.append(f"{i}: a long dash in `{k}`; use a comma or two sentences")
        if row.get("title") and str(row["title"]).rstrip().endswith("."):
            P.append(f"{i}: the title ends with a full stop")
        what = str(row.get("what") or "")
        if what:
            for rx, kind in JARGON:
                if rx.search(what):
                    P.append(f"{i}: the description carries {kind} ({rx.search(what).group()!r}); "
                             "it is written for somebody who never opens the register")
            if len(SENTENCE_END.findall(what)) > 2:
                P.append(f"{i}: the description has more than two sentences")
            if not what.rstrip().endswith((".", "!", "?")):
                P.append(f"{i}: the description does not end with a full stop")
        for child in row.get("split_into") or []:
            if child not in items:
                P.append(f"{i} is split into {child}, which is not an item")
        if row.get("split_into") and it.state == "closed":
            P.append(f"{i} is closed and split: one or the other")

    # The two lists hold exactly the open items, in the order the person chose.
    todo = {i for i, it in items.items() if it.state == "open" and it.scope == rel
            and not it.excluded and not split_parent(it) and not it.group}
    out = {i for i, it in items.items() if it.state == "open" and it.scope == OUT
           and not it.excluded and not split_parent(it) and not it.group}
    order = state.get("order") or {}
    if not isinstance(order, dict):
        P.append("`order` holds `todo` and `out`, the rows of the two lists in order")
        order = {}
    for k in sorted(set(order) - ORDER_KEYS):
        P.append(f"unknown key {k!r} under `order`")
    first = [str(x) for x in (order.get("first") or [])]
    for i in first:
        if i not in todo:
            P.append(f"`order.first` names {i}, which is not an open item of the perimeter")
    # With stages, the roadmap places every item it names, and `order.todo` holds only the
    # rest. An item it still lists and the stages now place is ignored, and said so: a state
    # file written before the stages is otherwise refused for being right a day ago.
    placed: set = set(first)
    if ctx.roadmap:
        ctx.staging = staging(ctx, items, todo, first,
                              state.get("waits") if isinstance(state.get("waits"), list)
                              else [])
        placed = set(ctx.staging.placed)
    outline = (gantt or {}).get("outline") if isinstance(gantt, dict) else None
    for sid in (outline if isinstance(outline, dict) else {}):
        if str(sid) not in ((ctx.roadmap or {}).get("stages") or {}):
            P.append(f"`gantt.outline` names {sid!r}, and the roadmap has no such stage")
            continue
        inside = sorted((i for i, (s_, _) in ctx.staging.owner.items()
                         if s_ == str(sid) and i in todo and i not in first), key=sort_id)
        if inside:
            P.append(f"`gantt.outline.{sid}` draws a phase not yet broken down, and "
                     f"{', '.join(inside)} {'is' if len(inside) == 1 else 'are'} in it and to "
                     "do: the estimate counts them, so the phase is drawn on them. Take the "
                     "phase out of `gantt.outline`")
    for key, expected in (("todo", todo - placed), ("out", out)):
        listed = [str(x) for x in (order.get(key) or [])]
        if len(set(listed)) != len(listed):
            P.append(f"`order.{key}` names an item twice")
        missing = sorted(expected - set(listed), key=sort_id)
        moved = [x for x in listed if key == "todo" and x in placed]
        extra = [x for x in listed if x not in expected and x not in moved]
        if missing:
            P.append(f"`order.{key}` does not list {', '.join(missing)}: add them where they "
                     "belong, at the end if nobody said otherwise")
        if extra:
            P.append(f"`order.{key}` lists {', '.join(extra)}, which no longer belong there")
        if moved:
            ctx.notes.append(f"`order.todo` still lists {', '.join(moved)}, which the stages "
                             "of the roadmap now place: take them out of it")

    if not ctx.baseline:
        nxt = next_working(when)
        plan = dated(state.get("plan"))
        for k in (state.get("plan") or {}):
            if as_date(k) is None:
                P.append(f"plan {k!r}: the key is a date, YYYY-MM-DD")
        for d in (when, nxt):
            if d not in plan:
                P.append(f"no plan for {d}: the workbook prints it, `[]` if nothing is planned")
                continue
            for e in plan[d] or []:
                if not isinstance(e, dict) or set(e) - PLAN_KEYS:
                    P.append(f"plan {d}: {e!r} is {{item, hours, closes}}")
                    continue
                i = str(e.get("item"))
                it = items.get(i)
                try:
                    h = num(e.get("hours"))
                except (ValueError, ZeroDivisionError):
                    h = Fraction(0)
                if h <= 0:
                    P.append(f"plan {d}: {i} has no hours; the workbook prints how many")
                if it is None:
                    P.append(f"plan {d}: {i} is not an item; a decision that closes an entry is "
                             "planned under the entry's identifier")
                elif it.state != "open":
                    P.append(f"plan {d}: {i} is {it.state}")
                elif it.excluded:
                    P.append(f"plan {d}: {i} is excluded from the digest")
                elif ctx.voci.get(i) and ctx.voci[i].status == "draft":
                    P.append(f"plan {d}: {i} is a `CHG` in draft, and a draft is not a mandate "
                             "to build. Approve it first, or plan the work that approves it")
                if not isinstance(e.get("closes", False), bool):
                    P.append(f"plan {d}: `closes` on {i} is true or false")
        milestones = state.get("milestones")
        if milestones is None:
            P.append("no `milestones`: the Gantt shows them; declare them, `[]` if there are "
                     "none")
        elif not isinstance(milestones, list):
            P.append("`milestones` is a list of {name, date}, or {stage, date} for the "
                     "milestone of a stage of the roadmap")
        else:
            named = {sid: ms for sid, _, ms, _ in (ctx.staging.stages if ctx.staging else [])
                     if ms}
            dated_stages = set()
            for m in milestones:
                if not isinstance(m, dict) or set(m) - MILESTONE_KEYS \
                        or as_date(m.get("date")) is None \
                        or bool(m.get("name")) == bool(m.get("stage")):
                    P.append(f"milestone {m!r} is {{name, date}}, or {{stage, date}} for the "
                             "milestone a stage of the roadmap names")
                elif "owner" in m and not named_text(m["owner"]):
                    P.append(f"milestone {m!r}: `owner` is who answers for it, a name or a team")
                elif m.get("stage"):
                    if str(m["stage"]) not in named:
                        P.append(f"a date for the milestone of stage {m['stage']!r}, and the "
                                 "roadmap has no such stage with a milestone: was it renamed?")
                    dated_stages.add(str(m["stage"]))
                elif DASHES.search(str(m["name"])):
                    P.append(f"milestone {m['name']!r}: a long dash")
            for sid, ms in named.items():
                if sid not in dated_stages:
                    P.append(f"the milestone of stage {sid!r}, «{ms}», has no date: declare it "
                             f"as {{stage: {sid}, date: YYYY-MM-DD}}")

    waits = state.get("waits") or []
    if not isinstance(waits, list):
        P.append("`waits` is a list")
        waits = []
    for n, w in enumerate(waits, 1):
        P += wait_problems(w, n, items, ctx.wait_ref)
    return P


def wait_problems(w, n: int, items, wait_ref: bool) -> list[str]:
    """What is wrong with the `n`-th wait: one rule for the run that checks the whole state file
    and for `--wait-add`, which writes one. `items`: what a wait may block or slow."""
    if not isinstance(w, dict):
        return [f"wait {n}: not a mapping"]
    P: list[str] = []
    label = w.get("what") or f"wait {n}"
    for k in sorted(set(w) - WAIT_KEYS - ({"ref"} if wait_ref else set())):
        P.append(f"{label}: unknown key {k!r}"
                 + (", read from 4.18.0 pinned" if k == "ref" else ""))
    for k in ("what", "owner", "without"):
        if not w.get(k):
            P.append(f"{label}: no `{k}`")
    for k in ("asked", "needed_by"):
        if as_date(w.get(k)) is None:
            P.append(f"{label}: `{k}` is a date, YYYY-MM-DD")
    if (w.get("blocks") or w.get("slows")) and not w.get("missing") \
            and not w.get("resolved"):
        P.append(f"{label}: blocks or slows something and has no `missing`, what the item "
                 "lacks")
    for k in ("blocks", "slows"):
        if w.get(k) is not None and not isinstance(w.get(k), list):
            P.append(f"{label}: `{k}` is a list of identifiers")
            continue
        for i in w.get(k) or []:
            if str(i) not in items:
                P.append(f"{label}: `{k}` names {i}, which is not an item")
    if wait_ref and "ref" in w and not (isinstance(w["ref"], str) and w["ref"].strip()):
        P.append(f"{label}: `ref` is a text, the round of questions the wait is on")
    for k in ("what", "owner", "without", "missing"):
        if w.get(k) and DASHES.search(str(w[k])):
            P.append(f"{label}: a long dash in `{k}`")
    return P


# ─────────────────────────────────────────────────────────────────────────────
# What the workbook shows

@dataclass
class Model:
    name: str
    when: date
    prev_date: date
    delivery: date
    start: date
    next_update: date
    rel: str
    prev_label: str
    this_label: str
    plan_rows: list
    todo: list
    done: list
    out: list
    status: dict          # id -> the Stato of its row
    waits: list
    prev_closed: dict
    this_closed: dict
    prev_open: dict
    table: list
    milestones: list
    changes: list
    staging: Staging | None = None
    stage_dates: dict = field(default_factory=dict)   # stage id -> the date of its milestone
    gantt: dict = field(default_factory=dict)         # the preferences of the Gantt
    stage_leads: dict = field(default_factory=dict)   # stage id -> who answers for its milestone
    release_owner: str | None = None                  # who answers for the agreed delivery
    blockers: dict = field(default_factory=dict)      # item id -> what it waits for, from whom
    mentions: list = field(default_factory=list)      # changes of another folder naming it


def period_label(a: date, b: date) -> str:
    if a == b:
        return dm(a)
    if (b - a).days == 1:
        return f"{dm(a)} e {dm(b)}"
    return f"dal {dm(a)} al {dm(b)}"


def day_row(d: date, entry: dict, items: dict, alias: dict) -> list:
    """One row of the day-by-day table: date, the four columns, the five categories."""
    cols = {k: Fraction(0) for k in BULK_KEYS}
    for k, h in ((entry or {}).get("themes") or {}).items():
        cols[k] += num(h)
    for k, h in ((entry or {}).get("hours") or {}).items():
        it = items[alias.get(str(k), str(k))]
        col = OUT if (it.excluded or it.scope == OUT) else it.theme
        cols[col] += num(h)
    cats = [num(((entry or {}).get("outside") or {}).get(c, 0)) for c in CATEGORIES]
    return [d, cols["architettura"], cols["sviluppo"], cols["deploy"], cols[OUT], *cats]


def wait_status(w: dict, when: date) -> str:
    e = as_date(w["needed_by"])
    if e < when:
        n = (when - e).days
        return f"SCADUTA da {n} {'giorno' if n == 1 else 'giorni'}"
    if e == when:
        return "Scade oggi"
    n = (e - when).days
    return f"Entro {n} {'giorno' if n == 1 else 'giorni'}"


def build_model(ctx: Context) -> Model:
    state, items, when = ctx.state, ctx.items, ctx.when
    rel = str(state["release"]["name"])
    start = as_date(state["release"]["start"])
    delivery = as_date(state["release"]["delivery"])
    order = state.get("order") or {}
    waits = sorted((w for w in state.get("waits") or [] if not w.get("resolved")),
                   key=lambda w: (as_date(w["needed_by"]), str(w["what"])))
    listed = [str(i) for i in order.get("todo") or []]
    first = [str(i) for i in order.get("first") or []]
    head = ctx.staging.placed if ctx.staging else first
    todo = [items[i] for i in head + [i for i in listed if i not in head]]
    out = [items[str(i)] for i in order.get("out") or []]
    theme_rank = list(THEMES)
    done = sorted((it for it in items.values() if it.state == "closed" and it.scope == rel
                   and not it.excluded),
                  key=lambda it: (it.closed_on, theme_rank.index(it.theme), sort_id(it.shown_id)))

    status = {}
    blockers = {}
    for it in todo:
        stop = [w for w in waits if it.id in [str(x) for x in w.get("blocks") or []]]
        if stop:
            # What it waits for, in the words of the request up to their first comma, and who
            # was asked: «ambiente preprod (team infrastruttura)», as the Gantt says it.
            blockers[it.id] = "; ".join(f"{lowered(str(w['what']).split(',')[0].strip())} "
                                        f"({w['owner']})" for w in stop)
        slow = [w for w in waits if it.id in [str(x) for x in w.get("slows") or []]]
        worked = f"{ore(it.hours, 'lavorat')}" if it.hours else ""
        if stop:
            s = "Bloccata: " + "; ".join(str(w["missing"]) for w in stop)
        elif slow:
            s = "Rallentata: " + "; ".join(str(w["missing"]) for w in slow)
        elif it.hours:
            s = f"In corso: {worked}"
        else:
            s = "Da iniziare"
        if (stop or slow) and it.hours:
            s += f"; {worked}"
        status[it.id] = s
    for it in done:
        word = "Risolto" if it.kind == "KI" else "Chiusa"
        s = f"{word} il {dm(it.closed_on)}"
        if it.kind == "OD" and it.closer:
            s += f", chiude {it.id}"
        status[it.shown_id] = s

    prev_voci = (ctx.prev.frozen.get("voci") or {}) if ctx.prev else {}
    history = chain(ctx.snaps, ctx.prev)

    def out_since(it: Item) -> date | None:
        if (prev_voci.get(it.id) or {}).get("scope") not in (None, OUT):
            return when
        later = None
        for s in history:                      # newest first
            v = (s.frozen.get("voci") or {}).get(it.id) or {}
            if v.get("scope") == OUT:
                later = s.date
            elif v.get("scope") is not None:
                return later
        return None

    for it in out:
        since = out_since(it)
        status[it.id] = ("Fuori perimetro" + (f" dal {dm(since)}" if since else "")
                         + f": {it.out_reason}")

    plan = dated(state.get("plan"))
    nxt = next_working(when)
    entries = [(d, e) for d in (when, nxt) for e in plan.get(d) or []]
    plan_rows = []
    for k, (d, e) in enumerate(entries):
        it = items[str(e["item"])]
        h = num(e["hours"])
        earlier = any(str(x["item"]) == it.id for _, x in entries[:k])
        closing_later = next((dd for dd, x in entries[k + 1:]
                              if str(x["item"]) == it.id and x.get("closes")), None)
        if e.get("closes"):
            phrase = "chiusura"
        else:
            phrase = "prosegue" if (it.hours or earlier) else "inizio"
            if closing_later:
                phrase += f", chiusura prevista il {dm(closing_later)}"
            elif phrase == "inizio":
                phrase += ", prosegue nei giorni successivi"
        plan_rows.append({"item": it, "status": f"In programma il {dm(d)}, {ore(h)}: {phrase}"})

    prev_date = ctx.prev.date
    pf = ctx.prev.frozen
    if pf.get("baseline"):
        prev_label = "linea di base"
    else:
        p = pf.get("period") or {}
        prev_label = period_label(as_date(p.get("from")), as_date(p.get("to")))

    def by_theme(ids_states) -> dict:
        out_ = {t: 0 for t in THEMES}
        for t in ids_states:
            if t in out_:
                out_[t] += 1
        return out_

    pp = chain(ctx.snaps, ctx.prev)[1:2]
    pp_voci = (pp[0].frozen.get("voci") or {}) if pp else {}
    p_rel = str((pf.get("release") or {}).get("name"))
    prev_closed = by_theme(frozen_theme(v) for i, v in prev_voci.items()
                           if v.get("state") == "closed" and str(v.get("scope")) == p_rel
                           and not v.get("excluded") and not pf.get("baseline")
                           and (pp_voci.get(i) or {}).get("state") != "closed")
    this_closed = by_theme(it.theme for it in done
                           if (prev_voci.get(it.id) or {}).get("state") != "closed")
    prev_open = by_theme(frozen_theme(v) for v in prev_voci.values()
                         if v.get("state") == "open" and str(v.get("scope")) == p_rel
                         and not v.get("excluded") and not v.get("split")
                         and not v.get("group"))

    frozen_table = {}
    if pf.get("format") == FORMAT:
        for r in pf.get("table") or []:
            frozen_table[as_date(r[0])] = [as_date(r[0])] + [num(x) for x in r[1:]]
    # A day as the earlier snapshot counted it, so a classification changed since does not
    # rewrite it; a day declared anew after it was sent is counted again.
    table = []
    d = start
    while d < when:
        table.append((None if d in ctx.corrected else frozen_table.get(d))
                     or day_row(d, ctx.days.get(d) or {}, items, ctx.alias))
        d += timedelta(days=1)

    milestones = sorted(((str(m["name"]), as_date(m["date"]), m.get("owner"))
                         for m in state.get("milestones") or [] if m.get("name")),
                        key=lambda x: (x[1], x[0]))
    stage_dates = {str(m["stage"]): as_date(m["date"])
                   for m in state.get("milestones") or [] if m.get("stage")}
    stage_leads = {str(m["stage"]): m["owner"]
                   for m in state.get("milestones") or [] if m.get("stage") and m.get("owner")}

    changes = []
    for it in items.values():
        before = prev_voci.get(it.id)
        if before is None:
            changes.append(f"nuova: {it.id}")
            continue
        if it.state == "closed" and before.get("state") != "closed" and it.scope == rel:
            changes.append(f"chiusa: {it.shown_id}")
        if split_parent(it) and not before.get("split") and not it.group:
            changes.append(f"spezzata: {it.id} in {', '.join(it.children)}")
        if it.state == "open" and before.get("state") == "open" and it.size and \
                before.get("size") and it.size != before.get("size"):
            changes.append(f"ristimata: {it.id} da {before['size']} a {it.size}")
        if it.state == "open" and it.scope == OUT and before.get("scope") not in (None, OUT):
            changes.append(f"uscita dal perimetro: {it.id}")
        if it.state == "open" and it.scope == rel and before.get("scope") == OUT:
            changes.append(f"entrata nel perimetro: {it.id}")
    this_label = period_label(prev_date, when - timedelta(days=1))
    return Model(ctx.name, when, prev_date, delivery, start, nxt, rel, prev_label, this_label,
                 plan_rows,
                 todo, done, out, status, waits, prev_closed, this_closed, prev_open, table,
                 milestones, sorted(changes), ctx.staging, stage_dates,
                 dict(state.get("gantt") or {}), stage_leads,
                 state["release"].get("owner"), blockers, shown_mentions(ctx))


def mention_rows(ctx: Context, m: dict) -> tuple[dict, dict]:
    """The rows a mention has in this product's state file and in that of the product whose
    digest has it as an item, `{}` where there is none or the file does not read, which `check`
    refuses."""
    def row(state) -> dict:
        rows = (state or {}).get("items")
        r = rows.get(m["id"]) if isinstance(rows, dict) else None
        return r if isinstance(r, dict) else {}
    home, _ = read_state(store_of(ctx.root), m["product"])
    return row(ctx.state), row(home)


def excludes_a_mention(ctx: Context, i: str, row) -> bool:
    """A row of the state file that keeps a mention out of the workbook: `excluded` alone, with
    the reason, on a change of another folder that names this product and was never an item of
    this digest -- one that was leaves it with `gone`, as any item does."""
    prev = (ctx.prev.frozen.get("voci") or {}) if ctx.prev else {}
    return (isinstance(row, dict) and set(row) == {"excluded"} and bool(row["excluded"])
            and i in {m["id"] for m in ctx.reg.mentions} and i not in prev)


def unprinted(ctx: Context, m: dict) -> str | None:
    """Why the workbook does not list a mention, or None where it does. Its own product's state
    file has the last word: a mention is printed only once that product's digest has classified
    it without excluding it, so that a change it keeps from whoever receives a workbook never
    reaches another's -- nor one whose state file is missing here, which says nothing either
    way -- and this product's state file can keep it out too. Where there is no row to read,
    the reason is the one that holds: no row yet, a row that is not one, or a state file that
    does not read, which `check` refuses."""
    mine, home = mention_rows(ctx, m)
    if mine.get("excluded"):
        return "excluded by this product's state file"
    if home.get("excluded"):
        return f"excluded by the state file of {m['product']}"
    if home:
        return None
    rel = (STORE / f"state-{m['product']}.yaml").as_posix()
    state, why = read_state(store_of(ctx.root), m["product"])
    rows = (state or {}).get("items") or {}
    if state is None and (ctx.root / rel).exists():
        return f"the state file of {m['product']} does not read: {why}"
    if not isinstance(rows, dict):
        return f"`items` in {rel} is not a mapping"
    if m["id"] in rows:
        return f"its row in {rel} is empty or not a mapping"
    return f"the digest of {m['product']} has not classified it: no row for it in {rel} here"


def shown_mentions(ctx: Context) -> list[dict]:
    """The changes of another folder that name this product, as the workbook lists them, in a
    list of their own and without hours: an item of their folder's digest, a mention here, once
    its own product's digest has classified it and neither state file excludes it (`unprinted`).
    Where its own product's state file confirmed a title for it -- `seen` is the register's
    title of today, and the title one its own check accepts --, that is the title printed, the
    register's otherwise."""
    out = []
    for m in ctx.reg.mentions:
        if unprinted(ctx, m):
            continue
        home = mention_rows(ctx, m)[1]
        title = str(home.get("title") or "")
        confirmed = (title and str(home.get("seen") or "").strip() == (m["title"] or "").strip()
                     and not DASHES.search(title) and not title.rstrip().endswith("."))
        out.append({**m, **({"title": title} if confirmed else {})})
    return out


def figures(m: Model) -> dict:
    """Every number the workbook shows, computed here and written beside its formula."""
    F: dict = {"pace_days": PACE_DAYS}
    when, start = m.when, m.start
    y = when - timedelta(days=1)
    windows = [(f"Ultimi {PACE_DAYS} giorni lavorativi", workday(when, -PACE_DAYS), y),
               ("Ultimi 7 giorni", when - timedelta(days=7), y),
               ("Ultimi 30 giorni", when - timedelta(days=30), y),
               ("Dall'inizio del progetto", start, y)]
    F["windows"] = []
    for label, a, b in windows:
        sel = [r for r in m.table if a <= r[0] <= b]
        cols = [sum((r[i] for r in sel), Fraction(0)) for i in range(1, 10)]
        arch, svil, dep, out_ = cols[:4]
        outside = sum(cols[4:], Fraction(0))
        tot = arch + svil + dep + out_ + outside
        nd = networkdays(max(a, start), b)
        avg = (arch + svil + dep) / nd if nd > 0 else Fraction(0)
        F["windows"].append({"label": label, "from": a, "to": b, "tot": tot, "arch": arch,
                             "svil": svil, "dep": dep, "out": out_, "outside": outside,
                             "avg": avg, "cats": cols[4:]})
    for wd in F["windows"]:
        t = wd["tot"]
        wd["pct"] = [x / t if t else Fraction(0)
                     for x in (wd["arch"], wd["svil"], wd["dep"], wd["out"], wd["outside"])]
    wp, w7, _, w0 = F["windows"]

    nd = networkdays(wp["from"], wp["to"])
    D = excel_round(wp["tot"] / nd, 1) if nd else Fraction(0)
    E = excel_round(wp["out"] / nd, 1) if nd else Fraction(0)
    Fo = excel_round(wp["outside"] / nd, 1) if nd else Fraction(0)
    G = excel_round(D - E - Fo, 1)
    C = sum((it.estimate() for it in m.todo), Fraction(0))
    if G <= 0:
        H = I = J = "non stimabile"
    else:
        H = math.ceil(excel_round(C / G, 9))
        I = workday(when - timedelta(days=1), max(1, H))
        J = networkdays(m.delivery + timedelta(days=1), I) if I > m.delivery else 0
    F["case"] = {"B": len(m.todo), "C": C, "D": D, "E": E, "F": Fo, "G": G, "H": H, "I": I,
                 "J": J}
    F["B4"] = dmy(m.delivery)
    F["B5"] = f"il {dm(I)}" if isinstance(I, date) else "non stimabile"
    if not isinstance(J, int):
        F["B6"] = "non stimabile"
    elif J == 0:
        F["B6"] = "nessuno"
    else:
        F["B6"] = f"{J} {'giorno lavorativo' if J == 1 else 'giorni lavorativi'}"
    statuses = [wait_status(w, when) for w in m.waits]
    late = sum(1 for s in statuses if s.startswith("SCADUTA") or s == "Scade oggi")
    F["wait_status"] = statuses
    n = len(m.waits)
    F["B7"] = ("non dipende da richieste ad altri." if not n else
               ("arriva in tempo l'unica cosa richiesta" if n == 1 else
                f"arrivano in tempo le {n} cose richieste") + " ad altri (punto 2). Oggi "
               + ("nessuna è scaduta." if late == 0 else "1 è scaduta o scade oggi."
                  if late == 1 else f"{late} sono scadute o scadono oggi."))
    r0 = [excel_round(x, 0) for x in (w0["arch"], w0["svil"], w0["dep"], w0["out"],
                                      w0["outside"])]
    pct0 = excel_round(w0["pct"][4] * 100, 0)
    F["B8"] = (f"Dall'inizio del progetto {hours(sum(r0, Fraction(0)))} ore lavorate: "
               f"{hours(r0[0])} architettura, {hours(r0[1])} sviluppo, {hours(r0[2])} deploy, "
               f"{hours(r0[3])} fuori perimetro, {hours(r0[4])} fuori dal prodotto "
               f"({hours(pct0)}%: riunioni, reportistica, supporto, formazione).")

    F["themes"] = {}
    for t in THEMES:
        lst = [it for it in m.todo if it.theme == t]
        est = sum((it.estimate() for it in lst), Fraction(0))
        F["themes"][t] = {"done": sum(1 for it in m.done if it.theme == t),
                          "prev_closed": m.prev_closed[t], "this_closed": m.this_closed[t],
                          "todo": len(lst), "delta": len(lst) - m.prev_open[t],
                          "est": f"{hours(est)} ore"}
    F["est_total"] = f"{hours(C)} ore"
    F["now_share"] = list(w7["pct"])

    # The Gantt: what is done where it happened, what is left in a row at the estimate's pace,
    # each item for the hours of its estimate, so the last one ends on the date of point 1.
    pref = m.gantt
    default_owner = pref.get("owner")
    sched: dict = {}
    cum = Fraction(0)
    for it in m.todo:
        if G > 0:
            begin = workday(when - timedelta(days=1), math.floor(excel_round(cum / G, 9)) + 1)
            end = workday(when - timedelta(days=1),
                          max(1, math.ceil(excel_round((cum + it.estimate()) / G, 9))))
        else:
            begin = end = None
        # An item already started is placed like any other, by its place in the queue and its
        # hours: a bar from the first day worked would cover the days of every item before it.
        # That day is said in its status instead.
        since = it.first_day if it.first_day and it.first_day < when else None
        sched[it.id] = {"kind": "todo", "item": it, "start": begin, "end": end, "since": since,
                        "owner": it.owner or default_owner, "level": 0}
        cum += it.estimate()

    def done_row(it: Item) -> dict:
        return {"kind": "done", "item": it, "start": it.first_day or it.closed_on,
                "end": it.closed_on, "owner": it.owner or default_owner, "level": 0}

    def holder(kind: str, name: str, members: list, **more) -> dict:
        """A row that holds others, a phase or a group: it spans what it holds."""
        for g in members:
            g["level"] += 1
        items = [g for g in members if g["kind"] in ("todo", "done")]
        starts = [g["start"] for g in items if g["start"]]
        ends = [g["end"] for g in items]
        return {"kind": kind, "name": name, "members": members, "items": items, "level": 0,
                "start": min(starts) if starts else None,
                "end": None if not ends or None in ends else max(ends), **more}

    # The days shown one by one: four weeks before the digest's and four after, from the
    # week the project started if that is later; with `from: week`, from the digest's own.
    # Before them one column a week, from the week the project started, or none with `from:
    # window` or `week`; after them one a week, to the last date of the sheet.
    gantt_from = pref.get("from", "start")
    monday = when - timedelta(days=when.weekday())
    day_from = (monday if gantt_from == "week" else
                max(monday - timedelta(weeks=WINDOW_WEEKS),
                    start - timedelta(days=start.weekday())))
    day_to = monday + timedelta(weeks=WINDOW_WEEKS, days=4)

    # With `done: false` only the work still open is drawn: no item closed, and no increment
    # or stage left with nothing to do. With `done: recent`, the same, and above it the items
    # closed since the first day shown one by one, in a group of their own. What an increment
    # is and what a milestone says are still read on every row, the closed ones included.
    show_done = pref.get("done", True)
    gantt = []
    if show_done == "recent":
        lately = [done_row(it) for it in m.done if it.closed_on >= day_from]
        if lately:
            gantt.append(holder("group", f"Chiuso dal {dm(day_from)}", lately))
            gantt += lately
        show_done = False
    st = m.staging
    stones = []                                    # the milestones of the phases
    if st is None:
        gantt += ([done_row(it) for it in m.done] if show_done else []) \
            + [sched[it.id] for it in m.todo]
    else:
        done_ids = {it.id: it for it in m.done}
        outline = {str(k): (as_date(v["from"]), as_date(v["to"]))
                   for k, v in (pref.get("outline") or {}).items()}
        if st.pinned:
            pinned = [sched[i] for i in st.pinned]
            gantt.append(holder("group", "Prima di tutto", pinned))
            gantt += pinned
        for sid, name, milestone, incs in st.stages:
            # «F2 · Gli avvisi ai clienti» is the phase F2 and its name; a name without a
            # code has the stage's identifier in its place.
            code, title = name.split(" · ", 1) if " · " in name else (sid, name)
            block = []
            in_stage: list = []                    # (status, every row) of each increment
            if sid in outline:
                # Not broken down yet: drawn on the days the plan gives it, with nothing under
                # it and no hours, outside the estimate.
                a, b = outline[sid]
                stage = holder("stage", title, [], id=sid, code=code, incs=[], outline=True)
                stage.update(start=a, end=b, status="da dettagliare")
                in_stage.append(("da scomporre", []))
            for inc in ([] if sid in outline else incs):
                comps = [c for c in st.components.get(inc, []) if c not in st.pinned]
                rows = ([done_row(done_ids[c]) for c in sorted(
                            (c for c in comps if c in done_ids),
                            key=lambda c: (done_ids[c].closed_on, sort_id(c)))]
                        + [sched[it.id] for it in m.todo if it.id in comps])
                if not st.components.get(inc):
                    # Delivered is done, carried by something or not: the to-do does not count
                    # it either.
                    status = "fatto" if st.states.get(inc) == "delivered" else "da scomporre"
                elif not rows:
                    status = "fuori perimetro"
                elif all(r["kind"] == "done" for r in rows):
                    status = "fatto"
                elif any(r["kind"] == "done" or r["item"].hours for r in rows):
                    status = "in corso"
                else:
                    status = "da fare"
                if st.states.get(inc) == "conditional":
                    status += ", condizionale"
                in_stage.append((status, rows))
                if not show_done:
                    # One still to break down is open work, even with nothing under it.
                    rows = [r for r in rows if r["kind"] != "done"]
                    if not rows and not status.startswith("da scomporre"):
                        continue
                hours_ = sum((r["item"].hours if r["kind"] == "done" else r["item"].estimate()
                              for r in rows), Fraction(0))
                starts = [r["start"] for r in rows if r["start"]]
                ends = [r["end"] for r in rows]
                # Who follows an increment: whom the person named for it, or else whoever
                # follows everything under it, when that is one.
                owners = {r["owner"] for r in rows}
                head = {"kind": "inc", "id": inc, "title": st.titles.get(inc, inc),
                        "owner": st.leads.get(inc) or (owners.pop() if len(owners) == 1
                                                       else None),
                        "status": status, "hours": hours_, "rows": rows, "level": 0,
                        "start": min(starts) if starts else None,
                        "end": (None if not ends or any(e is None for e in ends)
                                else max(ends))}
                for r in rows:
                    r["level"] = 1
                block.append(head)
                block += rows
            if sid not in outline:
                stage = holder("stage", title, block, id=sid, code=code,
                               incs=[g for g in block if g["kind"] == "inc"])
            if milestone:
                # The milestone of a phase heads the sheet with the others; what it says is
                # read on the rows of its phase.
                d = m.stage_dates.get(sid)
                ends = [r["end"] for _, every in in_stage for r in every]
                if any(e is None for e in ends):
                    verdict = "non stimabile"
                elif not ends and in_stage and all(s.startswith("fatto") for s, _ in in_stage):
                    # Every increment delivered with nothing under it: done, and no last day to
                    # set against the date.
                    verdict = "completa"
                elif any(s.startswith("da scomporre") for s, _ in in_stage) or not ends:
                    verdict = "incompleta"
                elif max(ends) > d:
                    verdict = "a rischio"
                else:
                    verdict = "in tempo"
                stones.append({"kind": "stage_milestone", "stage": sid, "phase": stage,
                               "name": milestone, "date": d, "status": verdict,
                               "owner": m.stage_leads.get(sid),
                               "end": max(ends) if ends and None not in ends else None})
            if stage["incs"] or stage.get("outline") or show_done:
                gantt += [stage] + block
        loose = (([done_row(it) for it in m.done if it.id not in st.owner] if show_done else [])
                 + [sched[it.id] for it in m.todo
                    if it.id not in st.owner and it.id not in st.pinned])
        if loose:
            gantt.append(holder("group", "Fuori dalle fasi", loose))
            gantt += loose
    # The milestones of the release head the sheet, as in the plan the readers agreed on: the
    # agreed delivery, the expected one, which is point 1 of the summary, then those declared
    # and those of the phases, by date. The milestone of a phase that falls on the agreed
    # delivery is that delivery, and has no row of its own.
    J = F["case"]["J"]
    top = [{"kind": "agreed", "name": "Consegna concordata", "date": m.delivery,
            "status": "Concordata", "owner": m.release_owner},
           {"kind": "expected", "name": "Consegna prevista", "date": F["case"]["I"],
            "status": ("Non stimabile" if not isinstance(J, int) else
                       f"Ritardo {J} gg lav." if J > 0 else "In tempo"),
            "owner": default_owner}]
    top += sorted([{"kind": "milestone", "name": name, "date": d, "status": "Pianificata",
                    "owner": owner} for name, d, owner in m.milestones]
                  + [g for g in stones if g["date"] != m.delivery],
                  key=lambda g: (g["date"], g["name"]))
    # The requests to others the person wants in view: of whom `gantt.requests` names, still
    # open, from the day they were asked to the day they are needed by.
    asked_of = [str(x) for x in pref.get("requests") or []]
    requests = []
    for w in m.waits:
        if str(w["owner"]) in asked_of:
            said = wait_status(w, when)
            requests.append({"wait": w, "asked": as_date(w["asked"]),
                             "needed_by": as_date(w["needed_by"]),
                             "status": ("Scaduta" + said[len("SCADUTA"):]
                                        if said.startswith("SCADUTA") else said)})

    ends = [g["end"] for g in gantt if g["kind"] in ("todo", "done") or g.get("outline")]
    ends += [g["date"] for g in top if isinstance(g.get("date"), date)]
    ends += [x["needed_by"] for x in requests]
    last = max([e for e in ends if e] + [when])
    cols = []
    week = start - timedelta(days=start.weekday())
    while gantt_from == "start" and week < day_from:
        cols.append((week, True))
        week += timedelta(days=7)
    d = day_from
    while d <= day_to:
        cols.append((d, False))
        d = workday(d, 1)
    week = day_to + timedelta(days=3)
    while week <= last:
        cols.append((week, True))
        week += timedelta(days=7)
    F["gantt"] = gantt
    F["gantt_top"] = top
    F["gantt_stones"] = stones
    F["gantt_requests"] = requests
    F["gantt_days"] = cols
    F["gantt_from"] = gantt_from
    F["gantt_done"] = pref.get("done", True)
    F["window_weeks"] = WINDOW_WEEKS
    # The next week, the first table of Attività: every item to do whose days on the Gantt
    # touch the five working days after the digest's, in the order of the Gantt. An item the
    # person planned keeps what the plan says of it; the others say when and for how long.
    lo, hi = workday(when, 1), workday(when, 5)
    planned: dict = {}
    for p in m.plan_rows:
        planned.setdefault(p["item"].id, []).append(p["status"])
    F["next_week"] = []
    for g in gantt:
        if g["kind"] != "todo" or g["start"] is None or g["end"] is None \
                or g["start"] > hi or g["end"] < lo:
            continue
        it = g["item"]
        if it.id in planned:
            first, *more = planned[it.id]
            status = "; ".join([first] + [x.removeprefix("In programma ") for x in more])
        else:
            span = (f"il {dm(g['start'])}" if g["start"] == g["end"]
                     else f"dal {dm(g['start'])} al {dm(g['end'])}")
            status = f"{span}, {ore(it.estimate())}"
        F["next_week"].append({"item": it, "status": status})

    # What the expected delivery does not count, said where the readers stop: the summary.
    F["undecomposed"] = [g["id"] for g in gantt if g["kind"] == "inc"
                         and g["status"].startswith("da scomporre")]
    if m.staging and F["undecomposed"]:
        n = len(F["undecomposed"])
        what = "incremento" if n == 1 else "incrementi"
        F["B7"] += f" Non conta {n} {what} ancora da scomporre (vedi Gantt)."
    return F


def summary(m: Model, F: dict) -> str:
    """What the skill shows in the conversation: the first block of the summary sheet, and
    what the person who sends it reads before sending, which the sheet no longer prints."""
    lines = [f"{m.name.upper()} · stato del rilascio al {dmy(m.when)}",
             f"Consegna concordata: {F['B4']}",
             f"Consegna prevista oggi: {F['B5']}",
             f"Ritardo: {F['B6']}",
             f"La previsione vale solo se {F['B7']}",
             f"Dove va il tempo: {F['B8']}"]
    for g in F["gantt_stones"]:
        if g["kind"] == "stage_milestone":
            tail = (f", la tappa finisce il {dm(g['end'])}"
                    if g["end"] and g["status"] in ("a rischio", "in tempo") else "")
            lines.append(f"Milestone «{g['name']}» (tappa {g['stage']}, {dm(g['date'])}): "
                         f"{g['status']}{tail}")
    if F.get("undecomposed"):
        lines.append("Da scomporre, fuori dalla stima: " + ", ".join(F["undecomposed"]))
    if m.changes:
        lines.append("Cambiato dall'aggiornamento precedente:")
        lines += [f"- {c}" for c in m.changes]
    return "\n".join(lines) + "\n"


def load_workbook_module():
    name = "_framework_digest_workbook"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, WORKBOOK)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ─────────────────────────────────────────────────────────────────────────────
# Writing, committing, pushing

def git(*args, cwd: Path, check: bool = False) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r


def is_local(url: str) -> bool:
    return (url.startswith(("/", "./", "../", "file://"))
            or (not re.match(r"^[\w.+-]+://", url) and ":" not in url))


def private(url: str) -> tuple[bool, str]:
    """Whether a remote is private, as GitHub reports it. A local path publishes nothing."""
    if is_local(url):
        return True, "a local path: nothing leaves the machine"
    try:
        r = subprocess.run(["gh", "repo", "view", url, "--json", "isPrivate", "-q", ".isPrivate"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"cannot ask GitHub whether {url} is private ({e}); `gh` is needed"
    if r.returncode:
        return False, f"cannot ask GitHub whether {url} is private: {r.stderr.strip()}"
    if r.stdout.strip() != "true":
        return False, f"{url} is not private: the hours somebody works do not go there"
    return True, "private"


def refresh_store(store: Path) -> dict:
    """Brings the store up to date from the remote branch it follows, fast-forward only, before
    it is read: whatever other clones pushed, another product's state file and this product's
    own state file and snapshots alike. It makes no merge commit and never rebases or stashes;
    git's own prompt for credentials is off -- one of ssh, for a passphrase or an unknown host,
    is not git's --, and a step that has not ended within a minute is stopped. A remote that
    holds nothing yet, the empty repository the store starts from, has nothing to bring. What
    does not fast-forward -- no network, a store and a remote that have each moved on, a local
    change the update would overwrite, a branch that follows none of the remote's -- is said,
    and the run goes on with the store as it is."""
    if not (store / ".git").exists():
        return {"updated": False, "why": "the store is not a repository"}
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    for args in (("fetch", "-q"), ("merge", "--ff-only", "-q", "@{u}")):
        if args[0] == "merge" and git("rev-parse", "--verify", "-q", "@{u}^{commit}",
                                      cwd=store).returncode:
            if not git("for-each-ref", "--count=1", "refs/remotes", cwd=store).stdout.strip():
                return {"updated": True}             # the remote holds nothing yet
            return {"updated": False, "why": "the store's branch follows no branch of its remote"}
        try:
            r = subprocess.run(["git", *args], cwd=store, capture_output=True, text=True,
                               env=env, timeout=60)
        except subprocess.TimeoutExpired:
            return {"updated": False, "why": f"git {args[0]}: no answer within a minute"}
        if r.returncode:
            said = (r.stderr.strip() or r.stdout.strip() or f"exit {r.returncode}")
            return {"updated": False, "why": f"git {args[0]}: {said.splitlines()[0]}"}
    return {"updated": True}


def store_status(root: Path) -> dict:
    store = root / STORE
    out = {"path": str(STORE), "exists": store.is_dir(), "git": False, "origin": None,
           "ignored": None}
    if store.is_dir() and (store / ".git").exists():
        out["git"] = True
        r = git("remote", "get-url", "origin", cwd=store)
        out["origin"] = r.stdout.strip() or None
    top = git("rev-parse", "--show-toplevel", cwd=root)
    if top.returncode == 0:
        out["ignored"] = git("check-ignore", "-q", f"{STORE.as_posix()}/frozen.probe",
                             cwd=root).returncode == 0
    return out


def freeze(ctx: Context, m: Model | None, path: Path, number: int) -> None:
    items = ctx.items
    rel = str(ctx.state["release"]["name"])
    frozen = {
        "format": FORMAT,
        "digest": f"DIG-{number:03d}",
        "product": ctx.product,
        "date": ctx.when.isoformat(),
        "at": (ctx.now or datetime.now().astimezone()).isoformat(timespec="seconds"),
        "baseline": ctx.baseline,
        "previous": ({"dir": ctx.prev.name, "sha256": ctx.prev.digest()} if ctx.prev else None),
        "release": {"name": rel,
                    "delivery": as_date(ctx.state["release"]["delivery"]).isoformat(),
                    "start": as_date(ctx.state["release"]["start"]).isoformat()},
        "period": (None if ctx.baseline else
                   {"from": ctx.prev.date.isoformat(),
                    "to": (ctx.when - timedelta(days=1)).isoformat()}),
        "voci": {i: {"kind": it.kind, "state": it.state, "scope": it.scope, "theme": it.theme,
                     "size": it.size, "excluded": it.excluded, "split": split_parent(it),
                     "closer": it.closer, "children": it.children, "hours": plain(it.hours),
                     "group": it.group,
                     "closed_on": it.closed_on.isoformat() if it.closed_on else None}
                 for i, it in sorted(items.items(), key=lambda x: sort_id(x[0]))},
        "days": {d.isoformat(): canonical_day(e)
                 for d, e in sorted(ctx.days.items()) if d < ctx.when},
    }
    table = m.table if m else [
        day_row(d, ctx.days.get(d) or {}, items, ctx.alias)
        for d in (as_date(ctx.state["release"]["start"]) + timedelta(days=k)
                  for k in range((ctx.when - as_date(ctx.state["release"]["start"])).days))]
    frozen["table"] = [[r[0].isoformat()] + [plain(x) for x in r[1:]] for r in table]
    if ctx.roadmap_frozen is not None:
        frozen["roadmap"] = dict(ctx.roadmap_frozen)
    if m is not None:
        frozen["order"] = [it.id for it in m.todo]
    mentioned = m.mentions if m is not None else shown_mentions(ctx)
    if mentioned:
        # What the workbook lists of other products, recorded with the rest it was computed
        # from.
        frozen["mentioned"] = mentioned
    frozen["sources_disagree"] = ctx.notes
    if ctx.corrected:
        frozen["corrected"] = [d.isoformat() for d in ctx.corrected]
    (path / "frozen.yaml").write_text(
        "# Written by skills/digest/scripts/digest.py. Never edited: the next digest checks "
        "its hash.\n" + yaml.safe_dump(frozen, allow_unicode=True, sort_keys=False),
        encoding="utf-8")


def commit_and_push(root: Path, message: str) -> tuple[bool, str]:
    store = root / STORE
    git("add", "-A", cwd=store, check=True)
    r = git("commit", "-q", "-m", message, cwd=store)
    if r.returncode and "nothing to commit" not in (r.stdout + r.stderr):
        return False, f"commit failed: {r.stderr.strip() or r.stdout.strip()}"
    url = git("remote", "get-url", "origin", cwd=store).stdout.strip()
    ok, why = private(url)
    if not ok:
        return False, f"committed in {STORE}, not pushed: {why}"
    r = git("push", "-q", "-u", "origin", "HEAD", cwd=store)
    if r.returncode:
        return False, f"committed in {STORE}, not pushed: {r.stderr.strip()}"
    return True, f"committed and pushed to {url}"


def init_store(root: Path, url: str) -> int:
    root = root.resolve()
    store = root / STORE
    if (store / ".git").exists():
        origin = git("remote", "get-url", "origin", cwd=store).stdout.strip()
        print(f"{STORE} is already a repository, origin {origin or 'none'}")
        return 0
    if store.exists() and any(store.iterdir()):
        print(f"{STORE} exists and is not a repository: move its contents into a clone of "
              f"{url}, or remove it", file=sys.stderr)
        return 1
    if is_local(url) and not url.startswith(("/", "file://")):
        url = str((root / url).resolve())          # relative to the project, not to the shell
    ok, why = private(url)
    if not ok:
        print(why, file=sys.stderr)
        return 1
    store.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["git", "clone", "-q", url, str(store)], capture_output=True, text=True)
    if r.returncode:
        print(f"git clone {url}: {r.stderr.strip()}", file=sys.stderr)
        return 2
    print(f"cloned {url} into {STORE} ({why})")
    if git("rev-parse", "--show-toplevel", cwd=root).returncode == 0:
        probe = f"{STORE.as_posix()}/frozen.probe"
        if git("check-ignore", "-q", probe, cwd=root).returncode != 0:
            gi = root / ".gitignore"
            before = gi.read_text(encoding="utf-8") if gi.exists() else ""
            gi.write_text(before + ("" if not before or before.endswith("\n") else "\n")
                          + f"{STORE.as_posix()}/\n", encoding="utf-8")
            print(f"added {STORE.as_posix()}/ to .gitignore: the hours stay out of the "
                  "documentation repository")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# The inventory: what the skill asks about

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
FILE = re.compile(r"^diff --git a/(.+?) b/(.+)$")


def ids_regex() -> re.Pattern:
    registry = read_yaml_file(FRAMEWORK / "schemas" / "artifact-types.yaml")
    return re.compile(r"\b((?:%s)-\d{3,})\b" % "|".join(registry["id_prefixes"]))


def repositories(ctx: Context) -> list[dict]:
    v = load_validator()
    out, seen = [], set()

    def add(name, where: Path, pathspec: str | None):
        if not where.is_dir():
            out.append({"name": name, "read": False, "why": f"{where} is not checked out here"})
            return
        top = git("rev-parse", "--show-toplevel", cwd=where)
        if top.returncode:
            out.append({"name": name, "read": False, "why": f"{where} is not a git repository"})
            return
        t = top.stdout.strip()
        if t in seen:
            return
        seen.add(t)
        out.append({"name": name, "read": True, "path": t, "pathspec": pathspec})

    root = ctx.root
    top = git("rev-parse", "--show-toplevel", cwd=root)
    if top.returncode == 0:
        rel = str(root.resolve().relative_to(Path(top.stdout.strip()).resolve())) or "."
        add("documents", root, rel)
    else:
        out.append({"name": "documents", "read": False, "why": "not a git repository"})
    man = ctx.reg.manifest
    for key, c in (v.as_map(man.meta.get("code")) if man else {}).items():
        if not isinstance(c, dict):
            continue
        if not c.get("path"):
            out.append({"name": f"product.{key}", "read": False,
                        "why": "no `path` in product.yaml: nobody clones it here"})
            continue
        add(f"product.{key}", (root / str(c["path"])).resolve(), None)
    for a in ctx.reg.arts:
        if a.type != "platform-architecture":
            continue
        for key, c in v.as_map(a.meta.get("code")).items():
            if isinstance(c, dict) and ctx.product in v.as_list(c.get("used_by")):
                if not c.get("path"):
                    out.append({"name": f"platform.{key}", "read": False,
                                "why": "no `path` in PLATFORM.md"})
                    continue
                add(f"platform.{key}", (root / str(c["path"])).resolve(), None)
    return out


def generated_lines(repo: Path, rev: str, path: str) -> set[int]:
    """The line numbers of `path` at `rev` that a generator wrote, between its markers."""
    r = git("show", f"{rev}:{path}", cwd=repo)
    if r.returncode:
        return set()
    out, inside = set(), False
    for n, line in enumerate(r.stdout.splitlines(), 1):
        if line.startswith("<!-- generated:"):
            inside = True
        if inside:
            out.add(n)
        if line.startswith("<!-- /generated"):
            inside = False
    return out


def front_matter_lines(repo: Path, rev: str, path: str) -> set[int]:
    """The line numbers of the front matter of `path` at `rev`, fences included."""
    r = git("show", f"{rev}:{path}", cwd=repo)
    lines = r.stdout.splitlines() if r.returncode == 0 else []
    if not lines or lines[0].strip() != "---":
        return set()
    end = next((n for n, line in enumerate(lines[1:], 2) if line.strip() == "---"), 0)
    return set(range(1, end + 1))


def changed_text(repo: Path, sha: str, diff: str, skip: set[str]) -> str:
    """The lines a commit added or removed in the documents, without what a generator wrote.

    A regenerated index names every open entry and every active change, so a commit that only
    ran `--emit-index` would otherwise propose the whole register as worked on.
    """
    out, path, old_n, new_n = [], None, 0, 0
    gen_old: set[int] = set()
    gen_new: set[int] = set()
    for line in diff.splitlines():
        m = FILE.match(line)
        if m:
            path = m.group(2)
            if Path(path).name in skip:
                path = None
                continue
            gen_old = generated_lines(repo, f"{sha}^", path)
            gen_new = generated_lines(repo, sha, path)
            if Path(path).name == "RMP.md":
                # The stages and increments of a roadmap name every item they place, and a
                # commit that reorders them is planning, not work on each one.
                gen_old |= front_matter_lines(repo, f"{sha}^", path)
                gen_new |= front_matter_lines(repo, sha, path)
            continue
        if path is None:
            continue
        h = HUNK.match(line)
        if h:
            old_n, new_n = int(h.group(1)), int(h.group(3))
            continue
        if line.startswith(("+++", "---")):
            continue
        if line.startswith("+"):
            if new_n not in gen_new:
                out.append(line[1:])
            new_n += 1
        elif line.startswith("-"):
            if old_n not in gen_old:
                out.append(line[1:])
            old_n += 1
    return "\n".join(out)


def _tags(ctx: Context, namespace: str) -> dict[str, dict]:
    """The tags of one namespace this clone holds, each with the fields of its message and its
    date as a Unix time (`at`)."""
    B = load_validator()._branches
    listed = git("for-each-ref", "--format=%(refname)%00%(taggerdate:unix)%00%(contents)%00%00",
                 namespace.rstrip("/"), cwd=ctx.root).stdout
    out: dict[str, dict] = {}
    for record in listed.split("\x00\x00"):
        name, _, rest = record.strip("\n").partition("\x00")
        if not name:
            continue
        when, _, body = rest.partition("\x00")
        out[name[len(namespace):]] = {**B.message_fields(body),
                                      "at": int(when) if when.strip().isdigit() else 0}
    return out


def held_threads(ctx: Context) -> list[tuple[str, list[str], int, bool]]:
    """The branches `ctx.who` holds, read from the claim tags this clone has -- never from git's
    configuration --, each with the references that hold it here (the local branch, where this
    machine has one, and the remote's), the moment the person took it, and whether it is a
    join's. A parking branch, which no claim names, is not read.

    The moment is the claim's own date, the earliest of the person's claims on that branch, as
    a Unix time: a thread taken again after it was abandoned goes on on its branch with the
    earlier holder's commits, and a claim points at the main line as it was when it was taken,
    which holds none of them, so its target cannot tell them apart and its date can.

    A join's branch is the person's who opened it, as `list` and the to-do say it
    (`branches.open_joins`): the reservation `id/ricongiungimento-<n>` names them, from that
    tag's date, or, with no reservation, the oldest of its locks. Not by a lock alone: from
    4.16.0 a `--widen` of another person writes a lock with that person's name, which would give
    them the join's commits. With one lock, written by whoever opened it, as before 4.16.0, the
    same as before."""
    B = load_validator()._branches
    claims = _tags(ctx, B.CLAIM_REF)
    taken: dict[str, int] = {}
    for name, f in claims.items():
        if B.lock_area(name) is None and f.get("who") == ctx.who and f.get("branch"):
            taken[f["branch"]] = min(taken.get(f["branch"], f["at"]), f["at"])
    remote = ctx.base.split("/", 1)[0] if ctx.base and "/" in ctx.base else None
    if any(B.lock_area(name) is not None for name in claims):
        reserved = _tags(ctx, B.RESERVED_REF)
        there = set()
        if remote:
            for ref in git("for-each-ref", "--format=%(refname)", f"refs/remotes/{remote}/",
                           cwd=ctx.root).stdout.split():
                there.add(ref[len(f"refs/remotes/{remote}/"):])
        for branch, j in B.open_joins(claims, reserved, there, ctx.prefix).items():
            if j.who != ctx.who:
                continue
            mark = reserved.get(f"{B.JOIN}{j.number}") if j.number is not None else None
            at = mark["at"] if mark else min(c["at"] for c in j.locks.values())
            taken[branch] = min(taken.get(branch, at), at)
    out = []
    for b in sorted(taken):
        refs = [r for r in (f"refs/heads/{b}", f"refs/remotes/{remote}/{b}" if remote else None)
                if r and git("rev-parse", "--verify", "-q", f"{r}^{{commit}}",
                             cwd=ctx.root).returncode == 0]
        if refs:
            # The join's branch is named as the to-do knows it, by what follows the prefix.
            join = b.startswith(ctx.prefix) and b[len(ctx.prefix):].startswith(B.JOIN)
            out.append((b, refs, taken[b], join))
    return out


def worked(ctx: Context, since: str) -> tuple[dict, list, list, dict, dict]:
    """Which items the commits since the last digest name, day by day: a proposal only.

    In the documents, the identifiers on the lines a commit changed; in the code, the ones its
    message cites. P-07 binds a change to the text of a pull request, not to a commit, so
    nothing here is certain, and the person writes the hours.

    Returns the work proposed for hours, the code's commits that cite no item, the
    repositories, the items that landed on the main line by the day they landed, and what was
    read of the threads.

    Where the registers are the main line's (`ctx.base`), the work proposed in the documents is
    the person's alone: on each thread they hold, what it has that the main line has not, from
    the moment they took it, on the day each commit was written; on each join's branch they
    opened -- from 4.16.0 pinned, possibly several (`read["joins"]`) --, its own commits, never
    those of the threads it merged. The main
    line's history is nobody's work: read on its first parents, each with what it brought --
    the join's merge, with the messages of the commits it lands --, it gives the day an item
    landed, which is the day it closed. Elsewhere every reference, as before, and the day an
    item closed is the day of the commit that names it.
    """
    rx = ids_regex()
    registry = read_yaml_file(FRAMEWORK / "schemas" / "artifact-types.yaml")
    skip = set(registry["scan"]["skip_files"])
    mine = set(ctx.voci) | set(ctx.alias)
    found: dict[str, dict[str, list]] = {}
    landed: dict[str, dict[str, list]] = {}
    loose, repos = [], repositories(ctx)
    threads = held_threads(ctx) if ctx.base and ctx.who else []
    # By number, as the to-do and `list` say them: the branches' order puts ricongiungimento-10
    # before ricongiungimento-2.
    joins = sorted((b for b, _, _, join in threads if join),
                   key=lambda b: (int(re.search(r"(\d+)$", b).group(1))
                                  if re.search(r"\d+$", b) else 0, b))
    read = ({"read": False, "why": "the registers are the working tree's: every reference is read"}
            if not ctx.base else
            {"read": False, "why": "no `--who`: the skill asks the name, never git's, and no "
                                   "work in the documents is proposed for hours"}
            if not ctx.who else
            {"read": True, "main_line": ctx.base, "who": ctx.who,
             "branches": [b for b, _, _, join in threads if not join],
             **({"join": joins[0]} if joins else {}),
             # From `AREA_LOCKS_SINCE` pinned on the main line, every join the person opened,
             # the first of them `join` as before.
             **({"joins": joins} if ctx.joins_by_area else {})})
    for repo in repos:
        if not repo.get("read"):
            continue
        docs = repo["pathspec"] is not None
        # (into, branch, refs, taken, landing): where the hits go, the branch named beside
        # them, what is read, the moment before which a commit is not the person's, and
        # whether the day is the one a commit landed on the main line.
        if docs and ctx.base:
            runs = [(landed, None, ["--first-parent", "--diff-merges=first-parent", ctx.base],
                     0, True)]
            runs += [(found, b, (["--first-parent", "--no-merges"] if join else [])
                      + [f"^{ctx.base}", *refs], t, False) for b, refs, t, join in threads]
        else:
            runs = [(found, None, ["--all"], 0, False)]
        where = Path(repo["path"])
        for into, branch, refs, taken, landing in runs:
            cmd = ["log", f"--since={since}",
                   "--format=%x1e%H%x1f%h%x1f%as%x1f%cs%x1f%at%x1f%P%x1f%s%x1f%b%x1f"]
            if docs:
                cmd += ["-p", "-U0", "--no-ext-diff", "--no-color"]
            cmd += refs + (["--", repo["pathspec"]] if docs else [])
            r = git(*cmd, cwd=where)
            if r.returncode and docs and ctx.base:
                # A git that does not know `--diff-merges`, or a reference gone since it was
                # listed: what could not be read is said, never left as an empty list. The
                # other runs, as before.
                said = (r.stderr.strip().splitlines() or [f"exit {r.returncode}"])[0]
                repo["read"] = False
                repo.setdefault("why", f"git log {' '.join(refs)}: {said}")
                continue
            for record in r.stdout.split("\x1e")[1:]:
                parts = record.split("\x1f")
                full, sha, authored, committed, at, parents, subject, body = parts[:8]
                if taken and at.strip().isdigit() and int(at) < taken:
                    continue                  # before the person took the thread: not theirs
                text = subject + "\n" + body
                if landing and len(parents.split()) > 1:
                    # A merge's own message names no item: the commits it lands do.
                    text += "\n" + git("log", "--format=%s%n%b", f"{full}^1..{full}",
                                       cwd=where).stdout
                if docs and len(parts) > 8:
                    text += "\n" + changed_text(where, sha, parts[8], skip)
                hits = {ctx.alias.get(i, i) for i in rx.findall(text) if i in mine}
                day = committed if landing else authored
                for i in hits:
                    into.setdefault(day, {}).setdefault(i, []).append(
                        f"{repo['name']} {branch + ' ' if branch else ''}{sha} {subject}")
                if not hits and not docs:
                    loose.append(f"{repo['name']} {day} {sha} {subject}")
    return found, loose, repos, landed, read


def inventory(ctx: Context) -> dict:
    if ctx.base and ctx.reg.broken:
        # Its entries would be listed as vanished, and `gone` proposed for each: nothing is
        # listed until the main line reads, which the validator on the checkout does not say.
        raise Refusal([f"front matter that does not parse, so its entries cannot be read: {b}"
                       for b in ctx.reg.broken])
    state = ctx.state or {}
    rows = state.get("items") or {}
    prev_v = (ctx.prev.frozen.get("voci") or {}) if ctx.prev else {}
    out = {"product": ctx.product, "date": ctx.when.isoformat(),
           "state_format": state.get("format"),
           "previous": ({"digest": ctx.prev.name, "date": ctx.prev.date.isoformat()}
                        if ctx.prev else None)}
    project = state.get("project")
    if ctx.project_start and not (isinstance(project, dict) and as_date(project.get("start"))):
        # Asked once: until it is written the plan sends no first day (4.21.0).
        out["project_start"] = ("to ask once: the first day of the project, `project.start`, no "
                                "later than `release.start`; until it is written the plan the "
                                "tracker receives has no `projectStart`")
    days = dated(state.get("days"))
    if ctx.prev:
        lo, d, need = ctx.prev.date, ctx.prev.date, []
        while d < ctx.when:
            if d not in days and working_day(d):
                need.append(d.isoformat())
            d += timedelta(days=1)
        out["period"] = {"from": lo.isoformat(),
                         "to": (ctx.when - timedelta(days=1)).isoformat(),
                         "working_days_without_hours": need}
    out["unclassified"] = [{"id": i, "kind": vo.kind, "status": vo.status, "title": vo.title,
                            "file": vo.file}
                           for i, vo in sorted(ctx.voci.items(), key=lambda x: sort_id(x[0]))
                           if i not in rows]
    out["changed"] = [{"id": i, "confirmed_as": rows[i].get("seen"), "now": vo.title}
                      for i, vo in ctx.voci.items()
                      if isinstance(rows.get(i), dict) and vo.title and vo.state == "open"
                      and (rows[i].get("seen") or "").strip() != vo.title.strip()]
    closed = sorted((i for i, vo in ctx.voci.items() if vo.state == "closed"
                     and (prev_v.get(i) or {}).get("state") not in (None, "closed")),
                    key=sort_id)
    out["new_since"] = sorted((i for i in ctx.voci if ctx.prev and i not in prev_v), key=sort_id)
    # A mention that was never an item here is not vanished: its row is `excluded` alone, or
    # `check` refuses it, `gone` included.
    never = {m["id"] for m in ctx.reg.mentions} - set(prev_v)
    out["vanished"] = sorted((i for i in rows if i not in ctx.voci and i not in ctx.alias
                              and (prev_v.get(i) or {}).get("state") not in
                              ("closed", "gone", "replaced")
                              and not (rows[i] or {}).get("gone")
                              and i not in never), key=sort_id)
    out["replaced"] = {i: vo.children for i, vo in ctx.voci.items() if vo.state == "replaced"
                       and (prev_v.get(i) or {}).get("state") != "replaced"}
    out["aliases"] = {a: od for a, od in sorted(ctx.alias.items())}
    if ctx.reg.mentions:
        # Changes of another folder that name this product: an item of their folder's digest,
        # a mention here, without hours; with the title the workbook prints, or why it does
        # not print it.
        shown = {m["id"]: m for m in shown_mentions(ctx)}
        out["mentioned"] = [shown.get(m["id"]) or {**m, "not_printed": unprinted(ctx, m)}
                            for m in ctx.reg.mentions]
    out["sources_disagree"] = ctx.notes
    proposed_close = {}
    if ctx.prev:
        since = ctx.prev.frozen.get("at") or ctx.prev.date.isoformat()
        found, loose, repos, landed, read = worked(ctx, str(since))
        out["worked_by_day"] = {
            d: {i: ev for i, ev in sorted(x.items(), key=lambda y: sort_id(y[0]))}
            for d, x in sorted(found.items())}
        if ctx.base:
            # The threads the hours are proposed from: said in the conversation, never a
            # closing, since an item is closed when it lands.
            out["threads"] = read
        out["commits_without_an_item"] = loose
        out["repositories"] = repos
        # The day an item closed: on the main line, the day it landed there; elsewhere the
        # day of the last commit that names it.
        for d, x in sorted((landed if ctx.base else found).items()):
            for i in x:
                proposed_close[i] = d
    out["closed_since"] = [{"id": i, "proposed_closed_on": proposed_close.get(i)}
                           for i in closed]
    waits = [w for w in (state.get("waits") or []) if isinstance(w, dict)
             and not w.get("resolved")]
    out["waits_open"] = [{"what": w.get("what"), "owner": w.get("owner"),
                          "status": wait_status(w, ctx.when)
                          if as_date(w.get("needed_by")) else None} for w in waits]
    out["milestones_declared"] = state.get("milestones") is not None
    if ctx.roadmap and state.get("format") == FORMAT:
        check(ctx)                       # builds the items and reads the stages against them
        st = ctx.staging
        if st is not None:
            have = {str(m.get("stage")) for m in state.get("milestones") or []
                    if isinstance(m, dict) and m.get("stage")}
            out["stages"] = [{"stage": sid, "name": name, "milestone": ms,
                              "milestone_date_declared": sid in have if ms else None,
                              "increments": incs} for sid, name, ms, incs in st.stages]
            out["increments_to_break_down"] = sorted(
                (i for i, c in st.components.items() if not c), key=sort_id)
            rel = str((state.get("release") or {}).get("name"))
            out["changes_in_no_increment"] = sorted(
                (i for i, it in ctx.items.items() if it.kind == "CHG" and it.state == "open"
                 and it.scope == rel and i not in st.owner), key=sort_id)
    out["store"] = store_status(ctx.root)
    if ctx.refreshed is not None:
        out["store"]["brought_up_to_date"] = ctx.refreshed
    return out


# ─────────────────────────────────────────────────────────────────────────────
# From the state file of 4.1.0

CATEGORY_HINTS = [("riunion", "riunioni"), ("formazion", "formazione"), ("junior", "formazione"),
                  ("sollecit", "solleciti"), ("access", "solleciti"),
                  ("report", "reportistica"), ("presentazion", "reportistica"),
                  ("support", "supporto"), ("demo", "supporto"), ("produzion", "supporto")]


def category_of(name: str) -> str | None:
    low = name.lower()
    return next((c for hint, c in CATEGORY_HINTS if hint in low), None)


def migrate(root: Path, product: str | None) -> int:
    """Rewrite a 4.1.0 state file as format 2: what is mechanical, converted; the rest, listed.

    Every conversion here is deterministic, and every one that is not is left for the person:
    a period of several days cannot be split into days by a script, a plan has no hours, a
    closing date and a reason for being outside the perimeter were never asked. The check
    refuses until they are declared, and lists them.
    """
    root = root.resolve()
    store = root / STORE
    if product is None:
        found = sorted(p.name[len("state-"):-len(".yaml")] for p in store.glob("state-*.yaml"))
        if len(found) != 1:
            print(f"say which product with --product: {', '.join(found) or 'none'}",
                  file=sys.stderr)
            return 2
        product = found[0]
    path = store / f"state-{product}.yaml"
    data, err = read_state(store, product)
    if err:
        print(err, file=sys.stderr)
        return 2
    if data.get("format") == FORMAT:
        print(f"{path.name} is already format {FORMAT}")
        return 0
    report = []
    new: dict = {"format": FORMAT, "product": data.get("product") or product}
    release = dict(data.get("release") or {})
    release.setdefault("start", None)
    new["release"] = release
    if release.get("start") is None:
        report.append("release.start: the first day of the project, to declare")
    items = {}
    for i, row in (data.get("items") or {}).items():
        row = dict(row or {})
        if row.get("theme") in OLD_THEMES:
            report.append(f"{i}: theme {row['theme']} is now {OLD_THEMES[row['theme']]}")
            row["theme"] = OLD_THEMES[row["theme"]]
        items[i] = row
    new["items"] = items
    ends = {}
    for s in snapshots(store):
        p = s.frozen.get("period") if s.product == product else None
        if p:
            ends[as_date(p["from"])] = as_date(p["to"])
    days, mapped = {}, {}
    for k, block in (data.get("periods") or {}).items():
        d = as_date(k)
        if d is None or not isinstance(block, dict):
            continue
        end = ends.get(d)
        outside = {}
        for name, h in (block.get("outside") or {}).items():
            c = category_of(str(name)) or str(name)
            mapped[str(name)] = c
            outside[c] = outside.get(c, 0) + h
        entry = {"hours": dict(block.get("hours") or {}), "outside": outside}
        if end == d:
            days[d] = entry
        else:
            report.append(f"the period from {d} to {end or 'the day before the next digest'} "
                          "covers several days: split its hours by day under `days`")
            days[d] = entry
    for name, c in sorted(mapped.items()):
        report.append(f"outside the register: {name!r} counted as {c!r}"
                      + ("" if c in CATEGORIES else ", which is not a category: choose one"))
    new["days"] = {d.isoformat(): e for d, e in sorted(days.items())}
    waits = []
    for w in data.get("waits") or []:
        w = dict(w or {})
        if w.pop("note", None):
            report.append(f"wait {w.get('what')!r}: its note has no place in the workbook")
        waits.append(w)
    new["waits"] = waits
    for i, r in (data.get("requests") or {}).items():
        report.append(f"requests: the decision on {i} asked of {r.get('to')} by {r.get('by')} "
                      "has no section in the workbook; if it is still pending, declare it as a "
                      "wait")
    if data.get("standard_hours") is not None:
        report.append("standard_hours: no longer used, the estimate subtracts the real averages")
    report.append("order.todo and order.out: the rows of the two lists, to declare")
    report.append("plan: the next two working days, with the hours and whether each closes")
    report.append("milestones: to declare, `[]` if there are none")
    report.append("days: every day from release.start to the day before the first digest, "
                  "rebuilt in bulk by theme and category, adding up theme by theme to the "
                  "hours_before of the items")
    report.append("then --check lists what each item still needs: size, closed_on, out_reason")
    path.write_text(
        "# Stato del digest: ciò che la persona ha dichiarato, scritto dalla skill `digest`.\n"
        + yaml.safe_dump(new, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"{path.name} rewritten in format {FORMAT}.")
    for line in report:
        print(f"- {line}")
    return 0


# ─────────────────────────────────────────────────────────────────────────────

def corrected(ctx: Context) -> None:
    """The days already sent and declared anew: allowed, and said, since what the readers
    received changes from one sending to the next."""
    if ctx.corrected:
        print(f"Giorni già inviati con {ctx.prev.name} e corretti, contati di nuovo: "
              + ", ".join(dm(d) for d in ctx.corrected))


# ─────────────────────────────────────────────────────────────────────────────
# The tracker (4.18.0): the waits written by a command, and what the board is sent
#
# A project that declares a tracker in `.framework/work.yaml` (`src/framework_data_ai/tracker.py`)
# has its board told the waits of the product -- the whole list, resolved included, after every
# run that writes the state file and with `--waits-send` -- and the plan, with `--plan-json` to
# read it and `--plan-send` to send it. Neither changes what the digest does or its exit status:
# the tracker's lines go to stderr. What the state file keeps out of anything sent stays out: an
# item `excluded` goes with its identifier alone, no title and no activity, and a wait that blocks
# or slows one is not sent at all, since its `what` would tell it. The hours worked day by day
# never leave.

TODO = FRAMEWORK / "skills" / "audit" / "scripts" / "todo.py"
WAIT_SENT_KEYS = ("what", "owner", "asked", "needed_by", "without", "missing", "blocks", "slows",
                  "resolved", "ref")
NEEDS_RANK = {"decide": 0, "implement": 1, "write": 2}


def plain_id(ref) -> str:
    """An identifier without the product that qualifies it: `atlas:RSK-012` and `atlas/INC-003`,
    as the to-do writes them, are `RSK-012` and `INC-003` on the board of `atlas`."""
    return str(ref).split(":", 1)[-1].split("/")[-1].strip()


def tracker_module(v):
    """The tracker client of this checkout, through the validator's own package."""
    return importlib.import_module(f"{v._CORE_NAME}.tracker")


def _iso(x):
    if isinstance(x, datetime):
        return x.date().isoformat()
    if isinstance(x, date):
        return x.isoformat()
    return x


def instant(ctx: Context) -> str:
    return (ctx.now or datetime.now(timezone.utc)).isoformat(timespec="seconds")


def kept_out(ctx: Context) -> set[str]:
    """What the state file excludes, under each of its names: an entry decided by a `DEC` is
    the same item under both."""
    rows = (ctx.state or {}).get("items") or {}
    out = {str(i) for i, r in rows.items() if isinstance(r, dict) and r.get("excluded")}
    out |= {d for d, od in ctx.alias.items() if od in out}
    out |= {ctx.alias[d] for d in list(out) if d in ctx.alias}
    return out


def waits_sent(ctx: Context) -> tuple[list[dict], list[str]]:
    """The waits of the state file as the tracker receives them, and the `what` of those kept
    here because they block or slow an excluded item."""
    hidden = kept_out(ctx)
    sent, held = [], []
    for w in (ctx.state or {}).get("waits") or []:
        if not isinstance(w, dict):
            continue
        touched = {str(i) for k in ("blocks", "slows") for i in (w.get(k) or [])
                   if isinstance(w.get(k), list)}
        if touched & hidden:
            held.append(str(w.get("what") or "?"))
            continue
        row = {}
        for k in WAIT_SENT_KEYS:
            if k not in w or (k == "ref" and not ctx.wait_ref):
                continue
            val = w[k]
            if k in ("blocks", "slows"):
                val = [str(i) for i in val or []]
            elif k == "resolved":
                val = True if val is True else _iso(val) if as_date(val) else bool(val)
            else:
                val = _iso(val)
            row[k] = val
        sent.append(row)
    return sent, held


def _report(outcomes: list[dict]) -> None:
    """What the tracker answered, for the skill to show: the counts, what it says to resolve in
    the digest, its notes."""
    for o in outcomes:
        r = o.get("result") if o.get("ok") else None
        if not isinstance(r, dict):
            continue
        counts = [f"{k} {len(r[k]) if isinstance(r[k], list) else r[k]}"
                  for k in ("created", "updated", "completed") if r.get(k)]
        if counts:
            print(f"tracker: {o['tool']}: {', '.join(counts)}", file=sys.stderr)
        for x in r.get("toResolve") or []:
            print(f"tracker: concluded, to resolve in the digest: "
                  f"{json.dumps(x, ensure_ascii=False)}", file=sys.stderr)
        for x in r.get("notes") or []:
            print(f"tracker: note: {x if isinstance(x, str) else json.dumps(x)}",
                  file=sys.stderr)


def send_waits(ctx: Context) -> None:
    """The waits of the product to its board, never raising and never changing an exit status."""
    try:
        T = tracker_module(load_validator())
        t = T.connect(ctx.root)
        if t is None:
            return
        if ctx.state is None:
            # A machine without the product's state file has no waits to tell: an empty list
            # would say there are none.
            t.say(f"no state file of {ctx.product} on this machine: its waits not sent")
            return
        sent, held = waits_sent(ctx)
        for what in held:
            t.say(f"the wait «{what}» blocks or slows an item kept out of what is sent: "
                  "not sent")
        _report(t.send([("sync_framework_waits", {"generatedAt": instant(ctx), "waits": sent})],
                       ctx.product))
    except Exception as e:  # noqa: BLE001 -- the tracker never changes the digest's outcome
        print(f"tracker: not sent ({type(e).__name__}: {e})", file=sys.stderr)


# The state file is written by people and by the skill, with comments: a command that adds a wait
# or resolves one edits the text of the `waits` block alone and checks, by reading it back, that
# the file says what it meant; where the text cannot be edited so, it writes the block anew, then
# the whole file, and says so.
TOP_KEY = re.compile(r"^(?P<key>[A-Za-z_][\w-]*)\s*:(?P<rest>.*)$")


def _norm(x):
    if isinstance(x, dict):
        return {str(k): _norm(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_norm(v) for v in x]
    return _iso(x)


def _block(lines: list[str], key: str) -> tuple[int, int] | None:
    """The lines of top-level `key`, [start, end), the comments and blank lines after it left to
    what follows."""
    start = next((n for n, line in enumerate(lines)
                  if (m := TOP_KEY.match(line)) and m["key"] == key), None)
    if start is None:
        return None
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or lines[end][0] in " \t#-"):
        end += 1
    while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].startswith("#")):
        end -= 1
    return start, end


def _items(lines: list[str], start: int, end: int) -> tuple[list[int], int]:
    """Where each item of the list in [start + 1, end) begins, and its indent."""
    starts, indent = [], None
    for n in range(start + 1, end):
        s = lines[n]
        stripped = s.lstrip(" ")
        if stripped.startswith("- ") or stripped.rstrip() == "-":
            ind = len(s) - len(stripped)
            if indent is None:
                indent = ind
            if ind == indent:
                starts.append(n)
    return starts, (indent if indent is not None else 0)


def _dump_item(w: dict, indent: int) -> list[str]:
    def dated(k, x):
        if k in ("asked", "needed_by", "resolved") and isinstance(x, str) and as_date(x):
            return as_date(x)
        return x
    data = {k: dated(k, x) for k, x in w.items()}
    text = yaml.safe_dump([data], allow_unicode=True, sort_keys=False, default_flow_style=None,
                          width=4096)
    return [" " * indent + line for line in text.splitlines()]


def rewrite_waits(text: str, state: dict, waits: list[dict], change: tuple) -> tuple[str, str]:
    """`text` with its waits as `waits`, the rest of the file as it was; `change` is
    `("add", wait)` or `("resolve", index, day)`. Returns the text and how it was written."""
    want = _norm({**state, "waits": waits})

    def same(candidate: str) -> bool:
        # The Python reader alone (4.22.1), not `read_yaml`: how a wait is written turns on
        # this reading, and it stays the reading it was.
        try:
            return _norm(yaml.safe_load(candidate)) == want
        except yaml.YAMLError:
            return False

    lines = text.splitlines()
    tail = "\n" if text.endswith("\n") or not text else ""
    span = _block(lines, "waits")
    try:
        new = list(lines)
        if change[0] == "add":
            if span is None:
                new += ["waits:"] + _dump_item(change[1], 0)
            else:
                start, end = span
                rest = TOP_KEY.match(new[start])["rest"].strip()
                if rest.split("#")[0].strip() in ("", "[]"):
                    new[start] = "waits:"
                    starts, indent = _items(new, start, end)
                    new[end:end] = _dump_item(change[1], indent if starts else 0)
                else:
                    raise ValueError("a list written inline")
        else:
            _, index, day = change
            start, end = span
            starts, indent = _items(new, start, end)
            first = starts[index]
            last = starts[index + 1] if index + 1 < len(starts) else end
            while last > first + 1 and (not new[last - 1].strip()
                                        or new[last - 1].lstrip().startswith("#")):
                last -= 1
            key_indent = indent + 2
            found = next((n for n in range(first, last)
                          if re.match(rf"^(?:\s*-\s+|\s{{{key_indent}}})resolved\s*:", new[n])),
                         None)
            if found is not None:
                new[found] = re.sub(r"(resolved\s*:).*$", rf"\g<1> {day}", new[found])
            else:
                new.insert(last, " " * key_indent + f"resolved: {day}")
        candidate = "\n".join(new) + tail
        if same(candidate):
            return candidate, "the waits block edited"
    except (ValueError, IndexError, TypeError, KeyError):
        pass
    if span is not None:
        start, end = span
        block = yaml.safe_dump({"waits": [{k: (as_date(x) if k in ("asked", "needed_by")
                                                and isinstance(x, str) and as_date(x) else x)
                                           for k, x in w.items()} for w in waits]},
                               allow_unicode=True, sort_keys=False, default_flow_style=None,
                               width=4096).splitlines()
        candidate = "\n".join(lines[:start] + block + lines[end:]) + tail
        if same(candidate):
            return candidate, "the waits block written anew, its comments lost"
    whole = yaml.safe_dump({**state, "waits": waits}, allow_unicode=True, sort_keys=False,
                           default_flow_style=None, width=4096)
    return whole, "the whole state file written anew, its comments lost"


def commit_state_and_push(root: Path, product: str, message: str) -> tuple[bool, str]:
    """The state file of `product` alone committed in the store and pushed, as the run that
    writes a workbook does with the whole store."""
    store = root / STORE
    rel = f"state-{product}.yaml"
    git("add", "--", rel, cwd=store, check=True)
    r = git("commit", "-q", "-m", message, "--", rel, cwd=store)
    if r.returncode and "nothing to commit" not in (r.stdout + r.stderr):
        return False, f"commit failed: {r.stderr.strip() or r.stdout.strip()}"
    url = git("remote", "get-url", "origin", cwd=store).stdout.strip()
    ok, why = private(url)
    if not ok:
        return False, f"committed in {STORE}, not pushed: {why}"
    r = git("push", "-q", "-u", "origin", "HEAD", cwd=store)
    if r.returncode:
        return False, f"committed in {STORE}, not pushed: {r.stderr.strip()}"
    return True, f"committed and pushed to {url}"


def _wait_target(ctx: Context) -> tuple[Path, str, dict]:
    st = store_status(ctx.root)
    if not st["git"] or not st["origin"]:
        raise Refusal([f"{STORE} is not a clone of a private repository: the wait cannot be "
                       "written. The digest's store starts with --init-store"])
    if ctx.state is None:
        raise Refusal([f"{STORE}/state-{ctx.product}.yaml does not exist: the product's first "
                       "digest (--baseline) writes it, and the wait goes in after"])
    path = ctx.root / STORE / f"state-{ctx.product}.yaml"
    return path, path.read_text(encoding="utf-8"), ctx.state


def wait_add(ctx: Context, given: str) -> int:
    """Write one wait in the state file, commit and push it, and tell the tracker."""
    try:
        w = json.loads(given)
    except ValueError as e:
        raise Refusal([f"--wait-add takes one wait as JSON: {e}"])
    if not isinstance(w, dict):
        raise Refusal(["--wait-add takes one wait, a JSON object"])
    if "resolved" in w:
        raise Refusal(["a wait is added open: `resolved` is written by --wait-resolve"])
    path, text, state = _wait_target(ctx)
    waits = state.get("waits") or []
    if not isinstance(waits, list):
        raise Refusal(["`waits` in the state file is not a list: fix it by hand first"])
    rows = state.get("items") or {}
    items = set(ctx.voci) | set(map(str, rows if isinstance(rows, dict) else {}))
    problems = wait_problems(w, len(waits) + 1, items, ctx.wait_ref)
    if problems:
        raise Refusal(problems)

    def key(x: dict):
        return ("ref", x.get("ref")) if x.get("ref") else ("what", x.get("what"),
                                                          _iso(x.get("asked")))
    twins = [x for x in waits if isinstance(x, dict) and not x.get("resolved")
             and key(x) == key(w)]
    if twins and _norm(twins[0]) != _norm(w):
        raise Refusal([f"an open wait {key(w)[0]} {key(w)[-1]!r} is already in the state file, "
                       "with other values: change it there, or resolve it first"])
    if twins:
        print(f"the wait is already in {path.relative_to(ctx.root)}: nothing to write")
    else:
        new, how = rewrite_waits(text, state, waits + [w], ("add", w))
        path.write_text(new, encoding="utf-8")
        state["waits"] = read_yaml(new).get("waits")
        print(f"wait written in {path.relative_to(ctx.root)} ({how})")
    pushed, how = commit_state_and_push(ctx.root, ctx.product,
                                        f"wait: {w.get('ref') or w.get('what')}")
    print(how)
    ctx.state = read_yaml(path.read_text(encoding="utf-8"))
    send_waits(ctx)
    return 0 if pushed else 3


def wait_resolve(ctx: Context, ref: str, day: date) -> int:
    """Resolve the open wait with `ref` on `day`, commit and push, and tell the tracker."""
    if not ctx.wait_ref:
        raise Refusal(["`ref` is read from 4.18.0 pinned: below, resolve the wait in the state "
                       "file with the digest skill"])
    path, text, state = _wait_target(ctx)
    waits = state.get("waits") or []
    found = [n for n, x in enumerate(waits) if isinstance(x, dict) and x.get("ref") == ref
             and not x.get("resolved")]
    if not found:
        done = any(isinstance(x, dict) and x.get("ref") == ref for x in waits)
        if done:
            print(f"the wait {ref!r} is already resolved: nothing to write")
            pushed, how = commit_state_and_push(ctx.root, ctx.product, f"wait resolved: {ref}")
            print(how)
            send_waits(ctx)
            return 0 if pushed else 3
        raise Refusal([f"no wait with `ref: {ref}` in the state file"])
    if len(found) > 1:
        raise Refusal([f"{len(found)} open waits have `ref: {ref}`: resolve the right one by hand"])
    n = found[0]
    after = [dict(x) for x in waits]
    after[n]["resolved"] = day
    new, how = rewrite_waits(text, state, after, ("resolve", n, day.isoformat()))
    path.write_text(new, encoding="utf-8")
    print(f"wait {ref!r} resolved on {day.isoformat()} in {path.relative_to(ctx.root)} ({how})")
    pushed, how = commit_state_and_push(ctx.root, ctx.product, f"wait resolved: {ref}")
    print(how)
    ctx.state = read_yaml(path.read_text(encoding="utf-8"))
    send_waits(ctx)
    return 0 if pushed else 3


def todo_of(root: Path) -> tuple[dict | None, str | None]:
    """The to-do as `todo.py --json` gives it, or why not."""
    try:
        r = subprocess.run([sys.executable, str(TODO), "--root", str(root), "--json"],
                           capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, f"todo.py did not run: {e}"
    if r.returncode:
        tail = (r.stderr.strip() or r.stdout.strip()).splitlines()[-1:] or ["failed"]
        return None, f"todo.py: {tail[0]}"
    try:
        return json.loads(r.stdout), None
    except ValueError as e:
        return None, f"todo.py gave no JSON: {e}"


def plan(ctx: Context, todo: dict | None) -> dict:
    """The plan of the product in the tracker's format (`references/tracker.md`): the threads to
    take and those open, the activities in order with their estimate, the milestones, what
    waits and why, the arcs between them, and the roadmap's increments by stage; from 4.21.0
    pinned, or no version that reads, the first day of the project."""
    v = load_validator()
    product = ctx.product
    prefix = f"{product}-"
    rows = (ctx.state or {}).get("items") or {}
    rows = rows if isinstance(rows, dict) else {}
    hidden = kept_out(ctx)
    voci = ctx.voci
    # A machine that cannot read the product's state -- no store, no state file, a thread's
    # worktree without `_meta/digest` -- cannot know what it excludes: every item goes by its id
    # alone, since a title once on a board is not taken back.
    blind = ctx.state is None

    def title_of(i: str, given: str = "") -> str | None:
        if blind or i in hidden:
            return None
        vo = voci.get(i)
        row = rows.get(i) if isinstance(rows.get(i), dict) else {}
        return (vo.title if vo and vo.title else None) or given or row.get("title") or None

    def node(i: str, given: str = "", kind: str | None = None) -> dict:
        t = title_of(i, given)
        return {"id": i, **({"title": t} if t else {}), **({"kind": kind} if kind else {})}

    def hours_of(i: str):
        size = (rows.get(i) or {}).get("size") if isinstance(rows.get(i), dict) else None
        return float(SIZES[size]) if size in SIZES else None

    def open_item(i: str) -> bool:
        vo = voci.get(i)
        return vo is None or vo.state == "open"

    threads, open_, people = [], [], set(ctx.people)
    if todo and todo.get("additive"):
        for t in todo.get("threads") or []:
            if not str(t.get("name", "")).startswith(prefix):
                continue
            nodes = [node(plain_id(i), (n.get("titles") or {}).get(i, ""), n.get("kind"))
                     for n in t.get("nodes") or [] for i in n.get("ids") or []]
            threads.append({"name": t["name"], "needs": t.get("needs"), "nodes": nodes,
                            "notes": list(t.get("notes") or [])[:10]})
        for branch, o in (todo.get("open") or {}).items():
            name = branch[len(ctx.prefix):] if branch.startswith(ctx.prefix) \
                else branch.split("/", 1)[-1]
            if o.get("parking") or not o.get("claims") or not name.startswith(prefix):
                continue
            who = list(o.get("who") or [])
            people |= set(who)
            open_.append({"thread": name, "branch": branch, "who": who,
                          "ready": bool(o.get("ready")), "effects": int(o.get("effects") or 0),
                          "nodes": [node(plain_id(str(c).split(":")[-1])) for c in o["claims"]]})

    # Where each item stands in the roadmap: stage, increment, requires first then changes.
    stages, increments = [], {}
    if ctx.roadmap:
        R = ctx.roadmap
        increments = R["increments"]
        for sid in R["order"]:
            st = R["stages"][sid]
            stages.append({"id": sid, "name": str(st.get("name") or sid),
                           "milestone": st.get("milestone"), "increments": R["per_stage"][sid]})

    def components(inc: str) -> list[str]:
        spec = increments.get(inc) or {}
        out = []
        for r in spec.get("requires") or []:
            i = ctx.alias.get(plain_id(r), plain_id(r))
            if i not in out:
                out.append(i)
        chgs = {i for i, vo in voci.items() if vo.kind == "CHG"
                and inc in {plain_id(x) for x in vo.derives_from}}
        chgs |= {plain_id(c) for c in spec.get("changes") or []
                 if plain_id(c) in voci and voci[plain_id(c)].status != "withdrawn"}
        out += [c for c in sorted(chgs, key=sort_id) if c not in out]
        return out

    where: dict[str, tuple] = {}
    for si, st in enumerate(stages):
        for ii, inc in enumerate(st["increments"]):
            for ci, i in enumerate(components(inc)):
                where.setdefault(i, (si, ii, ci))
    every = [{**o, "name": o["thread"], "open": True} for o in open_] \
        + [{**t, "open": False} for t in threads]

    def position(t):
        return min((where[n["id"]] for n in t["nodes"] if n["id"] in where), default=None)
    every.sort(key=lambda t: (0 if t["open"] else 1, 0 if position(t) else 1,
                              position(t) or (9, 9, 9), NEEDS_RANK.get(t.get("needs") or "", 3)))
    thread_of = {}
    for t in every:
        for n in t["nodes"]:
            thread_of.setdefault(n["id"], t["name"])
    taken = {o["thread"] for o in open_}

    activities, listed = [], set()

    def add(i: str, thread: str | None) -> None:
        if i in listed or i in hidden or not open_item(i):
            return
        vo = voci.get(i)
        row = rows.get(i) if isinstance(rows.get(i), dict) else {}
        if (vo is not None and vo.kind == "INC") or row.get("split_into"):
            return
        listed.add(i)
        h = hours_of(i)
        t = title_of(i)
        activities.append({"id": i, **({"title": t} if t else {}),
                           **({"hours": h} if h is not None else {}),
                           **({"thread": thread} if thread else {})})
    for t in every:
        if t["open"]:
            for n in t["nodes"]:
                add(n["id"], t["name"])
    for st in stages:
        for inc in st["increments"]:
            for i in components(inc):
                add(i, thread_of.get(i))
    for t in every:
        for n in t["nodes"]:
            add(n["id"], t["name"])
    if not (todo and todo.get("additive")):
        # Outside the additive mode there are no threads: the rest of what is open, in order.
        for i in sorted(voci, key=sort_id):
            if voci[i].kind in ("OD", "KI", "CHG"):
                add(i, None)

    # What waits, out of the threads, and why: the to-do's, then what a wait of the state file
    # blocks.
    blocked_by: dict[str, str] = {}
    for w in (ctx.state or {}).get("waits") or []:
        if isinstance(w, dict) and not w.get("resolved"):
            touched = {str(i) for k in ("blocks", "slows") for i in (w.get(k) or [])
                       if isinstance(w.get(k), list)}
            if touched & hidden:
                # Its `what` would tell the excluded item, as `waits_sent` holds it back.
                continue
            for i in w.get("blocks") or []:
                blocked_by.setdefault(str(i), f"{w.get('owner')}: {w.get('what')}")
    waiting, seen = [], set(thread_of)

    def wait_on(i: str, why: str) -> None:
        if i in seen or not open_item(i):
            return
        seen.add(i)
        if i in hidden:
            waiting.append({"id": i})
            return
        why = blocked_by.get(i) or why
        t = title_of(i)
        waiting.append({"id": i, **({"title": t} if t else {}), "kind": i.split("-")[0],
                        **({"why": why} if why else {})})
    edges: list[dict] = []
    if todo and todo.get("additive"):
        for w in todo.get("waiting_items") or []:
            if w.get("home") != product:
                continue
            for i in w.get("ids") or []:
                on = [plain_id(x) for x in w.get("waits_for") or []]
                wait_on(plain_id(i), f"aspetta {', '.join(on)}" if on else "")
        for a in todo.get("after_thread") or []:
            for i in a.get("ids") or []:
                if plain_id(i) in voci:
                    wait_on(plain_id(i), "dopo il filone " + ", ".join(a.get("threads") or []))
                    for th in a.get("threads") or []:
                        edges.append({"from": th, "to": plain_id(i), "kind": "after"})
        for ids in todo.get("after_join") or []:
            for i in ids:
                if plain_id(i) in voci:
                    wait_on(plain_id(i), "dopo il prossimo ricongiungimento")
        for e in todo.get("edges") or []:
            a, b = plain_id(str(e["from"])), plain_id(str(e["to"]))
            kind = "derives_from" if b in voci and a in {plain_id(x) for x in voci[b].derives_from} \
                else "depends_on"
            edges.append({"from": a, "to": b, "kind": kind})
    known = set(thread_of) | listed | {w["id"] for w in waiting} | {t["name"] for t in every}
    seen_edges, kept = set(), []
    for e in edges:
        k = (e["from"], e["to"])
        if k in seen_edges or e["from"] not in known or e["to"] not in known:
            continue
        seen_edges.add(k)
        kept.append(e)

    # The milestones: the delivery and those the state file names; a stage's go to the roadmap.
    milestones, stage_dates = [], {}
    release = (ctx.state or {}).get("release") or {}
    if isinstance(release, dict) and as_date(release.get("delivery")):
        milestones.append({"name": f"Rilascio {release.get('name', '')}".strip(),
                           "date": _iso(as_date(release["delivery"])),
                           **({"owner": str(release["owner"])} if release.get("owner") else {})})
    for m in (ctx.state or {}).get("milestones") or []:
        if not isinstance(m, dict) or not as_date(m.get("date")):
            continue
        if m.get("stage"):
            stage_dates[str(m["stage"])] = _iso(as_date(m["date"]))
        elif m.get("name"):
            milestones.append({"name": str(m["name"]), "date": _iso(as_date(m["date"])),
                               **({"owner": str(m["owner"])} if m.get("owner") else {})})

    # The first day of the project, `project.start`, where the state file says it as a date: the
    # first day the board lets one choose. Never sent where it does not, and never guessed from
    # `release.start`, which may be later.
    project = (ctx.state or {}).get("project")
    start = as_date(project.get("start")) if ctx.project_start and isinstance(project, dict) \
        else None
    out = {"generatedAt": instant(ctx), "base": (todo or {}).get("base") or ctx.base,
           **({"projectStart": start.isoformat()} if start else {}),
           "people": sorted(people), "threads": threads, "open": open_,
           "activities": activities, "milestones": milestones, "edges": kept,
           "waiting": waiting}
    if ctx.state is None:
        # Without the state file there is nothing to say of the milestones, and an empty list
        # would replace those the board has: left out, as the sizes are.
        del out["milestones"]
    if stages:
        out["functional"] = functional(ctx, stages, increments, components, rows, hidden,
                                       thread_of, taken, stage_dates, milestones)
        if ctx.state is None:
            del out["functional"]["milestones"]
    return out


# The threads of no product: those of the root's register and of the platform's, named after the
# home the to-do gives them, `radice-` and `platform-`. A board that follows one of the two names as
# its product takes them; their plan carries the threads, those open, what waits and the arcs --
# no estimate, milestone or roadmap, which are a product's.
HOMES = ("radice", "platform")


def home_plan(root: Path, home: str, todo: dict | None, when: date, now: str | None,
              read: dict | None = None) -> dict:
    """The plan of the threads of `home`, in the tracker's format, from the to-do alone. An item
    some product's state file excludes goes with its id only, as on that product's board."""
    prefix = f"{home}-"
    hidden: set[str] = set()
    # Titles only where every product's state was read: an element of the root or the platform
    # may be excluded by any of them, and a machine that cannot read one cannot know.
    every_read = True
    for product in products_of(root):
        try:
            pctx = prepare(root, product, when, False, None, refresh=False)
        except Refusal:
            every_read = False
            continue
        if pctx.state is None:
            every_read = False
        hidden |= kept_out(pctx)
    if read is not None:
        read["every"] = every_read
    if not every_read:
        print(f"tracker: the state of every product is not read on this machine, and any of "
              f"them may exclude an element of {home}: its plan goes by ids alone, and is not "
              "sent", file=sys.stderr)
    titles: dict[str, str] = {}

    def node(i: str, kind: str | None = None) -> dict:
        t = None if (i in hidden or not every_read) else titles.get(i)
        return {"id": i, **({"title": t} if t else {}), **({"kind": kind} if kind else {})}

    v = load_validator()
    line = main_line(root, v)
    # The people of work.yaml are the repository's, the same for every board: an empty list would
    # replace those the board has.
    threads, open_ = [], []
    people = set(v._branches.names(line[1].get("people"))) if line else set()
    for t in (todo or {}).get("threads") or []:
        for n in t.get("nodes") or []:
            for i, title in (n.get("titles") or {}).items():
                titles.setdefault(plain_id(i), title)
    for t in (todo or {}).get("threads") or []:
        if not str(t.get("name", "")).startswith(prefix):
            continue
        threads.append({"name": t["name"], "needs": t.get("needs"),
                        "nodes": [node(plain_id(i), n.get("kind"))
                                  for n in t.get("nodes") or [] for i in n.get("ids") or []],
                        "notes": list(t.get("notes") or [])[:10]})
    for branch, o in ((todo or {}).get("open") or {}).items():
        name = branch.rsplit("/", 1)[-1]
        if o.get("parking") or not o.get("claims") or not name.startswith(prefix):
            continue
        who = list(o.get("who") or [])
        people |= set(who)
        open_.append({"thread": name, "branch": branch, "who": who,
                      "ready": bool(o.get("ready")), "effects": int(o.get("effects") or 0),
                      "nodes": [node(plain_id(str(c).split(":")[-1])) for c in o["claims"]]})
    activities, listed = [], set()
    for t in [{"name": o["thread"], "nodes": o["nodes"]} for o in open_] + threads:
        for n in t["nodes"]:
            if n["id"] in listed or n["id"] in hidden:
                continue
            listed.add(n["id"])
            activities.append({**{k: n[k] for k in ("id", "title") if k in n},
                               "thread": t["name"]})
    in_threads = {n["id"] for t in threads for n in t["nodes"]} | \
        {n["id"] for o in open_ for n in o["nodes"]}
    waiting = []
    for w in (todo or {}).get("waiting_items") or []:
        if w.get("home") != home:
            continue
        on = [plain_id(x) for x in w.get("waits_for") or []]
        for i in map(plain_id, w.get("ids") or []):
            if i in in_threads or any(x["id"] == i for x in waiting):
                continue
            if i in hidden:
                waiting.append({"id": i})
                continue
            title = (((w.get("titles") or {}).get(i)) or titles.get(i)) if every_read else None
            waiting.append({"id": i, **({"title": title} if title else {}),
                            "kind": i.split("-")[0],
                            **({"why": f"aspetta {', '.join(on)}"} if on else {})})
    known = in_threads | {x["id"] for x in waiting} | {t["name"] for t in threads} | \
        {o["thread"] for o in open_}
    edges, seen = [], set()
    for e in (todo or {}).get("edges") or []:
        a, b = plain_id(str(e["from"])), plain_id(str(e["to"]))
        if (a, b) in seen or a not in known or b not in known:
            continue
        seen.add((a, b))
        edges.append({"from": a, "to": b, "kind": "depends_on"})
    return {"generatedAt": now or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "base": (todo or {}).get("base"), "people": sorted(people), "threads": threads,
            "open": open_, "activities": activities, "edges": edges, "waiting": waiting}


def functional(ctx: Context, stages, increments, components, rows, hidden, thread_of, taken,
               stage_dates, milestones) -> dict:
    """The roadmap's Gantt: each stage's increments, with what composes them and how far along.
    Dates only for what is done, from the closing days of the state file; the tracker places
    the rest from the activities."""
    voci = ctx.voci
    out_rows, placed = [], set()
    loose = [i for i in increments if not any(i in st["increments"] for st in stages)]
    every = stages + ([{"id": "", "name": "Fuori dalle fasi", "milestone": None,
                        "increments": loose}] if loose else [])
    for st in every:
        for inc in st["increments"]:
            if inc in placed or inc not in increments:
                continue
            placed.add(inc)
            spec = increments[inc] or {}
            comps = components(inc)
            closed = [c for c in comps if voci.get(c) is not None and voci[c].state == "closed"]
            todo = [c for c in comps if c not in closed]
            done = bool(comps) and not todo
            dates = {}
            if done:
                days = sorted(d for c in comps
                              if (d := as_date((rows.get(c) or {}).get("closed_on")
                                               if isinstance(rows.get(c), dict) else None)))
                if days:
                    dates = {"start": days[0].isoformat(), "end": days[-1].isoformat()}
            waiting = [c for c in todo if c not in thread_of]
            note = (f"aspettano: {', '.join(waiting[:6])}{'…' if len(waiting) > 6 else ''}"
                    if waiting else None)
            started = bool(closed) or any(thread_of.get(c) in taken for c in todo)
            vo = voci.get(inc)
            title = None if inc in hidden or ctx.state is None \
                else ((vo.title if vo else None) or inc)
            out_rows.append({"id": inc, "title": title or inc, "group": st["name"],
                             "status": "done" if done else "progress" if started else "todo",
                             **dates, "items": comps,
                             "progress": round(len(closed) / len(comps), 3) if comps else 0,
                             **({"conditional": True} if spec.get("state") == "conditional"
                                else {}),
                             "dependsOn": [plain_id(str(d)) for d in spec.get("depends_on") or []],
                             **({"note": note} if note else {})})
    stage_ms = [{"name": str(st.get("milestone") or f"Fine {st['name'].split(' · ')[0]}"),
                 "date": stage_dates[st["id"]]} for st in stages if st["id"] in stage_dates]
    seen = {(m["name"], m["date"]) for m in stage_ms}
    return {"rows": out_rows,
            "milestones": stage_ms + [m for m in milestones if (m["name"], m["date"]) not in seen]}


def products_of(root: Path) -> list[str]:
    """The products of the documentation, read where the digest reads the registers."""
    v = load_validator()
    root = root.resolve()
    line = main_line(root, v)
    additive = line is not None and line[1].get("mode") == "additive"
    try:
        pinned = line[2] if additive else v.load_project(root)
    except SystemExit as e:
        raise Refusal([str(e.code)])
    from_main = additive and v.rules_hold(pinned, FROM_MAIN_SINCE)
    arts, _ = discover(root, v, line[0] if from_main else None)
    return sorted({p for p, _ in v.product_dirs(arts).values()})


def home_send(root: Path, home: str, hp: dict) -> None:
    """Send the plan of the root's or the platform's threads, to the board that follows `home`."""
    try:
        T = tracker_module(load_validator())
        t = T.connect(root)
        if t is not None:
            _report(t.send([("sync_framework_plan", hp)], home))
    except Exception as e:  # noqa: BLE001 -- the tracker never changes the digest's outcome
        print(f"tracker: not sent ({type(e).__name__}: {e})", file=sys.stderr)


def plan_send(ctx: Context, todo: dict | None) -> None:
    try:
        T = tracker_module(load_validator())
        t = T.connect(ctx.root)
        if t is None:
            return
        if ctx.state is None:
            # A plan by ids alone would take the board's titles, hours and rows away until the
            # next whole one (4.18.1): not sent, and the next lead with the store sends it.
            t.say(f"no state file of {ctx.product} on this machine: the plan is not sent -- "
                  "sent without it, it would take the board's titles and estimates away; a lead "
                  "with the digest's store sends it")
            return
        payload = plan(ctx, todo)
        dated = "projectStart" in payload
        out = t.send([("sync_framework_plan", payload)], ctx.product, tell=not dated)
        if dated:
            if out and not out[0]["ok"] and out[0].get("answered"):
                # A tracker that does not take `projectStart` yet refuses the whole plan: sent
                # once more without it, so the board keeps its plan, and said in one line. Only
                # on a refusal the tracker answered: after no answer the first may have arrived.
                refused = out[0]["error"]
                out = t.send([("sync_framework_plan",
                               {k: x for k, x in payload.items() if k != "projectStart"})],
                             ctx.product, tell=False)
                if out and out[0]["ok"]:
                    t.say("sync_framework_plan sent without projectStart: the tracker refused "
                          f"the plan with it ({refused})")
                else:
                    t.tell(out)
            else:
                t.tell(out)
        _report(out)
    except Exception as e:  # noqa: BLE001 -- the tracker never changes the digest's outcome
        print(f"tracker: not sent ({type(e).__name__}: {e})", file=sys.stderr)



def main(argv: list[str] | None = None) -> int:
    # What it does, writes and leaves next, in `--help` (4.20.0): at most ten lines.
    ap = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter,
                                 description="""\
Computes one product's daily status from the registers and the state file the person fills, as
an Excel workbook; --check lists every reason not to write, --inventory what to ask the person.
Writes: in _meta/digest/, the private store, the workbook and its frozen snapshot, DIG-NNN-...,
committed and pushed; --wait-add and --wait-resolve the state file, committed and pushed;
--check, --inventory and --plan-json nothing.
Then: the person sends the workbook (--copy-to puts a copy where they want it); the skill never
sends it.""")
    ap.add_argument("--root", type=Path, default=Path("."), help="the project's documents")
    ap.add_argument("--product", help="the product; optional when there is one")
    ap.add_argument("--date", help="the digest's date, YYYY-MM-DD; default today")
    ap.add_argument("--now", help="the instant recorded in the snapshot, ISO 8601; default "
                                  "now. For fixtures, whose history is dated")
    ap.add_argument("--copy-to", type=Path, help="also copy the workbook into this directory")
    ap.add_argument("--who", help="in the additive mode, the person the digest is for: the "
                                  "threads they hold are read for the work proposed, the name "
                                  "asked, never read from git's configuration")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="list every reason not to write")
    mode.add_argument("--inventory", action="store_true",
                      help="what the skill asks about: new, changed, closed, worked, by day")
    mode.add_argument("--baseline", action="store_true",
                      help="the first run: freeze the state, write nothing to send")
    mode.add_argument("--migrate", action="store_true",
                      help="rewrite a state file of 4.1.0 in the current format")
    mode.add_argument("--init-store", metavar="URL",
                      help="clone the private repository into _meta/digest")
    mode.add_argument("--wait-add", metavar="JSON",
                      help="write one wait in the state file, commit and push it, and tell the "
                           "tracker: {what, owner, asked, needed_by, without, missing, blocks, "
                           "slows, ref}")
    mode.add_argument("--wait-resolve", metavar="REF",
                      help="resolve the open wait with this `ref`, on --date or today, commit "
                           "and push it, and tell the tracker")
    mode.add_argument("--waits-send", action="store_true",
                      help="send the tracker the waits of the product, or of every product")
    mode.add_argument("--plan-json", action="store_true",
                      help="print the plan of the product as the tracker receives it; reads, "
                           "writes nothing")
    mode.add_argument("--plan-send", action="store_true",
                      help="send the tracker the plan of the product, or of every product")
    a = ap.parse_args(argv)
    # In Codex every run that commits, pushes or sends wants the guard's mark of the session (the
    # plugin's 4.23.0, `hooks/harness.py`): all but `--inventory`, `--check` and `--plan-json`.
    if not (a.inventory or a.check or a.plan_json):
        load_validator().refuse_without_guard_mark("`digest.py`")
    if a.init_store:
        return init_store(a.root, a.init_store)
    if a.migrate:
        return migrate(a.root, a.product)
    try:
        when = date.fromisoformat(a.date) if a.date else date.today()
    except ValueError:
        print(f"--date {a.date!r} is YYYY-MM-DD", file=sys.stderr)
        return 2
    if a.wait_add or a.wait_resolve or a.waits_send or a.plan_json or a.plan_send:
        return tracker_main(a, when)
    try:
        ctx = prepare(a.root, a.product, when, a.baseline, a.who)
        ctx.now = datetime.fromisoformat(a.now) if a.now else None
        if not a.inventory and ctx.refreshed and not ctx.refreshed.get("updated"):
            # Said at every run, as the inventory says it, and the run goes on.
            print(f"{STORE.as_posix()} not brought up to date from its remote, read as it is: "
                  f"{ctx.refreshed.get('why')}", file=sys.stderr)
        if a.inventory:
            print(yaml.safe_dump(inventory(ctx), allow_unicode=True, sort_keys=False), end="")
            return 0
        problems = check(ctx)
        if problems:
            raise Refusal(problems)
        m = None if a.baseline else build_model(ctx)
        F = None if a.baseline else figures(m)
    except Refusal as r:
        for p in r.problems:
            print(p)
        return 1
    if a.check:
        corrected(ctx)
        print("ok")
        return 0

    st = store_status(ctx.root)
    setup = []
    if not st["git"] or not st["origin"]:
        setup.append(f"{STORE} is not a clone of a private repository: run --init-store first")
    if st["ignored"] is False:
        setup.append(f"{STORE} is not ignored by the documentation repository: the hours would "
                     "end up in it. Add it to .gitignore, or run --init-store")
    if setup:
        for p in setup:
            print(p)
        return 1
    number = max((s.number for s in ctx.snaps), default=0) + 1
    name = f"DIG-{number:03d}-{ctx.product}-{ctx.when.isoformat()}"
    path = ctx.root / STORE / name
    path.mkdir(parents=True)
    if a.baseline:
        # Nothing to send: the baseline is what the first workbook compares itself with.
        rel = str(ctx.state["release"]["name"])
        rest = [it for it in ctx.items.values() if it.state == "open" and it.scope == rel
                and not it.excluded and not split_parent(it)]
        est = sum((it.estimate() for it in rest), Fraction(0))
        text = (f"{ctx.name.upper()}, linea di base del {dmy(ctx.when)}\n"
                "Non si invia: il primo aggiornamento è quello del prossimo giorno lavorativo.\n"
                f"Voci da fare nel perimetro: {len(rest)}, {hours(est)} ore\n")
        freeze(ctx, None, path, number)
        out_file = None
    else:
        text = summary(m, F)
        out_file = path / f"{name}.xlsx"
        load_workbook_module().write(m, F, out_file, ctx.now or datetime.now().astimezone())
        freeze(ctx, m, path, number)
    pushed, how = commit_and_push(ctx.root, name)
    print(text, end="")
    if ctx.notes:
        print("Fonti in disaccordo:")
        for x in ctx.notes:
            print(f"- {x}")
    corrected(ctx)
    if out_file and a.copy_to:
        a.copy_to.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out_file, a.copy_to / out_file.name)
        print(f"copia: {a.copy_to / out_file.name}")
    print(f"{path.relative_to(ctx.root)} · {how}")
    send_waits(ctx)
    return 0 if pushed else 3


def tracker_main(a, when: date) -> int:
    """The commands of the waits and of the plan: one product, or, for the two that send, every
    product where none is given."""
    try:
        if a.wait_add or a.wait_resolve:
            ctx = prepare(a.root, a.product, when, False, a.who, refresh=True)
            if ctx.refreshed and not ctx.refreshed.get("updated"):
                print(f"{STORE.as_posix()} not brought up to date from its remote: "
                      f"{ctx.refreshed.get('why')}", file=sys.stderr)
            return (wait_add(ctx, a.wait_add) if a.wait_add
                    else wait_resolve(ctx, a.wait_resolve, when))
        products = ([a.product] if a.product or a.plan_json
                    else products_of(a.root) + ([] if a.waits_send else list(HOMES)))
        todo = None
        for product in products:
            if product in HOMES and not a.waits_send:
                if todo is None:
                    todo, why = todo_of(a.root.resolve())
                    if why:
                        print(f"the to-do could not be read, the plan has no threads: {why}",
                              file=sys.stderr)
                read: dict = {}
                hp = home_plan(a.root.resolve(), product, todo, when, a.now, read)
                every_read = read.get("every", True)
                if a.plan_json:
                    print(json.dumps(hp, ensure_ascii=False, indent=1))
                elif every_read and (hp["threads"] or hp["open"]
                                                      or a.product is not None):
                    home_send(a.root.resolve(), product, hp)
                continue
            ctx = prepare(a.root, product, when, False, a.who, refresh=False)
            ctx.now = datetime.fromisoformat(a.now) if a.now else None
            if a.waits_send:
                send_waits(ctx)
                continue
            if todo is None and ctx.base:
                todo, why = todo_of(ctx.root)
                if why:
                    print(f"the to-do could not be read, the plan has no threads: {why}",
                          file=sys.stderr)
            if a.plan_json:
                print(json.dumps(plan(ctx, todo), ensure_ascii=False, indent=1))
            else:
                plan_send(ctx, todo)
    except Refusal as r:
        for p in r.problems:
            print(p)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
