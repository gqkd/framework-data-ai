#!/usr/bin/env python3
"""
Validator for the Data & AI documentation framework.

One implementation, two entry points: the `audit` skill runs it interactively
and interprets the results, CI runs the same file on every push and blocks the merge on
errors. If the logic lived in the skill's instructions instead, it would drift from the
version that runs in CI, which is the one that counts.

    python validate.py --root path/to/project
    python validate.py --root path/ --json
    python validate.py --root path/ --all       # as text, every warning on its line
    python validate.py --root path/ --emit-index
    python validate.py --root path/ --emit-index --check

Exit code 0 when nothing is at `error` level. Warnings never block.

WHAT IT READS, AND WHY NONE OF IT IS HARD CODED HERE:

  schemas/artifact-types.yaml     what each type may be, which sections it must carry,
                                  which files to look at, which id prefixes exist
  schemas/framework/<t>/v1.json   the front matter check itself, generated from the above
  skills/audit/checks.yaml        which checks run, and at what severity

The schemas do the front matter checking rather than Python reimplementing it, so there is
one enforcement path and not two. Everything a schema cannot express, which is everything
about the body and everything that spans more than one file, is below.

A PROJECT CONFIGURES TWO THINGS in `framework.yaml` at its own root. Under `checks:`, the
severities, which is what makes "add a check when the failure it prevents has already
happened once" affordable: one line, not a commit of code. Under `scan:`, which files are
artifacts at all, because a project that also holds code holds a great deal of neither, and
the directories it keeps that code in are not knowable from here. Both extend the framework
defaults. A key that file does not recognise stops the validator rather than being ignored.

Requires pyyaml and jsonschema.
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import hashlib
import importlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Callable

try:
    import yaml
except ImportError:
    sys.exit("Needs pyyaml:  pip install pyyaml")

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("Needs jsonschema:  pip install jsonschema\n"
             "It is not optional: without it the front matter check does not run, and "
             "that is the one check this validator exists to perform.")


FRAMEWORK = Path(__file__).resolve().parents[3]
SCHEMA_DIR = FRAMEWORK / "schemas" / "framework"
REGISTRY = FRAMEWORK / "schemas" / "artifact-types.yaml"
CHECKS = FRAMEWORK / "skills" / "audit" / "checks.yaml"

# Bootstrap the package from *this* checkout, not an editable installation or PYTHONPATH.
# An export and a live validator can be imported in one process by tooling/tests. Give
# each root its own package namespace so sys.modules cannot silently mix their code.
_CORE_NAME = "_framework_data_ai_" + hashlib.sha256(str(FRAMEWORK).encode()).hexdigest()[:16]
if _CORE_NAME not in sys.modules:
    _core_spec = importlib.util.spec_from_file_location(
        _CORE_NAME, FRAMEWORK / "src/framework_data_ai/__init__.py",
        submodule_search_locations=[str(FRAMEWORK / "src/framework_data_ai")])
    _core = importlib.util.module_from_spec(_core_spec)
    sys.modules[_CORE_NAME] = _core
    _core_spec.loader.exec_module(_core)
_artifacts = importlib.import_module(f"{_CORE_NAME}.artifacts")
_references = importlib.import_module(f"{_CORE_NAME}.references")
_exchange = importlib.import_module(f"{_CORE_NAME}.exchange")
_branches = importlib.import_module(f"{_CORE_NAME}.branches")
_effects = importlib.import_module(f"{_CORE_NAME}.effects")
_temporary = importlib.import_module(f"{_CORE_NAME}.temporary")
_tracker = importlib.import_module(f"{_CORE_NAME}.tracker")
_pin = importlib.import_module(f"{_CORE_NAME}.pin")
_strict_yaml = importlib.import_module(f"{_CORE_NAME}.strict_yaml")
# The one YAML reader (4.22.1): `yaml.safe_load`'s outcome, read by libyaml where it reads a
# text as the Python reader does, and the framework's own files read once a process.
read_yaml = _strict_yaml.safe_load
read_yaml_file = _strict_yaml.load_file

# Public compatibility aliases: old callers keep importing validate.py directly.
Artifact = _artifacts.Artifact
SECTION_MARK = _artifacts.SECTION_MARK
as_map = _artifacts.as_map
as_list = _artifacts.as_list
jsonify = _artifacts.jsonify
is_bare_yaml = _artifacts.is_bare_yaml
parse_front_matter = _artifacts.parse_front_matter
skipped_dir = _artifacts.skipped_dir
discover = _artifacts.discover
locate_sections = _artifacts.locate_sections
body_first_line = _artifacts.body_first_line
canonical_repo = _references.canonical_repo
product_dirs = _references.product_dirs
ReferenceIndex = _references.ReferenceIndex


def reference_index(arts: list[Artifact]) -> ReferenceIndex:
    """Compatibility path for callers invoking one check rather than the full CLI."""
    return ReferenceIndex(arts, read_yaml_file(REGISTRY))

# A date inside a trigger, in any of the shapes one gets written in: `2026-09-30`, the
# same thing quoted or with the full stop a prose bullet leaves behind, `30/09/2026`,
# `Q4 2026`, `end of 2026`. The year is what all of them have in common, so the year is
# what is matched, plus the day-first forms that carry no four digit year at all. YAML
# hands back a `date` object for the unquoted ISO form, and that is caught before any
# matching happens.
#
# WHAT IT DOES NOT CATCH, and this is a limit rather than an omission: "by the end of the
# quarter", "within a month". Those are time expressions with no digits in them, and a
# check that tried to match them would have to match prose. The template says an event, the
# skill says an event, and this catches the half that can be caught without guessing.
# The value that says "every product, including the ones that do not exist yet". A list of
# names says the same thing until somebody adds a product, and then it quietly says less --
# which is the failure this word exists to prevent, and the reason it is not spelled by
# listing everybody.
ALL_PRODUCTS = _branches.ALL_PRODUCTS     # "all", defined in `branches.py` (4.16.0)

# THE FOURTH FLAVOUR, WHICH THE REGISTRY'S OWN NOTE NAMED AND NO VOCABULARY CARRIED. That note
# says the value a closed list keeps leaving out is "some form of 'not yet': not decided, not
# measurable, not applicable, not ours" -- four, and three of them got a value. This is the
# fourth. An entry whose subject is the repository itself, or the tooling it is checked with,
# binds no product and never will: written `[all]` it says something untrue in the field most
# things join on, and written as an absence it says the same thing `REG011` exists to remove.
#
# It is not `unanswerable`, and the difference is the criterion: `unanswerable` is for a field
# that has no true value *yet* and names the event that would give it one. This is for a field
# that will never have one, so there is no event to name, and a mechanism that demanded one
# would force somebody to invent it.
NO_PRODUCTS = _branches.NO_PRODUCTS       # "none", defined in `branches.py` (4.16.0)

# The third state of `leaves_open`, and the one a real repository needed four times in a
# week: this decision did not settle everything, and what it left is not in any register
# yet. A list of ids says where to look. Absence says nobody looked. This says somebody
# looked, found something, and has not written the entry -- which is a debt, and reads
# nothing like the other two.
UNREGISTERED = "unregistered"
# Where a decision says why it leaves something unregistered, from 4.16.0 pinned
# (`UNREGISTERED_REASON_SINCE`): a sentence in its front matter. Not typed in the schema, which
# leaves a decision's front matter open: a wrong value would be an `FM002`, an error, on an
# immutable that is not corrected after its acceptance, and `REG014` speaking on is the sign.
UNREGISTERED_REASON = "unregistered_reason"

# `commitment: none` on a risk. Same shape as the two above, and needed for the same reason:
# a commercial risk is not always about a promise. An untested market hypothesis, a
# comparison drawn against the wrong competitor set, an intellectual property transfer
# nobody completed -- all commercial exposures, none of them a claim made to anybody. Before
# this the only way to stop the check asking was to file the risk under a category that was
# not true, which is the repair `audit/SKILL.md` spends half a page warning against.
NO_COMMITMENT = "none"

DATE_IN_TEXT = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)"
                          r"|(?<!\d)\d{1,2}[/.]\d{1,2}[/.]\d{2,4}(?!\d)")
# Two capitals or more, a hyphen and a number: the shape of every identifier here and of most
# codes a heading names. `KI-2015` carries four digits that read as a year, and is not one.
# Narrow on purpose, because what it leaves out is no longer read: "Jun-2026", "mid-2026" and
# "Q3-2026" are not codes and stay dates, and so does a number followed by more of one
# (`KI-2015-03`); what it misses is a year written after a word in capitals and a hyphen --
# "FY-2026", "EOY-2026", "MVP-2026" --, which reads as a code.
CODE_LIKE = re.compile(r"\b[A-Z]{2,}-\d+\b(?!-\d)")
# Where a code stopped reading as a year: the first version whose rules leave it out.
CODES_NOT_DATES_SINCE = "4.11.0"
# The same, in the three other places that look for a date in what a person wrote: the
# `trigger` of an open entry (`REG009`, which asks for another entry of the register to be
# named there), the `settled_by` of a declaration (`UNA003`), the name and the milestone of a
# stage (`RMP005`). A version of their own: a project pinning the one before may have
# annotated one of them on a code, and the finding gone would turn the annotation into an
# `AN001` before it adopts.
CODES_NOT_DATES_IN_FIELDS_SINCE = "4.12.0"
# Where the warnings of a thread's or a parking branch are the join's to count: `require_all`
# makes no `AN003` there but on the two warnings that can say an exposure on that machine
# (`EXPOSURES`), the annotations on what `rereading: optional` silences there are not looked
# for, and the branch of a join, read with `--base`, is read as the main line will be.
WARNINGS_AT_THE_JOIN_SINCE = "4.12.0"
# Where the additive mode waits for no reading unless `work.yaml` writes `rereading: required`.
REREADING_OPTIONAL_SINCE = "4.12.0"
# Where a change withdrawn stays withdrawn, and `BR006` says one brought back out of it.
WITHDRAWN_STAYS_SINCE = "4.12.0"
# Where a change may be a hotfix, `hotfix: true`, and `CHG005` reads the field: the version that
# brought it. `join` and the to-do read it with their own constants.
HOTFIX_SINCE = "4.12.0"
# Where what is wrong with the `framework_commit` line itself -- a number, a name that is not a
# commit -- is `FW005`, the document's, and no longer the `FW003` it was. Below, it stays
# `FW003`: a project pinning the version before may have annotated it so, and CI, validating
# with that version, still reads the annotation as matching.
PIN_LINE_CODE_SINCE = "4.12.0"
# Where `exchange.py integrate` joins a second integration of an element to the first, one
# block more in `INTEGRATO`: a block that says nothing delivered -- a launch closed without a
# delivery -- stands beside the others, and `EXC003` reads what each name became across all of
# them. Below, an empty block beside another is still `EXC003`, as a second integration was a
# folder joined by hand.
JOINED_SINCE = "4.13.0"
# Where `.framework/work.yaml` may write `roles`, who may do what, and the commands, `BR004`,
# the quiet of `LC006` and `PR005` on a join and the main-line job read the actions from it
# (`_branches.ACTIONS`): below it the key is not read -- `WK001`, as a validator of before says
# it -- and the roles are those `admins` and `deputies` give, read as the built-in ones, which
# is what they gave before.
ROLES_SINCE = "4.14.0"
# Where a mandate's thread says in `_filoni/<slug>/decisioni.md` the decisions its code rests on,
# taken on the branch of another thread, and `EFF003` reads it; `work.py join` and the to-do
# read the same version.
DECISIONS_SINCE = "4.14.0"
# Where a change contract says in `depends_on` what it waits for besides what it derives from --
# an `OD`, a `KI` it does not repair, a `DEC`, a `CHG`, an `INC` of its product --, and the to-do,
# `REF001` and `BR006` read it: below it the field is not read, and a mandate waits as it did.
CHANGE_DEPENDS_SINCE = "4.15.0"
# Where the `requires` of a roadmap's increment groups and does not order: it says what composes
# the increment, which the digest draws and counts, and the to-do no longer makes a change wait
# for it -- what a mandate waits for is on the mandate, `derives_from` and `depends_on`. Below
# it a change carrying the increment waits for what the increment requires, as since 4.3.0.
GROUPING_SINCE = "4.15.0"
# FROM 4.15.0 THE NAMES GIT WRITES ARE READ AS THEY ARE (`PLAIN_NAMES_SINCE`). By default git
# writes a name with a byte above ASCII -- an accent -- between quotes and in octal,
# `"DC-001-anagrafica-qualit\303\240.md"`, and every reading that took names from it without
# `-z` matched nothing: a document with an accent in its name was never changed for `LC006`,
# `PR005` or `LC009`, never brought by a join, and a thread under a documentation folder with
# one was not read at all. Where the framework reads names out of git, `-c core.quotePath=false` has git
# write them as they are, and the output is decoded with the encoding Python reads the names on
# disk with, and bytes that are not of it kept as escapes, so that the two meet and nothing
# raises: by the locale, Windows would read it as cp1252, and a C locale would raise. A name
# the framework writes back to git -- `blob`, `oid` -- is encoded the same way (`plain_bytes`).
# It follows the pin, because what the checks report changes both ways: they speak where they
# were silent, and a document born in a join goes quiet for `LC001`. A name with a quote, a
# backslash or a line break stays quoted: `core.quotePath` does not reach it, and `-z` would.
PLAIN_NAMES_SINCE = "4.15.0"
# FROM 4.15.0 A TEXT READ OUT OF GIT HAS ITS LINE ENDINGS AS PYTHON READS A FILE'S
# (`LINE_ENDINGS_SINCE`). A document saved with Windows line endings is read off the disk with
# `\n` and was read out of the history with `\r\n`, so every honest reading of it was a change
# for `LC006`, and `attest.py` refused to attest it, the text "differing from HEAD" when nothing
# had changed. `Repository.blob` turns `\r\n` and `\r` into `\n`, as universal newlines do,
# and two versions that differ only in their line endings are one text. Under the same constant
# `blob` reads to its end an object that is not a file -- a folder asked for by its path --,
# which it used to leave in the pipe, and every read after it came out of step. It follows the
# pin: it takes away findings an annotation may stand on.
LINE_ENDINGS_SINCE = "4.15.0"
# FROM 4.15.0 `XP005` AND `XP003` NAME THE PRODUCT'S FOLDER (`PRODUCT_FOLDER_SINCE`), the one
# its manifest sits in, as `REG006` does, and not `products/<the name it declares>`: where the
# two differ the warning pointed at a folder that does not exist. It follows the pin because
# it moves the path of two warnings, and an annotation on the old path would be an `AN001`.
PRODUCT_FOLDER_SINCE = "4.15.0"
# FROM 4.16.0 A JOIN MERGES A CHANGE'S CODE ONLY FROM A REPOSITORY ITS BLOCK IN THE CONTRIBUTION
# POLICY NAMES (`CODE_REPOSITORY_SINCE`, h2): where the policy of the main line says nothing of
# the change -- no policy, no block, a block with no repository --, the thread waits at the join's
# step 1 and `join --merge` refuses, until the block names it; below, the join says so and merges
# as before. A repository the block does not name is refused whatever the pin: that is a tool's.
# Neither stops a merge request merged on the forge already, which the join merges nothing of --
# a hotfix's, one merged at step 1, or one found at `--merge` merged at the delivery's commit
# (h4, j) --: the join says so and counts it merged.
CODE_REPOSITORY_SINCE = "4.16.0"
# FROM 4.16.0 A JOIN'S REVIEW IS COMMITTED ACT BY ACT, AND AN ACT IS TAKEN OFF WHOLE
# (`PARTIAL_LANDING_SINCE`). `work.py join --corrections` commits the corrections of the review
# in one commit for each set of owners -- an act whose cascade wrote the lines a hunk replaces or
# stands beside, a thread, several of them, nobody -- and the review's log last; `join
# --drop-act <ID>` takes an act off with its cascade and its corrections in one commit, a parking
# line in it under the `# §3` heading of the register of the one product those commits write --
# `products/<p>/OPEN.md` -- or else of the root's `OPEN.md`, and never settles a conflict. Each
# pass after the first whole one reads only what changed. Read on the join's branch, as `work.py`
# reads what is left of a join: the join that adopts it holds it. Below, both commands refuse,
# and the skill and the reviser work as before.
PARTIAL_LANDING_SINCE = "4.16.0"
# FROM 4.16.0 THE CONTRIBUTION POLICY IS SPLIT BY PRODUCT (`POLICY_SPLIT_SINCE`, S1): the blocks of
# the changes of `products/<p>/changes/` may be written in `products/<p>/contribution-policy.json`,
# which holds `schema` and `mandates` alone, and the root's `.framework/contribution-policy.json`
# keeps the repository's keys and, optional, `mandates`. Read at the commit whose policy is read,
# by the to-do, `work.py` and `CHG006`, as `branches.policy_at` reads it: what no reader reads --
# a block in another product's file, a key in the root and in its product's, a key a product's
# file does not hold, a product's file that does not read -- is refused by `join --finish` and
# `--merge` and said by `CHG006`. Below, the root's file alone, and a product's is not read.
POLICY_SPLIT_SINCE = "4.16.0"
# FROM 4.16.0 A DECISION SAYS WHY IT LEAVES SOMETHING UNREGISTERED (`UNREGISTERED_REASON_SINCE`,
# S2): a decision whose `leaves_open` holds `unregistered` and whose `unregistered_reason` is a
# sentence carries no `REG014` -- the debt stays, `open_unregistered` still lists it, the field
# says why. An empty string, a list or a number is the field missing. `REG014` says the field on
# a `proposed` decision; on an `accepted` one, which does not change, it says that its reason is
# an annotation, and those already annotated keep theirs. Below, the field is not read.
UNREGISTERED_REASON_SINCE = "4.16.0"
# FROM 4.16.0 A PRODUCT'S ANNOTATIONS MAY BE WRITTEN IN ITS FOLDER (`ANNOTATIONS_SPLIT_SINCE`, S2):
# `products/<p>/expected-findings.yaml`, holding `expected` alone, is read beside the root's, for
# the findings on a path under `products/<p>/` and on a decision of `p` alone
# (`branches.annotation_home`); a row there on anything else is not applied and is an `AN001` on
# that file, and one on a decision no longer on the disk is a row that names nothing, as
# anywhere. The root's covers everything still, and keeps `require_all`, which a product's file
# does not hold. `AN001` and `AN002` name the file that carries the row. Below, the root's alone.
ANNOTATIONS_SPLIT_SINCE = "4.16.0"
# FROM 4.16.0 THE ROWS OF ONE PRODUCT MAY LIVE IN ITS FOLDER (`ROWS_SPLIT_SINCE`, S6):
# `products/<p>/STACK.md` and `products/<p>/COMMITMENTS.md` are placements of their types from
# this version pinned, as the registry's `path_since` says and `placements` reads -- below, each
# is a `LOC001`, as before. A row there reads as one at the root and carries its field, `used_by`
# or `products`. `REG017` says a `CMT` declared by two files, and a key of `stack:` in a
# product's file and in the root's, where the root's row binds that product too; two products may
# each keep a row on one capability, one of them at the root. In the additive mode a thread
# writes a product's rows as the root's, as effects: `BR005` says one of those files it created.
ROWS_SPLIT_SINCE = "4.16.0"
# FROM 4.16.0 A ROLE MAY BE HELD ON ONE PRODUCT ALONE (`PRODUCT_ROLES_SINCE`, R1-R3):
# `.framework/work.yaml` may write `product_roles`, for each folder of `products/` the people
# who hold a role there (`_branches.product_table`), and the commands read it on the areas of
# what an act writes -- a thread's elements, a hotfix's change, a join's forecast at its opening
# and its true diff at `--finish` and `--merge`, with who signed it --, `BR004` on the areas of
# the file a decision or an approval is written in, at the head and at every base. Read with the
# pin of the commit whose `work.yaml` is read, the main line's for the commands, as `roles` is:
# a branch that pins the version and writes the roles does not authorize itself. What does not
# read gives nothing, and is a `WK003`, which does not stop: read as nothing it only takes rights
# away. From the pin too, whatever `product_roles` says: `join --merge` refuses a signature of
# somebody who does not hold `join` on what the join writes, and `join --finish` signs it again;
# and it writes the areas of what it lands in its merge, one `area:` line each, which
# `read_joins` reads at the merge's first parent -- `LC006`, `PR005`, `LC001`, `LC009` and the
# texts not read of the to-do count as a join's a landing signed by whoever holds `join` by
# product on every one of them --, and a copy of `ci/branches.yml` from the version reads the
# areas of the true diff through `--landing` (`landing_report`). Below, the key is a `WK001`,
# and nobody holds a role by product.
PRODUCT_ROLES_SINCE = "4.16.0"
# From this version pinned on the main line when a join opens, or no version that reads, its locks
# are its areas (P1-P3): one tag for each, `claim/ricongiungimento/<kind>/...`
# (`branches.lock_name`), so that a join of one product and a join of another are open together;
# a join that writes the configuration -- from `CONFIG_AREA_SINCE` what every area reads alone --,
# or declares nothing, takes the single lock of before,
# `claim/ricongiungimento`, which holds every area and keeps every other out. `work.py join`
# chooses the join a step works on (`--join <n>`, the join's copy, the only one open), takes an
# area more before it merges or with `--widen <area>`, and refuses at `--finish` and at `--merge`
# a true diff outside the locks it holds. Read once, at the opening: a branch that adopts the
# version does not change the form of its own locks, which stays for the join's life. Below, one
# join at a time, and `--join` and `--widen` are refused.
AREA_LOCKS_SINCE = "4.16.0"
# From this version pinned, or no version that reads, a brief changed after its launch -- a change
# asked for after it, a new launch on the same branch -- has a review of the parts changed alone,
# each line as it was and as it is, as the pass on a brief's answers (4.14.0): one of its passes
# where one is left, one more where they are spent (D11). `exchange.py code` says those parts at
# the first call, against the brief the last launch ran on, and names them first to the new
# launch's code session, at every version. Below, a brief changed after its review is reviewed
# again whole.
CHANGED_BRIEF_SINCE = "4.17.0"
# From this version pinned, or no version that reads, the review is on what is written: a question
# with options, a mail or a message, an estimate, an outline, which write nothing, are shown with
# no review -- at a join the reviser and the critic no longer receive its `domande.md` --; and the
# whole pass of a join reads what the join writes and, of each thread and parking branch whose
# holder holds `join` on its areas, only what it brought after the `read:` line of its log, not
# again what that pass read. Below, as before: what is asked of the person is a plan, reviewed,
# the questions of a join go to the reviser with the corrections, and the whole pass reads the
# whole join -- what a project's attested `AGENTS.md` says of its review holds until `--adopt`
# rewrites it. Read by the skills and the subagents in their texts, with the pin of the repository
# under review; no command decides by it.
REVIEW_ON_WRITTEN_SINCE = "4.17.0"
# FROM 4.18.0 A PROJECT MAY DECLARE A TRACKER, AND TAKE QUESTIONS TO A TEAM OUTSIDE IT. Where it pins
# this version or a later one, or no version that reads: `tracker` in `.framework/work.yaml`, the
# board's address, read from the main line and told by the commands (`TRACKER_SINCE`,
# `src/framework_data_ai/tracker.py`); `.framework/consult.yaml`, the commands of a team outside
# the project that `consult` runs, read from the main line and changed only by whoever holds
# `administer` (`CONSULT_SINCE`); `ref` in a wait of the digest's state, the round of questions it
# waits on (`WAIT_REF_SINCE`). Below, `tracker` is a `WK001`, only text, `consult.yaml` is not read,
# and `ref` is an unknown key of a wait.
TRACKER_SINCE = "4.18.0"
CONSULT_SINCE = "4.18.0"
WAIT_REF_SINCE = "4.18.0"
# FROM 4.24.0 THE TEAM'S SITE IS AN EXCHANGE BOTH WAYS (`CONSULT_EXCHANGE_SINCE`). Where the
# project pins this version or a later one, or no version that reads, a team of
# `.framework/consult.yaml` may declare two more commands, both optional: `proposals`, which
# prints as JSON the requirements the team proposes for a product, and `decisions`, which
# receives what the project shows the team of its own (`consult.py`, `COMMANDS_EXCHANGE`). Below,
# either is an unknown command, which refuses every team of the file, as before, and the message
# says from which version it is read. What reads the site -- `consult.py poll`, the last reading the
# to-do shows, `ready` read from `status` -- follows the plugin, at every pin from
# `CONSULT_SINCE`.
CONSULT_EXCHANGE_SINCE = "4.24.0"
# FROM 4.19.0 THE PROJECT'S `AGENTS.md` HAS A CEILING. Every session and every subagent loads it
# whole, before anything it reads: on 18/11 it was about a fifth of what entered the sessions of a
# project with many additions. Where the project pins this version or a later one, or no version
# that reads, a file over `AGENTS_CAP_LINES` lines or `AGENTS_CAP_CHARS` characters, the
# framework's sections included, is an `AG001`: a warning, never a stop, and `migrate.py --adopt`
# prints it apart rather than among the findings that keep it from adopting -- a size the project
# brings down over time, not a defect of the migration.
AGENTS_CAP_SINCE = "4.19.0"
AGENTS_CAP_LINES = 200
AGENTS_CAP_CHARS = 12000
# FROM 4.20.0 A LIST OR A MAPPING WHERE ONE IDENTIFIER GOES IS SAID AS WHAT IT IS (`ID_SHAPE_SINCE`,
# `FM007`). A note written beside an identifier -- `depends_on: [OD-NNN: once the contract is
# signed]` -- is read by YAML as a key and a value, and a second pair of brackets as a list inside
# the list: where the checks look for an identifier they then found something no set and no map
# can hold, and until the plugin of 4.20.0 the validator died there, with a Python error, no
# report and no index. Every value of that shape in a field of `ID_FIELDS`, `ROW_ID_FIELDS` and
# `ID_SCALARS` is taken out of what the checks read (`neutralise_ids`), and where the project
# pins this version or a later one, or no version that reads, each is an `FM007`, a warning that
# says what YAML read. Below, nothing is taken out unless the run would have died, and then each
# is an `FM002` in one line: an error, on a document that did not validate before either.
ID_SHAPE_SINCE = "4.20.0"
# FROM 4.20.0 THE TWO RESERVED WORDS OF `products:` ARE NOT PRODUCTS (`RESERVED_WORDS_SINCE`).
# `all` and `none` say how many products are bound, and were counted among the products the
# repository has: `products: [all]` on any document gave an `XP003`, "product 'all' has no PBR",
# and whether `used_by: [all]` or `consumers: [all]` matched a product (`STK001`, `VER003`,
# `XP002`) depended on some other document having said `[all]`. From this version pinned, or no
# version that reads, neither word is a product, and neither is looked up as one. Below, as
# before, so that an annotation written on the false finding still finds it.
RESERVED_WORDS_SINCE = "4.20.0"
# FROM 4.20.0 A PRODUCT'S REGISTER THAT CARRIES THE MARKERS OF A GENERATED REGION IS SAID
# (`COPIED_MARKERS_SINCE`, `REG018`). The union is the root's alone, and the generator writes
# nowhere else; copied with the template into `products/<p>/OPEN.md`, the markers take what sits
# between them out of what `REG015` and `REG016` read, and excuse a register with no `entries:`
# from `REG004`. A warning where the project pins this version or a later one, or no version
# that reads; the readings themselves do not change, at any version.
COPIED_MARKERS_SINCE = "4.20.0"
# FROM 4.20.0 A CIRCLE OF `depends_on` IS SAID (`CIRCLES_SINCE`, `REF009`): open entries, or
# change contracts not yet done, each of which waits for another of the same circle. Only the
# increments of a roadmap were looked at (`RMP002`). A warning where the project pins this
# version or a later one, or no version that reads; the to-do says the circle at every version.
CIRCLES_SINCE = "4.20.0"
# FROM 4.20.0 THE CONFIGURATION THAT DOES NOT CHANGE THE RULES OF THE DOCUMENTS IS AN AREA OF ITS
# OWN (`CONFIG_AREA_SINCE`, `branches.AREA_CONFIG`). Where the main line pins this version or a
# later one, or no version that reads, what a join writes under `.framework/` -- but
# `.framework/work.yaml`, the people and their roles, and the root's contribution policy -- and
# under `.github/` has the area `configurazione`, not `tutto`: a join holds it with its lock,
# `claim/ricongiungimento/configurazione`, as it holds `piattaforma` or `radice`, and the joins
# of the products go on beside it. Still `tutto`, as in 4.16.0: `framework.yaml`, an adoption;
# `work.yaml`; the root's policy; the framework's sections of the root's `AGENTS.md`; and what
# Claude Code loads by name. Read by whoever reads the areas, with the pin of the main line the
# join leaves -- the to-do's forecast, `work.py`'s locks and roles, `--landing` at the first
# parent --, so that the opening and `--finish` read one table. Below, the table of 4.16.0, and
# `--widen configurazione` is refused. A plugin before 4.20.0 does not know the lock: it reads a
# join that holds it alone as no join, and the single lock it would take for the same files is
# refused by git beside it (`branches.lock_name`).
CONFIG_AREA_SINCE = "4.20.0"
# FROM 4.20.0 A PROJECT KEEPS THE RULES IT MOVES OUT OF `AGENTS.md` IN `regole/`, AND `AGENTS.md`
# POINTS TO THEM (`RULES_FOLDER_SINCE`, `AG002`). `regole/` at the root holds plain Markdown a
# session reads when `AGENTS.md` sends it there -- "Read `regole/<file>.md` before <when>" --: no
# front matter, no owners, no attestation, so it is out of the scan of typed documents, as
# `_filoni/` is, at the root alone (`load_scan`, `skip_root`). And `AG002`, a warning: a path of
# the repository the project's sections of `AGENTS.md` name that is not there, and a file of
# `regole/` that `AGENTS.md` names nowhere -- a pointer to nothing, and a rule no session loads.
# Where the project pins this version or a later one, or no version that reads; below, `regole/`
# is read as any folder, and nothing is said.
RULES_FOLDER = _artifacts.RULES_FOLDER
RULES_FOLDER_SINCE = "4.20.0"
# FROM 4.22.0 AN INSTRUCTION FILE OF CLAUDE CODE THAT LEAVES `AGENTS.md` OUT IS SAID
# (`CLAUDE_IMPORT_SINCE`, `AG003`). Claude Code reads `AGENTS.md` by itself only where no
# `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is in the folder or above it; with one of
# them it reads those alone, and `AGENTS.md` -- the project's rules and the framework's sections --
# reaches no session unless one of them imports it, `@AGENTS.md` outside code, directly or through
# a file it imports, within the four hops Claude Code follows, or is a link to it
# (`CLAUDE_FILES`, `check_claude_import`). A warning where the project pins this version or a later
# one, or no version that reads; below, nothing. Read: the two the project commits. `CLAUDE.local.md`
# counts for Claude Code and not here: a person's file, which git ignores, would make the finding one
# machine's -- `--adopt` refusing there alone, an annotation of it an `AN001` on every other. The
# setting that has Claude Code read both files is a person's too, in their own settings, which no
# file of the project declares and nothing here reads.
CLAUDE_IMPORT_SINCE = "4.22.0"
CLAUDE_FILES = ("CLAUDE.md", ".claude/CLAUDE.md")
CLAUDE_IMPORT_HOPS = 4
# FROM 4.23.0 WHAT CODEX AND PI LOAD BY THEMSELVES FROM THE PROJECT IS READ AS RULES
# (`HARNESS_FILES_SINCE`, `AG004`). Codex and pi read `AGENTS.override.md`, in any folder that has
# one, in the place of that folder's `AGENTS.md`; Claude Code never reads it. One project would then
# hold two sets of rules, each harness's sessions running under one, and nothing would say so. Where
# the project pins this version or a later one, or no version that reads: `AG004`, a warning on each
# `AGENTS.override.md` of the repository, at any depth, but one git ignores -- a person's file,
# which would make the finding one machine's, as `CLAUDE.local.md` is left out of `AG003`
# (`check_harness_overrides`); the file out of the scan of typed documents at any depth, as
# `CLAUDE.md` is at the root (`load_scan`); and the areas of a join (`area_table`,
# `branches.TABLE_HARNESS`): `.codex/`, `.agents/` and `.pi/` at any depth everything, as `.claude`
# is, since they run commands -- hooks, rules, extensions -- in the sessions of every product, and
# `AGENTS.override.md` the root, as `CLAUDE.md` is. The name as Codex and pi look it up, as `AG003`
# reads `CLAUDE.md`. The strict profiles guard it as they guard `AGENTS.md`
# (`authority.claude_files`), with the runtime of the version pinned, as they always run. Below,
# nothing is said, the file is read as any other and the table is the one of 4.22.0.
HARNESS_FILES_SINCE = "4.23.0"
HARNESS_OVERRIDE = "AGENTS.override.md"
# FROM 4.22.0 AN OPEN REGISTER IS KEPT SHORT, AND WHAT MAKES IT GROW IS SAID
# (`SHORT_REGISTERS_SINCE`).
# The register is the file a session reads before deciding anything, and it grew in two places
# nothing looked at: the parking lot, one line each by its own rule, where a line became a
# paragraph and nobody deleted one; and an entry closed with its body left in §1, the register
# then reading as open what a `DEC` has closed. Three warnings, where the project pins this
# version or a later one, or no version that reads (`check_short_registers`):
#
#   REG019  a line of the parking lot -- a list item under the level-one heading that starts
#           with `# §3`, with the lines that continue it -- over `PARKING_LINE_CHARS`
#           characters: an entry to write, not a line;
#   REG020  a line of the parking lot nobody touched for more than `PARKING_LINE_DAYS` days, by
#           the author instant of the newest commit `git blame` gives for its lines: one call per
#           register and run, on the lines of §3 alone, walking only the commits after the
#           cutoff (`Repository.written`), none where §3 has no line. Outside a repository
#           (`history: none`) nothing is dated, and the report says so once;
#   REG021  an entry `decided` whose heading still sits in §1 or §2: the body leaves for one
#           line in §4, and the row of `entries:` stays, which `depends_on` resolve against.
#
# REG020 and REG021 are not said on a thread's or a parking branch of the additive mode: there a
# line of the main line cannot be removed nor a body moved (`BR005`), and the join, which can,
# says them. Below, nothing is said. Thresholds of the framework, not of a project.
SHORT_REGISTERS_SINCE = "4.22.0"
PARKING_LINE_CHARS = 600
PARKING_LINE_DAYS = 60
# FROM 4.22.0 A KNOWN ISSUE WHOSE CLOSING HAS ALREADY HAPPENED IS SAID (`KI_TRIGGERS_SINCE`).
# A `KI` carried what closes it in its prose -- "closes when CHG-x is implemented" -- and nothing
# read it: the change landed, or the premise fell, and the entry stayed open, read as true by
# every session that opened the register. On a `KI` row, three optional keys, which the registry
# declares at every pin and nothing reads below: `closes_when`, one condition in the grammar of
# an effect's `Quando` -- `dopo il merge di CHG-<n>`, `dopo l'atto su DEC-<n>` or `ICG-<n>` --;
# `measured_at`, the commit of the code a premise on the code was measured at,
# `[<code repository>@]<commit>`; `checked_on`, the day somebody last checked the entry against
# what is true. Two warnings, on a `KI` `open` or `parked`, where the project pins this version
# or a later one, or no version that reads (`check_known_issues`):
#
#   REG022  its closing has happened: its `closes_when` holds; without one, every change
#           contract whose `derives_from` names it -- not one that names it in its `depends_on`
#           too, which waits for it, nor one `rolled-back` or `withdrawn` -- is `implemented` or
#           `verified`, and there is one; or it names a `closed_by`, which `View.closed`, and so
#           the to-do, already reads as closed;
#   REG023  a key of it that does not read: a `closes_when` outside the grammar, on the act of a
#           `CHG` -- a known issue closes when the code is merged --, naming what the repository
#           does not declare, or one that can no longer hold -- the change withdrawn or rolled
#           back, the decision or the classification superseded --; a `measured_at` that is not
#           a commit; a `checked_on` that is not a day, or a day to come.
#
# One finding per entry and code, each with its identifier. Not said on a thread's or a parking
# branch of the additive mode, as `REG020` and `REG021`: the join closes what a thread repairs.
# From the same pin the to-do lists the known issues nobody checked for `KI_REREAD_DAYS` days, by
# `checked_on` (`todo.py`, `reread`): a proposal to the person, and no finding.
KI_TRIGGERS_SINCE = "4.22.0"
KI_REREAD_DAYS = 90
# FROM 4.22.0 A CELL OF A TABLE IN A LIVING DOCUMENT IS KEPT SHORT (`SHORT_CELLS_SINCE`, `TBL001`).
# A table is read across, and a cell that holds a paragraph is the row nobody reads to the end;
# where a register keeps its entries in rows -- `RSK`, `STACK` -- the cell is the only place the
# entry can grow. A warning, one per document with the count and the lines, for a cell over
# `TABLE_CELL_CHARS` characters outside a fenced block, a region the generator writes and the
# framework's sections of `AGENTS.md`, where the project pins this version or a later one, or no
# version that reads; below, nothing is said. An entry written as a card -- one fact a line, with its label -- has no cell.
SHORT_CELLS_SINCE = "4.22.0"
TABLE_CELL_CHARS = 200
# FROM 4.22.0 AN EFFECT CARRIES THE TEXT IT WRITES, AND `join --effects` WRITES IT
# (`EFFECT_TEXT_SINCE`, `effects.py`). Beside `Da` and `Perché`, `Tipo` -- `aggiunge`,
# `sostituisce`, `toglie` -- and `Testo`, a fenced block word for word, `Campi` the row of an
# entry, and `Quando`, `dopo il merge di CHG-<n>` or `dopo l'atto su DEC-<n>`: the join applies
# it byte for byte, where before the agent rewrote the document from a sentence, `Diventa vero`,
# and the review took off or corrected most of what it added. Where the project pins this version
# or a later one, or no version that reads, `EFF001` reads the new lines and holds each to where
# it is anchored (`effects.fit`); `EFF004`, a warning, says an effect still described, but on a
# row of a table, `RSK` or `STACK`, which whoever runs the join writes; the effects a join left
# waiting for their condition are kept in `_in-attesa/<area>/effetti.md`, out of the scan of
# typed documents (`load_scan`, `skip_root`), read by `EFF001`, and `EFF005`, a warning, says one
# whose condition can no longer hold -- a change withdrawn or rolled back, a decision superseded.
# Below, the three lines alone, any other label a line that does not read, and `_in-attesa/` a
# folder as any other, as before.
EFFECT_TEXT_SINCE = "4.22.0"


def area_table(project: dict) -> int:
    """The table of the areas a project's pin reads (`branches.TABLE_CONFIG`, `TABLE_PENDING`,
    `TABLE_HARNESS`), passed to its readers as `config`: from `HARNESS_FILES_SINCE` the folders
    Codex and pi load everything and their `AGENTS.override.md` the root, from
    `EFFECT_TEXT_SINCE` the folders of `_in-attesa/` the areas they name, from
    `CONFIG_AREA_SINCE` the configuration an area of its own, below the table of 4.16.0."""
    if rules_hold(project, HARNESS_FILES_SINCE):
        return _branches.TABLE_HARNESS
    if rules_hold(project, EFFECT_TEXT_SINCE):
        return _branches.TABLE_PENDING
    return _branches.TABLE_CONFIG if rules_hold(project, CONFIG_AREA_SINCE) else 0


def plain_git(plain: bool) -> tuple[list[str], dict]:
    """The options and the decoding of a git call that reads names (`PLAIN_NAMES_SINCE`)."""
    if not plain:
        return [], {}
    return ["-c", "core.quotePath=false"], {"encoding": sys.getfilesystemencoding(),
                                            "errors": "surrogateescape"}


def plain_bytes(name: str) -> bytes:
    """A name read by `plain_git`, back to the bytes git holds."""
    return name.encode(sys.getfilesystemencoding(), "surrogateescape")


def as_listed(name: str, plain: bool) -> str:
    """A line of a list of changed files, from `PLAIN_NAMES_SINCE`, as git writes it with
    `core.quotePath=false`, whichever copy of the CI wrote it: a name a copy from before the
    version put between quotes for its bytes above ASCII is read as it is; one git quotes
    whatever the option says -- a quote, a backslash, a control character in it -- stays
    between quotes, with those bytes as they are. Below the version a line is read as it
    always was: what wrote it, a copy of the CI, `find` or a hand, is not known."""
    if not plain or len(name) < 2 or name[0] != '"' or name[-1] != '"':
        return name
    body, raw, i = name[1:-1], bytearray(), 0
    escapes = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}
    while i < len(body):
        if body[i] == "\\" and re.fullmatch(r"[0-3][0-7]{2}", body[i + 1:i + 4]):
            raw.append(int(body[i + 1:i + 4], 8))
            i += 4
        elif body[i] == "\\" and body[i + 1:i + 2] in escapes:
            raw.append(escapes[body[i + 1]])
            i += 2
        else:
            raw += plain_bytes(body[i])
            i += 1
    text = bytes(raw).decode(sys.getfilesystemencoding(), "surrogateescape")
    if not any(ord(c) < 0x20 or c in '"\\\x7f' for c in text):
        return text
    back = {7: "a", 8: "b", 9: "t", 10: "n", 11: "v", 12: "f", 13: "r", 34: '"', 92: "\\"}
    return '"' + "".join(c if not (ord(c) < 0x20 or c in '"\\\x7f') else
                         "\\" + back[ord(c)] if ord(c) in back else f"\\{ord(c):03o}"
                         for c in text) + '"'


# The version whose rules this run reads, in place of the one the project declares: set by
# `--rules-version`, which `migrate.py` passes so that what the project will be told once it
# declares the version of arrival is seen before the number is written. The rules only:
# `FW001` and `FW004` still read the line as it is, and nothing else passes it.
RULES_VERSION: str | None = None


# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Finding:
    code: str
    path: str
    message: str
    level: str = "warn"
    # Filled in by `apply_annotations` when the project has examined this finding and left
    # it standing. It never changes `level`, and that is not tidiness: a project checking
    # its own warnings keys on `level`, so a finding that quietly became something else
    # would drop out of that check without a word. The annotation arrives beside the
    # finding, never instead of it.
    accepted: dict | None = None
    # Counted by `require_all` whatever its code says. One finding has it: below the version
    # that gave it `FW005`, the `framework_commit` line that is wrong is still an `FW003`, and
    # the document's, counted as it was, while every other `FW003` says only what a machine
    # runs and stays outside.
    counted: bool = False

    def line(self) -> str:
        icon = {"error": "x", "warn": "!", "info": "-"}[self.level]
        out = f"{icon} [{self.code}] {self.path}\n    {self.message}"
        if self.accepted:
            out += (f"\n    why it stays: {self.accepted['reason']}"
                    f"\n    cleared by:   {self.accepted['clears_when']}")
        return out

    def as_json(self) -> dict:
        """The finding as it goes into `--json`, with `accepted` only when there is one.

        Written out rather than handed `__dict__`, so that a project reading this output
        does not get an `accepted: null` on every finding it has ever seen -- and so that
        the four keys that were there before are still the four keys, in the same order.
        """
        out = {"code": self.code, "path": self.path, "message": self.message,
               "level": self.level}
        if self.accepted:
            out["accepted"] = dict(self.accepted)
        return out




class Report:
    """Collects findings and drops the ones the project has switched off.

    Severity is resolved here rather than at each call site: a check does not get to
    decide how much it matters, because how much it matters is a property of the project
    and not of the check.
    """

    def __init__(self, config: dict):
        self.config = config
        self.findings: list[Finding] = []

    def enabled(self, code: str) -> bool:
        return self.level(code) not in ("off", RETIRED)

    def level(self, code: str) -> str:
        return (self.config.get(code) or {}).get("level", "warn")

    def add(self, code: str, path: str, message: str, counted: bool = False) -> None:
        if self.enabled(code):
            self.findings.append(Finding(code, path, message, self.level(code),
                                         counted=counted))


# ─────────────────────────────────────────────────────────────────────────────
# Reading



LEVELS = {"error", "warn", "info", "off"}
# A code that used to be a check and is not one any more. It stays in the catalog with the
# version and the reason, and the number is never given to another failure: an annotation
# joins on the code, and a code that changed meaning under an annotation would make a reason
# written about one thing cover another. Only the catalog may say it; a project that pins a
# retired code is told so and stopped, because the line switches nothing on. Since 4.12.0 the
# catalog may also keep a code at its level with a `retired_in`: it retires by the version the
# project pins (`rules_hold`), and below that version it reports as it did -- `load_config`
# reads it so, and everything that reads the level after it, `Report` and the annotations,
# follows.
RETIRED = "retired"


def normalize_level(v, code: str, *, catalog: bool = False) -> str:
    """YAML 1.1 reads a bare `off` as the boolean False.

    `checks.yaml` quotes it, but a project's `framework.yaml` is not ours to quote, and a
    check silently reading as enabled because of a YAML quirk is the kind of failure that
    is only discovered by the incident it did not prevent. An unrecognised level stops the
    validator instead of being ignored. `retired` is a level only the catalog may declare.
    """
    if v is False:
        return "off"
    v = str(v)
    if catalog and v == RETIRED:
        return v
    if v not in LEVELS:
        sys.exit(f"{code}: unknown level {v!r}. One of: {', '.join(sorted(LEVELS))}")
    return v


PROJECT_KEYS = {"checks", "stale_days", "scan", "framework_version",
                "framework_commit"}
SCAN_KEYS = {"skip_dirs", "skip_files", "skip_hidden"}


def load_project(root: Path) -> dict:
    """The project's own `framework.yaml`, with every key it holds recognised.

    An unrecognised key stops the validator instead of being dropped. The check codes
    already behaved this way and the reason carries over one level up unchanged: a `scan:`
    block that reads as applied and is not leaves you with a validator you believe you
    configured, and the first sign of it is CI failing on the very files you excluded.
    """
    path = root / "framework.yaml"
    # Read by the one reader of the pin (`src/framework_data_ai/pin.py`, 4.20.0), which stops
    # nobody; what does not read stops here, in this function's words.
    pin = _pin.read(root)
    if pin.error:
        # A traceback here is the worst place for one: this file is the first thing read,
        # so a stray quote in it makes the validator die before it has looked at a single
        # document, with a message about a unicode string and no filename in it. The other
        # failures in this function exit with the path and the repair; so does this one, and
        # from 4.20.0 a file that is not UTF-8, or that the system does not let read.
        kind, detail = pin.error
        if kind == "yaml":
            sys.exit(f"{path}: does not parse as YAML.\n{detail}")
        if kind == "mapping":
            sys.exit(f"{path}: the top level has to be a mapping")
        if kind == "file":
            sys.exit(f"{path}: cannot be read.\n{detail}")
        sys.exit(f"{path}: cannot be read as UTF-8 text.\n{detail}")
    project = pin.project

    def reject(unknown: list, where: str, allowed: set) -> None:
        if unknown:
            sys.exit(f"{path}: unknown key(s) {', '.join(map(repr, unknown))}{where}. "
                     f"This file holds: {', '.join(sorted(allowed))}.")

    reject(sorted(set(project) - PROJECT_KEYS), "", PROJECT_KEYS)
    scan = project.get("scan") or {}
    if not isinstance(scan, dict):
        sys.exit(f"{path}: `scan` has to be a mapping")
    reject(sorted(set(scan) - SCAN_KEYS), " under `scan`", SCAN_KEYS)
    return project


# WHERE A PROJECT SAYS HOW ITS SESSIONS HAND EACH OTHER MATERIAL, AND WHY NOT IN
# `framework.yaml`. For the reason the annotations below are not there either: a key that file
# does not know stops every validator released before it, the one `migrate.py` rebuilds and
# the one a CI job pins alike, so the day a project wrote it every older run would stop. A
# hidden path is read by the tooling that knows it and is invisible, by construction, to all
# the rest. Optional: without the file, nothing about the exchange runs.
SESSIONS = ".framework/sessions.yaml"
SESSIONS_KEYS = {"exchange"}


def load_exchange(root: Path) -> tuple[str | None, Path | None]:
    """The exchange `.framework/sessions.yaml` declares: the value as written, and the place.

    A file that does not say a place stops the validator, for the reason an unknown key in
    `framework.yaml` does: a place that reads as declared and is not leaves every check on it
    silent, and the silence reads as an exchange with nothing waiting in it.
    """
    path = root / SESSIONS
    if not path.exists():
        return None, None
    try:
        data = read_yaml(path.read_text(encoding="utf-8")) or {}
    except (yaml.YAMLError, UnicodeError) as e:
        sys.exit(f"{path}: does not parse as YAML.\n{str(e).strip()}")
    if not isinstance(data, dict):
        sys.exit(f"{path}: the top level has to be a mapping")
    unknown = sorted(set(data) - SESSIONS_KEYS)
    if unknown:
        sys.exit(f"{path}: unknown key(s) {', '.join(map(repr, unknown))}. This file holds: "
                 f"{', '.join(sorted(SESSIONS_KEYS))}.")
    if data.get("exchange") is None:     # absent, or `exchange:` with nothing after it
        return None, None
    place, problem = _exchange.declared(data["exchange"], root)
    if problem:
        sys.exit(f"{path}: {problem}")
    return str(data["exchange"]).strip(), place


def roles_read(project: dict | None) -> bool:
    """Whether `roles` in `.framework/work.yaml` is read: where the project pins `ROLES_SINCE`
    or later, or no version that reads. The commands and the checks read it here, each with the
    pin of the commit whose `work.yaml` it reads."""
    return rules_hold(project or {}, ROLES_SINCE)


def product_roles_read(project: dict | None) -> bool:
    """Whether `product_roles` in `.framework/work.yaml` is read: where the project pins
    `PRODUCT_ROLES_SINCE` or later, or no version that reads -- the pin of the commit whose
    `work.yaml` is read, as `roles_read`."""
    return rules_hold(project or {}, PRODUCT_ROLES_SINCE)


def tracker_read(project: dict | None) -> bool:
    """Whether `tracker` in `.framework/work.yaml` is read: where the project pins
    `TRACKER_SINCE` or later, or no version that reads -- the pin of the commit whose `work.yaml`
    is read, as `roles_read`."""
    return rules_hold(project or {}, TRACKER_SINCE)


def _project_quietly(root: Path) -> dict:
    """`framework.yaml`, or an empty map: for a reader of `work.yaml` that is not handed the
    project, read here and quietly -- `load_project` stops on what it cannot read, and the
    validator, which reads it first, says so."""
    return _pin.read(root).project


def load_work(root: Path, report: "Report", project: dict | None = None) -> dict | None:
    """`.framework/work.yaml`, the declaration that documentation is written on branches.

    None where the file does not exist, which is every project that does not work that way.
    A key, a value or a threshold this version does not read is `WK001` and not a stop: the
    file is new, read by nothing older than 4.8.0, and the version that adds the next one must
    not stop this one.
    What does not parse still stops, because a declaration that cannot be read is the one
    that would leave `BR003` silent and read as satisfied.

    `roles`, from `ROLES_SINCE` pinned -- `project`, or the `framework.yaml` beside `root` --:
    a mapping of roles, each `people` and `can`, whose shape stops as `admins` does, an action
    or a key of a role this version does not know a `WK001`. Below it, the key a validator of
    before does not know, `WK001` as there.

    `product_roles`, from `PRODUCT_ROLES_SINCE` pinned: what of it gives nothing is a `WK003`,
    which does not stop (`_read_product_roles`). Below it, a `WK001`: nobody holds a role by
    product.
    """
    path = root / _branches.WORK
    if not path.exists():
        return None
    try:
        data = read_yaml(path.read_text(encoding="utf-8")) or {}
    except (yaml.YAMLError, UnicodeError) as e:
        sys.exit(f"{path}: does not parse as YAML.\n{str(e).strip()}")
    if not isinstance(data, dict):
        sys.exit(f"{path}: the top level has to be a mapping")
    for key in ("people", "admins", "deputies"):
        if data.get(key) is not None and not isinstance(data[key], (dict, list)):
            sys.exit(f"{path}: `{key}` is a mapping or a list of names, and a single value would "
                     "read as no list at all.")
    # A value this version does not know is a warning, as a key is: the next version may add
    # one, and must not stop this one.
    for key, known in (("mode", ("additive",)), ("rereading", ("optional", "required")),
                       ("merge_method", _branches.MERGE_METHODS)):
        if data.get(key) is not None and data[key] not in known:
            report.add("WK001", _branches.WORK,
                       f"`{key}: {data[key]}` is not a value this version reads "
                       f"({', '.join(known)}), so it does nothing here. A newer version may "
                       "read it; until the project declares that version, it is only text.")
    thresholds = data.get("thresholds")
    if thresholds is not None and not isinstance(thresholds, dict):
        sys.exit(f"{path}: `thresholds` is a mapping: {', '.join(_branches.THRESHOLDS)}.")
    for key, value in (thresholds or {}).items():
        if str(key) not in _branches.THRESHOLDS:
            report.add("WK001", _branches.WORK,
                       f"`thresholds.{key}` is not a threshold this version reads, so it does "
                       f"nothing here. The thresholds: {', '.join(_branches.THRESHOLDS)}.")
        elif isinstance(value, bool) or not isinstance(value, int) or value < 1:
            sys.exit(f"{path}: `thresholds.{key}` is a whole number from 1 up, not {value!r}.")
    for key in sorted(set(map(str, data)) - _branches.WORK_KEYS):
        report.add("WK001", _branches.WORK,
                   f"`{key}` is not a key this version reads, so it does nothing here. This "
                   f"file holds: {', '.join(sorted(_branches.WORK_KEYS))}. A newer version may "
                   "read it; until the project declares that version, it is only text.")
    pin = project if project is not None else _project_quietly(root)
    roles_on = roles_read(pin)
    if data.get("roles") is not None and not roles_on:
        # What a validator of the version pinned says of it, a key it does not know: the rules
        # follow the pin, and an annotation written for one must not turn into an `AN001` here.
        report.add("WK001", _branches.WORK,
                   f"`roles` is read from {ROLES_SINCE} pinned, and the project pins "
                   f"{RULES_VERSION or pin.get('framework_version')}"
                   ": until it declares that version, it does nothing here, and who may do "
                   "what is read from `admins` and `deputies`. Write it at the join that adopts "
                   f"{ROLES_SINCE}, or after.")
    elif data.get("roles") is not None:
        _read_roles(path, data["roles"], report)
    product_on = product_roles_read(pin)
    if data.get("product_roles") is not None and not product_on:
        report.add("WK001", _branches.WORK,
                   f"`product_roles` is read from {PRODUCT_ROLES_SINCE} pinned, and the project "
                   f"pins {RULES_VERSION or pin.get('framework_version')}: until it declares "
                   "that version, it does nothing here, and nobody holds a role by product. "
                   f"Write it at the join that adopts {PRODUCT_ROLES_SINCE}, or after.")
    elif data.get("product_roles") is not None:
        _read_product_roles(root, data, report, roles_on)
    if data.get("tracker") is not None and not tracker_read(pin):
        report.add("WK001", _branches.WORK,
                   f"`tracker` is read from {TRACKER_SINCE} pinned, and the project pins "
                   f"{RULES_VERSION or pin.get('framework_version')}: until it declares that "
                   "version, it does nothing here, and the commands tell no tracker anything. "
                   f"Write it at the join that adopts {TRACKER_SINCE}, or after.")
    elif data.get("tracker") is not None:
        _read_tracker(data["tracker"], report)
    check_roles(data, root, report, roles_on, product_on)
    return data


def _read_tracker(declared, report: "Report") -> None:
    """`WK004`: a `tracker` that tells nothing. Not a stop, as a role by product is not one: read
    as nothing it only keeps the board from being told, and a stop would halt every validation
    over a setting that only adds. A key of it this version does not read is a `WK001`."""
    if not isinstance(declared, dict):
        report.add("WK004", _branches.WORK,
                   f"`tracker` is a mapping with the board's `url`, not {declared!r}: the commands "
                   "tell no tracker anything.")
        return
    for key in sorted(set(map(str, declared)) - _branches.TRACKER_KEYS):
        report.add("WK001", _branches.WORK,
                   f"`tracker.{key}` is not a key this version reads, so it does nothing here. "
                   f"`tracker` holds: {', '.join(sorted(_branches.TRACKER_KEYS))} -- the key to "
                   f"it is each person's, in {_tracker.ENV_KEY}, never named in this file.")
    url = declared.get("url")
    if not url or not isinstance(url, str):
        report.add("WK004", _branches.WORK,
                   "`tracker` gives no `url`, a string: the commands tell no tracker anything.")
        return
    why = _tracker.valid_url(url)
    if why:
        report.add("WK004", _branches.WORK,
                   f"`tracker.url: {url}` is refused, {why}: the commands tell no tracker "
                   "anything, so that no person's key goes where it can be read on the way.")


def _read_product_roles(root: Path, data: dict, report: "Report", roles_on: bool) -> None:
    """`WK003`: what of `product_roles` gives nothing. Not a stop, as the shape of `roles` is:
    read as nothing, a role by product only takes rights away, and stopping every check for a
    setting that can only add some would be the wrong way round. Not a `WK001` either, which
    says a newer version may read it: none will. Said: a value that does not read as
    `<folder>: {<role>: [people]}`; a key that is not a folder of the first level of `products/`
    holding a file; a role neither `roles`, where it is read, nor the framework declares; a role
    that carries `administer`, which is the repository's."""
    held = data["product_roles"]
    folders = sorted(d.name for d in (root / "products").iterdir()
                     if d.is_dir() and any(f.is_file() for f in d.rglob("*"))) \
        if (root / "products").is_dir() else []
    if not isinstance(held, dict):
        report.add("WK003", _branches.WORK,
                   "`product_roles` is not a mapping, `<folder>: {<role>: [people]}`: it does "
                   "not read, and gives nothing -- nobody holds a role by product.")
        return
    declared = data.get("roles") if _branches.roles_written(data, roles_on) else {}
    for folder, roles in held.items():
        if str(folder) not in folders:
            report.add("WK003", _branches.WORK,
                       f"`product_roles.{folder}` is not a folder of `products/` holding a file, "
                       f"so it gives nothing: a key is the folder, never the name a manifest "
                       f"declares. The folders: {', '.join(folders) or 'none'}.")
        if not isinstance(roles, dict):
            report.add("WK003", _branches.WORK,
                       f"`product_roles.{folder}` is not a mapping, `{{<role>: [people]}}`: it "
                       "does not read, and gives nothing.")
            continue
        for name, people in roles.items():
            if not isinstance(people, (list, dict)):
                report.add("WK003", _branches.WORK,
                           f"`product_roles.{folder}.{name}` is not a list of names: it does not "
                           "read, and gives nothing -- a single value would read as no list.")
            if str(name) in declared:
                role = declared[name] if isinstance(declared[name], dict) else {}
                can = [str(a) for a in as_list(role.get("can")) if str(a) in _branches.ACTIONS]
            elif str(name) in _branches.BUILT_IN:
                can = list(_branches.BUILT_IN[str(name)])
            else:
                known = sorted(set(map(str, declared)) | set(_branches.BUILT_IN))
                report.add("WK003", _branches.WORK,
                           f"`product_roles.{folder}.{name}` is a role neither `roles` nor the "
                           f"framework declares, so it gives nothing. The roles: "
                           f"{', '.join(known)}.")
                continue
            if "administer" in can:
                rest = [a for a in can if a != "administer"]
                report.add("WK003", _branches.WORK,
                           f"`product_roles.{folder}.{name}` carries `administer`, which is the "
                           f"repository's: on `{folder}` it gives "
                           + (", ".join(f"`{a}`" for a in rest) if rest else "nothing")
                           + ", and `administer` nowhere.")


def _read_roles(path: Path, roles, report: "Report") -> None:
    """The shape of `roles`, which stops where it does not read -- a declaration of who may do
    what read as no declaration at all would leave everybody refused, or `BR004` silent --, and
    what in it this version does not know, `WK001`: the next version may add an action, or a key
    to a role, and must not stop this one."""
    if not isinstance(roles, dict):
        sys.exit(f"{path}: `roles` is a mapping, each role by its name: "
                 "`<role>: {people: [...], can: [...]}`.")
    for name, role in roles.items():
        if not isinstance(role, dict):
            sys.exit(f"{path}: `roles.{name}` is a mapping, `{{people: [...], can: [...]}}`.")
        for key in ("people", "can"):
            if role.get(key) is not None and not isinstance(role[key], (list, dict) if key ==
                                                            "people" else list):
                sys.exit(f"{path}: `roles.{name}.{key}` is a list, and a single value would read "
                         "as no list at all.")
        for key in sorted(set(map(str, role)) - set(_branches.ROLE_KEYS)):
            report.add("WK001", _branches.WORK,
                       f"`roles.{name}.{key}` is not a key of a role this version reads, so it "
                       f"does nothing here. A role holds: {', '.join(_branches.ROLE_KEYS)}.")
        unknown = [str(a) for a in as_list(role.get("can")) if str(a) not in _branches.ACTIONS]
        if unknown:
            report.add("WK001", _branches.WORK,
                       f"`roles.{name}` can {', '.join(f'`{a}`' for a in unknown)}, which "
                       f"{'is not an action' if len(unknown) == 1 else 'are not actions'} this "
                       f"version reads, so it gives nothing here. The actions: "
                       f"{', '.join(_branches.ACTIONS)}.")


def check_roles(work: dict, root: Path, report: "Report", roles_on: bool = False,
                product_on: bool = False) -> None:
    """`WK002`: the roles, and the additive mode, as `.framework/work.yaml` declares them, hold
    together.

    Whoever a role names is among the people, or no `--who` can name them. In the additive mode
    somebody holds `join` and somebody `administer` -- without `roles`, an admin, or a deputy
    for `join` but not for `administer`: `work.py join` refuses whoever does not hold `join`, a
    mode with nobody to run a join is a mode in which everything waits, one with nobody to
    administer is one whose settings and version nobody moves, and one with no exchange is one
    where nothing a code session learned arrives. With `roles` read (`roles_on`), `admins` and `deputies` are read no more, and a file
    that keeps them reads as though they still counted. Outside the mode the deputies, the
    roles, the rereading and the thresholds do nothing, and a file that sets them reads as
    though they did.

    From `PRODUCT_ROLES_SINCE` pinned (`product_on`): whoever `product_roles` names is among the
    people too; "nobody holds" counts the roles for the repository alone, as a join on a root
    or a platform wants them, and says so where `product_roles` is written; and `product_roles`
    without the mode is among the keys that do nothing.
    """
    people = _branches.names(work.get("people"))
    by_product = product_on and isinstance(work.get("product_roles"), dict)
    if by_product:
        named = {n for roles in work["product_roles"].values() if isinstance(roles, dict)
                 for held in roles.values() for n in _branches.names(held)}
        stray = sorted(named - people) if people else []
        if stray:
            report.add("WK002", _branches.WORK,
                       f"{', '.join(stray)} {'is' if len(stray) == 1 else 'are'} named in "
                       "`product_roles` and not among the people: `--who` accepts only the "
                       "people, so a role by product nobody can act under is no role.")
    repository = " for the repository" if by_product else ""
    admins, deputies = _branches.names(work.get("admins")), _branches.names(work.get("deputies"))
    written = _branches.roles_written(work, roles_on)
    if written:
        named = {n for held, _ in _branches.role_table(work, True).values() for n in held or ()}
        stray = sorted(named - people) if people else []
        if stray:
            report.add("WK002", _branches.WORK,
                       f"{', '.join(stray)} {'is' if len(stray) == 1 else 'are'} named in "
                       "`roles` and not among the people: `--who` accepts only the people, so "
                       "a role nobody can act under is no role.")
        kept = [k for k in ("admins", "deputies") if work.get(k) is not None]
        if kept:
            report.add("WK002", _branches.WORK,
                       f"{' and '.join(f'`{k}`' for k in kept)} beside `roles`, which is what "
                       "is read: say them as roles -- `admin`, which can every action, "
                       "`product-owner`, which can all but `administer` --, and take "
                       f"{'them' if len(kept) > 1 else 'it'} off.")
    else:
        stray = sorted((admins | deputies) - people) if people else []
        if stray:
            report.add("WK002", _branches.WORK,
                       f"{', '.join(stray)} {'is' if len(stray) == 1 else 'are'} among the admins "
                       "or the deputies and not among the people: `--who` accepts only the "
                       "people, so a role nobody can act under is no role.")
    if work.get("mode") == "additive":
        if not people:
            report.add("WK002", _branches.WORK,
                       "`mode: additive` with no `people`: anybody is accepted as `--who`, and "
                       "a join, which names who made it, refuses to run.")
        if written:
            for action, what in (("administer", "changes `work.yaml`, gives a delegation or "
                                                "adopts a version"),
                                 ("join", "runs a join, approves a change or lands a thread")):
                if not _branches.holders(work, set(), action, True):
                    report.add("WK002", _branches.WORK,
                               f"`mode: additive` and nobody holds `{action}`{repository} in "
                               f"`roles`: nobody {what}"
                               + (" outside one product's folder -- the root, the platform, "
                                  "everything --, and that waits." if repository and
                                  action == "join" else ", and everything waits."))
        elif not admins:
            # The deputies decide and join (`product-owner`): what nobody does without an admin
            # is administer -- and, without deputies either, everything else.
            report.add("WK002", _branches.WORK,
                       "`mode: additive` with no `admins`: nobody changes `work.yaml`, gives a "
                       "delegation or adopts a version"
                       + ("; the deputies decide and join."
                          if (deputies & people if people else deputies) else
                          ", and with no `deputies` nobody decides an open decision, approves "
                          "a change or joins the threads either: everything waits."))
        try:
            sessions = read_yaml((root / SESSIONS).read_text(encoding="utf-8")) or {}
        except (OSError, UnicodeError, yaml.YAMLError):
            sessions = {}
        if not (isinstance(sessions, dict) and sessions.get("exchange")):
            report.add("WK002", _branches.WORK,
                       f"`mode: additive` with no `exchange:` in {SESSIONS}: a code session "
                       "delivers what the documentation should say as `documentazione.md` "
                       "through the exchange, and without one nothing it learned reaches a "
                       "thread.")
    else:
        idle = [k for k in ("deputies", "rereading", "thresholds", "merge_method")
                + (("roles",) if roles_on else ()) + (("product_roles",) if product_on else ())
                if work.get(k) is not None]
        if idle:
            report.add("WK002", _branches.WORK,
                       f"{', '.join(f'`{k}`' for k in idle)} without `mode: additive`: read only "
                       "in the additive mode, so here they do nothing.")


# WHERE A PROJECT SAYS "I LOOKED AT THIS FINDING AND DECIDED", AND WHY IT IS NOT IN
# `framework.yaml`. The place was forced rather than chosen. `migrate.py` reconstructs the
# validator of the version a project declares out of the framework's own git history, so
# that validator can never be changed after the fact -- which means an annotation has to be
# readable by the tooling arriving and invisible to every validator already released. A key
# in `framework.yaml` exits on the unknown key and takes the whole comparison down with it;
# a field on a register entry is an `FM002`, at `error`, because the entry schema is closed;
# a new artifact type is an `FM003` on every run. A hidden path is the only slot left, and it
# has the property by construction rather than by anybody maintaining it.
#
# The old path is where the first project to need this had to put it, and it is read for one
# version so that repository is not broken by the framework catching up with it. When both
# exist the new one wins and says so, because choosing in silence is how a project ends up
# editing the file that is not being read.
#
# From 4.16.0 pinned (`ANNOTATIONS_SPLIT_SINCE`) a product's findings may be ruled on in its
# folder too, `products/<p>/expected-findings.yaml`: not hidden, and excluded from the scan by
# its name at every depth (`skip_files`), as every validator since 3.1.0 has done. Its area is
# `p`'s, so a join that holds `p` alone changes how the findings of `p` alone are judged. Both
# names are `branches.py`'s, which says where a row is read (`annotation_home`).
ANNOTATIONS = _branches.ANNOTATIONS                  # ".framework/expected-findings.yaml"
PRODUCT_ANNOTATIONS = _branches.PRODUCT_ANNOTATIONS  # "expected-findings.yaml", under products/<p>/
ANNOTATIONS_WAS = ".claude/expected-findings.yaml"

# All four required, and the shape is adopted rather than designed: it is what a real
# repository converged on over five annotations before the framework had anything to offer.
# `reason` without `clears_when` is a permanent exemption with a paragraph; `clears_when`
# without `reason` is a condition nobody can weigh.
ANNOTATION_FIELDS = ("code", "path", "reason", "clears_when")


def load_annotations(root: Path, split: bool = False) -> tuple[list[dict], bool, str | None]:
    """The findings this project has examined and left standing, and whether all of them.

    A malformed file stops the validator rather than being skipped, for the reason
    `load_project` stops on an unknown key: a file that reads as applied and is not leaves
    somebody believing they annotated a finding, and the first sign of it is a gate that
    stays red for a reason nobody can see in the report.

    Each row carries `file`, the path of the file that holds it. With `split`
    (`ANNOTATIONS_SPLIT_SINCE`) the products' files are read too, after the root's and in the
    order of their names, with the same checks and `expected` alone: `require_all` is the
    root's. Without it, the root's alone, as `exchange.py` reads it at every pin. The path
    returned is the root's wherever a file is read -- `AN003` names it, beside `require_all` --
    and None where none is.
    """
    here, was = root / ANNOTATIONS, root / ANNOTATIONS_WAS
    # THE GRACE PERIOD ENDED WHERE IT SAID IT WOULD. `3.1.0` read the old path and wrote down
    # that `3.2.0` would stop, and a version note that says when something ends is a promise
    # or it is decoration. What does not end is saying so: a file sitting there doing nothing
    # is exactly the state that gets discovered six months later, so the path stops being
    # read and does not stop being reported.
    if was.exists():
        print(f"framework-data-ai: {ANNOTATIONS_WAS} is not read any more. It moved to "
              f"{ANNOTATIONS} in 3.1.0 and the old path was read for that one version. "
              "Nothing in that file is applying. Move it.", file=sys.stderr)
    files = [(here, ANNOTATIONS)] if here.exists() else []
    products = root / "products"
    if split and products.is_dir():
        files += [(f, f"products/{f.parent.name}/{PRODUCT_ANNOTATIONS}")
                  for f in sorted(products.glob(f"*/{PRODUCT_ANNOTATIONS}")) if f.is_file()]
    if not files:
        return [], False, None
    rows: list[dict] = []
    strict = False
    for path, rel in files:
        read, said = _annotation_file(path, rel)
        rows += read
        strict = strict or said
    return rows, strict, ANNOTATIONS


def _annotation_file(path: Path, rel: str) -> tuple[list[dict], bool]:
    """The rows of one file of annotations, each with `file`, and its `require_all`: the root's
    holds `expected` and `require_all`, a product's `expected` alone."""
    root_file = rel == ANNOTATIONS
    holds = ("expected", "require_all") if root_file else ("expected",)
    try:
        data = read_yaml(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        # A product's file named on the last line too: `migrate.py` says the last line of a
        # validator that stops as the problem of the adoption. The root's message is the one
        # it was, at every pin and under `exchange.py`.
        sys.exit(f"{path}: does not parse as YAML.\n{str(e).strip()}"
                 + ("" if root_file else
                    f"\nRepair {rel}: nothing is read until it parses."))
    if not isinstance(data, dict):
        sys.exit(f"{path}: the top level has to be a mapping, with `expected:` under it.")
    if not root_file and "require_all" in data:
        sys.exit(f"{path}: `require_all` is the root's, in `{ANNOTATIONS}`: a product's file "
                 "holds `expected` alone, and asks for nothing about the warnings of the "
                 "others. Move it there, or take it off.")
    unknown = sorted(set(data) - set(holds))
    if unknown:
        sys.exit(f"{path}: unknown key(s) {', '.join(map(repr, unknown))}. "
                 f"This file holds: {', '.join(holds)}.")
    strict = data.get("require_all", False)
    if not isinstance(strict, bool):
        sys.exit(f"{path}: `require_all` is {strict!r}: it has to be true or false. "
                 "YAML reads a bare `no` as the boolean and a quoted one as a string, and "
                 "a strictness that reads as on because of a quirk is worse than none.")
    rows = data.get("expected") or []
    if not isinstance(rows, list):
        sys.exit(f"{path}: `expected` has to be a list of annotations.")

    clean = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            sys.exit(f"{path}: entry {i} is not a mapping. One entry per finding, with "
                     f"{', '.join(ANNOTATION_FIELDS)}.")
        missing = [f for f in ANNOTATION_FIELDS if not str(row.get(f) or "").strip()]
        if missing:
            sys.exit(f"{path}: entry {i} carries no {', '.join(missing)}. An annotation "
                     "with no reason, or with no event that removes it, is not an "
                     "annotation: it is the warning it explains with one more line.")
        # Folded, because these are written as YAML block scalars and land here with the
        # line breaks of the file in them. What a reader needs is the sentence.
        clean.append({**{f: " ".join(str(row[f]).split()) for f in ANNOTATION_FIELDS},
                      "file": rel})
    return clean, strict


# The checks of the exchange that `require_all` does not count: its upkeep, the state and the
# shape of a working folder that differs on every machine and that CI never sees. A ruling on
# them would go into a file every machine shares, which in the additive mode only whoever holds
# `administer` writes, at a join. Still warnings, still annotatable. Not what exposes something -- `EXC005`, a
# credential in the list or a copy of one under the projects folder, and `EXC006`, which says
# among other names an exchange inside a git repository, where one `git add` publishes what is
# in it --, nor `EXC008`, which reads the value committed, the same on every machine.
# Since 4.12.0 also `FW001` and `FW003`, whatever version the project pins: they say which
# validator, and which commit of the framework, a machine runs -- between a plugin updated and
# an adoption a newer one is the normal state, and CI, which checks out the framework the project
# pins, does not see them -- it does where it checks out another, as a project declaring a version
# older than 4.8.1 may (`ci/pull-request.yml`). `FW004`, a `framework_version` that is not three
# numbers, and `FW005`, a `framework_commit` that is a number or not a commit at all, are the
# document's, and stay counted; a commit this checkout does not have is an `FW003`, since without
# a fetch it cannot be told from a checkout behind a pin adopted elsewhere. Below the version that
# gave the line its own code, the line that is wrong is still an `FW003`, and counted as it was
# (`Finding.counted`). The line between them: what is the document's, or exposes something, is
# counted; what says only the state of a machine is not.
OUTSIDE_REQUIRE_ALL = ("EXC001", "EXC002", "EXC003", "EXC004", "EXC007", "FW001", "FW003")

# What `require_all` still counts on a thread's or a parking branch, where the other warnings are
# the join's to count (`WARNINGS_AT_THE_JOIN_SINCE`): the two warnings that can say an exposure on
# the machine the session runs on, which the join, run on another machine, never sees -- a copy
# of credentials under the projects folder or a value in the list (`EXC005`), the exchange inside
# a git repository among the other names `EXC006` says. On the branch the annotations are the
# join's to write, so the way out is the repair, and nobody but the person working sees it.
EXPOSURES = ("EXC005", "EXC006")


def apply_annotations(report: Report, rows: list[dict], require_all: bool,
                      where: str, unread: tuple[str, ...] = (),
                      outside: tuple[str, ...] = (),
                      only: tuple[str, ...] | None = None,
                      misplaced: Callable[[dict], str | None] | None = None) -> None:
    """Join the annotations onto the findings, on `(code, path)` and nothing finer.

    THE KEY IS THE ONE `migrate.py` ALREADY USES, and that is the argument for it rather
    than economy. `key()` there identifies a finding across two versions of the validator on
    exactly this pair, with the reason written beside it: a reworded message is a PATCH by
    this framework's own definition, so the message cannot be part of the identity. Two
    tools that identify the same thing have to identify it the same way, or the day they
    disagree neither of them is wrong on its own terms.

    ONE ANNOTATION COVERS EVERY FINDING SHARING THE PAIR, which is a constraint on the
    checks and not only on this function. A check that reports one finding per occurrence
    where it used to report one per file would multiply a project's annotations by the
    number of lines, so `REG016` states the count in its message rather than emitting a
    finding for each: the join is what makes that the right shape, and the first repository
    to annotate a `REG016` was relying on the single-finding behaviour without knowing it.

    WHERE A ROW IS READ IS LOOKED AT FIRST (`ANNOTATIONS_SPLIT_SINCE`): `misplaced` gives, for a
    row a product's file holds about what is not that product's, the file it goes in, and the
    row is not applied -- whatever it names, found or not, exchange or not --: an `AN001` on the
    file that holds it. None, or no `misplaced`, and the row is read. `AN001` and `AN002` name
    the file of the row; `AN003` names `where`, the root's, where `require_all` is.
    """
    # Snapshotted before anything is added, so an `AN00x` cannot be annotated and cannot be
    # counted as an unannotated warning. It is the report's own bookkeeping, not a finding
    # about a document.
    found = list(report.findings)
    by_pair: dict[tuple[str, str], list[Finding]] = {}
    for f in found:
        by_pair.setdefault((f.code, f.path), []).append(f)

    for row in rows:
        here = row.get("file") or where
        home = misplaced(row) if misplaced is not None else None
        if home is not None:
            # A product's file rules on its own findings alone, so that a join that holds one
            # product changes how the findings of that product alone are judged (D-1).
            folder = here.split("/")[1] if here.count("/") >= 2 else here
            report.add("AN001", here,
                       f"an annotation names [{row['code']}] {row['path']}, which is not "
                       f"`{folder}`'s: `{here}` rules on what is under `products/{folder}/` "
                       "and on the decisions of the product in that folder alone, and this "
                       f"one is not read. It goes in `{home}`.")
            continue
        matched = by_pair.get((row["code"], row["path"]))
        if not matched and str(row["code"]).startswith(unread):
            # NOT LOOKED FOR, WHICH IS NOT REPAIRED. The exchange is on the machines where
            # sessions work and nowhere else, so an annotation written there about it would
            # read as obsolete on every CI run, where nothing about the exchange runs but
            # `EXC008`, which reads the declared value and is looked for everywhere.
            continue
        if not matched:
            if report.level(row["code"]) == RETIRED:
                since = (report.config.get(row["code"]) or {}).get("retired_in",
                                                                    "an earlier version")
                report.add("AN001", here,
                           f"an annotation names [{row['code']}] {row['path']}, and "
                           f"{row['code']} was retired in {since}: nothing reports it any "
                           "more and nothing will. The annotation goes; the reason it "
                           "carried belongs to the history of the file, not to its present.")
                continue
            report.add("AN001", here,
                       f"an annotation names [{row['code']}] {row['path']}, and nothing "
                       "reports it. Either it was repaired, in which case the annotation "
                       "goes with it, or it moved and this paragraph now explains nothing. "
                       "A reason left standing for a finding that is gone reads as current "
                       f"to whoever opens this file next. It says it is cleared by: "
                       f"{row['clears_when']}")
            continue
        blocking = sorted({f.level for f in matched} & {"error"})
        if blocking:
            report.add("AN002", here,
                       f"an annotation names [{row['code']}] {row['path']}, which is "
                       "reported at `error`. An error is not annotatable: a level that can "
                       "be explained away inside one project is a level that has stopped "
                       "meaning anything. If the check is wrong, lower it or repair it in "
                       "the framework; if it is right, the repair is the document. Refused "
                       "rather than skipped, so that this is not discovered by the gate "
                       "staying red with an explanation sitting beside it.")
            continue
        for f in matched:
            f.accepted = {"reason": row["reason"], "clears_when": row["clears_when"]}

    if not require_all:
        return
    # The findings as they stood before this function added its own: an `AN001` a project
    # lowered to `warn` cannot be annotated -- no row is ever matched against it --, so asking
    # for its annotation was an `AN003` nothing could satisfy.
    for f in found:
        if f.level != "warn" or f.accepted or (f.code in outside and not f.counted):
            continue
        if only is not None:
            # A thread's or a parking branch: only the two warnings that can say an exposure on
            # this machine are counted, and the annotation is not the way out here.
            if f.code in only:
                report.add("AN003", f.path,
                           f"[{f.code}] is one of the two warnings that can say an exposure on "
                           "this machine, which the join, run on another one, does not see, "
                           "and this repository asked for every warning to be ruled on with "
                           f"`require_all` in {where}. On a thread's or a parking branch the "
                           "annotations are the join's to write, so the way out is the repair.")
            continue
        report.add("AN003", f.path,
                   f"[{f.code}] carries no annotation, and this repository asked for "
                   f"all of them with `require_all` in {where}. Write why it stays and "
                   "the event that removes it, or repair it. The cost of an unexplained "
                   "warning is not paid on this one: it is paid on the first warning "
                   "that reports something true inside a list nobody reads any more.")


def annotation_misplaced(root: Path, arts: list[Artifact]) -> Callable[[dict], str | None]:
    """Where a row of a product's file goes when it is not that product's, as
    `branches.annotation_home` reads the disk (`disk_side`), or None where it is read: a row of
    the root's, which covers everything, and one about a decision no longer on the disk, whose
    place cannot be read, and which is a row that names nothing, in whichever file, rather than
    one in the wrong file. A decision on the disk that does not read -- not UTF-8, say -- is not
    gone: it binds every product, and its row is the root's."""
    side: list = []

    def misplaced(row: dict) -> str | None:
        if row.get("file", ANNOTATIONS) == ANNOTATIONS:
            return None
        if not side:
            side.append(_branches.disk_side(root, arts))
        path = str(row["path"]).replace("\\", "/")
        if _branches.is_decision(path) and not (root / path).is_file():
            return None
        home = _branches.annotation_home(path, side[0])
        return None if home == row["file"] else home
    return misplaced


def load_scan(registry: dict, project: dict) -> dict:
    """The scan of `artifacts.load_scan`, and from `RULES_FOLDER_SINCE` pinned, or no version that
    reads, `regole/` at the root out of it (`skip_root`): the rules a project moved out of
    `AGENTS.md`, plain text; from `CLAUDE_IMPORT_SINCE`, `CLAUDE.md` at the root too; from
    `EFFECT_TEXT_SINCE`, `_in-attesa/` too, the effects a join left waiting; from
    `HARNESS_FILES_SINCE`, `AGENTS.override.md` at any depth. Every script of the
    framework reads the scan through here -- the to-do, `work.py`, the exchange, the digest,
    `migrate.py` --, so that they read one tree."""
    scan = _artifacts.load_scan(registry, project)
    if rules_hold(project, RULES_FOLDER_SINCE):
        scan["skip_root"] = frozenset({RULES_FOLDER})
    # From `CLAUDE_IMPORT_SINCE` pinned `AG003` asks a `CLAUDE.md` at the root to import
    # `AGENTS.md`, a line with no front matter: read as a document it would be an `FM001`, an
    # error, for following the warning. It is Claude Code's configuration, as `.claude/` is, and
    # the strict profiles guard it as they guard `AGENTS.md` (`authority.claude_files`).
    if rules_hold(project, CLAUDE_IMPORT_SINCE):
        scan["skip_root_files"] = frozenset({"CLAUDE.md"})
    # From `EFFECT_TEXT_SINCE` the effects a join left waiting, plain text as `_filoni/` is.
    if rules_hold(project, EFFECT_TEXT_SINCE):
        scan["skip_root"] = frozenset({*scan.get("skip_root", ()), _effects.PENDING})
    # From `HARNESS_FILES_SINCE` the file Codex and pi read in the place of a folder's `AGENTS.md`,
    # at any depth (`skip_files` is a name wherever it is): `AG004` asks to remove it, and read as
    # a document it would be an `FM001`, an error, on top of the warning.
    if rules_hold(project, HARNESS_FILES_SINCE):
        scan["skip_files"] = {*scan["skip_files"], HARNESS_OVERRIDE}
    return scan


def load_config(project: dict) -> tuple[dict, int]:
    """Framework defaults, overlaid with the project's own `framework.yaml`."""
    base = read_yaml_file(CHECKS)
    checks: dict[str, dict] = {}
    for code, spec in (base.get("checks") or {}).items():
        spec = dict(spec or {})
        spec["level"] = normalize_level(spec.get("level", "warn"), code, catalog=True)
        if spec["level"] != RETIRED and spec.get("retired_in") \
                and rules_hold(project, str(spec["retired_in"])):
            spec["level"] = RETIRED      # retired by the version pinned, as `RETIRED` says
        checks[code] = spec

    stale_days = int(project.get("stale_days", base.get("stale_days", 90)))
    for code, override in (project.get("checks") or {}).items():
        if not isinstance(override, dict):     # `LC002: error` is the short form
            override = {"level": override}
        override = dict(override)
        if "level" in override:
            override["level"] = normalize_level(override["level"], code)
        if code not in checks:
            sys.exit(f"framework.yaml overrides {code!r}, which is not a check this "
                     "validator knows. A typo here switches nothing on, silently. "
                     "Run --list-checks for the catalog.")
        if checks[code]["level"] == RETIRED:
            since = checks[code].get("retired_in", "an earlier version")
            declared, gone = semver(project.get("framework_version")), semver(since)
            if RULES_VERSION is not None:
                # READ BY THE RULES OF ANOTHER VERSION, FOR `--adopt`. The rules follow the
                # version given, this refusal does not: it is about the line the project wrote,
                # which `migrate.py` files under GONE and `--adopt` removes with the number --
                # stopping here would leave the comparison nothing to compare.
                print(f"framework-data-ai: framework.yaml pins {code!r}, retired in {since}. "
                      f"Read by the rules of {RULES_VERSION}, the line is ignored, and "
                      "`migrate.py --adopt` removes it.", file=sys.stderr)
                continue
            if declared and gone and declared < gone:
                # NOT WRONG YET. A project that still declares the version before the one
                # that retired the code wrote the line when it was right, and a machine whose
                # validator is newer than the pin -- the normal state between a plugin updated
                # and the adoption -- reads it here; `migrate.py`, which reads by the rules of
                # the version of arrival, takes the branch above. The line switches nothing on,
                # which is said on stderr rather than in a finding, and `--adopt` removes it
                # with the number. Once the project declares the version that retired the
                # code, the same line stops the run below.
                print(f"framework-data-ai: framework.yaml pins {code!r}, retired in {since}. "
                      f"This repository declares {project.get('framework_version')}, so the "
                      "line is ignored until it adopts, and `migrate.py --adopt` removes it.",
                      file=sys.stderr)
                continue
            refuse(f"framework.yaml overrides {code!r}, which was retired in {since}: nothing "
                   "emits it and no level brings it back. Remove the line; the catalog says "
                   "what took its place, and `migrate.py --adopt` would have removed it with "
                   "the number. Nothing was checked.")
        checks[code] = {**checks[code], **override}
    return checks, stale_days






# ─────────────────────────────────────────────────────────────────────────────
# Checks

def check_front_matter(a: Artifact, registry: dict, report: Report) -> None:
    # The registry decides what is a known type, not the filesystem. Building a path out of
    # the declared value and asking whether it exists is how `artifact_type: ../../..` in a
    # front matter turns into a schema lookup somewhere else entirely. The `.exists()` stays
    # for the case the registry names a type whose schema was never generated.
    t = a.type
    schema_file = SCHEMA_DIR / t / "v1.json" if t and t in registry["types"] else None

    if schema_file is None or not schema_file.exists():
        declared = a.meta.get("artifact_type")
        report.add("FM003", a.rel,
                   f"artifact_type {declared!r} has no schema in the registry: new "
                   "template, or a typo? Until it is known, no type specific check runs "
                   "on this file.")
        return

    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(jsonify(a.meta)),
                    key=lambda e: list(e.path))
    for e in errors:
        where = "/".join(map(str, e.path)) or "front matter"
        report.add("FM002", a.rel, f"{where}: {e.message}")


def one_edit_apart(a: str, b: str) -> bool:
    """Whether two keys differ by a single letter: one substituted, added or removed."""
    if a == b:
        return False
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long = (a, b) if len(a) < len(b) else (b, a)
    i = 0
    while i < len(short) and short[i] == long[i]:
        i += 1
    return short[i:] == long[i + 1:]


def check_key_typos(arts: list[Artifact], registry: dict, report: Report) -> None:
    """A front matter key one letter away from one that is read.

    Declaring a field types its value and not its name. No type here closes
    `additionalProperties`, because real front matter carries `approvers`, `classification`,
    `icg` and others nobody should have to enumerate -- so `supercedes:` is an unknown field,
    and an unknown field is silence: the document validates, the checks that read
    `supersedes` see nothing, and what the writer meant to say is in the file and has no
    effect. That is the flattering failure in its purest form, because the line is there and
    looks right.

    The vocabulary is not a list kept somewhere. It is the schema's own properties, plus the
    fields every artifact has, plus every key at least two documents of the same type in this
    repository already use -- which is what makes it work in both directions: a typo in a
    repository with nineteen decisions stands beside eighteen correct spellings, and a
    repository with one decision falls back to the schema.
    """
    known_by_type: dict[str, set[str]] = {}
    seen: dict[str, Counter] = {}
    for a in arts:
        if not a.type or a.type not in registry["types"]:
            continue
        seen.setdefault(a.type, Counter()).update(k for k in a.meta if isinstance(k, str))
    # THE VOCABULARY IS THE FRAMEWORK'S AND NOT ONE TYPE'S. `products` is declared on the
    # manifest and not on a decision, so with one decision in the repository `product:` was
    # one edit from nothing and went unreported -- in the framework that renamed that exact
    # field once, for this exact reason. A name this framework reads anywhere is a name a
    # typo can be measured against.
    everywhere = set(registry["base_required"])
    for other in registry["types"]:
        f = SCHEMA_DIR / other / "v1.json"
        if f.exists():
            everywhere |= set(json.loads(f.read_text(encoding="utf-8"))
                              .get("properties", {}))

    for t, spec in registry["types"].items():
        schema_file = SCHEMA_DIR / t / "v1.json"
        props = set(everywhere)
        if schema_file.exists():
            props |= set(json.loads(schema_file.read_text(encoding="utf-8"))
                         .get("properties", {}))
        # THE FREQUENCY HALF CANNOT WHITELIST A TYPO, which it did: a key used twice was
        # vocabulary, so `supercedes` written in two decisions became legal and both went
        # quiet -- and a typo somebody copies is more likely than one somebody makes once.
        # A key that already looks like a declared field is never learned from repetition,
        # whatever it costs the writer who genuinely wanted `owner` beside `owners`.
        declared = props | set(registry["base_required"])
        learned = {k for k, n in seen.get(t, Counter()).items() if n > 1
                   and not any(one_edit_apart(k.lower(), d.lower()) or k.lower() == d.lower()
                               for d in declared if d != k)}
        known_by_type[t] = declared | learned

    for a in arts:
        if not a.type or a.type not in known_by_type:
            continue
        known = known_by_type[a.type]
        for key in a.meta:
            if not isinstance(key, str) or key in known:
                continue
            lower = key.lower()
            near = sorted(k for k in known
                          if k.lower() == lower or one_edit_apart(lower, k.lower()))
            if not near or len(key) < 3:
                continue
            report.add("FM006", a.rel,
                       f"{key!r} is one letter from {', '.join(map(repr, near))}, which "
                       "something reads, and nothing reads this. An unknown key does not "
                       "fail: the document validates, the checks looking for the real field "
                       "find nothing, and the line sits there looking right. Either it is "
                       "the field next to it spelled wrong, or it is yours and it needs a "
                       "name that cannot be read as that one.")


def check_sections(a: Artifact, registry: dict, report: Report) -> None:
    wanted = (registry["types"].get(a.type) or {}).get("sections") or []
    if not wanted:
        return
    found = set(SECTION_MARK.findall(a.body))
    for sid in wanted:
        if sid not in found:
            report.add("SEC001", a.rel,
                       f"mandatory section {sid!r} not found. It is looked up by its "
                       f"marker, `<!-- section: {sid} -->`, not by the heading: if you "
                       "reworded the title the marker should still be above it.")


def check_placeholders(a: Artifact, registry: dict, report: Report) -> None:
    """A field still holding the value the template shipped with.

    The schemas reject the two `enforced` sentinels, and that is as far as they reach: they
    reject a plain string in a required field, and the fields this actually happens to are
    not that. `owners` is a list, so `[NAME]` clears its `minItems`. `created` carries no
    format on purpose, so `YYYY-MM-DD HH:MM` clears it too. `derives_from: [PRB-NNN]` is
    not something `REF001` can report, because `PRB-NNN` never matched the identifier
    pattern that check resolves against. A `verified_code: {backend: COMMIT_HASH}` sits
    inside a map, where the value rule is the map's and not `non_placeholder`.

    So the whole day one set copied out of `templates/` validates, and the registry says
    two lines above its own list what that costs: a placeholder that reaches a real
    repository reads as a real value to anything that does not know the template. `owners`
    names somebody to ask, `derives_from` names a document that exists, and neither is
    true.

    It cannot be fixed in the schemas. Every template ships `owners: [NAME]`, and the
    templates have to validate against their own schemas -- they are the thing people copy,
    and one that fails the check it teaches is worse than a permissive pattern. So this is
    a check on repositories, where `templates/` is not looked at anyway.

    At `warn`, and deliberately: a half filled scaffold is a normal state to be in for an
    hour. It is the state nobody comes back to that costs, and a warning is what says so.

    `last_review` is left to `LC004`, which already reports the same value and says more
    about it. Two findings on one field is how both get skimmed.
    """
    sentinels = set(registry["placeholders"]["enforced"])
    sentinels |= set(registry["placeholders"].get("other") or [])
    # `NNN` reaches a front matter attached to a prefix, never on its own: the templates
    # carry `derives_from: [PRB-NNN]` and `id: DEC-NNN`, and matching the bare sentinel
    # found neither. Built from the registry's own prefixes rather than from any `-NNN`,
    # which is the same shape the generated schemas already allow as a map key.
    unfilled_id = re.compile(r"^(?:%s)-NNN$" % "|".join(registry["id_prefixes"]))

    def walk(value, where: str) -> None:
        if isinstance(value, str):
            v = value.strip()
            if v in sentinels or unfilled_id.match(v):
                report.add("FM004", a.rel,
                           f"{where} is still the template's {v!r}. In a repository that "
                           "reads as a filled field to anything that did not copy the "
                           "template: a person to ask, a date, a document that exists. "
                           "Fill it, or delete the field if it does not apply here.")
        elif isinstance(value, dict):
            for k, v in value.items():
                walk(v, f"{where}/{k}")
        elif isinstance(value, list):
            for i, v in enumerate(value):
                walk(v, f"{where}[{i}]")

    for field, value in a.meta.items():
        if field == "last_review":
            continue
        walk(value, str(field))


MOMENT_FORMATS = ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M",
                  "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S",
                  "%Y-%m-%d",
                  # With an offset, which is what `attest.py` writes from 4.0.0. `+02:00`,
                  # `+0200` and `Z` all parse. Without seconds the value is not a YAML
                  # timestamp and arrives as a string, which is why the forms are listed.
                  "%Y-%m-%d %H:%M %z", "%Y-%m-%dT%H:%M%z", "%Y-%m-%d %H:%M%z",
                  "%Y-%m-%d %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S%z")


def parse_moment(v) -> datetime | None:
    """An instant, or None if it is not one.

    YAML returns three different types for the same field: `2026-07-29` is a date,
    `2026-07-29 14:30:00` is a datetime, `2026-07-29 14:30` stays a string because
    without seconds it is not a valid YAML timestamp. All three are legitimate.

    No truncation: `2026-07-29 HH:MM` is a half filled field, and letting it pass for
    midnight would turn it into a document reviewed today.

    AN OFFSET MAKES THE VALUE AN INSTANT; WITHOUT ONE IT IS A WALL CLOCK READING. Both come
    back from here as they are, aware or naive, and which clock a naive value was read on is
    `as_instant`'s question, answered from the commit that carries the line. A `datetime`
    with `tzinfo` is what YAML returns for `2026-07-29 14:30:00 +02:00`, and what the
    format list above returns for the same value without seconds.
    """
    if isinstance(v, datetime):        # before date: it is a subclass of it
        return v
    if isinstance(v, date):
        return datetime(v.year, v.month, v.day)
    if isinstance(v, str):
        for fmt in MOMENT_FORMATS:
            try:
                return datetime.strptime(v.strip(), fmt)
            except ValueError:
                continue
    return None


def check_lifecycle(a: Artifact, stale_days: int, now: datetime, report: Report,
                    by_join=None) -> None:
    lc = a.meta.get("lifecycle")
    if lc == "living":
        raw = a.meta.get("last_review")
        lr = parse_moment(raw)
        if lr is None and raw not in (None, "", []):
            report.add("LC004", a.rel,
                       f"last_review is {raw!r}, which is not an instant: expected "
                       "'YYYY-MM-DD', 'YYYY-MM-DD HH:MM' or 'YYYY-MM-DD HH:MM +HH:MM'. While "
                       "it stays like this the document never counts as reviewed.")
        elif lr is None:
            # Where a join waits for no reading, a document born in a join, or on a branch of the
            # mode, owes no stamp: `LC009` reminds of it instead. None everywhere else.
            if by_join is None or not by_join(a.rel.replace("\\", "/")):
                report.add("LC001", a.rel,
                           "a living document needs last_review: without it there is no way "
                           "to notice it has gone stale")
        else:
            # `LC002` asks how old, not which minute. A value carrying an offset is folded
            # onto this machine's clock rather than resolved against a commit: hours do not
            # change a count of days, and this runs before any history is read.
            local = lr.astimezone().replace(tzinfo=None) if lr.tzinfo is not None else lr
            age = (now - local).days
            if age > stale_days:
                report.add("LC002", a.rel,
                           f"living document not reviewed for {age} days (threshold "
                           f"{stale_days}). A stale living document is worse than an "
                           "absent one: it gets read as current.")
    elif lc == "immutable":
        carried = [f for f in ATTESTATION_FIELDS if a.meta.get(f) is not None]
        if carried:
            named = " or ".join(f"`{f}`" for f in carried)
            report.add("LC003", a.rel,
                       f"an immutable has no {named}: it is not reviewed, it is superseded")


# ─────────────────────────────────────────────────────────────────────────────
# Attestations, and the history behind each one
#
# `last_review` is a claim that a person read a living document and found it still true, and
# no check can verify a reading. What the history can verify is the shape a false claim takes,
# and there are three of them, each with a check: an instant that cannot be true because the
# line carrying it did not exist yet (`LC007`); text that changed after the instant that
# attests it (`LC006`); and a stamp with no sentence saying what was read, or the same
# sentence pasted onto several documents at once (`LC008`). All three read the same thing --
# which commit wrote which line -- so it is read once, here, and handed to each.

ATTESTATION_FIELDS = ("last_review", "review_scope")
ATTESTATION_KEY = re.compile(r"""^["']?(last_review|review_scope)["']?\s*:""")
REVIEW_KEY = re.compile(r"""^["']?last_review["']?\s*:""")
# A `review_scope:` line whose value is empty or a block scalar indicator (`>-`, `|`): only
# then do the indented lines that follow belong to the note. After a plain value -- and always
# after `last_review`, which is one scalar -- an indented line is a comment or a hand written
# continuation, and both are text.
BLOCK_SCALAR = re.compile(r"""^["']?review_scope["']?\s*:\s*(?:[>|][-+0-9]*)?\s*(?:#.*)?$""")


def _front_matter_lines(text: str) -> tuple[int, int]:
    """The lines of `text` that are front matter, as a half open range of 0-based indices.

    A bare `.yaml` artifact is front matter throughout; a document without any has an
    empty range, so nothing in it can be an attestation line.
    """
    raw, _, error = _artifacts.split_front_matter(text)      # the one split (4.20.0)
    if error:
        return 0, 0
    if text.startswith("---\n"):
        return 1, raw.count("\n") + 2
    return 0, text.count("\n") + 1


def split_attestation(text: str) -> tuple[str, str]:
    """The document without its attestation block, and the block on its own.

    THE BLOCK IS STRUCTURAL AND NOT A COMMENT. It is the front matter lines that open with
    `last_review:` or `review_scope:`, plus the indented or blank lines that continue them, up
    to the next line at column zero. Everything else is attested text, YAML comments included.
    A comment beside the stamp used to be where people wrote what a reading had covered, and
    editing it after the reading is an edit to text nobody reread -- the check cannot tell a
    comment that describes the reading from one that describes the document, and it does not
    try. `review_scope` is where that sentence goes now, and the two fields are the only thing
    a reading may write without the write counting as a change.
    """
    lines = text.split("\n")
    lo, hi = _front_matter_lines(text)
    inside = {i for start, end in attestation_spans(lines, lo, hi) for i in range(start, end)}
    kept = [line for i, line in enumerate(lines) if i not in inside]
    return "\n".join(kept), "\n".join(lines[i] for i in sorted(inside))


def attested_text(text: str, rel: str) -> str:
    """What a reading of `rel` vouches for: the document without its attestation block, and
    without the body of the regions `--emit-index` writes into that file.

    A GENERATED REGION IS CHECKED, NOT READ. Its content is derived from the other registers
    and `--emit-index --check` says whether it is what they derive to; a person attesting the
    file vouches for the prose around it. Counted as text, the union at the root changed
    whenever any register gained an entry, and every such change made the root `OPEN.md` owe
    a reading of lines nobody wrote -- on one branch at a time that is noise, and on several
    branches it is a conflict in the one file all of them touch, followed by a reattestation
    of the largest document in the repository after every merge.

    ONLY THE REGIONS THE GENERATOR OWNS, IN THE FILE WHERE IT WRITES THEM, AND ONLY WHERE A
    CHECK STANDS IN FOR THE READING. The markers accept any name, and `--check` passes over a
    name it does not produce: excluding every marked region would let text written by hand
    between two markers with an invented name leave `LC006`, `PR005` and `attest.py`'s refusal
    at once. A region with another name, the union's markers copied into a product's register,
    or a root `OPEN.md` that is not an open register -- the generator writes nothing into it --
    stays attested text. The markers themselves stay too: removing them is an edit. And what
    stands in for the reading is `GEN001`, on every run, which compares the region with what
    the registers derive to; `--emit-index --check` alone runs only where somebody asks for it.
    """
    kept, _ = split_attestation(text)
    owned = GENERATED_REGIONS.get(rel.replace("\\", "/"))
    if not owned:
        return kept
    kind, names = owned
    lo, hi = _front_matter_lines(text)
    if not any(re.match(rf"""^artifact_type:\s*["']?{re.escape(kind)}["']?\s*(#.*)?$""", line)
               for line in text.split("\n")[lo:hi]):
        return kept
    return REGION.sub(lambda m: m.group("open") + m.group("close")
                      if m.group("name") in names else m.group(0), kept)


def attestation_spans(lines: list[str], lo: int, hi: int) -> list[tuple[int, int]]:
    """The half open index ranges of the attestation block, inside lines `lo:hi`.

    One range per key. `last_review` is one line, always: it is a scalar, and an indented
    line under it is a YAML comment, which is text. `review_scope` takes its indented and
    blank lines only when its own line opens a block scalar or carries no value, because
    that is what `attest.py` writes and the only case where the lines below are the note; a
    `#` inside a block scalar is content, and is the note's. `attest.py` uses the same ranges
    to replace the block, so the two cannot disagree about where it ends.
    """
    spans = []
    i = lo
    while i < hi:
        if ATTESTATION_KEY.match(lines[i]):
            start = i
            i += 1
            if BLOCK_SCALAR.match(lines[start]):
                while i < hi and (not lines[i].strip() or lines[i][0] in " \t"):
                    i += 1
            spans.append((start, i))
            continue
        i += 1
    return spans


def _review_line(text: str) -> int | None:
    """The 1-based line carrying `last_review:` at column zero of the front matter."""
    lines = text.split("\n")
    lo, hi = _front_matter_lines(text)
    for i in range(lo, hi):
        if REVIEW_KEY.match(lines[i]):
            return i + 1
    return None


def _git(args: list[str], cwd: Path, plain: bool = False) -> subprocess.CompletedProcess | None:
    """git, or None when there is no answer to be had. Never an exception and never a guess.
    `plain`: the call reads names, by `PLAIN_NAMES_SINCE`."""
    options, decoding = plain_git(plain)
    try:
        return subprocess.run(["git", "-C", str(cwd), *options, *args], capture_output=True,
                              text=True, timeout=30, **decoding)
    except (OSError, subprocess.SubprocessError):
        return None


def refuse(message: str) -> None:
    """Stop before reporting anything, with the exit code that means "not run".

    2 AND NOT 1. Exit 1 is the validator's verdict that a repository has errors, and a caller
    reading the code alone -- a CI job, `migrate.py` -- has to tell "this repository is wrong"
    from "nothing was checked". The strict profiles already use 2 for an invocation they
    cannot act on, and this is the same claim. Stdout stays empty on purpose: a partial JSON
    would be parsed.
    """
    print(f"framework-data-ai: {message}", file=sys.stderr)
    sys.exit(2)


# THE GUARD'S MARK IN CODEX (the plugin's 4.23.0). Codex 0.179.0 runs no hook of a plugin updated
# since the person last trusted its hooks, and the session goes on without the write guard. So in
# Codex a command of the framework that writes -- each says which of its actions, once it has
# read its arguments -- refuses where the guard has left no mark of its session in the last five
# minutes (`hooks/harness.py`, `mark_refusal`). Claude Code and pi have no such check. A rule
# against a mistake: it says the guard is off, it does not stop whoever goes round it.
_HARNESS_PROFILE: list = []


def guard_mark_refusal(action: str, env=None) -> str | None:
    """Why `action`, a command of the framework that writes, refuses here; `None` where it may
    write. Where the profile of the harness does not load from this checkout, a session that shows
    Codex -- its variable, or its declaration -- refuses, and any other goes on: a copy of the
    scripts without the hooks is no reason to stop a session of Claude Code."""
    env = os.environ if env is None else env
    try:
        if not _HARNESS_PROFILE:
            spec = importlib.util.spec_from_file_location("framework_data_ai_harness",
                                                          FRAMEWORK / "hooks" / "harness.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            _HARNESS_PROFILE.append(module)
        harness = _HARNESS_PROFILE[0]
    except Exception as e:      # noqa: BLE001 -- a checkout without it, or one it cannot read
        if (env.get("CODEX_THREAD_ID") or "").strip() \
                or (env.get("FRAMEWORK_DATA_AI_HARNESS") or "").strip() == "codex":
            return (f"{action} writes, and the profile of the harness, hooks/harness.py, does not "
                    f"load from {FRAMEWORK} ({type(e).__name__}: {e}): in Codex a command that "
                    "writes looks there for the mark of the framework's guard. Nothing was "
                    "written.")
        return None
    return harness.mark_refusal(env, action)


def refuse_without_guard_mark(action: str, env=None) -> None:
    """`refuse` with `guard_mark_refusal`'s reason, where there is one."""
    why = guard_mark_refusal(action, env)
    if why:
        refuse(why)


# WHAT A PROCESS KEEPS OF THE HISTORY, ACROSS VALIDATOR RUNS (4.22.1). `work.py` runs the
# validator in its own process (`run`), twenty times in a join of ten threads, and each run asked
# git again what the last one had: the line of `last_review` of each document blamed, the commit
# that last changed each text. Kept by what decides each answer, never by a name that can move --
# a ref, HEAD, `start` as written --, and only what was answered: a refusal exits. A long process
# lets them go at `KEPT_IN_PROCESS` entries, all at once.
KEPT_IN_PROCESS = 200_000
_BLAMES: dict[tuple, tuple] = {}
_TEXT_CHANGES: dict[tuple, "tuple[str, datetime, str] | None"] = {}


def _object_id(data: bytes, like: str) -> str:
    """The object git would name `data` as a file, in the hash of the object id `like`."""
    digest = hashlib.sha256 if len(like) == 64 else hashlib.sha1
    return digest(b"blob %d\0" % len(data) + data).hexdigest()


@dataclass
class Repository:
    """What the checks on attestations read out of git, once per run.

    NONE OF IT IS OPTIONAL INSIDE A REPOSITORY. A history that cannot be read is a run that
    must not report, and `refuse` says so with exit 2 and the command that repairs it. A
    shallow clone is the case that produced the rule: `actions/checkout` clones one commit
    unless told otherwise, and in that clone every attestation is on a line whose commit is
    absent. Reading that as "nothing to compare" would make the checks below pass exactly
    where they run for everybody, and say nothing about it.

    OUTSIDE ANY REPOSITORY THERE IS NOTHING TO FETCH, so `open` returns None and the checks
    treat every line as not committed: `LC007` compares with the clock, `LC006` and the
    history half of `LC008` do not run, and the report says so in a line rather than in a
    finding. That is a project distributed as an archive, and unverifiable is not violated.

    ONE `git log` FOR THE COMMITS AND ONE `git cat-file --batch` FOR THE CONTENTS. A
    subprocess per question is the check paying for itself in seconds on every run, and a
    slow check is one somebody moves out of the loop that runs it. The exception is
    `git blame`, which has no batch form and runs once per attested line: about 20 ms each,
    measured on a repository of 150 commits, and it is the price of asking which commit wrote
    a line rather than which commit last touched a file. The two answers differ whenever a
    file is edited after its stamp, which is the ordinary case.
    """
    root: Path
    prefix: str
    in_head: set[str]                    # files under the root that HEAD holds, root-relative
    has_head: bool
    tip: str = "HEAD"                    # where the history is read from: the main line, for the to-do
    plain: bool = False                  # names read as they are (`PLAIN_NAMES_SINCE`), by the pin
    endings: bool = False                # line endings read as a file's (`LINE_ENDINGS_SINCE`)
    _commits: dict[str, list[tuple[str, datetime]]] | None = None
    _parents: dict[str, list[str]] = field(default_factory=dict)
    _when: dict[str, datetime] = field(default_factory=dict)
    _touching: dict[str, set[str]] = field(default_factory=dict)
    _batch: subprocess.Popen | None = None
    _check: subprocess.Popen | None = None
    _blobs: dict[str, str | None] = field(default_factory=dict)
    _oids: dict[str, str | None] = field(default_factory=dict)
    _folders: dict[str, bool] = field(default_factory=dict)
    _head: str | None = None             # what `tip` names, once asked (`head`)
    _head_known: bool = False
    _revs: dict[str, str | None] = field(default_factory=dict)   # a `rev` blamed at, resolved
    _dirs: tuple[Path, str] | None = None    # the worktree's git folder, the common one (`_git_dirs`)
    _dirs_read: bool = False
    _moved: bool = False                 # this process committed with the instance open (`moved`)

    @classmethod
    def open(cls, root: Path, tip: str = "HEAD", plain: bool = False,
             endings: bool = False) -> "Repository | None":
        where = _git(["rev-parse", "--show-prefix"], root, plain)
        if where is None or where.returncode != 0:
            return None                      # not inside a repository: nothing to read
        prefix = where.stdout.strip()
        shallow = _git(["rev-parse", "--is-shallow-repository"], root)
        if shallow is not None and shallow.returncode == 0 and shallow.stdout.strip() == "true":
            refuse(f"{root} is a shallow clone, and the checks on `last_review` read the "
                   "commit behind every attestation. Fetch the full history first: "
                   "`git fetch --unshallow` here; in CI, `fetch-depth: 0` on actions/checkout, "
                   "`GIT_DEPTH: 0` on GitLab, `fetchDepth: 0` on Azure Pipelines. Nothing was "
                   "checked.")
        # THE FILES HEAD HOLDS, AND NOT THE INDEX. A file added and not yet committed is in
        # `git ls-files` and has no line in any commit, so `git blame` on it fails: every one of
        # its lines is simply not committed, which is what the clock is for. A repository with
        # no commit yet is the same state for every file -- the first documented set, written
        # in an afternoon -- and has a history that is empty rather than unreadable.
        head = _git(["rev-parse", "--verify", "-q", tip], root)
        has_head = head is not None and head.returncode == 0
        in_head: set[str] = set()
        if has_head:
            tree = _git(["ls-tree", "-r", "-z", "--name-only", "--full-tree", tip], root, plain)
            if tree is None or tree.returncode != 0:
                refuse(f"{root} is inside a repository whose HEAD could not be read: "
                       f"{_last_line(tree)}. Nothing was checked.")
            in_head = {p[len(prefix):] for p in tree.stdout.split("\0")
                       if p and p.startswith(prefix)}
        return cls(root, prefix, in_head, has_head, tip, plain, endings)

    def is_tracked(self, rel: str) -> bool:
        """Whether HEAD holds a version of `rel`: the condition for a line to have a commit."""
        return rel in self.in_head

    @property
    def commits(self) -> dict[str, list[tuple[str, datetime]]]:
        """Every path in the history with the commits that touched it, read when first asked.

        One `git log` for the whole history, and only when a check needs it: a run with no
        attested document, or one that only regenerates the indices, does not pay for it.

        `--cc`, OR A MERGE TOUCHES NOTHING. Without it `git log --name-only` lists no file for
        a merge commit, so text written while resolving a conflict -- or the combination of two
        sides that both changed a document -- belonged to no commit, and the walk below went
        past it to an older one on either side. With it a merge lists the files that differ
        from every one of its parents, which is exactly the set the merge itself produced; a
        file taken whole from one side is that side's and is not listed. The parents are read
        in the same pass, because the walk has to compare a merge with each of them.
        """
        if self._commits is None:
            commits: dict[str, list[tuple[str, datetime]]] = {}
            if self.has_head:
                log = _git(["log", "--format=%x00%H%x00%aI%x00%P", "--cc", "--name-only",
                            "--no-renames", self.tip], self.root, self.plain)
                if log is None or log.returncode != 0:
                    refuse(f"{self.root} is inside a repository whose history could not be "
                           f"read: {_last_line(log)}. Nothing was checked.")
                sha = when = ""
                for line in log.stdout.split("\n"):   # not at U+2028, which a name may hold
                    if line.startswith("\x00"):
                        _, sha, when, parents = line.split("\x00")
                        self._parents[sha] = parents.split()
                        self._when[sha] = datetime.fromisoformat(when)
                        continue
                    path = line.strip()
                    if path:
                        commits.setdefault(path, []).append((sha, datetime.fromisoformat(when)))
            self._commits = commits
        return self._commits

    def touching(self, rel: str) -> set[str]:
        """The commits the history lists for `rel`, as a set: the walk asks it at every step."""
        key = self.prefix + rel
        if key not in self._touching:
            self._touching[key] = {sha for sha, _ in self.commits.get(key, [])}
        return self._touching[key]

    def when(self, sha: str) -> datetime:
        """The author instant of a commit the history listed."""
        self.commits
        return self._when[sha]

    def head(self) -> str | None:
        """The commit `tip` names, asked of git once an instance (4.22.1).

        `last_text_change` asks it of every document it reads, and a join's validator runs read
        about four hundred documents each: 8,754 `git rev-parse` on the join of ten threads of
        `tests/timing/`, every one on the same tip. What it names moves only where this process
        commits with the instance open, and the one place that does, `attest.commit_attestations`,
        says so with `moved`. A call git gave no answer to is not kept: the next one asks again,
        as every call did."""
        if not self._head_known:
            r = _git(["rev-parse", "--verify", "-q", self.tip], self.root)
            if r is None:
                return None
            self._head = r.stdout.strip() if r.returncode == 0 else None
            self._head_known = True
        return self._head

    def moved(self) -> None:
        """This process has just committed with the instance open: `head` and a `rev` asked
        again, and nothing blamed on the working tree from here is kept (`blame`), since the
        history this instance read is no longer the one HEAD has."""
        self._head_known = False
        self._revs.clear()
        self._moved = True

    def _git_dirs(self) -> tuple[Path, str] | None:
        """This worktree's git folder and the repository's common one, asked once an instance and
        only by what is kept across validator runs (`last_text_change`, `blame`): one process, where
        `head` took one for each document. None where git does not say."""
        if not self._dirs_read:
            self._dirs_read = True
            r = _git(["rev-parse", "--git-dir", "--git-common-dir"], self.root)
            lines = r.stdout.split("\n") if r is not None and r.returncode == 0 else []
            if len(lines) == 3 and lines[0] and lines[1] and not lines[2]:
                where = os.path.abspath(self.root)
                self._dirs = (Path(os.path.join(where, lines[0])),
                              os.path.normpath(os.path.join(where, lines[1])))
        return self._dirs

    def common_dir(self) -> str | None:
        """The repository every worktree of it shares, as git names it: one key of what is kept."""
        dirs = self._git_dirs()
        return dirs[1] if dirs is not None else None

    def in_history(self, sha: str) -> bool:
        """Whether the history this instance read from `tip` holds the commit `sha`."""
        self.commits
        return sha in self._parents

    def resolved(self, rev: str) -> str | None:
        """The object `rev` names, asked once an instance; `tip` is `head`'s."""
        if rev == self.tip:
            return self.head()
        if rev not in self._revs:
            r = _git(["rev-parse", "--verify", "-q", f"{rev}^{{commit}}"], self.root)
            if r is None:
                return None
            self._revs[rev] = r.stdout.strip() if r.returncode == 0 else None
        return self._revs[rev]

    def commits_of(self, rel: str) -> list[tuple[str, datetime]]:
        """The commits touching `rel`, newest first, each with its author instant."""
        return self.commits.get(self.prefix + rel, [])

    def parents_of(self, sha: str) -> list[str]:
        """The parents of a commit the history above listed: two or more for a merge."""
        self.commits
        return self._parents.get(sha, [])

    def dirty(self) -> set[str]:
        """Paths under the root with uncommitted changes, relative to the root."""
        status = _git(["status", "--porcelain", "--", "."], self.root, self.plain)
        out = set()
        if status is not None and status.returncode == 0:
            for line in status.stdout.split("\n"):
                name = line[3:].strip().strip('"')
                if name.startswith(self.prefix):
                    out.add(name[len(self.prefix):])
        return out

    def blame(self, rel: str, line: int,
              rev: str | None = None) -> tuple[str | None, datetime | None, datetime | None, bool]:
        """`_blame`, kept for the process (4.22.1): a join runs the validator twenty times in
        one process, and each run blamed the line of `last_review` of every attested document
        again -- 4,473 `git blame` on the join of ten threads of `tests/timing/` --, most of them
        on files nothing had touched in between. What is kept is keyed by what decides the
        answer (`_blame_key`); a call with no key runs as before."""
        key = self._blame_key(rel, line, rev)
        if key is not None:
            found = _BLAMES.get(key)
            if found is not None:
                return found
        found = self._blame(rel, line, rev)
        if key is not None:
            if len(_BLAMES) >= KEPT_IN_PROCESS:
                _BLAMES.clear()
            _BLAMES[key] = found
        return found

    def _blame_key(self, rel: str, line: int, rev: str | None) -> tuple | None:
        """What decides `git blame -w -M -L line,line` of `rel`, or None where it is not known.

        AT A COMMIT, THE COMMIT: `rev` resolved, whose history never changes. ON THE WORKING TREE,
        what git reads there: the commit where git starts to give the file's lines out (`_reached`),
        whose history never changes either, the object HEAD holds for the file, and the bytes of
        the file on the disk, where a line not yet committed or changed only there is: what is not
        committed is what differs between the two. HEAD's history is the one this instance read
        only where `tip` is HEAD and no commit was made since (`moved`), and a file HEAD does not
        hold is blamed against the index: not kept. A MERGE IN PROGRESS adds its other side to
        what git blames the working tree against (`MERGE_HEAD`), after HEAD, and git gives the
        whole file to the first of them that holds the same object: so where the bytes on the
        disk are HEAD's object, the answer is the one without the merge, and kept as that one --
        a join validates its branch between each merge and its commit, on files the merge did
        not touch --; where they are not, nothing is kept. Beside these, the repository
        (`common_dir`), the folder of the documentation, the path, the line and `plain`, which
        changes how git is asked."""
        dirs = self._git_dirs()
        if dirs is None:
            return None
        here, common = dirs
        if rev is not None:
            sha = self.resolved(rev)
            return (common, self.prefix, rel, line, self.plain, "at", sha) if sha else None
        if self.tip != "HEAD" or self._moved or not self.has_head or not self.is_tracked(rel):
            return None
        try:
            data = (self.root / rel).read_bytes()
        except OSError:
            return None
        held = self.oid("HEAD", rel)
        if (here / "MERGE_HEAD").exists() and (held is None or held != _object_id(data, held)):
            return None
        reached = self._reached(rel)
        if reached is None:
            return None
        return (common, self.prefix, rel, line, self.plain, "tree", reached, held,
                hashlib.blake2b(data, digest_size=20).digest())

    def _reached(self, rel: str) -> str | None:
        """The first commit, back from HEAD, that the history lists for `rel`: up to it git's blame
        passes the whole file on, from a commit that does not change it to its parent, and at a
        merge that does not to the first parent holding the same object -- the walk
        `last_text_change` takes over what does not touch the file, on the objects it asks. The
        commits listed are not enough: the same change on two sides, one a cherry-pick of the
        other, merged once with each side first, lists the same commits with the same parents
        under two merges that give the line to different sides. None where the walk ends
        elsewhere: nothing kept."""
        touching = self.touching(rel)
        sha, seen = self.head(), set()
        while sha is not None and sha not in seen:
            if sha in touching:
                return sha
            seen.add(sha)
            parents = self.parents_of(sha)
            if len(parents) > 1:
                here = self.oid(sha, rel)
                sha = next((p for p in parents if here is not None and self.oid(p, rel) == here),
                           None)
            else:
                sha = parents[0] if parents else None
        return None

    def _blame(self, rel: str, line: int,
               rev: str | None = None) -> tuple[str | None, datetime | None, datetime | None, bool]:
        """Which commit wrote line `line` of `rel` as it stands in the working tree, or at `rev`.

        Returns the sha, its committer and author instants in the offset the commit
        recorded, and whether that commit is the one that brought the file into the history
        -- `git blame` says so by giving no `previous` version, and it follows renames, so a
        renamed file is not born again at the rename. Four Nones and False for a line not yet
        committed.

        `-w -M`, so that a commit which re-indented the line or moved it among the other
        keys is not read as the commit that wrote the value: the question is who wrote the
        value, and a formatter did not. What still moves the answer is a change to the
        line's content -- quoting the value, adding an offset -- and the catalog says so.
        `blame.ignoreRevsFile` is switched off for the call: a project that lists its
        reformatting commits there would have the line attributed to an older commit than
        the one that wrote the value.
        """
        r = _git(["-c", "blame.ignoreRevsFile=", "blame", "-w", "-M", "-L", f"{line},{line}",
                  "--porcelain", *([rev] if rev else []), "--", rel], self.root, self.plain)
        if r is None or r.returncode != 0:
            refuse(f"`git blame` could not read {rel}: {_last_line(r)}. Nothing was checked.")
        head = r.stdout.split("\n", 1)[0].split()
        sha = head[0] if head else ""
        if not sha or set(sha) == {"0"}:
            return None, None, None, False
        fields: dict[str, str] = {}
        first = True
        for row in r.stdout.splitlines()[1:]:
            key, _, value = row.partition(" ")
            if key in ("author-time", "author-tz", "committer-time", "committer-tz"):
                fields[key] = value
            elif key == "previous":
                first = False

        def instant(kind: str) -> datetime:
            tz = fields[f"{kind}-tz"]
            sign = -1 if tz.startswith("-") else 1
            offset = timezone(sign * timedelta(hours=int(tz[1:3]), minutes=int(tz[3:5])))
            return datetime.fromtimestamp(int(fields[f"{kind}-time"]), offset)

        try:
            return sha, instant("committer"), instant("author"), first
        except (KeyError, ValueError):
            refuse(f"`git blame` answered for {rel} without the dates of {sha[:12]}. "
                   "Nothing was checked.")
            return None, None, None, False   # unreachable: `refuse` exits

    def _kind(self, key: str) -> tuple[str, str] | None:
        """The object `key` names and its type, `rev:path`, from the one `cat-file
        --batch-check` process `oid` and `folder` share; None where there is none. A missing
        path is "<key> missing", whatever spaces the key holds: an answer is three words, the
        last a size."""
        try:
            if self._check is None:
                self._check = subprocess.Popen(
                    ["git", "-C", str(self.root), "cat-file", "--batch-check"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self._check.stdin.write((plain_bytes(key) if self.plain else key.encode("utf-8"))
                                    + b"\n")
            self._check.stdin.flush()
            header = self._check.stdout.readline().decode("utf-8", "replace").split()
        except (OSError, ValueError):
            return None
        return (header[0], header[1]) if len(header) == 3 and header[2].isdigit() else None

    def oid(self, rev: str, rel: str) -> str | None:
        """The object `rel` is at `rev`, or None: enough to tell two versions apart without
        reading either, which matters at every merge the walk passes for a file of half a
        megabyte."""
        key = f"{rev}:{self.prefix}{rel}"
        if key not in self._oids:
            kind = self._kind(key)
            self._oids[key] = kind[0] if kind is not None and kind[1] == "blob" else None
        return self._oids[key]

    def folder(self, rev: str, rel: str) -> bool:
        """Whether `rel` is a folder at `rev`: a tree, which holds a file, as `ls-tree -r` lists
        one. Asked of the process `oid` has open, with no git process more, and kept apart
        from what `oid` keeps, which holds the object of a file alone."""
        key = f"{rev}:{self.prefix}{rel}"
        if key not in self._folders:
            kind = self._kind(key)
            self._folders[key] = kind is not None and kind[1] == "tree"
        return self._folders[key]

    def blob(self, rev: str, rel: str) -> str | None:
        """The file at `rev`, or None when it is not there. One process serves them all."""
        key = f"{rev}:{self.prefix}{rel}"
        if key in self._blobs:
            return self._blobs[key]
        text: str | None = None
        try:
            if self._batch is None:
                self._batch = subprocess.Popen(
                    ["git", "-C", str(self.root), "cat-file", "--batch"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            # The name as the file system holds it (`PLAIN_NAMES_SINCE`): one Python read off
            # the disk under a locale that is not UTF-8 has escapes UTF-8 cannot encode.
            self._batch.stdin.write((plain_bytes(key) if self.plain else key.encode("utf-8"))
                                    + b"\n")
            self._batch.stdin.flush()
            header = self._batch.stdout.readline().decode("utf-8", "replace").split()
            # Three fields for an object found, `<sha> <type> <size>`: a name git did not find
            # comes back with ` missing`, and one with spaces would split into more.
            if len(header) == 3 and header[1] == "blob":
                size = int(header[2])
                data = self._batch.stdout.read(size + 1)[:size]
                text = data.decode("utf-8", errors="replace")
                if self.endings:
                    text = text.replace("\r\n", "\n").replace("\r", "\n")
            elif self.endings and len(header) == 3 and header[1] in ("tree", "commit", "tag"):
                self._batch.stdout.read(int(header[2]) + 1)    # a folder: drained, not read
        except (OSError, ValueError):
            text = None
        self._blobs[key] = text
        return text

    def written(self, rel: str, first: int, last: int,
                since: datetime | None = None) -> dict[int, tuple[datetime, bool] | None] | None:
        """When each line from `first` to `last` of `rel`, as it stands in the working tree, was
        written: the author instant of the commit `git blame` gives it, and whether that commit is
        the boundary `since` puts -- None for a line not yet committed. None where `rel` has no
        commit or git gives no answer: what `REG020` then does not date, as a line not yet
        committed is not old.

        ONE CALL FOR THE RANGE, `--porcelain`, and not `blame` once a line: a register's parking
        lot is read in one process, whatever its length. The author and not the committer: a
        line a join takes again with `cherry-pick` keeps the instant it was written. `-w -M` and
        no `ignoreRevsFile`, as `blame` above: a line moved or re-indented is not a line
        touched.

        `since`, AND THE WALK STOPS THERE. The question is only whether a line is older than a
        cutoff, and a blame walks every commit that ever touched the file: on the long register
        of `tests/timing/` given a parking lot and 300 commits a day apart, 10,270 lines, 2.0 to
        2.4 seconds for its parking lot alone, at every run of the validator on the main line or
        a join's branch; 0.33 to 0.44 bounded, with 59 commits after the cutoff. With `--since`
        git walks the commits after the cutoff, and gives every line unchanged since then to the
        boundary -- the most recent commit committed before it, `boundary` in the porcelain --,
        written at or before it: older than the cutoff, its instant a bound and not the line's.
        The walk goes by the committer's dates: in a history whose dates run backwards across
        the cutoff -- a commit dated before its parent, which a clock set wrong or a rewritten
        date makes -- a line a whole walk gives to a younger commit may go to the boundary, a
        warning said early; a line older than the cutoff is never given a younger commit."""
        if not self.has_head or not self.is_tracked(rel) or last < first:
            return None
        options, _ = plain_git(self.plain)
        bound = [f"--since=@{int(since.timestamp())}"] if since is not None else []
        try:
            r = subprocess.run(["git", "-C", str(self.root), *options,
                                "-c", "blame.ignoreRevsFile=", "blame", "-w", "-M", "--porcelain",
                                *bound, "-L", f"{first},{last}", "--", rel],
                               capture_output=True, timeout=120)
        except (OSError, subprocess.SubprocessError):
            return None
        if r.returncode != 0:
            return None
        when: dict[str, datetime] = {}
        edge: set[str] = set()
        out: dict[int, tuple[datetime, bool] | None] = {}
        sha, line = "", 0
        for row in r.stdout.decode("utf-8", "replace").split("\n"):
            if row.startswith("\t"):
                out[line] = None if not sha or set(sha) == {"0"} or sha not in when \
                    else (when[sha], sha in edge)
                continue
            head = row.split(" ")
            if len(head) >= 3 and re.fullmatch(r"[0-9a-f]{40,64}", head[0]) \
                    and head[1].isdigit() and head[2].isdigit():
                sha, line = head[0], int(head[2])
            elif head[0] == "author-time" and len(head) == 2 and head[1].isdigit():
                when[sha] = datetime.fromtimestamp(int(head[1]), timezone.utc)
            elif head[0] == "boundary" and len(head) == 1:
                edge.add(sha)
        return out

    def close(self) -> None:
        for proc in (self._batch, self._check):
            if proc is not None:
                try:
                    proc.stdin.close()
                    proc.wait(timeout=10)
                except (OSError, subprocess.SubprocessError):
                    pass
        self._batch = self._check = None


def _last_line(r: subprocess.CompletedProcess | None) -> str:
    if r is None:
        return "git did not answer"
    tail = (r.stderr or "").strip().splitlines()
    return tail[-1] if tail else "no reason given"


@dataclass
class Attestation:
    """One living document's `last_review`, and what the history says about the line."""
    artifact: Artifact
    value: datetime                      # `parse_moment(last_review)`, naive or aware
    line: int | None                     # where `last_review:` sits in the source
    sha: str | None                      # the commit that wrote the current value, or None
    committed: datetime | None           # its committer instant, in the commit's own offset
    authored: datetime | None            # its author instant, likewise
    first: bool                          # that commit is the one that brought the file in
    tracked: bool                        # whether HEAD holds a version of the file at all

    @property
    def instant(self) -> tuple[datetime, str]:
        """The attested value as an instant, and a sentence saying which clock read it."""
        return as_instant(self.value, self.offset)

    @property
    def offset(self):
        """The offset a bare value is read in: the author's, of the commit that carries the line.
        Not the committer's, which a rebase, an amend or a cherry-pick by somebody elsewhere
        rewrites with their own clock while the value and its author stay: read there, an
        honest stamp moved by hours, into an `LC007` or out of an `LC006`."""
        at = self.authored or self.committed
        return at.tzinfo if at else None


def _offset(dt: datetime) -> str:
    z = dt.strftime("%z")
    return f"{z[:3]}:{z[3:]}" if len(z) == 5 else (z or "+00:00")


def _minute(dt: datetime) -> datetime:
    return dt.replace(second=0, microsecond=0)


def as_instant(value: datetime, offset) -> tuple[datetime, str]:
    """A wall clock value made into an instant, with the sentence that says which clock.

    A `last_review` written with an offset is an instant already. A bare one is what a person
    saw on their own clock, and the repository knows one thing about that clock: the offset the
    author of the commit that carries the line wrote it in, which is by construction the
    writer's -- the committer's is whoever last rewrote the commit. For a line not
    yet committed there is no commit, so the only clock left is this machine's, and that
    assumption is said in every finding built on it -- a validator run in a container at UTC
    on a tree written at +02:00 reads a fresh attestation two hours later than it was written,
    and the sentence is what makes that diagnosable rather than mysterious. The comparisons
    are made at the minute, because that is the precision `last_review` is written at, and
    with no tolerance beyond it: equality is not "after".
    """
    if value.tzinfo is not None:
        return value, f"with its own offset {_offset(value)}"
    if offset is not None:
        v = value.replace(tzinfo=offset)
        return v, f"read in the offset of the author of the commit that carries it, {_offset(v)}"
    v = value.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return v, (f"read in this machine's offset, {_offset(v)}, because the line is not "
               "committed")


def read_attestations(arts: list[Artifact], repo: Repository | None) -> list[Attestation]:
    """Every living document with a `last_review` that parses, and the commit behind its line."""
    out = []
    for a in arts:
        if a.meta.get("lifecycle") != "living":
            continue
        value = parse_moment(a.meta.get("last_review"))
        if value is None:
            continue
        text = a.path.read_text(encoding="utf-8", errors="replace")
        line = _review_line(text)
        rel = a.rel.replace("\\", "/")
        sha = committed = authored = None
        first = False
        tracked = repo is not None and repo.is_tracked(rel)
        if tracked and line is not None:
            sha, committed, authored, first = repo.blame(rel, line)
        out.append(Attestation(a, value, line, sha, committed, authored, first, tracked))
    return out


def check_review_not_ahead(attestations: list[Attestation], now: datetime,
                           report: Report) -> None:
    """A `last_review` later than the moment the line carrying it entered the history.

    `LC006` asks whether the text changed after the reading; `LC005` used to ask whether
    several readings shared a minute. Neither looked in this direction, and it is the one a
    chosen value takes: in one repository four living documents were attested with instants
    up to ninety minutes after their own commits, picked apart from each other precisely so
    that `LC005` stayed quiet. A value later than the commit that carries it cannot be the
    instant anybody finished reading, so this is not a reading to redo: it is a date that is
    false, and it is an error.

    THE COMMITTER DATE OF THE COMMIT THAT WROTE THE LINE, found with `git blame` and not with
    the last commit that touched the file. The last commit is in general a different one, and
    a rebase moves the committer date forward without touching the value, so the bound only
    gets looser: a value that was fine stays fine, and the one thing a rebase cannot do is
    make a false value true. A line not yet committed is compared with the current time, and
    the finding names the clock it used. At the minute, no tolerance, equality is not after:
    the honest procedure writes the instant the command runs at and commits a minute later,
    and reading the value as the end of its minute would have reported exactly those.
    """
    for att in attestations:
        raw = att.artifact.meta.get("last_review")
        value, how = att.instant
        if att.sha is None:
            if _minute(value) <= _minute(now):
                continue
            clock = (f"carries its own offset {_offset(value)}" if att.value.tzinfo is not None
                     else f"is read in this machine's offset {_offset(value)}")
            report.add("LC007", att.artifact.rel,
                       f"`last_review` says {raw}, and the line is not committed: the value "
                       f"{clock}, and it is after the current time on this machine, "
                       f"{now:%Y-%m-%d %H:%M} {_offset(now)}. A reading cannot be attested "
                       "before the clock reaches it, so this instant was chosen, not read. "
                       "`attest.py` writes the instant it runs at, with its offset.")
            continue
        if _minute(value) <= _minute(att.committed):
            continue
        report.add("LC007", att.artifact.rel,
                   f"`last_review` says {raw}, {how}, and the line that carries it entered the "
                   f"history in commit {att.sha[:12]} at {att.committed:%Y-%m-%d %H:%M} "
                   f"{_offset(att.committed)}. A reading cannot be attested before its record "
                   "exists: the value was chosen, not read. `LC006` is quiet because nothing "
                   "changed after it; this is the direction it does not look in. Reattest "
                   "with `attest.py`, which writes the instant it runs at, with its offset.")


def last_text_change(repo: Repository, rel: str,
                     start: str | None = None) -> tuple[str, datetime, str] | None:
    """The newest commit that changed what a reading of `rel` vouches for.

    Returns the sha, its author instant and what it did: `born` for the commit that brought
    the file into the history, `text`, `text and stamp` when the same commit moved the
    attestation block as well, or `merge`. None when no commit touched the file. `LC006` and
    `attest.py` both read this, so the commit a finding names and the commit an attestation
    says it covers are found the same way.

    A commit whose only change is the attestation block, or the body of a region the generator
    owns, is stepped over: the first is a reading and the second is `GEN001`'s. So is one that
    changed only line endings, from `LINE_ENDINGS_SINCE` pinned, since `blob` reads them as a
    file's. The walk goes back over as many of them as there are.

    IT FOLLOWS THE LINE THE TEXT CAME DOWN, NOT THE LOG. From HEAD, one parent at a time: at a
    merge that took the file whole from one side, the side whose object is the same. Read in log
    order instead, two branches interleave by date, and a merge that kept one side's version
    while the other side's newer commits were thrown away named those commits -- text no longer
    in the file -- as the change; a side that deleted the file made the walk stop as though the
    file had gone. On a history with no merge the line is the log, and nothing differs.

    A MERGE RECORDS NO READING. A merge the history lists for this file produced a version that
    differs from each of its parents, and that version is text nobody attested as a whole:
    taking one side's prose and the other side's stamp puts a reading of one text on top of
    another. So it counts as a change at its own author instant, and the one exception is a
    merge equal to one of its parents in everything but a generated region -- the union taken
    from the other side and nothing else -- which changed no attested text at all: the walk
    goes on down that parent.

    From `start` when it is given -- the merge of a join, to ask what that join brought -- and
    from the tip of the history otherwise.
    """
    touching = repo.touching(rel)
    if not touching:
        return None
    sha = start or repo.head()
    # Kept for the process (4.22.1) by the commit the walk starts from, resolved -- a full sha
    # the history read from `tip` holds, whose history never changes, and never `start` as
    # written or HEAD --, the repository, the folder and the path apart, since `attested_text`
    # reads the path from the root, and the two rules of the pin that change what the walk reads
    # (`plain`, `endings`). Asked of every living document by `LC006`, `PR005`, the joins nobody
    # read and the stamps a join owes, several times a run.
    common = repo.common_dir() if sha is not None and repo.in_history(sha) else None
    key = (common, sha, repo.prefix, rel, repo.plain, repo.endings) if common else None
    if key is not None and key in _TEXT_CHANGES:
        return _TEXT_CHANGES[key]
    found = _text_change_from(repo, rel, touching, sha)
    if key is not None:
        if len(_TEXT_CHANGES) >= KEPT_IN_PROCESS:
            _TEXT_CHANGES.clear()
        _TEXT_CHANGES[key] = found
    return found


def _text_change_from(repo: Repository, rel: str, touching: set[str],
                      sha: str | None) -> tuple[str, datetime, str] | None:
    """`last_text_change`'s walk, from `sha`."""
    seen: set[str] = set()
    while sha is not None and sha not in seen:
        seen.add(sha)
        parents = repo.parents_of(sha)
        if sha not in touching:
            if len(parents) > 1:
                here = repo.oid(sha, rel)
                sha = next((p for p in parents if repo.oid(p, rel) == here), parents[0])
            else:
                sha = parents[0] if parents else None
            continue
        when = repo.when(sha)
        after = repo.blob(sha, rel)
        if after is None:
            return None                  # deleted on this line; what was attested went with it
        if len(parents) > 1:
            text, block = attested_text(after, rel), split_attestation(after)[1]
            versions = [(p, repo.blob(p, rel)) for p in parents]
            if all(b is None for _, b in versions):
                return sha, when, "born"
            same = next((p for p, b in versions if b is not None
                         and attested_text(b, rel) == text
                         and split_attestation(b)[1] == block), None)
            if same is None:
                return sha, when, "merge"
            sha = same                   # one side's text and stamp, the other's union
            continue
        before = repo.blob(parents[0], rel) if parents else None
        if before is None:
            return sha, when, "born"
        if attested_text(before, rel) == attested_text(after, rel):
            sha = parents[0]             # the attestation block, or a generated region, alone
            continue
        moved = split_attestation(before)[1] != split_attestation(after)[1]
        return sha, when, "text and stamp" if moved else "text"
    return None


def check_review_gap(attestations: list[Attestation], repo: Repository | None,
                     report: Report, changed: set[str] | None = None,
                     quiet: "Quiet | None" = None) -> tuple[int, list]:
    """A living document changed after the instant it says somebody read it.

    `LC002` measures elapsed time and can only ever guess when truth decays. `LC007` catches an
    instant that cannot be true. Neither compares the attested instant with when the document
    was last changed, and that comparison is the one question separating the two things
    `last_review` exists to distinguish: read and still true, or edited since and never reread.
    A document edited after the instant it attests contains text nobody attested, and both
    other checks are silent about it.

    TWO EXCLUSIONS, AND THE FIRST IS NOT A REFINEMENT. THE COMMIT THAT INTRODUCES A FILE IS
    NOT A CHANGE TO IT. A repository whose history begins after its documents do -- which is
    every project that adopted git once the documentation already existed, and that is the
    ordinary way to arrive at this framework -- has one commit importing everything, dated
    after every `last_review` in it. Measured on this repository's own fixtures before the
    exclusion existed: twenty-nine of thirty findings were that import, in six repositories
    where nothing had been edited at all.

    REGISTERING THAT YOU HAVE READ SOMETHING IS NOT MODIFYING IT. A reading is written down by
    editing the document, so without this every honest review leaves a gap of the minutes
    between the stamp and the commit, and the report grows a tail of rows that are not the
    problem. The rows somebody learns to skip are how a check dies. So a commit whose only
    change to a file is its attestation block -- `last_review` and `review_scope`, and nothing
    else -- is the reading, and the comparison steps back to the commit before it, as many
    times as it has to. The block is structural: a YAML comment beside the stamp is text, and
    editing it counts, because the check cannot tell a comment about the reading from a
    comment about the document. A commit that moves the block AND anything else counts, which
    is correct and is said in the message, because somebody looking at that finding has to
    know why it was not excluded.

    TWO MORE SINCE 4.8.0, AND ONE THING THAT IS NO LONGER EXCLUDED. A commit that changes only
    the body of a region the generator owns is stepped over like a reading, because `GEN001`
    checks that body on every run; and a merge equal to one parent in everything but such a
    region is not a change. A merge that produced a version neither parent had used to belong
    to no commit at all, and now counts: `last_text_change` has the walk.

    NO FLOOR, AND THE GAP IS STATED RATHER THAN JUDGED. Any threshold would have lost the low
    end of the case that produced this: gaps from 45 minutes to 21 days in one repository.
    What replaces it is the ordering, which is by gap and not by path, because thirty findings
    sorted by size get read and thirty sorted alphabetically do not.

    THE AUTHOR DATE AND NOT THE COMMIT DATE, the opposite of `LC007`, and both are right: a
    rebase moves the committer date without anybody touching the document, so the instant the
    text changed is the author's, while the instant a line could first exist is the
    committer's. Returns how many living documents carry uncommitted changes, which the report
    states as a note: those are compared against what is committed, so a gap measured here can
    be smaller than the real one, and that is worth a line rather than a finding that appears
    and disappears with every save.

    QUIET ON WHAT A JOIN BROUGHT, WHERE A JOIN WAITS FOR NO READING. `quiet` is given in the
    additive mode with `rereading: optional`, its default where the project pins
    `REREADING_OPTIONAL_SINCE` or later, or no version that reads: a text whose last change
    reached the main line through a join is no finding here, nor `PR005`'s, and on a thread's or
    a parking branch nothing is, since what is written there reaches the main line through a
    join. On the branch of a join read with `--base`, from `WARNINGS_AT_THE_JOIN_SINCE` pinned
    or no version that reads, what the join brings counts as a join's and the rest is read as
    on the main line (`quiet_joins`). `LC009` reminds of a
    join's text once it has waited longer than the project allows.
    """
    if repo is None:
        return 0, []                     # no history to ask: unverifiable is not violated
    dirty = repo.dirty()
    found = []
    for att in attestations:
        a = att.artifact
        rel = a.rel.replace("\\", "/")
        change = last_text_change(repo, rel)
        if change is None or change[2] == "born":
            continue                     # untracked, or only ever imported: not a change
        sha, when, kind = change
        attested, _ = att.instant
        if _minute(when) <= _minute(attested):
            continue
        if quiet is not None and (quiet.branch or sha in quiet.joins):
            continue                     # a join waits for no reading here
        why = {"text and stamp": " That commit moved the attestation block and changed "
                                 "something else as well, so it counts: recording a reading "
                                 "is not a modification, and this was both.",
               "merge": " That commit is a merge, and the version it produced differs from "
                        "both sides: a merge records no reading, so whoever attested either "
                        "side has not read what came out of putting them together."}.get(kind, "")
        found.append((when - attested, a, sha, when, why, kind))

    # BY GAP AND NOT BY PATH. The lesson is one version old: a document came out first in a
    # generated view because its directory sorted before the others, and being first was read
    # as being foremost. An ordering that carries no meaning will be read as though it did.
    #
    # A DOCUMENT THE CHANGE SET TOUCHES IS `PR005`'S AND NOT THIS ONE'S. Both would be true
    # and they are addressed to different readers: this one to whoever is auditing a
    # repository, that one to whoever is proposing the change, in one finding rather than
    # thirty. Reporting both would put the same document twice on the pull request that has
    # the best reason to exist.
    found.sort(key=lambda x: x[0], reverse=True)
    for gap, a, sha, when_changed, why, _ in found:
        if changed is not None and a.rel.replace("\\", "/") in changed:
            continue
        size = _gap_size(gap)
        report.add("LC006", a.rel,
                   f"last changed {size} after the instant it attests: `last_review` says "
                   f"{a.meta.get('last_review')} and commit {sha[:12]} touched its text on "
                   f"{when_changed:%Y-%m-%d %H:%M} {_offset(when_changed)}. Whatever changed in "
                   "between is text nobody has said is still true. `LC002` is quiet because "
                   "the date is recent and `LC007` because the attestation is not ahead of its "
                   "own commit; this is the same claim examined from the side a date cannot "
                   "show. A change to `last_review` or `review_scope` alone would not have "
                   f"counted; a YAML comment does.{why}")
    return len(dirty & {att.artifact.rel.replace("\\", "/") for att in attestations}), found


def _normalized(note) -> str:
    return " ".join(str(note or "").split())


def _same_minute(a: datetime, b: datetime, offset) -> bool:
    """Whether two values, naive or aware, name the same minute once read in `offset`."""
    return _minute(as_instant(a, offset)[0]) == _minute(as_instant(b, offset)[0])


def check_review_scope(attestations: list[Attestation], repo: Repository | None,
                       report: Report) -> None:
    """The sentence beside the stamp: absent, shared across a batch, or copied forward.

    `last_review` says a person read this document and found it still true, and no check can
    verify a reading. `LC005` used to look for the shape the false version takes -- several
    documents stamped with one minute -- and the shape stopped being available the day the
    instant became a thing that is read from the history rather than chosen: documents
    attested in one commit share an instant by construction, honestly. What a reading leaves
    behind that a batch does not is a sentence saying what was read, and this looks at that
    sentence, three ways: missing, identical across the documents one commit attested, or the
    same as at the previous attestation of the same document.

    IT IS A PROXY, AND THE CATALOG SAYS SO. A note written to be different passes it, and a
    batch that pastes three different sentences is invisible here. What it costs the person
    who did read is one sentence per document, which is the smallest thing that separates a
    reading from a stamp; what it costs the one who did not is having to invent that
    sentence, which is the falsification made visible to whoever reads the file next.

    OWED ONLY AFTER A READING OF A DOCUMENT THAT ALREADY EXISTED. On day one there is nothing
    to have reread: `start` writes the whole first set in one session and every document is
    born attesting itself. In the history that is a `last_review` line written by the commit
    that created the file; outside any history, or for a line not yet committed in a file not
    yet tracked, it is a `last_review` on the same day as `created`, the coarser rule because
    `created` is written as a day and the finer one would fire on every new repository.
    """
    groups: dict[tuple[str, str], list[str]] = {}
    for att in attestations:
        a = att.artifact
        rel = a.rel.replace("\\", "/")
        raw = a.meta.get("last_review")
        if att.sha is not None:
            owed = not att.first         # written by a later commit than the one that created the file
        elif att.tracked:
            owed = True                  # an existing document, attested again and not yet committed
        else:
            created = parse_moment(a.meta.get("created"))
            owed = created is None or created.date() != att.value.date()
        if not owed:
            continue
        note = _normalized(a.meta.get("review_scope"))
        if not note:
            report.add("LC008", a.rel,
                       f"attested {raw} and `review_scope` is empty: nothing says what the "
                       "reading covered. A stamp with no sentence beside it is what a batch "
                       "leaves behind, and what a reading leaves behind is one sentence per "
                       "document -- the whole file, or which sections, and what was not read. "
                       "`attest.py` writes both fields together; a note added later, in a "
                       "commit that touches only these two fields, is not a change to the "
                       "text.")
            continue
        if att.sha is None:
            continue                     # not committed: which commit, and its parent, are unknown
        groups.setdefault((att.sha, note.casefold()), []).append(a.rel)
        parent = repo.blob(f"{att.sha}^", rel) if repo is not None else None
        if parent is None:
            continue
        previous, _, err = parse_front_matter(parent)
        if err or not previous:
            continue
        prior_note = _normalized(previous.get("review_scope"))
        prior_value = parse_moment(previous.get("last_review"))
        # Compared as instants, in the offset of the author of the commit that wrote the line:
        # a commit that only added the offset to the same minute did not move the stamp.
        if (prior_note and prior_note.casefold() == note.casefold() and prior_value is not None
                and not _same_minute(prior_value, att.value, att.offset)):
            report.add("LC008", a.rel,
                       f"commit {att.sha[:12]} moved `last_review` from "
                       f"{previous.get('last_review')} to {raw} and left `review_scope` as it "
                       "was. The same sentence describes two readings, which is what copying "
                       "the previous attestation forward looks like; a reading that covered "
                       "the same parts still happened at a different time, over text that had "
                       "a chance to change, and one clause saying so is what tells the two "
                       "apart.")

    for (sha, _), rels in sorted(groups.items()):
        if len(rels) < 2:
            continue
        rels = sorted(rels)
        report.add("LC008", rels[0],
                   f"{len(rels)} living documents attested in commit {sha[:12]} carry the same "
                   f"`review_scope`: {', '.join(rels)}. One sentence for several documents is "
                   "the shape a batch takes, whether or not each was read: if they were, what "
                   "each reading covered is the honest content of each note, and the notes "
                   "differ; if one sentence was pasted, this is the only trace of it a check "
                   "can hold. It is a proxy, and a sentence written to differ passes it.")


def _gap_size(gap) -> str:
    days, rest = gap.days, gap.seconds // 60
    return (f"{days} day(s)" if days else f"{rest // 60}h {rest % 60}m" if rest >= 60
            else f"{rest} minute(s)")


def check_pr_review(gaps: list, changed: set[str] | None, report: Report) -> None:
    """A change set that edits a living document and does not say anybody reread it.

    `LC006` MEASURES THE STATE A REPOSITORY IS ALREADY IN. This stops it being reached. The
    finding arrives at the moment the edit is proposed, addressed to whoever made it, when the
    cheap repair -- rereading a document you have just finished editing -- is still cheap. At
    an audit weeks later it is not, and the person reading the report is usually not the person
    who wrote the text.

    ONE FINDING FOR THE CHANGE SET AND NOT ONE PER DOCUMENT. A migration touches thirty, and
    thirty findings on the pull request that has the best reason to exist is a wall in the
    worst possible place.

    AND IT ASKS RATHER THAN ASSERTS, which `PR004` already does for its own repair. Correcting
    a typo in a sentence nobody has to reread is the obvious counter-case and no check can tell
    it from a change of meaning. What it can say is that the edit happened and the attestation
    did not move, which is a question somebody can answer in a sentence.

    Its yield is unknown, exactly as `LC006`'s is: it runs only where a project has wired the
    pull request context in, and nothing here can say how often a change set edits a living
    document without rereading it until it runs somewhere nobody here wrote.
    """
    if changed is None or not gaps:
        return
    mine = [(gap, a, kind) for gap, a, _, _, _, kind in gaps
            if a.rel.replace("\\", "/") in changed]
    if not mine:
        return
    listed = "; ".join(f"`{a.rel}` ({_gap_size(gap)}"
                       f"{', changed by a merge, which records no reading' if kind == 'merge' else ''})"
                       for gap, a, kind in mine)
    report.add("PR005", "the change set",
               f"{len(mine)} living document(s) in this change set were last changed after the "
               f"instant they attest, and no reading in this change set covers them as they "
               f"stand: {listed}. That may "
               "be right: a typo in a sentence nobody has to reread is a change, and no check "
               "can tell it from a change of meaning. What it cannot be is unnoticed. If what "
               "the document says has moved, the reading is cheapest now, while whoever wrote "
               "the text is still the person answering. If it has not, say so in the pull "
               "request and nothing else is owed.")


def read_joins(repo: Repository) -> dict[str, str]:
    """What the joins brought to the main line: each commit, mapped to the merge that landed it,
    the merges in the order they were made.

    A join is signed by the commit `work.py join --finish` makes, with the trailer
    `Ricongiungimento-di:`, and lands with a merge of its own whose message names its branch.
    What it brought is what the signed commit reaches and the merge's first parent does not: the
    threads' commits, the join's merges and rewriting -- not a commit made on its branch after it
    was signed, which no signature covers. The signer holds `join`, as the main-line job asks:
    by a role in the `work.yaml` of the merge's first parent, read with the version that commit
    pins (`roles_read`) -- below `ROLES_SINCE`, an admin or a deputy --, or by a delegation this
    clone holds, given before the merge -- one given later does not make an earlier join quiet,
    and one revoked since is not seen: what that delegate landed is then read as text that
    reached the main line outside a join. One name of the trailer is enough, a value split at its
    commas.

    BY PRODUCT, ON THE `area:` LINES OF THE MERGE, from `PRODUCT_ROLES_SINCE` pinned at the first
    parent, or no version that reads: a signer who holds `join` by a role of `product_roles`
    there on every area the lines say (`_branches.landed_areas`), each `prodotto:<f>` a folder of
    `products/` at the first parent. `join --merge` writes them from that pin; a merge without
    them -- by hand, before the version, by an older plugin -- reads as everything, and wants the
    repository's role. THE LINES ARE TEXT, as the trailer is: one written by hand quiets every
    reader of this function -- `LC006`, `PR005`, `LC001`, `LC009`, the texts not read in the
    to-do -- and the `LC006` the main-line job repeats; the job's own line on who joined reads
    the areas of the true diff (`--landing`), and says it -- unless any trailer of what the merge
    brought, an earlier signature's or one written by hand in a thread, names somebody who holds
    `join` for the repository or by product on those areas: the job reads every one, as before.
    Not the diff here: two trees read for
    each landing of the history, at every `sync` and at every commit in CI, is not a cost this
    can pay, and a path alone does not decide -- the root's `OPEN.md` changes at almost every
    join, in its `open-union` region, and a decision is of its `products:`.

    This runs without knowing which branch is the main line. A join that reached it without a
    merge naming it -- a fast-forward -- brings nothing here: its text is read as any other, and
    `LC006` speaks, which is the safe way to be wrong.

    TWO `git log`s, WHATEVER THE NUMBER OF JOINS: the signed commits and the merges, whose
    messages hold the `area:` lines; the rest is walked over the parents the history above
    already read, which `LC006` needs anyway, and the folders are asked of the `cat-file
    --batch-check` process `Repository.oid` keeps open. Asking git for each join's range cost
    seconds a run at two hundred joins, and this runs at every `sync`, twice, and in CI at every
    commit of the main line.
    """
    def ask(args: list[str]) -> subprocess.CompletedProcess:
        r = _git(args, repo.root)
        if r is None or r.returncode != 0:
            refuse(f"{repo.root}: the joins in the history could not be read "
                   f"(`git {args[0]}`): {_last_line(r)}. Nothing was checked.")
        return r

    tip = repo.head()
    if tip is None:
        return {}
    signed: dict[str, set[str]] = {}
    log = ask(["log", f"--format=%H%x00%(trailers:key={_branches.JOIN_TRAILER},valueonly,"
                      "separator=%x2C)%x1e", tip])
    for record in log.stdout.split("\x1e"):
        sha, _, who = record.strip().partition("\x00")
        names = {w.strip() for w in who.split(",") if w.strip()}
        if sha and names:
            signed[sha] = names
    if not signed:
        return {}
    brought: dict[str, str] = {}
    behind: set[str] = set()             # what the first parents seen so far reach: closed
    roles: dict[tuple, tuple[dict, bool]] = {}
    tags = _git(["for-each-ref", "--format=%(taggerdate:iso-strict)%00%(contents)%1e",
                 _branches.DELEGATION_REF.rstrip("/")], repo.root)
    delegations: list[tuple[str, datetime]] = []
    for record in (tags.stdout.split("\x1e") if tags is not None and tags.returncode == 0 else []):
        when, _, body = record.strip().partition("\x00")
        to = _branches.message_fields(body).get("to")
        if to and when:
            delegations.append((to, datetime.fromisoformat(when)))

    def walk(starts: list[str], stop: set[str], into: set[str] | None = None) -> set[str]:
        out = into if into is not None else set()
        stack = list(starts)
        while stack:
            c = stack.pop()
            if c in stop or c in out:
                continue
            out.add(c)
            stack.extend(repo.parents_of(c))
        return out

    merges = ask(["log", "--merges", "--topo-order", "--reverse",
                  "--format=%H%x00%P%x00%s%x00%B%x1e", tip])
    bodies: dict[str, str] = {}
    rows: list[tuple[str, str, str]] = []
    for record in merges.stdout.split("\x1e"):
        merge, parents, subject, body = (record.strip("\n").split("\x00", 3) + ["", "", ""])[:4]
        if merge:
            bodies[merge] = body
            rows.append((merge, parents, subject))
    for merge, parents, subject in rows:
        first, *others = parents.split() or [""]
        if not others or _branches.landing(subject) is None:
            continue                     # not the landing of a join
        walk([first], set(), behind)
        # The signatures on the join's line only, walked as `join` reads it (4.16.0, A3): a
        # trailer written by hand in a thread, with the name of whoever holds `join`, does not
        # make the thread's commits read as brought by a join.
        line, _ = _branches.walk_line(others[0],
                                      lambda c: None if c in behind else repo.parents_of(c),
                                      lambda c: bodies.get(c, ""))
        # The roles and the pin of the first parent, read together: a join that writes `roles`
        # and the version that reads them does not make its own signer one who joins.
        oid = (repo.oid(first, _branches.WORK), repo.oid(first, "framework.yaml"))
        if oid not in roles:
            try:
                work = read_yaml(repo.blob(first, _branches.WORK) or "") or {}
            except yaml.YAMLError:
                work = {}
            # The pin by the one reader of it (`pin.of_text`, 4.20.0), on the text read here.
            pinned = _pin.of_text(repo.blob(first, _pin.FILE) or "").project
            roles[oid] = (work if isinstance(work, dict) else {}, roles_read(pinned),
                          product_roles_read(pinned))
        work, on, by_product = roles[oid]
        given = {to for to, since in delegations if since <= repo.when(merge)}
        deciders = _branches.holders(work, given, "join", on)
        # From `PRODUCT_ROLES_SINCE` pinned at the first parent, or no version that reads: a
        # signer who holds `join` by product on every area the merge's `area:` lines say, each
        # `prodotto:<f>` a folder of `products/` there -- a name of the first level, as the
        # keys of `product_roles` are read (`_branches.product_dirs`), asked of the process
        # `oid` has open. No line reads as everything, and wants the repository's role.
        areas = _branches.landed_areas(bodies.get(merge, "")) if by_product else None
        folders: frozenset | None = None
        for sha in [s for s in line if s in signed]:
            if not signed[sha] & deciders:
                if not areas:
                    continue
                if folders is None:
                    folders = frozenset(
                        f for f in (a[len(_branches.AREA_PRODUCT):] for a in areas
                                    if a.startswith(_branches.AREA_PRODUCT))
                        if f and "/" not in f and f not in (".", "..")
                        and repo.folder(first, f"products/{f}"))
                if not any(_branches.can(work, given, n, "join", on, areas, folders)
                           for n in signed[sha]):
                    continue
            for c in walk([sha], behind):
                brought[c] = merge
    return brought


def landing_report(root: Path, merge: str, registry: dict, scan: dict) -> dict:
    """What the merge `merge` lands, for the main-line job of `ci/branches.yml`, which reads
    only `re`, `sys` and `yaml` and asks here, through `--landing`: `areas`, those of its true
    diff from its first parent -- what arrived, what a merge by hand adds included --, with the
    code of the `merge-request:` lines of the last signature on the join's line, as the roles
    read them (`_branches.roles_why`), `tutto` for none; `why`, for each of them the first three
    paths or links that give it -- a converted `codice:` under its `prodotto:` --; `join`, the
    people `product_roles` names at the first parent who hold `join` on every one of them by
    product. Read from git alone: nothing is written or fetched.

    `{}` WHERE THE JOB NEEDS NOTHING MORE, before any tree is read: not a merge; a first parent
    not in the additive mode, pinning below `PRODUCT_ROLES_SINCE`, or giving nobody `join` by
    product; or a last signature on the join's line, above the first parent, one of whose
    names holds `join` for the repository as the job reads it -- each value of the trailer a
    name, as the job takes it, and a delegation this clone holds, given whenever, as the job
    counts it. That signature, and not an earlier one: the job names the join's branch from
    the trailer of the tip, and a join signed again by whoever holds `join` by product after a
    correction would go unnamed. A commit that does not resolve is an error, as any other here:
    refused, nothing printed, so that the job says the areas were not read."""
    B = _branches
    try:
        sha = B.resolve(root, merge)
        parents = str(B.git(root, "rev-list", "--parents", "-n", "1", sha)).split()[1:]
    except B.BranchError as e:
        refuse(f"{merge} is not a commit here ({e}): no areas read. Nothing was printed.")
        return {}                        # unreachable: `refuse` exits
    if len(parents) < 2:
        return {}
    first = parents[0]
    work, project = B.work_at(root, first), B.project_at(root, first)
    if work.get("mode") != "additive" or not product_roles_read(project):
        return {}
    on = roles_read(project)
    folders = B.product_dirs(root, first)
    table = B.product_table(work, on, folders)
    if not any("join" in can for rows in table.values() for _, can in rows.values()):
        return {}
    line = B.join_line(root, parents[1], first)
    signed = line.signature()
    names = {n.strip() for n in line.graph[signed][1].split("\n") if n.strip()} if signed \
        else set()
    given = B.delegates(root) if names else set()
    if any(B.can(work, given, n, "join", on) for n in names):
        return {}
    before, after = B.snapshot(root, first, registry, scan), B.snapshot(root, sha, registry, scan)
    # By the table the first parent pins, as `work.py` read it at `--merge` (`area_table`).
    found = B.roles_why(B.areas_of(root, first, sha, before, after,
                                   line.signed_merge_requests(),
                                   config=area_table(project)), before)
    why = {a: list(r[:3]) for a, r in found.why.items()} or {B.AREA_ALL: []}
    areas = frozenset(why)
    people = {n for rows in table.values() for held, _ in rows.values() for n in held}
    return {"areas": sorted(areas), "why": why,
            "join": sorted(n for n in people
                           if B.can(work, set(), n, "join", on, areas, folders))}


@dataclass
class Quiet:
    """Where a join waits for no reading: what the joins brought, the days after which `LC009`
    speaks, and whether this is a branch of the additive mode where nothing is owed, since what
    is written there reaches the main line through a join -- a thread, a parking branch, and the
    branch of a join read without `--base`, or below `WARNINGS_AT_THE_JOIN_SINCE`. `preview` is
    the tip of a join's branch read with `--base`, standing for the merge that will land it."""
    joins: dict[str, str]
    days: int
    branch: bool
    preview: str | None = None


def read_work_quietly(root: Path) -> dict:
    """`.framework/work.yaml`, or an empty map: read here and quietly, because the checks of the
    readings run before `load_work`, which reports what the file gets wrong and stops on what
    does not parse."""
    try:
        work = read_yaml((root / _branches.WORK).read_text(encoding="utf-8")) or {}
    except (OSError, UnicodeError, yaml.YAMLError):
        return {}
    return work if isinstance(work, dict) else {}


def rereading_optional(work: dict, project: dict | None) -> bool:
    """Whether a join waits for no reading: `rereading: optional` written, or, where the project
    pins `REREADING_OPTIONAL_SINCE` or later, nothing written -- the default of the additive
    mode from that version; `required` written stays required. The validator and the to-do read
    it here, so that the two apply one rule -- each to its own files: the validator to the
    checkout's, the to-do to the main line's."""
    said = work.get("rereading")
    if said is None:
        return rules_hold(project or {}, REREADING_OPTIONAL_SINCE)
    return said == "optional"


def mode_branch(root: Path, work: dict) -> str | None:
    """`"join"` on the branch of a join, `"branch"` on any other branch of the additive mode --
    a thread, a parking branch --, None elsewhere and outside the mode.

    The branch is HEAD's, or `GITHUB_HEAD_REF` where HEAD is detached, as `--base` reads it; a
    branch of the mode is one whose name starts with the prefix, and a join's has the join's
    name after it, as `check_mandate_moves` reads it."""
    if work.get("mode") != "additive":
        return None
    head = _git(["symbolic-ref", "--short", "-q", "HEAD"], root)
    name = (head.stdout.strip() if head is not None and head.returncode == 0
            else os.environ.get("GITHUB_HEAD_REF", ""))
    prefix = str(work.get("branch_prefix") or "work/")
    if not name or not name.startswith(prefix):
        return None
    return "join" if name[len(prefix):].startswith(_branches.JOIN) else "branch"


def quiet_joins(root: Path, repo: Repository | None, project: dict | None = None,
                base: str | None = None) -> Quiet | None:
    """`Quiet`, in the additive mode where a join waits for no reading (`rereading_optional`);
    None everywhere else, where every text is read as before.

    THE BRANCH OF A JOIN IS READ AS THE MAIN LINE WILL BE, from `WARNINGS_AT_THE_JOIN_SINCE` and
    with `--base`. It is the preview of the main line: what passes there passes there. Before
    `--merge` the merge that names it does not exist, and before `--finish` neither does the
    signature, so what the join brings is what HEAD holds and the base does not -- every common
    ancestor left out, not the one `merge-base` picks: where there are two, as `check_branch`
    says, a range from one alone would count as the join's what the main line holds through the
    other --, standing for the merge, and `LC009` dates it today, as the merge would. The
    text the join brings is then quiet, and what reached the main line by other roads speaks,
    so an annotation finds its finding before the merge and not after. Without `--base` it
    is quiet throughout, as a thread is: the validator does not know which line is the main one.
    """
    work = read_work_quietly(root)
    if (repo is None or not repo.has_head or work.get("mode") != "additive"
            or not rereading_optional(work, project)):
        return None
    limits = work.get("thresholds") if isinstance(work.get("thresholds"), dict) else {}
    days = limits.get("unread_days")
    if isinstance(days, bool) or not isinstance(days, int) or days < 1:
        days = _branches.THRESHOLDS["unread_days"]
    kind = mode_branch(root, work)
    joins = read_joins(repo)
    if kind == "join" and base is not None \
            and rules_hold(project or {}, WARNINGS_AT_THE_JOIN_SINCE):
        tip = repo.head()
        brought = _git(["rev-list", f"{base}..HEAD"], root)
        if tip is not None and brought is not None and brought.returncode == 0:
            for sha in brought.stdout.split():
                joins.setdefault(sha, tip)
            return Quiet(joins, days, False, tip)
    return Quiet(joins, days, kind is not None)


def unread_join(repo: Repository, joins: dict[str, str], rel: str,
                attested: datetime | None) -> tuple[str, datetime] | None:
    """The first join whose text in `rel` nobody has read since, and when it landed. None when
    the text was last changed by something other than a join -- `LC006`'s, then -- or has been
    read since the last join that changed it.

    THE COUNT STARTS AT THE FIRST JOIN NOT READ, NOT AT `last_review`. Counting from the reading
    is `LC002`'s, and lowered to a few days it would speak on every living document nobody
    rereads, those no join touched included. Going back from the newest join that changed the
    text, the first one whose text is older than the reading ends the count: what it brought
    was read, and so was everything before it.
    """
    change = last_text_change(repo, rel)
    if change is None or change[0] not in joins:
        return None
    if attested is not None and (change[2] == "born" or _minute(change[1]) <= _minute(attested)):
        return None
    first = None
    # The joins whose commits touched the document, newest first by topology.
    touched = {joins[c] for c in repo.touching(rel) if c in joins}
    for merge in reversed([m for m in dict.fromkeys(joins.values()) if m in touched]):
        brought = last_text_change(repo, rel, start=merge)
        if brought is None or joins.get(brought[0]) != merge:
            continue                     # it moved a stamp or a generated region, not the text
        if attested is not None and _minute(brought[1]) <= _minute(attested):
            break
        first = merge
    return (first, repo.when(first)) if first else None


def check_unread_joins(arts: list[Artifact], attestations: list[Attestation],
                       repo: Repository | None, quiet: Quiet | None,
                       now: datetime, report: Report) -> None:
    """`LC009`: a living document a join wrote more than `unread_days` ago, and nobody has read
    since.

    With `rereading: optional` a join waits for no reading, and `LC006`, `LC001` and `PR005`
    are quiet about what it brought, and on a thread's or a parking branch about everything --
    on a join's read with `--base`, from `WARNINGS_AT_THE_JOIN_SINCE` pinned or no version that
    reads, about what the join brings, dated today: this is
    the one reminder that the text is still nobody's reading. It counts from the first join not read (see `unread_join`), and it is quiet where
    `LC002` speaks, which already says to reread the document, and where `LC004` does, whose
    `last_review` reads as no reading at all.
    """
    if repo is None or quiet is None:
        return
    joins, days = quiet.joins, quiet.days
    attested = {att.artifact.rel: att.instant[0] for att in attestations}
    spoken = {f.path for f in report.findings if f.code in ("LC002", "LC004")}
    for a in arts:
        if a.meta.get("lifecycle") != "living" or a.rel in spoken:
            continue
        hit = unread_join(repo, joins, a.rel.replace("\\", "/"), attested.get(a.rel))
        if hit is None:
            continue
        merge, landed = hit
        if merge == quiet.preview:
            landed = now                 # the merge that will land it, read as made today
        age = (now - landed).days
        if age > days:
            report.add("LC009", a.rel,
                       f"text a join brought on {landed:%Y-%m-%d} (merge {merge[:12]}) has not "
                       f"been read since: {age} days, past `thresholds.unread_days` ({days}) in "
                       f"{_branches.WORK}. With `rereading: optional` a join waits for no "
                       "reading and `LC006` is quiet about what it brings; this is the reminder "
                       "that nobody has said it is still true. Reread it and attest it with "
                       "attest.py on a thread or a parking branch: the next join brings the stamp.")


# WHERE ONE IDENTIFIER GOES, OR A LIST OF THEM: the fields the checks read by putting what they
# hold in a set or a map -- of the document, and of a row of one of its maps, the lists first and
# then the single ones. `ID_SHAPE_SINCE` says what is done with a value there that is neither.
ID_SCALARS = ("id",)
ID_FIELDS = ("products", "consumers", "derives_from", "depends_on", "supersedes", "leaves_open")
ROW_ID_FIELDS = {
    "entries": (("depends_on", "decide_with", "products"), ("closed_by",)),
    "terms": ((), ("blocked_by",)),
    "risks": ((), ("commitment",)),
    "commitments": (("products",), ()),
    "stack": (("used_by", "decided_in"), ()),
    "code": (("used_by",), ()),
}


def _shape_said(value) -> str:
    """A list or a mapping found where one identifier goes, said for a person."""
    if isinstance(value, dict) and len(value) == 1:
        (key, note), = value.items()
        return (f"a mapping, `{key}: {note}`: YAML reads what is written after the colon beside "
                f"{str(key)!r} as the value of a key, and the identifier is gone with it")
    return "a mapping" if isinstance(value, dict) else "a list"


def neutralise_ids(arts: list[Artifact]) -> list[tuple[str, str, str]]:
    """Take out of the front matter the checks read every list or mapping that sits where one
    identifier goes, and say each: the document, where in it, and what was found.

    AFTER THE SCHEMA HAS READ THE DOCUMENT AS WRITTEN (`check_front_matter`), and before
    anything resolves an identifier. `depends_on: [OD-NNN: a note]` is one colon away from
    `depends_on: [OD-NNN]`, and what YAML gives back for it cannot be put in a set: eleven
    places in this file did, and each took the run down with a Python error -- no report, no
    index, and CI red without a word on the document that did it. The schema says the shape of
    most of these fields, as `FM002`; two it does not type at all, `consumers` of a data
    contract and `products` of a decision, so skipping the value in each check would have left
    those two silent. Taken out here instead, once, and said by the caller: a list keeps its
    identifiers and loses the rest, a single field is read as empty.
    """
    out: list[tuple[str, str, str]] = []

    def many(holder: dict, key: str, rel: str, where: str) -> None:
        value = holder.get(key)
        if isinstance(value, dict):
            out.append((rel, where, _shape_said(value)))
            holder[key] = []
        elif isinstance(value, list) and any(isinstance(x, (list, dict)) for x in value):
            out.extend((rel, f"{where}[{i}]", _shape_said(x)) for i, x in enumerate(value)
                       if isinstance(x, (list, dict)))
            holder[key] = [x for x in value if not isinstance(x, (list, dict))]

    def one(holder: dict, key: str, rel: str, where: str) -> None:
        value = holder.get(key)
        if isinstance(value, (list, dict)):
            out.append((rel, where, _shape_said(value)))
            holder[key] = None

    for a in arts:
        for key in ID_SCALARS:
            one(a.meta, key, a.rel, key)
        for key in ID_FIELDS:
            many(a.meta, key, a.rel, key)
        for field, (lists, singles) in ROW_ID_FIELDS.items():
            for name, row in as_map(a.meta.get(field)).items():
                if not isinstance(row, dict):
                    continue
                for key in lists:
                    many(row, key, a.rel, f"{field}/{name}/{key}")
                for key in singles:
                    one(row, key, a.rel, f"{field}/{name}/{key}")
    return out


def check_references(arts: list[Artifact], registry: dict, report: Report, *, references=None,
                     depends: bool = False) -> None:
    """`depends`: from `CHANGE_DEPENDS_SINCE` pinned, the `depends_on` of a change contract is
    resolved as its `derives_from` is, `REF001` -- the schema admits no qualified reference
    there --, but for an `INC`, which is looked for where the to-do reads it, among the
    `increments:` of the roadmap of the change's own folder; below, the field is not read."""
    references = references or ReferenceIndex(arts, registry)
    id_re = references.id_re
    qual_re = references.qualified_re
    products = references.products

    by_id: dict[str, Artifact] = {}
    for a in arts:
        if not a.id:
            continue
        if a.id in by_id:
            report.add("ID001", a.rel,
                       f"id {a.id!r} is already used by {by_id[a.id].rel}")
        else:
            by_id[a.id] = a

    # Declaration policy is shared with the resolver, including the bounded legacy rule:
    # a register can vouch only for the inline prefixes its artifact type declares.
    inline_per_product = references.inline_per_product
    known = references.known
    sup_edges: dict[str, list[str]] = {}

    def resolve(ref: object, a: Artifact, field: str) -> None:
        """One reference, in either form, reported once.

        A bare id that names a qualified prefix does not reach here: the schema's reference
        pattern rejects it, which is `FM002` and blocks. What is left for this to say is
        about the qualifier -- a product that is not in the repository, or one the document
        does not claim to bind -- and neither is expressible as a pattern.
        """
        if not isinstance(ref, str):
            return
        m = qual_re.match(ref)
        if m:
            prod, bare = m.group(1), m.group(2)
            if prod not in products:
                report.add("REF007", a.rel,
                           f"{field} names {ref!r}, and this repository has no product "
                           f"{prod!r}. The products it has are "
                           f"{', '.join(sorted(products)) or 'none'}.")
                return
            named = [p for p in as_list(a.meta.get("products")) if isinstance(p, str)]
            if named and ALL_PRODUCTS not in named and prod not in named:
                report.add("REF008", a.rel,
                           f"{field} resolves {ref!r} in {prod!r}, which is not among the "
                           f"products this document declares ({', '.join(named)}). Either "
                           "it binds a product it does not list -- and every view built "
                           "from `products:` is missing it -- or the reference came from "
                           "another document.")
            if bare not in inline_per_product.get(prod, set()):
                report.add("REF001", a.rel,
                           f"{field} points at {ref!r}, and no register under {prod!r} "
                           f"declares {bare}")
            return
        if id_re.fullmatch(ref) and ref not in known:
            report.add("REF001", a.rel, f"{field} points at {ref!r}, which does "
                                        "not exist anywhere in this repository")

    # The increments each roadmap declares in its front matter, by the folder it is in, as the
    # to-do reads them (`products/<p>/`, and the root otherwise), for an `INC` in the
    # `depends_on` of a change, which the to-do reads in the change's own folder.
    def home_of(rel: str) -> str:
        rel = rel.replace("\\", "/")
        return rel.split("/")[1] if rel.startswith("products/") and rel.count("/") >= 2 \
            else "radice"
    increments_of: dict[str, set[str]] = {}
    for r in arts if depends else ():
        if r.type == "roadmap":
            increments_of.setdefault(home_of(r.rel), set()).update(
                str(k) for k in as_map(r.meta.get("increments")))
    for a in arts:
        for ref in as_list(a.meta.get("derives_from")):
            resolve(ref, a, "derives_from")
        if depends and a.type == "change-contract":
            # An increment there is read where the to-do reads it: a key of `increments:` in the
            # roadmap of the change's own folder. Declared only by another product's roadmap, or
            # only in its body, the mandate would wait for nothing.
            home = home_of(a.rel)
            for ref in as_list(a.meta.get("depends_on")):
                if isinstance(ref, str) and ref.startswith("INC-"):
                    if ref.endswith("-NNN"):
                        continue                 # a placeholder, which `FM004` says
                    if ref not in increments_of.get(home, set()):
                        where = ("the root's" if home == "radice"
                                 else f"the product {home!r}'s")
                        report.add("REF001", a.rel,
                                   f"depends_on names {ref!r}, which no roadmap of {where} "
                                   "folder, this change's, declares among its `increments:`. "
                                   "An increment there is read in the change's own folder, and "
                                   "as written the mandate waits for nothing")
                    continue
                resolve(ref, a, "depends_on")
        # One decision replacing two earlier ones is an ordinary thing to write, and
        # `supersedes: [DEC-001, DEC-004]` is how anyone would write it: `derives_from`
        # in the same front matter already takes a list. It used to be read only when it
        # was a bare string, so the list form skipped REF002 and REF003 in silence and
        # then killed the cycle walk with an unhashable type.
        for sup in as_list(a.meta.get("supersedes")):
            if not (isinstance(sup, str) and id_re.fullmatch(sup)):
                continue
            sup_edges.setdefault(a.id, []).append(sup)
            if sup not in known:
                report.add("REF002", a.rel, f"supersedes points at {sup!r}, which does "
                                            "not exist")
                continue
            target = by_id.get(sup)
            if target is not None and target.meta.get("status") != "superseded":
                report.add("REF003", target.rel,
                           f"superseded by {a.id} but status is "
                           f"{target.meta.get('status')!r}: it has to move to "
                           "'superseded', or both documents claim to be current")

    # Depth first, colouring what is on the current path. An edge back into the path is a
    # cycle; an edge into something already finished is not. The difference only shows up
    # once supersedes can branch: two decisions replaced by the same later one meet again
    # further up, and a plain visited set would call that meeting a loop.
    on_path, done = set(), set()
    for root in by_id:
        if root in done:
            continue
        stack = [(root, iter(sup_edges.get(root, ())))]
        on_path.add(root)
        while stack:
            node, edges = stack[-1]
            nxt = next(edges, None)
            if nxt is None:
                on_path.discard(node)
                done.add(node)
                stack.pop()
            elif nxt in on_path:
                report.add("REF004", by_id[nxt].rel,
                           f"cyclic supersedence chain through {nxt}")
            elif nxt not in done and nxt in by_id:
                on_path.add(nxt)
                stack.append((nxt, iter(sup_edges.get(nxt, ()))))


def check_release(arts: list[Artifact], report: Report) -> None:
    for a in arts:
        if a.type != "release-manifest":
            continue
        rb = a.meta.get("rollback") or {}
        if not isinstance(rb, dict):
            continue
        if not rb.get("target"):
            report.add("RLM001", a.rel,
                       "rollback.target is empty: the manifest is useless at the one "
                       "moment it exists for")
        if rb.get("tested") is False:
            report.add("RLM002", a.rel,
                       "rollback.tested is false: an untested rollback procedure is not "
                       "a procedure, it is an intention")




UNION_MARK = "<!-- generated: open-union -->"
# The opening marker of a generated region, whatever its name: what `body_ids` and `REG016` take
# out of a body from, to the closing one.
GENERATED_OPEN = re.compile(r"<!-- generated:.*?-->")




# What `product.index.yaml` now answers, and what a manifest used to answer by hand while
# claiming to be generated. Kept as a list rather than folded into the schema because these
# are not illegal fields -- they are answers that have moved, and the finding has to say
# where they moved to.
MOVED_TO_INDEX = {
    "open_decisions": "the registers, composed by `--emit-index`",
    "open_risks": "`RSK.md` §state, which is where a risk is actually written",
    "active_changes": "the `CHG` records themselves",
}


# `GLOSSARY §Tenant`, with or without the backticks around the file name. The section sign
# is the whole convention and it is worth one: "see the glossary" is not a reference, it is
# a gesture, and nothing can resolve it.
# The pipe is in the stop set because a citation is very often written inside a table cell,
# and without it the match ran to the end of the row: a document citing a term in a column
# produced a finding naming `'Metriche | routed |'`, which resolves to nothing for a reason
# that has nothing to do with the glossary.
GLOSSARY_CITE = re.compile(r"GLOSSARY`?\s*§\s*([^`\n,.;:)\]|]+)")

# `§Metrics`, `§Domain terms` -- the headings of the glossary itself, and the section sign is
# required. Pointing a reader at a section is a legitimate citation and resolves to no term
# by construction, so a check that only knows terms would report the one form of reference
# that cannot be wrong.
#
# WITHOUT THE `§` THIS EXEMPTED EVERY HEADING IN THE FILE, which handed back the hole the
# `terms:` map was added to close: a word defined only as `### Freshness` in the body, absent
# from the map, resolved a citation and reported nothing. That is resolving against prose
# headings, which two checks here already went quiet for once.
GLOSSARY_SECTION = re.compile(r"^#{1,6}\s*§\s*(.+?)\s*$", re.M)


def declared_entries(arts: list[Artifact]) -> set[str]:
    """Every entry id any register in the repository declares."""
    return {od for a in arts if a.type == "open-register"
            for od in (a.meta.get("entries") or {})}


def check_glossary_terms(arts: list[Artifact], report: Report) -> None:
    """A term cited by a document and defined by nobody.

    The pair whose second end nothing resolved. A data contract sending a reader to the
    glossary for what a column means is a reference exactly like `derives_from`, and a
    contract citing three terms that the glossary does not contain reads as defined and is
    not -- which is more expensive than citing nothing, because the reader stops looking.

    Resolved against `terms:` and not against the `###` headings of the body, because this
    framework has already been bitten once by an index built on prose: two checks read
    headings and lines, somebody reworded a label, and both went quiet reporting nothing.
    """
    glossaries = [a for a in arts if a.type == "glossary"]
    declared: dict[str, tuple[str, dict]] = {}
    sections: set[str] = set()
    for g in glossaries:
        for name, row in as_map(g.meta.get("terms")).items():
            declared[str(name).strip().lower()] = (g.rel, row if isinstance(row, dict) else {})
        sections |= {m.group(1).strip().lower()
                     for m in GLOSSARY_SECTION.finditer(g.body)}

    known = declared_entries(arts)
    for term, (rel, row) in sorted(declared.items()):
        blocked = row.get("blocked_by")
        if blocked and blocked not in known:
            report.add("REF005", rel,
                       f"the term {term!r} says its definition is blocked by {blocked!r}, "
                       "which no register in this repository declares. Either the decision "
                       "was taken and the term is waiting on nothing, or the id is a typo "
                       "and the reason this word has no definition is not written down "
                       "anywhere.")

    for a in arts:
        if a.type == "glossary":
            continue
        for m in GLOSSARY_CITE.finditer(a.body):
            name = " ".join(m.group(1).split()).strip("*_`")
            if name.lower() in sections:
                continue
            if not glossaries:
                report.add("REF005", a.rel,
                           f"this document sends a reader to the glossary for {name!r} and "
                           "there is no glossary in this repository.")
            elif not declared:
                report.add("REF005", a.rel,
                           f"this document cites {name!r} and no glossary declares any "
                           "`terms:`, so nothing can say whether the word is defined. The "
                           "definitions may well be in the body; what is missing is the "
                           "half a reference can be resolved against.")
            elif name.lower() not in declared:
                report.add("REF005", a.rel,
                           f"this document cites {name!r} and no glossary declares it. A "
                           "citation that resolves to nothing is worse than none: the "
                           "reader stops looking, and the word goes on meaning whatever "
                           "each document assumed.")


def check_decisions_leave_open(arts: list[Artifact], report: Report,
                               project: dict | None = None) -> None:
    """What a decision did not settle, named where it can be counted.

    A `DEC` that says in its prose that something remains explicitly open leaves a question
    that no register holds and no count of open decisions includes. `leaves_open: []` is the
    answer when there is nothing, and it is a different claim from the field being absent --
    the third time this repository has had to buy that distinction, after `entries: {}` and
    `products: [all]`.

    From 4.16.0 pinned (`UNREGISTERED_REASON_SINCE`) a decision that says in
    `unregistered_reason` why it leaves something unregistered carries no `REG014`: the debt
    stays where `open_unregistered` counts it, and the reason is the decision's own.
    """
    known = declared_entries(arts)
    reasons = rules_hold(project or {}, UNREGISTERED_REASON_SINCE)
    for a in arts:
        if a.type != "decision-record" or a.meta.get("status") == "superseded":
            continue
        if "leaves_open" not in a.meta:
            report.add("REG012", a.rel,
                       "this decision does not say what it leaves open. `leaves_open: []` "
                       "is the answer when it settles everything it touched, "
                       f"`[{UNREGISTERED}]` when it left something nobody has written down "
                       "yet, and both are different statements from saying nothing: a "
                       "question a decision names in its prose and no register holds is a "
                       "question nobody is counting.")
            continue
        declared = as_list(a.meta.get("leaves_open"))
        reason = a.meta.get(UNREGISTERED_REASON)
        said = reasons and isinstance(reason, str) and bool(reason.strip())
        if UNREGISTERED in declared and not said:
            others = [od for od in declared if od != UNREGISTERED]
            also = f" It also names {', '.join(others)}." if others else ""
            status = a.meta.get("status")
            # The way out the decision still has: a `proposed` one is written yet, and says why
            # in its own field; an `accepted` one does not change, and its annotation says it.
            out = ("Write the entry and name it here." if not reasons else
                   "Write the entry and name it here, or, if it stays unregistered on purpose, "
                   f"say why in `{UNREGISTERED_REASON}`. On a decision the main line holds "
                   "already, in the additive mode, whoever holds `join` writes it at a join, "
                   "and an annotation of this finding, an `AN001` from then on, stays "
                   "`administer`'s to take away." if status == "proposed" else
                   "Write the entry and name it here. An accepted decision does not change: "
                   "its reason is an annotation." if status == "accepted" else
                   "Write the entry and name it here.")
            report.add("REG014", a.rel,
                       "this decision leaves something open that no register holds, and "
                       f"says so.{also} The debt is declared and that is the whole "
                       "difference from the silence next door -- but it is still a question "
                       "nobody can find, nothing ranks by cost to reverse, and no count of "
                       f"what is open includes. {out}")
        for od in declared:
            if od == UNREGISTERED:
                continue
            if od not in known:
                report.add("REG012", a.rel,
                           f"this decision leaves {od!r} open and no register declares it. "
                           "The open half of a decision is only open if somebody can find "
                           "it, and a register is where it gets looked for. If the entry "
                           f"has not been written yet, `{UNREGISTERED}` is how to say so.")


def check_commitments_and_risks(arts: list[Artifact], report: Report,
                                project: dict | None = None) -> None:
    """The pair that had no second end because neither register could be read.

    A commitment beyond what exists yet is supposed to produce a risk and an open entry.
    Both halves were markdown tables until now, so nothing could join them, and in a real
    repository the two failures showed up together: a product carrying eleven commitments
    and no risk register at all, and -- in another product -- a commercial risk tracking a
    claim that the commitments file did not contain. A risk with no promise behind it is a
    risk nobody will renegotiate, because there is nothing to renegotiate.
    """
    cmts = {cid: (a.rel, row)
            for a in arts if a.type == "commitments"
            for cid, row in as_map(a.meta.get("commitments")).items()
            if isinstance(row, dict)}
    risk_files = [a for a in arts if a.type == "risk-register"]

    # FROM 4.16.0 PINNED A `CMT` IS DECLARED BY ONE FILE (`REG017`, `ROWS_SPLIT_SINCE`): a
    # product's rows may live in `products/<p>/COMMITMENTS.md`, and a `CMT` in two files was read
    # from whichever came last, in silence -- the map above keeps doing so, so that what `XP005`
    # and `XP007` read does not move. Said on each file after the first, by its path, as
    # `REG007` says an entry.
    if rules_hold(project or {}, ROWS_SPLIT_SINCE):
        first: dict[str, str] = {}
        for a in sorted((a for a in arts if a.type == "commitments"),
                        key=lambda a: a.rel.replace("\\", "/")):
            for cid in as_map(a.meta.get("commitments")):
                if cid not in first:
                    first[cid] = a.rel
                    continue
                report.add("REG017", a.rel,
                           f"{cid} is also declared by {first[cid]}. A commitment is one row, "
                           "and every reader of it -- the risk that names it, the triage of "
                           "an `ICG`, a reference -- finds one of the two and not the other, "
                           "whichever was read last. Keep the row in one file: in "
                           "`products/<p>/COMMITMENTS.md` when it binds that product alone, "
                           "else at the root.")

    # WHICH PROMISES HAVE SOMEBODY BEHIND THEM. A risk that names a commitment is the
    # exposure owned; `closed` and `expired` are the two states that say it is not owned any
    # more, the same pair `REF006` already excludes. Read across every register and not only
    # the ones of the products the promise binds: the question is whether anybody has taken
    # responsibility at all, and a risk filed under the wrong product is `REG008`, said
    # better there than by a second finding about the same row.
    owned = {row.get("commitment")
             for a in risk_files
             for row in as_map(a.meta.get("risks")).values()
             if isinstance(row, dict) and row.get("state") not in ("closed", "expired")}

    # Which products have a risk register, read off the directory the register sits in,
    # the same way a register's scope is read everywhere else here.
    dirs = product_dirs(arts)
    # A REGISTER THAT SAYS SOMETHING, AND NOT A FILE THAT EXISTS. Until 3.0.0 this was
    # the set of products with an `RSK.md`, so `risks: {}` cleared the finding -- and an
    # empty map is exactly the state in which `REF006` and `XP007` also have nothing to
    # iterate, so one empty field took three checks down and the file on disk answered
    # for all of them. `REG004` reports the map nobody wrote, on its own account.
    covered = {dirs[a.path.parent][0] for a in risk_files
               if a.path.parent in dirs and a.meta.get("risks")}

    # A PROMISE NOBODY HAS RECEIVED CREATES NO EXPOSURE, AND COUNTING IT WEAKENS THE
    # FINDING RATHER THAN STRENGTHENING IT. `not-yet-issued` is the row that exists in an
    # internal document and has been said to nobody -- the state `COMMITMENTS.md` puts first
    # because it is the only one where the remedy costs an afternoon. There is no risk to
    # own yet. A finding that counted it invited the obvious check, and whoever checked
    # found one of the eleven had never been said to anybody and began doubting the other
    # ten: a number that does not survive being verified takes the argument down with it.
    every = sorted({prod for prod, _ in dirs.values()})
    promised: dict[str, list[str]] = {}
    withheld: dict[str, list[str]] = {}
    for cid, (rel, row) in sorted(cmts.items()):
        named = as_list(row.get("products"))
        # A COMMITMENT THAT NAMES NOBODY IS PAIRED WITH NOTHING, AND NOTHING SAID SO. The
        # whole join runs through this field: with it empty the promise cannot reach a risk
        # register, a product's derived view or this check, and the row still reads as
        # filled in. Same silence-with-two-meanings as an entry at the root -- somebody
        # meant every product, or nobody asked -- and the same answer: `[all]` says it.
        if not named:
            report.add("XP006", rel,
                       f"{cid} names no `products:`. Nothing can pair it with anything: not "
                       "a risk register, not a product's derived view, not the check that "
                       "asks whether the exposure it creates has a home. Name the products "
                       "it binds, or `[all]` when the promise is about the whole suite.")
            continue
        # `[none]` IS AN ANSWER ON AN OPEN ENTRY AND NOT ON A PROMISE. An open question can
        # be about the repository or its tooling and bind no product; a commitment is
        # something somebody was told, and a promise binding no product has no exposure to
        # own, no risk register to reach and nothing an `EVP` could ever measure. Reported
        # rather than silently bucketed under a product called `none`, which is the shape
        # `[all]` had before it was a word.
        if NO_PRODUCTS in named:
            report.add("XP006", rel,
                       f"{cid} declares `[{NO_PRODUCTS}]`. On an open entry that says the "
                       "subject is not a product; on a promise it says nobody was promised "
                       "anything about anything, and then the row is not a commitment. Name "
                       f"the products it binds, or `[{ALL_PRODUCTS}]` when it is the whole "
                       "suite.")
            continue
        # `[all]` was being read as a product called `all`, which no repository has, so a
        # promise about the whole suite bound nothing. It binds every product there is.
        targets = every if ALL_PRODUCTS in named else named
        bucket = withheld if row.get("status") == "not-yet-issued" else promised
        for prod in targets:
            bucket.setdefault(prod, []).append(cid)

    for prod in sorted(set(promised) | set(withheld)):
        ids = promised.get(prod, [])
        if not ids or prod in covered or prod not in {p for p, _ in dirs.values()}:
            continue
        held = withheld.get(prod, [])
        aside = (f" ({len(held)} more are `not-yet-issued` and are not counted: nothing has "
                 "been said to anybody yet, so there is no exposure to own.)" if held else "")
        folder = ({p: rel for p, rel in dirs.values()}.get(prod)
                  if rules_hold(project or {}, PRODUCT_FOLDER_SINCE) else None)
        report.add("XP005", f"{folder or f'products/{prod}'}/RSK.md",
                   f"{prod!r} carries {len(ids)} commitment(s) that have been made -- "
                   f"{', '.join(sorted(ids))} -- and no risk register that declares "
                   f"anything.{aside} A promise made before the thing exists is the "
                   "ordinary case here and it is supposed to leave two marks: a risk "
                   "somebody owns and an entry in the register. With no `risks:` to read "
                   "the first one has nowhere to be, and the exposure lives only in the "
                   "sentence that created it.")

    # A PROMISE DECLARED BEYOND REACH, AND NOBODY ON THE HOOK FOR IT. `COMMITMENTS.md`
    # §Owed a conversation is the mandatory section for the two rows whose next move is not
    # building anything, and this is the first of them: out of technical reach, so it will
    # not be delivered and somebody is planning around it. The remedy is a renegotiation and
    # the register cannot hold one -- what it can hold is the name of whoever owns the
    # exposure until the conversation happens, which is a risk row naming the promise.
    #
    # AND IT IS WHAT MAKES A CARVE-OUT SAFE. `ICG` §3 stops a triage on a candidate that
    # contradicts a promise still standing and passes over one that contradicts a row
    # already written off -- because stopping the candidate does not make the promise
    # possible, and the alternative is the small share of commercial promises that were
    # never buildable holding up every candidate that touches them, in every cycle, for a
    # call that has to be made once. That is only safe while writing a row off cannot make
    # it disappear quietly: `out-of-reach` would otherwise be the cheapest way to remove a
    # promise from the triage's attention and from everybody's. This is the check that keeps
    # the write-off honest -- somebody's name stays on it.
    #
    # `renegotiated` and `met` are settled, and `not-yet-issued` was said to nobody -- the
    # state `XP005` already declines to count, for the same reason: no exposure yet, and the
    # remedy is an internal document, not a phone call.
    for cid, (rel, row) in sorted(cmts.items()):
        status, feas = row.get("status"), row.get("feasibility")
        if status in ("not-yet-issued", "renegotiated", "met") or cid in owned:
            continue
        if feas != "out-of-reach" and status != "unsatisfiable":
            continue
        which = ("is `unsatisfiable`" if status == "unsatisfiable"
                 else "is out of technical reach")
        report.add("XP007", rel,
                   f"{cid} {which} and no live risk names it. §Owed a conversation says "
                   "what this row is owed is a renegotiation, and a promise whose exposure "
                   "nobody owns is not renegotiated by being filed: every triage from here "
                   "reads it as a promise still standing and stops on the candidate that "
                   "contradicts it. Give it a row in the risk register of a product it "
                   f"binds, with `commitment: {cid}`, and the triage can cite the owner and "
                   "carry on; move the status to `renegotiated` once the conversation has "
                   "happened.")

    for a in arts:
        if a.type != "risk-register":
            continue
        for rid, row in sorted(as_map(a.meta.get("risks")).items()):
            if not isinstance(row, dict):
                continue
            named = row.get("commitment")
            if named and named != NO_COMMITMENT and named not in cmts:
                report.add("REF006", a.rel,
                           f"{rid} names {named!r}, which no commitments register declares. "
                           "The risk is about a promise nobody can find, so nothing can be "
                           "renegotiated and nothing can be closed by the promise changing.")
            elif not named and row.get("category") == "commercial" \
                    and row.get("state") not in ("closed", "expired"):
                # ASKS, AND DOES NOT ASSERT. This used to say the risk was a claim recorded
                # as a promise nowhere, which is false of every commercial risk that is not
                # about a promise -- and there is no category for those, so the only way to
                # silence it was to file the risk under something untrue. Two readings, and
                # the field can now hold either answer.
                report.add("REF006", a.rel,
                           f"{rid} is a commercial risk and says nothing about a promise. "
                           "Either somebody promised this and the commitments register does "
                           "not have it -- in which case the exposure cannot be "
                           "renegotiated, because there is no record of a promise to "
                           f"renegotiate -- or it is an exposure nobody promised, and "
                           f"`commitment: {NO_COMMITMENT}` says so. The two are different "
                           "risks with different remedies, and silence reads as the first.")


def body_ids(a: Artifact, spec: dict, prefixes: tuple[str, ...] = ()) -> set[str] | None:
    """The ids the body of a register still carries, or None when it has no body to read.

    Two shapes, declared per type in the registry as `body_ids.from`. A table, where the id
    is the first cell of each row inside one section -- §state of a risk register, and only
    that section: §events names risks too and it is a history, so a closed risk keeps its
    line there. Or a heading, `### CMT-001 · title`, which is how the other two write an
    entry.

    None and an empty set are different answers and the caller needs both apart. A register
    whose §state section is missing entirely has no rows to compare, and reporting every id
    in the map as missing from a section that does not exist says the wrong thing: `SEC001`
    is the finding for an absent section.

    AND ONLY THE PREFIXES THIS TYPE DECLARES, WHICH IS `inline_id_declarations` BEING READ BY
    THE FUNCTION THAT NEEDED IT. That key exists to say which identifiers a body *defines*
    rather than only cites, and its own comment says which half matters: "Every one of these
    registers also cites identifiers it does not own, constantly". A register that argues in a
    table -- one row per decision, the id in the first cell -- had every citation read as a
    half-written entry, and there is no textual signal that separates the two:
    `| DEC-011 | framework and products in two repositories |` is exactly the shape an
    entry-in-a-table has. The prefix is the only signal, and it was already declared. Empty
    `prefixes` means no filter, which is what a type with no row there gets.

    TWO COSTS, WRITTEN HERE BECAUSE THIS IS WHAT THE SILENCE IS PAID WITH.
    A MISTYPED PREFIX GOES QUIET. `### DEC-083 - ...` written where `OD-083` was meant is
    reported today and is not after this. It bites only when the mistyped id *exists*, because
    otherwise the reference checks report it dangling -- so the loss is narrow, but it is a
    loss and not a refinement, and somebody widening this filter should know it was priced.
    A REGISTER THAT RENAMES ITS FAMILY DISAGREES ASYMMETRICALLY. A project whose open register
    held `QST-*` ids would have a silent body and a map reporting every row as missing from
    it: loud in one direction and quiet in the other. That is the right way round, because the
    map is the authority -- but somebody reading only the body half would see a clean register.
    """
    id_in = re.compile(r"\b([A-Z]{2,4}-\d{3,})\b")

    def mine(ids: set[str]) -> set[str]:
        """Only the ids this register type declares -- `inline_id_declarations`."""
        return {i for i in ids if not prefixes or i.split("-", 1)[0] in prefixes}

    def rows_of(chunk: str) -> set[str]:
        """The first cell of every table row in `chunk`, which is where a register puts the id."""
        found = set()
        for line in chunk.splitlines():
            line = line.strip()
            if line.startswith("|"):
                found |= set(id_in.findall(line.strip("|").split("|", 1)[0]))
        return found

    # A GENERATED REGION IS NOT THIS REGISTER'S OWN WRITING, AND §5 OF A ROOT OPEN REGISTER IS
    # THE CASE THAT MATTERS. `--emit-index` composes every register in the repository into a
    # table there, ids in the first column, and those ids belong to the registers under each
    # product. Read as body, the root register would appear to carry entries its own map does
    # not declare -- a finding on precisely the arrangement the framework asks for, which is
    # how a check gets switched off.
    body = re.sub(r"<!-- generated:.*?-->.*?<!-- /generated -->", "", a.body, flags=re.S)

    if spec.get("from") == "table":
        marker = f"<!-- section: {spec['section']} -->"
        if marker not in body:
            return None
        return mine(rows_of(body.split(marker, 1)[1].split("<!-- section:", 1)[0]))

    # EITHER SHAPE, BECAUSE BOTH ARE WRITTEN, AND THE SECOND IS AN ALTERNATIVE RATHER THAN AN
    # ADDITION. The templates give each entry a `### CMT-001 · title` heading with the
    # reasoning under it; a register adopted from before the framework, or one written by
    # somebody who preferred a table, puts the same ids in a first column. Both are the body
    # saying the entry exists, and a check that recognised only one would report a register
    # for its formatting while calling it a missing row.
    #
    # SO THE TABLE IS READ ONLY WHERE THE HEADINGS SAY NOTHING. The sentence above was written
    # about a register that has no headings, and it was applied as "read the tables too",
    # which is wider than the case it was written for. What that cost: a register keeping a
    # section to declare an identifier space retired from another repository -- a table
    # mapping *there* to *here*, prefixes identical because the collision is between two
    # repositories -- had those ids read as entries of its own, and the finding landed on the
    # one section that exists to prevent the confusion the finding described. No prefix filter
    # can separate them, because there is nothing textual to separate.
    #
    # WHAT IT COSTS, AND THE COST IS VISIBLE RATHER THAN SILENT. A register caught halfway
    # through migrating from one shape to the other -- some entries already headings, the rest
    # still rows -- loses the rows. They do not disappear: they come back as `REG015` saying
    # they are in the map and nowhere in the body, which is a different finding that somebody
    # reads. A cost that shows up as another finding is a cost somebody sees.
    #
    # EVERY ID IN THE HEADING AND NOT THE FIRST. `### OD-038 and OD-039 moved down to the
    # product register` is one line declaring two entries, and taking the first made the
    # composition of a finding depend on the order the prose happened to use. The price is the
    # other direction: a heading that cites an entry rather than declaring one now counts as
    # declaring it, and that is a silence. It is the narrower risk, because a register's
    # headings name their own entry and citations live in the prose under them.
    headings = set()
    for line in body.splitlines():
        if re.match(r"^#{2,4}\s", line):
            headings |= set(id_in.findall(line))
    headings = mine(headings)
    return headings or mine(rows_of(body))


def check_register_halves(arts: list[Artifact], registry: dict, report: Report) -> None:
    """The map and the body of a register carry the same ids, and the map exists at all.

    What is left of a comparison that used to be worth making field by field, before the
    fields stopped being in two places. `REG015` is the id sets, both directions; `REG004`
    is the map that was never written -- reported here for the risk and commitments
    registers, and at `check_open_register` for the open one, which has an exemption of its
    own for the generated union at the root.
    """
    types = registry["types"]
    for a in arts:
        spec = types.get(a.type or "", {})
        decl = spec.get("body_ids")
        if not decl:
            continue
        field = decl["map"]
        rows = a.meta.get(field)
        if not isinstance(rows, dict):
            # The open register says this itself, with the union exemption the other two
            # cannot have: there is no composed view of risks or of commitments, because
            # there is one of each in the repository.
            if a.type != "open-register":
                report.add("REG004", a.rel,
                           f"no `{field}:` in the front matter. The body may say anything "
                           f"it likes and every check that reads this register has nothing "
                           f"to read, so it reports clean however it is filled in.")
            continue
        prefixes = tuple(registry.get("inline_id_declarations", {}).get(a.type) or ())
        in_body = body_ids(a, decl, prefixes)
        if in_body is None:
            continue
        exempt = set(decl.get("exempt_status") or ())
        missing_from_body = {
            i for i, row in rows.items()
            if i not in in_body
            and not (isinstance(row, dict) and row.get("status") in exempt)
        }
        if missing_from_body:
            report.add("REG015", a.rel,
                       f"{', '.join(sorted(missing_from_body))} "
                       f"{'is' if len(missing_from_body) == 1 else 'are'} in `{field}:` and "
                       "nowhere in the body. The row validates and carries no argument, no "
                       "owner and nothing a person can act on.")
        missing_from_map = in_body - set(rows)
        if missing_from_map:
            report.add("REG015", a.rel,
                       f"{', '.join(sorted(missing_from_map))} "
                       f"{'is' if len(missing_from_map) == 1 else 'are'} written in the body "
                       f"and not in `{field}:`. Every check here reads the map, so as "
                       "written this is invisible to all of them while a person reading the "
                       "document sees it.")


LABEL_AT_HEAD = re.compile(r"\s*(?:[-*]\s+)?\*{0,2}([A-Za-z_][A-Za-z_ ]{2,24}?)\*{0,2}\s*:")
TABLE_RULE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
ID_IN_CELL = re.compile(r"\b([A-Z]{2,4}-\d{3,})\b")

# What a line says once the list marker and any label have been taken off it, which is the
# prose equivalent of a table cell. Comparing that whole against the whole value is the only
# safe way to look for a value outside a table: searching for the value *inside* the line
# reported `default_in_force: Italian only` against a body line reading
# `- **Question:** Italian only, or Italian and English?`, where the question is about that
# choice and repeats nothing. Found in this repository's own fixtures, which is what they are
# for.
STRIP_MARKER = re.compile(r"^[-*]\s+")
STRIP_LABEL = re.compile(r"^\*{0,2}[A-Za-z_][A-Za-z_ ]{0,30}?\*{0,2}\s*:\s*")


def _payload(line: str) -> str:
    s = STRIP_MARKER.sub("", line.strip())
    return _as_value(STRIP_LABEL.sub("", s))


def _as_label(s: str) -> str:
    return str(s).strip().lower().replace(" ", "_")


def _as_value(s) -> str:
    return " ".join(str(s).strip().lower().split())


def check_body_repeats_a_field(arts: list[Artifact], registry: dict,
                               report: Report, project: dict | None = None) -> None:
    """A field the map owns, written in the body again, found two ways because it takes two.

    THE LABEL FINDS THE SHAPE AND THE VALUE FINDS THE FACT, AND EACH IS BLIND WHERE THE OTHER
    SEES. Both holes were measured on this repository's own fixtures rather than argued about:

      by label only    a risk table with columns `Likelihood` and `Impact` writing `medium`
                       and `high`, where the map holds `M` and `H`. The same fact in two
                       spellings, which is the duplication that costs most because the two
                       halves cannot be seen to agree. The value search finds nothing.
      by value only    a commitments table whose column is `To whom` and whose cells are the
                       `to:` of the map, verbatim. The label is a paraphrase of the field
                       name, in English, so a vocabulary of field names misses it without
                       anybody changing language. The label search finds nothing.

    WHICH ANSWERS THE QUESTION THIS CHECK KEPT BEING ASKED: it needs a vocabulary only because
    it looks for a label. Looking for the value needs none, and of the twenty-one fields the
    three registers' maps own, eight are enums whose values are short common words -- so the
    value can be compared as a whole cell against a whole value, and must not be searched for
    inside prose. That is the boundary, and it is why the label half stays.

    THE MESSAGE HAS TO SAY WHICH ONE SPOKE, and that is a rule rather than a nicety. The
    repairs are different: a label with the map's value under it is a column to delete; a
    label with something else under it is two claims and somebody has to decide which is
    true before deleting either; a value with no label is the same duplication wearing a name
    the check cannot recognise, so the finding has to say where it is.
    """
    types = registry["types"]
    for a in arts:
        spec = types.get(a.type or "", {})
        decl, maps = spec.get("body_ids"), spec.get("maps") or {}
        if not decl:
            continue
        rule = (maps.get(decl["map"]) or {}).get("fields") or {}
        owned = {f for key in ("required", "optional", "lists") for f in (rule.get(key) or ())}
        # The keys of a known issue are fields of the map from `KI_TRIGGERS_SINCE` pinned: below,
        # a body that writes `Closes when:` repeats nothing the project's version declares.
        if a.type == "open-register" and not rules_hold(project or {}, KI_TRIGGERS_SINCE):
            owned -= set(KI_KEYS)
        if not owned:
            continue
        enums = set(rule.get("enums") or {})
        rows = as_map(a.meta.get(decl["map"]))
        body = re.sub(r"<!-- generated:.*?-->.*?<!-- /generated -->", "", a.body, flags=re.S)
        lines = body.splitlines()
        found: dict[str, dict[str, list[int]]] = {}

        def note(field: str, how: str, line_no: int) -> None:
            seen = found.setdefault(field, {"label": [], "value": []})
            if line_no not in seen[how]:
                seen[how].append(line_no)

        for n, line in enumerate(lines, 1):
            # THE LABEL, at the head of a line: `- **Trigger:** ...`, the shape the templates
            # carried before 3.0.0 and the one a hand goes back to first.
            m = LABEL_AT_HEAD.match(line)
            if m and _as_label(m.group(1)) in owned:
                note(_as_label(m.group(1)), "label", n)
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            # THE LABEL AGAIN, in the only other place a register writes one: the header of a
            # column. A table is where a register that argues in rows keeps its duplication,
            # and there is no colon and no bullet anywhere in it.
            if n < len(lines) and TABLE_RULE.match(lines[n]):
                for c in cells:
                    if _as_label(c) in owned:
                        note(_as_label(c), "label", n)
            # THE VALUE: this row's own cells against what the map holds for this row. Keyed
            # on the id in the first cell, so nothing is searched for and nothing is guessed:
            # either the cell is the value or it is not.
            ids = ID_IN_CELL.findall(cells[0]) if cells else []
            if ids and ids[0] in rows:
                row = as_map(rows[ids[0]])
                for field in owned:
                    v = row.get(field)
                    if isinstance(v, str) and _as_value(v) and any(
                            _as_value(c) == _as_value(v) for c in cells[1:]):
                        note(field, "value", n)

        # THE VALUE IN A REGISTER THAT ARGUES IN HEADINGS, where there are no cells to compare
        # and the region under the entry's heading is the delimited place instead. The line is
        # reduced to what it says -- list marker off, label off -- and compared whole, exactly
        # as a cell is. Enum fields are excluded on top of that: `open` and `high` are whole
        # answers to other questions, and a check reporting those would be off in a week.
        if decl.get("from") != "table":
            heads = [(n, m.group(1)) for n, line in enumerate(lines, 1)
                     for m in [re.match(r"^#{2,4}\s+.*?\b([A-Z]{2,4}-\d{3,})\b", line)] if m]
            for i, (n, eid) in enumerate(heads):
                if eid not in rows:
                    continue
                stop = heads[i + 1][0] - 1 if i + 1 < len(heads) else len(lines)
                row = as_map(rows[eid])
                for field in owned:
                    v = row.get(field)
                    if field in enums or not isinstance(v, str) or not _as_value(v):
                        continue
                    for k in range(n, stop):
                        if _payload(lines[k]) == _as_value(v):
                            note(field, "value", k + 1)

        for field in sorted(found):
            by = found[field]
            where = sorted(set(by["label"]) | set(by["value"]))
            shown = ", ".join(str(x) for x in where[:10])
            more = f" and {len(where) - 10} more" if len(where) > 10 else ""
            if by["label"] and by["value"]:
                what = ("The body names it and carries the value the map holds. Two homes for "
                        "one fact and every check here reads the other one: delete it from the "
                        "body, the map already has it.")
            elif by["label"]:
                what = ("The body names it and what it writes underneath is not what the map "
                        "holds. That is two claims rather than one repeated, and which of them "
                        "is true is not decidable from here: decide before deleting either.")
            else:
                what = ("The body carries the value the map holds without naming the field, so "
                        "nothing looking for a label would find it. Same duplication, and the "
                        "line numbers are where it is.")
            report.add("REG016", a.rel,
                       f"`{field}` is a field of `{decl['map']}:` since "
                       f"{KI_TRIGGERS_SINCE if field in KI_KEYS else '3.0.0'}, and the body "
                       f"writes it again on {len(where)} line(s): {shown}{more}. {what}")


# The notation a `path` pattern is written in, and the whole of it. Four tokens and nothing
# else, so that a pattern can be read by a person and by this function and mean the same thing.
# Written here because the registry declares the same four beside the patterns: two statements
# of one rule is what this check exists to stop, and the fix is that the registry's is the
# prose and this is the parser, not two parsers.
#
# `-slug` INCLUDES ITS HYPHEN AND IS OPTIONAL, which is the token that carries the correction.
# Thirteen types number their files and until 3.3.0 exactly one of them said so; the other
# twelve declared `PREFIX-NNN.md` while real files carry `PREFIX-001-some-words.md`. The
# convention was one rule written out thirteen times by hand, which is the shape this whole
# area is about.
PLACEMENT_TOKENS = ((("<p>", "<i>"), "[^/]+"),
                    (("-slug",), "(?:-[^/]+)?"),
                    (("NNN",), r"\d{3,}"))


def placement_pattern(one: str) -> re.Pattern:
    """One declared placement, as something that can be matched against a path."""
    marks: dict[str, str] = {}
    s = one.strip()
    for i, (tokens, rx) in enumerate(PLACEMENT_TOKENS):
        mark = f"QQ{i}QQ"                      # letters and digits: `re.escape` leaves it alone
        for tok in tokens:
            s = s.replace(tok, mark)
        marks[mark] = rx
    s = re.escape(s)
    for mark, rx in marks.items():
        s = s.replace(mark, rx)
    return re.compile("^" + s + "$")


def placements(spec: dict, project: dict | None) -> list[str]:
    """The placements of a type, its `path`, that hold for this project: each but those whose
    version in `path_since` the project does not pin (`rules_hold`), in their order. The one
    reader of `path_since`: a placement a version brought is a `LOC001` below it, as before."""
    since = spec.get("path_since") if isinstance(spec.get("path_since"), dict) else {}
    return [one for one in as_list(spec.get("path"))
            if one not in since or rules_hold(project or {}, str(since[one]))]


def check_placement(arts: list[Artifact], registry: dict, report: Report,
                    project: dict | None = None) -> int:
    """Where an artifact sits, against where its type says it lives.

    THE FILE THAT PRODUCED THIS WAS NOT BROKEN, IT WAS SOMEWHERE ELSE. A working directory
    held a derived planning document that declared `artifact_type: roadmap`, `living`, and a
    product, with legal front matter and a `last_review` fresher than the real roadmap's.
    Every check passed. It was counted as an artifact, it was joined by everything that reads
    `products:` and `lifecycle:`, and because the derived view lists living artifacts by path
    it came out *above* the document it was derived from, with the most recent date beside it.
    A view an agent is told to read first, whose first line is a draft.

    UNTIL NOW `path` COULD NOT HAVE CAUGHT IT, AND NOT BECAUSE NOBODY WIRED IT UP. The field
    was a sentence: five notations nothing declared, three placements for one type separated
    by a typographic bullet, and two declarations that were simply false about this
    repository's own files and had been for months. A field wrong for months is a field
    nobody reads. It is a list of patterns now, the catalog sentence is generated from it, and
    this is the only thing that reads it.

    IT IS A WARNING AND THE REASON IS A LIMIT ON THE EVIDENCE. Measured over every fixture
    here, no artifact sits anywhere its type does not describe -- which is zero out of
    everything that can be observed, and not zero. There is one body of fixtures and it was
    written by the same hand as the patterns. A project that legitimately keeps its artifacts
    elsewhere annotates the findings in `.framework/expected-findings.yaml` -- from 4.16.0
    pinned, those under a product's folder in `products/<p>/expected-findings.yaml` too --
    with the reason and what would end it, which is a door that did not exist when this check
    was first proposed and is what makes it affordable now.

    The placements are those the project's pin holds (`placements`): from 4.16.0 pinned a
    product's `STACK.md` and `COMMITMENTS.md` among them (`ROWS_SPLIT_SINCE`).
    """
    types = registry["types"]
    exempt = sum(1 for spec in types.values() if spec.get("path_not_enforced"))
    for a in arts:
        spec = types.get(a.type or "")
        if not spec or not spec.get("path") or spec.get("path_not_enforced"):
            continue
        rel = a.rel.replace("\\", "/")
        where = placements(spec, project)
        if any(placement_pattern(one).match(rel) for one in where):
            continue
        report.add("LOC001", a.rel,
                   f"this declares `artifact_type: {a.type}`, and a {a.type} lives at "
                   f"{' or '.join('`' + w + '`' for w in where)}. Being somewhere else is not "
                   "a filing preference: the front matter is the half tools read, so this "
                   "file is counted among the repository's artifacts, joined by every check "
                   "that reads `products:` and `lifecycle:`, and listed in the derived view "
                   "of the product it names. If it is the artifact, move it. If it is "
                   "something derived from the artifact, the front matter is what makes it "
                   "claim otherwise.")
    return exempt


def check_product_of_the_directory(arts: list[Artifact], registry: dict,
                                   report: Report, project: dict | None = None) -> None:
    """An artifact filed under one product's directory while declaring another.

    `REG008` IS THIS RULE, WRITTEN FOR AN ENTRY INSTEAD OF FOR A DOCUMENT. A register scoped
    to a product is about that product, and an entry declaring another one is reported: the
    directory says one thing and the field says another. Nothing said the same about the
    document the register is written in, so `products/beta/RMP.md` declaring `products:
    [alpha]` passed everything. `LOC001` passes it too, because both are legal placements for
    a roadmap and the question here is not where the file sits but which of its two statements
    about itself is wrong.

    IT IS A CODE OF ITS OWN AND NOT `REG008` WIDENED, WHICH IS A DECISION AND NOT TIDINESS. An
    annotation in `.framework/expected-findings.yaml` -- or, from 4.16.0 pinned, in a product's
    `products/<p>/expected-findings.yaml` -- joins on `(code, path)` and covers every
    finding sharing that pair, including ones that arrive later. Growing an existing code with
    a class nobody had in mind when they annotated it would make those new findings born
    explained by a reason written about something else, silently. Two codes that resemble each
    other cost a sentence saying how they differ; one code costs a silence.

    WHAT IT COVERS, AND IT IS WIDER THAN IT LOOKS. Seventeen of the thirty types carry `<p>` in
    their placement, so for seventeen the directory names the product. That includes the ones
    a register-shaped rule would never reach: a change contract, a data contract, a release
    note, an impact classification. From 4.16.0 pinned two more, `STACK.md` and
    `COMMITMENTS.md` in a product's folder (`ROWS_SPLIT_SINCE`): the placements read are those
    the pin holds (`placements`), so below it the folder names no product and `LOC001` says the
    file.
    """
    types = registry["types"]
    for a in arts:
        spec = types.get(a.type or "")
        if not spec or spec.get("path_not_enforced"):
            continue
        named = as_list(a.meta.get("products"))
        if not named:
            continue
        rel = a.rel.replace("\\", "/")
        # The product comes from the placement the type declares and not from a guess about
        # the path: the pattern says which segment is `<p>`, so a repository keeping its
        # products somewhere the registry does not describe gets `LOC001` and not this.
        here = None
        for one in placements(spec, project):
            parts = one.strip().split("/")
            if "<p>" not in parts:
                continue
            if placement_pattern(one).match(rel):
                here = rel.split("/")[parts.index("<p>")]
                break
        if here is None:
            continue
        stray = [p for p in named if p not in (here, ALL_PRODUCTS)]
        if stray:
            report.add("LOC002", a.rel,
                       f"this sits in the directory of {here!r} and declares "
                       f"{', '.join(map(repr, stray))}. The directory is how a per-product "
                       "artifact says whose it is, and the field says otherwise: one of the "
                       "two is wrong and no check can say which. If the file is misfiled it "
                       f"belongs under `products/{stray[0]}/`; if the field is wrong it is "
                       "being counted against a product it is not about, and the derived view "
                       "of that product lists it.")


def check_unanswerable(arts: list[Artifact], registry: dict, report: Report,
                       project: dict | None = None) -> int:
    """Fields a map entry declares it cannot answer, and how many there are.

    THE FAILURE THIS ANSWERS IS DESCRIBED IN THE REGISTRY AND WAS LEFT WITHOUT A REPAIR. Faced
    with a vocabulary no value of which is true, the careful writer omits the field, and the
    note beside the vocabularies says what that costs: the honest thing to write is the most
    invisible one, indistinguishable from never having looked. A commitments register carried
    three fields left empty on purpose, because the true assessment was composite and every
    single value of the enum was false on one half of it, and nothing in the framework could
    tell those three from the rows nobody had read.

    WHAT IS CHECKABLE AND WHAT IS NOT, WHICH IS THE HONEST HALF. `settled_by` names an event,
    and no script can know whether an event has happened -- the same limit `REG009` states
    about a trigger. What a script can see is the declaration being contradicted by the
    document that carries it: a field declared unanswerable and answered anyway. That is the
    stale declaration made mechanical, and it is the analogue of `AN001` on the annotation
    file, which is the same guard for the same reason.
    """
    types = registry["types"]
    declared = 0
    codes_out = rules_hold(project or {}, CODES_NOT_DATES_IN_FIELDS_SINCE)
    for a in arts:
        maps = (types.get(a.type or "", {}) or {}).get("maps") or {}
        for field, rule in maps.items():
            spec = rule.get("fields")
            if not spec:
                continue
            required = {f for f in (spec.get("required") or ())}
            known = required | {f for key in ("optional", "lists")
                                for f in (spec.get(key) or ())}
            rows = a.meta.get(field)
            if not isinstance(rows, dict):
                continue
            for key, row in sorted(rows.items()):
                if not isinstance(row, dict):
                    continue
                said = row.get("unanswerable")
                if not isinstance(said, dict):
                    continue
                for name, decl in sorted(said.items()):
                    declared += 1
                    if name not in known:
                        report.add("UNA002", a.rel,
                                   f"{key} declares {name!r} unanswerable, and `{field}:` "
                                   f"has no field by that name. A declaration about a field "
                                   "that does not exist reads as an answer given and is "
                                   "none: nothing joins it, nothing reports it missing, and "
                                   "the field it was meant for is still empty and still "
                                   "silent.")
                        continue
                    if name in required:
                        report.add("UNA002", a.rel,
                                   f"{key} declares {name!r} unanswerable, and `{name}` is "
                                   f"required by `{field}:`. A required field is one the "
                                   "framework has decided every row can answer; if this row "
                                   "genuinely cannot, that is an argument about the "
                                   "vocabulary and it belongs upstream, not in one entry.")
                        continue
                    if row.get(name) not in (None, "", [], {}):
                        report.add("UNA001", a.rel,
                                   f"{key} declares {name!r} unanswerable and carries a "
                                   f"value for it. One of the two is untrue. If the value is "
                                   "right the declaration is stale and goes; if the "
                                   "declaration is right the value is a guess, and a guess "
                                   "in a field every check reads is worse than the emptiness "
                                   "this was written to explain. It says it would be settled "
                                   f"by: {' '.join(str(decl.get('settled_by', '')).split())}")
                        continue
                    settled = str(decl.get("settled_by") or "")
                    if DATE_IN_TEXT.search(CODE_LIKE.sub("", settled) if codes_out
                                           else settled):
                        report.add("UNA003", a.rel,
                                   f"{key} says {name!r} would be settled by a date. It takes "
                                   "the event after which the field would have a true value, "
                                   "in the form `trigger` takes on an open entry and for the "
                                   "reason `REG009` gives: a date written on something nobody "
                                   "has settled is read as a promise by whoever finds it "
                                   "next.")
    return declared


def check_manifest_derived_fields(arts: list[Artifact], report: Report) -> None:
    """A manifest answering a question something else now answers.

    These three were marked GENERATED in the template for months with a note underneath
    admitting nothing generated them, so they were hand written and read as derived: the
    worst of both, because a section labelled generated is a section nobody rereads. They
    are derived now, in `product.index.yaml`, and a manifest that still carries them is a
    second answer to a question that has one -- which is exactly how a repository ends up
    telling three different stories about which entries belong to which product.
    """
    for a in arts:
        if a.type != "product-manifest":
            continue
        for field_name, where in sorted(MOVED_TO_INDEX.items()):
            if field_name in a.meta:
                report.add("FM005", a.rel,
                           f"`{field_name}` is still in this manifest. It is derived now, "
                           f"and the authority is {where}; `product.index.yaml` beside this "
                           "file holds the computed answer. Two answers to one question, "
                           "and the hand written one is the one that goes stale without "
                           "anybody noticing, because the label says it is generated.")


def check_open_register(arts: list[Artifact], report: Report, project: dict | None = None) -> None:
    opens = [a for a in arts if a.type == "open-register"]
    if not opens:
        report.add("REG001", "OPEN.md",
                   "no open register: an agent has no way to know what has not been "
                   "decided, and will fill the gaps itself")
        return

    # One register per product, at the product's own root. It is not a convenience: the
    # register is the file an agent reads before deciding anything, and an agent working on
    # one product reads the one beside the product. A product without one has its open
    # questions filed under somebody else's heading, or nowhere.
    dirs = product_dirs(arts)
    held = {a.path.parent for a in opens}
    for d, (prod, rel) in sorted(dirs.items(), key=lambda kv: kv[1][0]):
        if d not in held:
            report.add("REG006", f"{rel}/OPEN.md",
                       f"product {prod!r} has no open register of its own. Whatever is "
                       "undecided about it is filed in another product's register or in "
                       "none, and an agent sent to work on this product finds a directory "
                       "that says nothing is open.")

    # THE MARKERS OF A GENERATED REGION IN A REGISTER THAT IS NOT THE ROOT'S (`REG018`, from
    # `COPIED_MARKERS_SINCE` pinned). The template of a register carries the union's section,
    # for the root, and a product's register copied whole keeps it: the generator writes
    # nothing there, and yet what sits between the markers is not read as this register's own
    # (`body_ids`, `REG016`), and the marker excuses a register with no `entries:` (`REG004`).
    # Said here, on the register; none of those readings changes.
    if rules_hold(project or {}, COPIED_MARKERS_SINCE):
        for a in opens:
            if a.rel.replace("\\", "/") != "OPEN.md" and GENERATED_OPEN.search(a.body):
                report.add("REG018", a.rel,
                           "this register carries the markers of a generated region, "
                           "`<!-- generated: ... -->` and `<!-- /generated -->`. They are the "
                           "root's: `--emit-index` writes the union of every register between "
                           "them in the root `OPEN.md` and nowhere else. Here nothing is "
                           "written between them, and what a person writes there no check "
                           "reads -- an entry under a heading is not compared with `entries:`, "
                           "and a register with no `entries:` at all passes for the union. "
                           "Delete the section with its two markers, and move what was written "
                           "between them above it.")

    # A date in a heading binds every entry filed under it, and no field of any entry
    # records it. The tier headings of this framework's own template used to read "decide
    # within the first month", which put a term of time on sixteen entries at once in the
    # first repository that copied them -- and `REG009` could not see it, because it reads
    # the `trigger` of an entry and a heading belongs to no entry.
    #
    # Headings only, and that is what makes this checkable rather than a guess at prose: a
    # line starting with `#` is a structure a person wrote on purpose, and a date in one is
    # addressed to whoever files an entry underneath it.
    codes_out = rules_hold(project or {}, CODES_NOT_DATES_SINCE)
    codes_in_fields_out = rules_hold(project or {}, CODES_NOT_DATES_IN_FIELDS_SINCE)
    for a in opens:
        # A `#` inside a fenced block is a comment in somebody's example, not a heading, and
        # a bash snippet saying `# rigenerato il 2026-09-30` was reported as a heading
        # carrying a date. A false finding costs the trip to the document, and the second
        # trip is the one where somebody stops reading the output.
        # Read as every other reader of a body reads one (`fenced_lines`): a switch at every
        # line that starts with a run took a block inside a block for the end of the outer one.
        for i, (line, fenced) in enumerate(_artifacts.fenced_lines(a.body, any_indent=True), 1):
            if fenced:
                continue
            heading = CODE_LIKE.sub("", line) if codes_out else line
            if line.startswith("#") and DATE_IN_TEXT.search(heading):
                report.add("REG010", a.rel,
                           f"a heading carries a date: {line.strip()[:70]!r}. It applies to "
                           "every entry filed under it and belongs to none of them, so no "
                           "`trigger` records it and nothing will report it going stale. A "
                           "heading says what a group of entries have in common -- what "
                           "changing your mind costs -- and when each of them has to be "
                           "decided is the `trigger` of that entry.")

    # Numbering is one sequence across every register in the repository. `depends_on` and
    # the `derives_from` of a `DEC` resolve an entry by its id alone, so two registers that
    # both start at `OD-001` make those references ambiguous, and the ambiguity resolves
    # itself silently: whichever file was read last wins.
    where: dict[str, str] = {}
    for a in opens:
        rows = a.meta.get("entries")
        for od in rows if isinstance(rows, dict) else ():
            if od in where:
                report.add("REG007", a.rel,
                           f"{od} is also declared by {where[od]}. Entry ids are one "
                           "sequence across every register here, because `depends_on` and "
                           "the `derives_from` of a `DEC` name an entry by its id and "
                           "nothing else. Continue the numbering instead of restarting it, "
                           "and keep the old label in the prose beside the heading.")
            else:
                where[od] = a.rel

    # Only a `DEC` that *derives from* an entry closes it. A `DEC` names an open entry for
    # three different reasons, and inferring closure from the mere mention would flag all
    # three the same way. A warning that is usually wrong teaches people to dismiss it.
    closed_by: dict[str, str] = {}
    decisions: dict[str, Artifact] = {}
    for d in arts:
        if d.type != "decision-record":
            continue
        if d.id:
            decisions[d.id] = d
        if d.meta.get("status") != "accepted":
            continue
        for ref in as_list(d.meta.get("derives_from")):
            if isinstance(ref, str) and ref.startswith("OD-"):
                closed_by[ref] = d.id or d.rel

    for a in opens:
        # Read out of `entries:` in the front matter, not out of the prose. Both of these
        # used to match `- **Cost to reverse:** high` in the body, so translating the label
        # or reformatting the bullet switched them off silently -- and a silent REG003 reads
        # as "nothing high-cost is undecided", which is the answer somebody wanted.
        entries = a.meta.get("entries")
        if not isinstance(entries, dict):
            # One register is allowed to hold no entries, and only one: the union at the
            # root of a repository that files its entries per product. It carries the
            # marker that says so, the marker is what `--emit-index` writes into, and a
            # repository with a single register does not qualify however it is marked.
            # Without this the file that gathers every other register would be reported for
            # being what it is, and the reliable way to clear that finding is to paste the
            # entries back in, which is the divergence the union exists to remove.
            if not (UNION_MARK in a.body and len(opens) > 1):
                report.add("REG004", a.rel,
                           "no `entries:` in the front matter. The body may say anything "
                           "it likes and REG002 and REG003 have nothing to read, so this "
                           "register reports clean however it is filled in.")
            continue

        # What this register is about, read off where it sits. An entry in a product's
        # register that names a different product is filed under the wrong heading: a
        # person reading that directory takes it for the directory's, and the derived view
        # attributes it elsewhere, so the two disagree with nobody being told.
        scope = dirs.get(a.path.parent, (None, None))[0]

        undecided = []
        for od, row in sorted(entries.items()):
            if not isinstance(row, dict):
                continue

            # The register's own instructions call `Default in force` mandatory, and until
            # now only `REG003` looked at it and only on a high cost entry. A medium one with
            # no default passed, which is the field the whole file is built around: a
            # decision not taken does not mean nothing is happening, and naming what is
            # happening is what turns a worry into a decidable question.
            #
            # `OD-` only. A known issue has no default in force and no cost to reverse:
            # those are properties of a choice, and a `KI` is not one.
            if od.startswith("OD-"):
                if row.get("status") == "open" and not str(row.get("default_in_force") or "").strip():
                    report.add("REG005", a.rel,
                               f"{od} is open and names no `default_in_force`. Something is "
                               "happening in the absence of this decision; write it, and "
                               "write `none` when the honest answer is that nothing is.")
                # While it is open, and not after. `cost_to_reverse` is what orders §1, and
                # an entry that has been decided is not in that queue any more: the field
                # was already spent. Asked of a `decided` row it made the documented
                # closure -- write the `DEC`, move the entry to §4 -- report a finding for
                # having been carried out, which is the one direction a check must never
                # fail in.
                if row.get("status") == "open" and not row.get("cost_to_reverse"):
                    report.add("REG005", a.rel,
                               f"{od} is open and declares no `cost_to_reverse`. It is what "
                               "orders this register, and an entry without it is filed "
                               "nowhere.")

            # What forces the decision, and a date on its own does not force anything. The
            # field was called `deadline` until 2.0.0, and a field named for a date collects
            # dates: an end of quarter that reads as a commitment and was picked because the
            # line had to say something. A date is reported bare or beside an event alike --
            # "the external audit, 2026-10-31" -- because the date is the half that gets quoted
            # back, on an entry that is by definition one nobody has decided. What is matched
            # is a year or a full date, so "15/10" passes, as "by the end of the quarter" does.
            # Where the project's rules hold `CODES_NOT_DATES_IN_FIELDS_SINCE`, a code is not a
            # date: naming another entry is what this asks for.
            if row.get("status") == "open":
                trg = row.get("trigger")
                if isinstance(trg, (date, datetime)) or (
                        isinstance(trg, str) and DATE_IN_TEXT.search(
                            CODE_LIKE.sub("", trg) if codes_in_fields_out else trg)):
                    report.add("REG009", a.rel,
                               f"{od} has a date in its `trigger`. A date does not force a "
                               "decision by arriving; something does, and the entry is open "
                               "precisely because nobody has decided when. Name the event "
                               "and drop the date: the second customer, the first line of "
                               "code written against it, the contract, or another entry in "
                               "this register -- `depends_on` for one before the other, "
                               "`decide_with` for two that have to be taken together.")
            if row.get("status") == "decided":
                # Resolved, and not only present. A `closed_by` naming a decision that does
                # not exist has the identical consequence to naming none -- the reasoning
                # cannot be reached -- and it reads better, which makes it worse. Same shape
                # `STK001` already applies to `decided_in`: the record has to exist and be
                # accepted.
                #
                # `OD-` only. The register's own template says a `KI` links a `CHG`, a `DEC`
                # or a `SIG`, so resolving a known issue's closer as a decision record would
                # report the two thirds of that sentence that are not one.
                named = row.get("closed_by")
                dec = decisions.get(named) if isinstance(named, str) else None
                if not named:
                    report.add("REG005", a.rel,
                               f"{od} is `decided` and names no `closed_by`. The decision "
                               "exists somewhere and nothing here points at it, so the "
                               "reasoning has to be found again by whoever asks next.")
                elif not od.startswith("OD-"):
                    pass
                elif dec is None:
                    report.add("REG005", a.rel,
                               f"{od} is `decided` and names {named!r}, which is not a "
                               "decision in this repository. The entry reads as settled and "
                               "the reasoning cannot be reached, which is the state naming "
                               "nothing at all would have left it in.")
                elif dec.meta.get("status") != "accepted":
                    report.add("REG005", a.rel,
                               f"{od} is `decided` and names {named!r}, whose status is "
                               f"{dec.meta.get('status')!r}. An entry closed on a decision "
                               "still in draft, or on one already superseded, is not closed.")
                elif od not in as_list(dec.meta.get("derives_from")):
                    # The two checks disagree about one fact, and one of them is silent.
                    # `REG002` reads closure off `derives_from` and nothing else, on purpose,
                    # so a `decided` entry whose decision does not name it is one `REG002`
                    # could never have caught had the status been left `open`. The chain in
                    # `TRACEABILITY.md` is built from the same field, so the closure is
                    # missing from the graph too.
                    report.add("REG005", a.rel,
                               f"{od} says it was closed by {named}, and {named} does not "
                               f"name {od} in `derives_from`. Closure is read off that field "
                               "everywhere else here -- by `REG002`, and by the traceability "
                               "chain -- so as written this entry is closed in one direction "
                               "only, and invisible in the other.")
            # Against every register and not against this one. Once the entries are filed
            # per product, an entry waiting on a substrate decision is the ordinary case
            # and its `depends_on` points at another file by design. Resolving it locally
            # reported each of those as a dangling reference -- a check firing on the
            # arrangement the framework asks for, which is how a check gets switched off.
            for dep in as_list(row.get("depends_on")):
                if dep not in where:
                    report.add("REG005", a.rel,
                               f"{od} depends on {dep!r}, which no register in this "
                               "repository declares. Either it was decided and the "
                               "dependency is stale, or it is a typo and this entry is "
                               "waiting for nothing.")

            # `decide_with` is the relation `depends_on` cannot express: two entries that
            # have to be taken in one sitting because deciding either alone decides the
            # other by implication. Same resolution, because the failure is the same -- a
            # pairing with an entry nobody can find reads as a pairing that was honoured.
            # Naming itself is reported separately: it looks like a filled-in field and
            # binds the entry to nothing, which is the shape that survives a review.
            for peer in as_list(row.get("decide_with")):
                if peer == od:
                    report.add("REG005", a.rel,
                               f"{od} names itself in `decide_with`. The field says which "
                               "other entry has to be decided in the same sitting, and an "
                               "entry paired with itself is an empty field that reads as a "
                               "full one.")
                elif peer not in where:
                    report.add("REG005", a.rel,
                               f"{od} is to be decided with {peer!r}, which no register in "
                               "this repository declares. Either it was decided and the "
                               "pairing is stale, or it is a typo and this entry is paired "
                               "with nothing.")

            stray = [p for p in as_list(row.get("products")) if p != scope]
            if scope and stray:
                report.add("REG008", a.rel,
                           f"{od} sits in the register of {scope!r} and declares "
                           f"{', '.join(map(repr, stray))}. A register scoped to a product "
                           "is about that product: an entry belonging to another one goes "
                           "in that product's register, and one belonging to several goes "
                           "in the register at the root, where naming them is what the "
                           "field is for.")
            # THE ROOT REGISTER IS WHERE NOTHING ELSE ANSWERS THE QUESTION. Under
            # `products/<p>/` the directory says who an entry is about, which is why the
            # field is normally left off and `REG008` reports one that contradicts it. At
            # the root there is no directory to ask, and an entry with no `products:` binds
            # every product by rule -- indistinguishable from an entry nobody asked the
            # question about. Both look like silence, and one of them is a decision.
            #
            # The same distinction `entries: {}` bought against an absent `entries:`: read
            # and there is nothing, versus nobody filled this in. `products: [all]` is the
            # statement; nothing is the gap.
            #
            # NOT ASKED BEFORE THERE ARE PRODUCTS TO NAME. A repository at day one has a
            # register and no `product.yaml` anywhere -- that is the state `start` is
            # written for, and the whole point of the register is that it fills up before
            # the products do. Asking which products an entry binds when the repository
            # declares none is a question with no available answers, and `[all]` there says
            # nothing. Same shape as not reporting a product in discovery for lacking what
            # discovery has not reached.
            if a.rel == "OPEN.md" and dirs:
                named = as_list(row.get("products"))
                if not named:
                    report.add("REG011", a.rel,
                               f"{od} sits in the register at the root and names no "
                               "`products:`. It binds every product in this repository, "
                               "which may be what somebody meant or may be a question "
                               "nobody asked -- and the two are written identically. Name "
                               "the products it binds, or `[all]` when it really is all of "
                               "them.")
                elif len(named) == 1 and named[0] != ALL_PRODUCTS \
                        and named[0] in {prod for prod, _ in dirs.values()}:
                    # WHAT THE ROOT REGISTER IS FOR, WRITTEN TWICE AND ENFORCED NOWHERE.
                    # `FRAMEWORK.md` says it keeps the entries that belong to no single
                    # product; `REG008` says an entry belonging to one goes in that
                    # product's register. Neither could see this, because `REG008` only
                    # looks inside `products/<p>/` and at the root there is no directory to
                    # contradict. So a green `REG011` came to mean the question was
                    # answered, which is not the same as the answer implying the entry is
                    # where it belongs -- a check that a field is filled in is not a check
                    # that the value is right.
                    #
                    # Only when the product has a directory. An entry naming a product that
                    # has no register anywhere has nowhere to be moved to, and asking is
                    # asking for something impossible; `REG006` is the finding for that,
                    # and it is about the product rather than the entry.
                    report.add("REG013", a.rel,
                               f"{od} sits in the register at the root and binds "
                               f"{named[0]!r} alone. The root is for what belongs to no "
                               "single product; this belongs beside the product, in "
                               f"`products/{named[0]}/OPEN.md`, which is the file an agent "
                               "working on it reads first. Moving it costs a cut and a "
                               "paste: ids are one sequence across every register here, so "
                               "the entry keeps its number and every `depends_on` and "
                               "`derives_from` naming it still resolves.")
                elif len(named) > 1 and ({ALL_PRODUCTS, NO_PRODUCTS} & set(named)):
                    # Both reserved words say how many products are bound, so neither can
                    # share the field with a list, and the two together are the same fault
                    # twice. Reported as one finding rather than three: what the reader has
                    # to do is identical in every case, which is decide which half was meant.
                    words = [w for w in (ALL_PRODUCTS, NO_PRODUCTS) if w in named]
                    others = [p for p in named if p not in (ALL_PRODUCTS, NO_PRODUCTS)]
                    said = " and ".join(f"`[{w}]`" for w in words)
                    report.add("REG011", a.rel,
                               f"{od} declares {said}"
                               + (f" and also names {', '.join(map(repr, others))}"
                                  if others else "")
                               + ". A reserved word answers how many products are bound, so "
                               "it cannot sit beside anything else, and as written the "
                               "reader has to guess which half was the afterthought.")

            if od in closed_by and row.get("status") == "open":
                report.add("REG002", a.rel,
                           f"{od} is still `status: open` but {closed_by[od]} derives from "
                           "it: set it `decided`, name the decision in `closed_by`, and "
                           "move the entry to §4 with a cross reference")
            # `none` however it is qualified: an entry saying "none, because there is no
            # retraining yet" states that nothing is happening, with its reason. Reading only
            # an exact match let that one through, and it is the entry this check exists for.
            # The looseness errs towards reporting an entry that does have a default, which is
            # the cheap direction: the other one hides the most expensive combination there is.
            default = str(row.get("default_in_force") or "none").strip().lower()
            if (row.get("status") == "open" and row.get("cost_to_reverse") == "high"
                    and (not default or re.match(r"none\b", default))):
                undecided.append(od)
        if undecided:
            report.add("REG003", a.rel,
                       f"{', '.join(undecided)}: high cost to reverse and no default in "
                       "force. These have to be decided even on incomplete information, "
                       "because the cost of waiting exceeds the cost of being wrong.")


def _body_offset(a: Artifact) -> int:
    """How many lines of the file come before the first line of `a.body`: line `n` of the body,
    1-based, is line `n` plus this of the file. Read as `discover` reads the file, with universal
    newlines, which keeps the count; 0 where the body is not the tail of the file."""
    try:
        text = a.path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0
    return text[:len(text) - len(a.body)].count("\n") if text.endswith(a.body) else 0


# A list item at the head of a line, its marker and the column its text starts at.
LIST_ITEM = re.compile(r"^(?P<indent> {0,3})(?P<mark>[-*+]|\d{1,9}[.)])(?P<gap>[ \t]+|$)")
THEMATIC_BREAK = re.compile(r"^\s*(?:-\s*){3,}$|^\s*(?:\*\s*){3,}$|^\s*(?:_\s*){3,}$")


def parking_lines(body: str) -> list[tuple[int, int, str]]:
    """The lines of the parking lot of a register's body, as `(first, last, text)`: the body's
    lines, 1-based, and the text on one line without its marker.

    A line of the parking lot is a list item under the level-one heading that starts with
    `# §3`, up to the next level-one heading -- where `work.py` parks the lines of an act taken
    off (`_park`) and `sync` keeps them --, with the lines that continue it: indented to its text,
    a nested item among them, or written straight after it. Prose that is no item is not a line:
    the guidance a template writes under the heading, copied into every project, would otherwise
    be the oldest line of each. A fenced block continues the item it sits in and opens none; a
    heading, a thematic break or a blank line followed by what is not indented ends it."""
    out: list[tuple[int, int, str]] = []
    inside = False
    item: list | None = None             # [first, last, parts, column]
    blank = False

    def close() -> None:
        nonlocal item
        if item is not None:
            out.append((item[0], item[1], " ".join(p for p in item[2] if p)))
        item = None

    for n, (line, fenced) in enumerate(_artifacts.fenced_lines(body, any_indent=True), 1):
        if not fenced and line.startswith("# "):
            close()
            inside = line.startswith("# §3")
            continue
        if not inside:
            continue
        if fenced:
            if item is not None:
                item[1] = n
                item[2].append(line.strip())
            continue
        if not line.strip():
            blank = True
            continue
        indent = len(line) - len(line.lstrip(" "))
        mark = LIST_ITEM.match(line)
        nested = item is not None and indent >= item[3]
        if mark and not nested:
            close()
            column = len(mark.group(0)) if mark.group("gap") else len(mark.group(0)) + 1
            item = [n, n, [line[len(mark.group(0)):].strip()], column]
        elif item is not None and (nested or not blank) and not line.lstrip().startswith("#") \
                and not THEMATIC_BREAK.match(line):
            item[1] = n
            item[2].append(line.strip())
        else:
            close()
        blank = False
    close()
    return out


# The heading of an entry of an open register, the identifier first: `### OD-033 · (was K7) Title`.
ENTRY_HEADING_ID = re.compile(r"^#{2,4}\s+((?:OD|KI)-\d+)\b")


def check_short_registers(arts: list[Artifact], repo: "Repository | None", report: Report,
                          project: dict | None = None, now: datetime | None = None,
                          on_branch: bool = False) -> None:
    """`REG019`, `REG020` and `REG021`, from `SHORT_REGISTERS_SINCE` pinned: an open register
    kept short. One finding per register and code, with the count and the lines, since an
    annotation joins on the code and the path (`apply_annotations`).

    `REG020` asks `repo.written` once per register, on the lines of its parking lot alone, and
    not at all where the lot has no line, outside a repository or on a thread's or a parking
    branch (`on_branch`), where `REG021` is not said either: there a line of the main line cannot
    be removed nor a body moved, and the join says them."""
    if not rules_hold(project or {}, SHORT_REGISTERS_SINCE):
        return
    now = now or datetime.now().astimezone()
    for a in arts:
        if a.type != "open-register":
            continue
        offset = None

        def at(n: int) -> int:
            nonlocal offset
            if offset is None:
                offset = _body_offset(a)
            return n + offset

        parked = parking_lines(a.body)
        long = [(at(first), len(text)) for first, _, text in parked
                if len(text) > PARKING_LINE_CHARS]
        if long:
            report.add("REG019", a.rel,
                       f"{len(long)} line{'s' if len(long) > 1 else ''} of the parking lot "
                       f"over {PARKING_LINE_CHARS} characters, at line"
                       f"{'s' if len(long) > 1 else ''} "
                       + ", ".join(f"{n} ({size})" for n, size in long[:8])
                       + (f" and {len(long) - 8} more" if len(long) > 8 else "")
                       + ". A line of the parking lot points to an idea, one each; one that "
                       "needs a paragraph has become an entry -- a question with its answers, "
                       "an `OD` in §1, or a `KI` in §2 -- or the work of a document of its own. "
                       "Write it there and take the line off, or bring it back to one line.")
        if repo is not None and parked and not on_branch:
            cutoff = now - timedelta(days=PARKING_LINE_DAYS)
            ages = repo.written(a.rel, at(parked[0][0]), at(parked[-1][1]), since=cutoff)
            old = []
            for first, last, _ in parked if ages else ():
                stamps = [ages.get(at(n), None) for n in range(first, last + 1)]
                if not stamps or any(s is None for s in stamps):
                    continue                     # a line not yet committed is not old
                newest = max(t for t, _ in stamps)
                if newest < cutoff:
                    # Given to the boundary, the line is at least as old as the instant said.
                    bound = all(edge for t, edge in stamps if t == newest)
                    old.append((at(first), f"{(now - newest).days} days"
                                + (" or more" if bound else "")))
            if old:
                report.add("REG020", a.rel,
                           f"{len(old)} line{'s' if len(old) > 1 else ''} of the parking lot "
                           f"nobody touched for more than {PARKING_LINE_DAYS} days, at line"
                           f"{'s' if len(old) > 1 else ''} "
                           + ", ".join(f"{n} ({days})" for n, days in old[:8])
                           + (f" and {len(old) - 8} more" if len(old) > 8 else "")
                           + ", by `git blame`. A parking lot that never empties is a second "
                           "backlog nobody reads. Take each off, or qualify it: an entry in §1 "
                           "or §2 when it has become a question, or the line it repeats, with "
                           "a reference to this one, when an idea came back.")
        if on_branch:
            continue
        entries = as_map(a.meta.get("entries"))
        closed = {i for i, row in entries.items()
                  if isinstance(row, dict) and row.get("status") == "decided"}
        if not closed:
            continue
        whole: list[tuple[str, int, str]] = []
        section = ""
        for n, (line, fenced) in enumerate(_artifacts.fenced_lines(a.body, any_indent=True), 1):
            if fenced:
                continue
            if line.startswith("# "):
                section = "§1" if line.startswith("# §1") else "§2" if line.startswith("# §2") \
                    else ""
                continue
            m = ENTRY_HEADING_ID.match(line)
            if section and m and m.group(1) in closed:
                whole.append((m.group(1), at(n), section))
        if whole:
            ids = sorted({i for i, _, _ in whole})
            report.add("REG021", a.rel,
                       f"{', '.join(ids)} {'is' if len(ids) == 1 else 'are'} `decided` and still "
                       "written whole, at line"
                       f"{'s' if len(whole) > 1 else ''} "
                       + ", ".join(f"{n} ({s})" for _, n, s in whole[:8])
                       + (f" and {len(whole) - 8} more" if len(whole) > 8 else "")
                       + ". The register then reads as open what a decision has closed, and "
                       "the body is read again by every session that opens it. The body "
                       "leaves for one line in §4 -- the date, the identifier, what closed it "
                       "and one line on what was decided --, its reasoning lives in what "
                       "closed it, and the row of `entries:` stays, `decided` with its "
                       "`closed_by`, which the `depends_on` of other entries resolve against.")


# What a `closes_when` says (`KI_TRIGGERS_SINCE`): a condition of the grammar of an effect's
# `Quando`, read by its one reader, `effects.condition_of`, and where it stands by
# `effects.standing`, as `join --effects`, `EFF005` and the to-do read an effect's; the act on a
# `CHG`, which an effect may wait for, a known issue refuses (`REG023`): it closes when the code
# is merged.
# The keys of a known issue this version reads, which below its pin no check reads: `REG016`
# does not take them for fields of the map there (`check_body_repeats_a_field`).
KI_KEYS = ("closes_when", "measured_at", "checked_on")
# A day, as `checked_on` is written.
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def checked_day(value, today: date) -> tuple[date | None, str | None]:
    """A known issue's `checked_on`, read: the day, or None with what is wrong with it; `(None,
    None)` where there is none, or where it is no string and no day, which the schema says
    (`FM002`). YAML gives a day written bare as a `date`, an instant as a `datetime`, a day
    quoted as a string."""
    if value is None or value == "":
        return None, None
    if isinstance(value, datetime):
        return None, "is an instant: write the day alone, YYYY-MM-DD"
    if isinstance(value, date):
        day = value
    elif isinstance(value, str) and DAY.match(value.strip()):
        try:
            day = date.fromisoformat(value.strip())
        except ValueError:
            return None, f"{value!r} is no day of the calendar"
    elif isinstance(value, str):
        return None, f"{value!r} is not a day, YYYY-MM-DD"
    else:
        return None, None
    if day > today:
        return None, f"{day.isoformat()} is a day to come: write the day it was checked"
    return day, None


def ki_open(row: dict) -> bool:
    """A known issue still to look at, for `REG022` and the to-do's list to reread: `open` or
    `parked` by its row. One that names a `closed_by` is closed for `View.closed` and the to-do;
    `REG022` says it, and the list leaves it out."""
    return row.get("status") in ("open", "parked") and not row.get("closed_by")


def check_known_issues(arts: list[Artifact], registry: dict, report: Report,
                       project: dict | None = None, today: date | None = None,
                       on_branch: bool = False) -> None:
    """`REG022` and `REG023`, from `KI_TRIGGERS_SINCE` pinned: a known issue whose closing has
    already happened, and a key of it that does not read. One finding per entry and code; not on
    a thread's or a parking branch (`on_branch`), where the join closes."""
    if on_branch or not rules_hold(project or {}, KI_TRIGGERS_SINCE):
        return
    today = today or datetime.now().astimezone().date()
    bare = lambda ident: ident.rsplit("/", 1)[-1]
    states = {a.id: str(a.meta.get("status")) for a in arts
              if a.type in _effects.ACT_TYPES and isinstance(a.id, str)}
    # The changes that repair each known issue: those whose `derives_from` names it and whose
    # `depends_on` does not -- one that names it in both waits for it, as the to-do reads it --,
    # and that are not gone. By the bare identifier, as `REG002`: a `KI` is one sequence across
    # the registers (`REG007`).
    repairs: dict[str, list[str]] = {}
    for a in arts:
        if a.type != "change-contract" or not isinstance(a.id, str) \
                or a.meta.get("status") in ("rolled-back", "withdrawn"):
            continue
        waits = {str(x) for x in as_list(a.meta.get("depends_on"))}
        for ref in as_list(a.meta.get("derives_from")):
            if isinstance(ref, str) and ref.startswith("KI-") and ref not in waits:
                repairs.setdefault(ref, []).append(a.id)
    code = registry["types"]["architecture"]["maps"]["verified_code"]["keys"].strip("^$")
    measured = re.compile(rf"^(?:{code}@)?[0-9a-fA-F]{{7,40}}$")
    number = lambda ident: int(re.sub(r"\D", "", bare(ident)) or 0)
    grammar = ("one condition in the grammar -- `dopo il merge di CHG-<n>`, `dopo l'atto su "
               "DEC-<n>` or `dopo l'atto su ICG-<n>` --, or leave the trigger in the prose")
    for a in arts:
        if a.type != "open-register":
            continue
        for ki, row in as_map(a.meta.get("entries")).items():
            if not (isinstance(ki, str) and ki.startswith("KI-") and isinstance(row, dict)):
                continue
            still = row.get("status") in ("open", "parked")
            bad: list[str] = []
            # A day where a condition or a commit goes: YAML reads it as one, and the schema, which
            # reads the JSON of it, takes it for a string. Another value that is no string is
            # the schema's (`FM002`).
            for key in ("closes_when", "measured_at"):
                if isinstance(row.get(key), (date, datetime)):
                    bad.append(f"`{key}: {row.get(key)}` is a day, not "
                               + ("a condition" if key == "closes_when" else "a commit"))
            at = row.get("measured_at")
            if isinstance(at, str) and not measured.match(at.strip()):
                bad.append(f"`measured_at: {at}` is not a commit of the code: 7 to 40 hexadecimal "
                           "characters, after the code repository and `@` where it is not the "
                           "only one -- `product.<name>@<commit>`, `platform.<name>@<commit>`")
            _, wrong = checked_day(row.get("checked_on"), today)
            if wrong:
                bad.append(f"`checked_on`: {wrong}")
            when = row.get("closes_when")
            # Written, whatever it holds: a `closes_when` replaces the reading of `derives_from`,
            # and one that does not read is a `REG023` to correct, not a reason to read it.
            written = when.strip() != "" if isinstance(when, str) else when is not None
            cond, holds = None, None
            if isinstance(when, str) and when.strip():
                cond = _effects.condition_of(when.strip())
                ident = bare(cond[1]) if cond else ""
                if cond is None:
                    bad.append(f"`closes_when: {when}` does not read: write {grammar}")
                elif cond[0] == "act" and ident.startswith("CHG-"):
                    bad.append(f"`closes_when: {when}` waits for the act on a change: a known "
                               f"issue closes when the code is merged -- write `dopo il merge di "
                               f"{ident}`")
                elif ident not in states:
                    bad.append(f"`closes_when: {when}` names {ident}, which this repository "
                               "does not declare")
                elif still:
                    holds = _effects.standing(cond, states[ident])
                    if holds == _effects.DEAD:
                        bad.append(f"`closes_when: {when}` can no longer hold: {ident} is "
                                   f"`{states[ident]}`. Rewrite the trigger, or close the entry")
            if bad:
                report.add("REG023", a.rel, f"{ki}: {'; '.join(bad)}.")
            if not still:
                continue
            status = row.get("status")
            partial = ("If the repair was partial, close it and open what is left as a new `KI` "
                       "with a new number, or write in it what is left and give it a "
                       "`closes_when`")
            named = row.get("closed_by")
            if named:
                report.add("REG022", a.rel, (
                    f"{ki} is `{status}` and names `closed_by: {named}`, which the to-do already "
                    "reads as closed. If that closed it, set `status: decided` and move it as "
                    "the register's rules say; if not yet, take `closed_by` off, and write what "
                    "closes it in `closes_when`."))
            elif written:
                if holds == _effects.HOLDS:
                    ident = bare(cond[1])
                    report.add("REG022", a.rel, (
                        f"{ki} is `{status}`, and its `closes_when` holds: `{when.strip()}`, "
                        f"{ident} is `{states[ident]}`. Close it -- `status: decided`, "
                        f"`closed_by: {ident}` -- and move it as the register's rules say. "
                        f"{partial}, which then replaces this one."))
            else:
                by = sorted(set(repairs.get(ki, ())), key=number)
                if by and all(_effects.standing(("merge", c), states.get(c)) == _effects.HOLDS
                              for c in by):
                    last, others = by[-1], by[:-1]
                    report.add("REG022", a.rel, (
                        f"{ki} is `{status}`, and its repair has landed: "
                        + ", ".join(f"{c} `{states[c]}`" for c in by)
                        + f" derive{'s' if len(by) == 1 else ''} from it. Close it -- `status: "
                        f"decided`, `closed_by: {last}`"
                        + (f", the last written -- the field holds one identifier, and a list "
                           f"there is an `FM007` --, citing {', '.join(others)} in its body"
                           if others else "")
                        + " -- and move it as the register's rules say. "
                        + f"{partial}, which then replaces this reading of `derives_from`."))


def table_cells_over(body: str, limit: int) -> list[tuple[int, int]]:
    """`(line, length)` of each cell of a table in `body` over `limit` characters: a row is a
    line that starts with `|`, the separator row aside, cut at every `|` not escaped, as GitHub
    reads it, a code span included. Not inside a fenced block, nor between the markers of a
    region the generator writes, whatever its name."""
    out: list[tuple[int, int]] = []
    generated = False
    for n, (line, fenced) in enumerate(_artifacts.fenced_lines(body, any_indent=True), 1):
        if fenced:
            continue
        if generated:
            generated = "<!-- /generated -->" not in line
            continue
        if GENERATED_OPEN.search(line):
            generated = "<!-- /generated -->" not in line[GENERATED_OPEN.search(line).end():]
            continue
        row = line.strip()
        if not row.startswith("|") or TABLE_RULE.match(row):
            continue
        cells = re.split(r"(?<!\\)\|", row)[1:]
        if cells and not cells[-1].strip():
            cells = cells[:-1]
        longest = max((len(c.strip()) for c in cells), default=0)
        if longest > limit:
            out.append((n, longest))
    return out


def check_table_cells(arts: list[Artifact], report: Report, project: dict | None = None) -> None:
    """`TBL001`, from `SHORT_CELLS_SINCE` pinned: a cell of a table in a living document over
    `TABLE_CELL_CHARS` characters, one finding a document with the count and the lines.

    Not in the framework's sections of `AGENTS.md`, which `--adopt` rewrites with the
    framework's text: a finding there would have no repair the project may make, as `AG002`
    leaves them to the framework."""
    if not rules_hold(project or {}, SHORT_CELLS_SINCE):
        return
    for a in arts:
        if a.meta.get("lifecycle") != "living" or "|" not in a.body:
            continue
        over = table_cells_over(a.body, TABLE_CELL_CHARS)
        if not over:
            continue
        offset = _body_offset(a)
        if a.type == "agents-control-plane":
            try:
                text = a.path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                text = ""
            theirs = {n for s in _branches._sections(text) if s["id"]
                      for n in range(s["start"], s["end"])}
            over = [(n, size) for n, size in over if n + offset - 1 not in theirs]
            if not over:
                continue
        report.add("TBL001", a.rel,
                   f"{len(over)} row{'s' if len(over) > 1 else ''} of a table with a cell over "
                   f"{TABLE_CELL_CHARS} characters, at line{'s' if len(over) > 1 else ''} "
                   + ", ".join(f"{n + offset} ({size})" for n, size in over[:8])
                   + (f" and {len(over) - 8} more" if len(over) > 8 else "")
                   + ". A table is read across, and a cell that holds a paragraph is the row "
                   "nobody reads to the end. Keep in the cell the fact, and move the "
                   "reasoning where it is argued -- a `DEC`, an entry, a section of its own -- "
                   "with the cell naming it; where the whole row is an entry with its reasons, "
                   "write it as a card, one fact a line with its label.")


def check_circles(arts: list[Artifact], registry: dict, report: Report,
                  project: dict | None = None, *,
                  references: ReferenceIndex | None = None) -> None:
    """`REF009`, from `CIRCLES_SINCE` pinned: a circle of `depends_on` among what is still to do.

    An entry waits for what its `depends_on` names, and so does a change contract: where two
    wait for each other, or three in a ring, each is to do only once another of them is closed,
    and none ever is. Nothing said it -- `REG005` and `REF001` ask that each name exists, and
    only the increments of a roadmap were looked at for a circle (`RMP002`) -- and the to-do
    counted them under what waits, as if for something that will happen.

    Only what can still wait: an entry `open` or `parked` and not closed by a decision, a change
    `draft` or `approved`, as `AFF001` reads them. A circle among closed entries, or among
    changes already done, holds nobody, and a warning on an immutable change nobody may touch
    again would be one nothing can clear. One finding a circle, on the document of its first
    name, with the others' documents."""
    if not rules_hold(project or {}, CIRCLES_SINCE):
        return
    view = _branches.View.of(arts, registry, references)
    home: dict[str, str] = {}
    waits: dict[str, set[str]] = {}

    def node(name, rel: str, named) -> None:
        if not isinstance(name, str) or name in home:
            return                       # declared twice is `REG007` or `ID001`, said there
        home[name] = rel
        waits[name] = {d for d in as_list(named) if isinstance(d, str)}

    for a in sorted(arts, key=lambda a: a.rel.replace("\\", "/")):
        if a.type == "open-register":
            for name, row in as_map(a.meta.get("entries")).items():
                if isinstance(row, dict) and row.get("status") in ("open", "parked") \
                        and not view.closed(str(name)):
                    node(name, a.rel, row.get("depends_on"))
        elif a.type == "change-contract" and a.meta.get("status") in ("draft", "approved"):
            node(a.id, a.rel, a.meta.get("depends_on"))
    for ring in _branches.circles({n: {d for d in named if d in home}
                                   for n, named in waits.items()}):
        where = sorted({home[n] for n in ring} - {home[ring[0]]})
        also = f" (also in {', '.join(where)})" if where else ""
        if len(ring) == 1:
            said = (f"{ring[0]} names itself in `depends_on`: it waits for itself, and is never "
                    "to do.")
        else:
            said = (f"{', '.join(ring)}{also} wait for one another through `depends_on`: each "
                    "is to do only once another of them is closed, so none ever is, and the "
                    "to-do gives none of them to take.")
        report.add("REF009", home[ring[0]],
                   said + " Take off the `depends_on` that is not an order -- two entries that "
                   "have to be decided in one sitting say so with `decide_with`, which holds "
                   "neither back.")


def check_change_contracts(arts: list[Artifact], report: Report, *, references=None) -> None:
    """What an `ICG` said a change touches, against what the change actually cites.

    These two were catalogued and switched off from the day they were written, because the
    only place the routing existed was prose inside the `CHG` body, and the recovered
    version matched words in it. Matching prose is the fragility the section markers were
    introduced to remove, so putting it back for two checks was never worth it.

    The `ICG` made the join possible. A `CHG` names the classification it came from in
    `icg` and its candidate in `derives_from`, and the classification records what that
    candidate touches in `impacts`. So the question is a lookup and not a search.

    Both bind on `status` rather than on existence, because the artifacts arrive in an
    order. A `DEC` precedes the contract: the reshaping happens before the change is
    authorized, so an approved `CHG` should already cite one. An `EVR` follows the build,
    so demanding it earlier than `verified` would forbid the order the framework
    prescribes.

    A `CHG` with no `icg` is not reported by either of them, and is reported by `CHG003`
    instead. Keeping it separate is what stops the first two from being about something
    other than their titles, and `CHG003` is a check of its own because the gap it names is
    not a missing `EVR` or a missing `DEC`: it is the join itself being absent, which is
    how both of the others come back clean without having looked at anything.
    """
    references = references or reference_index(arts)
    AUTHORIZED = ("approved", "implemented", "verified", "rolled-back")

    for a in arts:
        if a.type != "change-contract":
            continue
        resolved = references.artifact(a.meta.get("icg"), kind="impact-classification")
        icg = resolved.target.artifact if resolved.target else None
        if icg is None:
            # From `approved` onwards only. Writing the proposal before the triage that
            # classifies it is the order the framework prescribes, so a `draft` with no
            # classification is a change waiting for one, not a change that dodged it.
            if a.meta.get("status") in AUTHORIZED:
                named = a.meta.get("icg")
                why = (f"names {named!r}, which resolves ambiguously" if resolved.status == "ambiguous"
                       else f"names {named!r}, which is not an impact classification in this "
                       "repository" if named else "names no impact classification")
                report.add("CHG003", a.rel,
                           f"authorized at {a.meta.get('status')!r} and {why}. Nothing "
                           "says what this change touches, so CHG001 and CHG002 pass "
                           "without looking: the report is green because the question was "
                           "never asked. Classify it in an `ICG`, `routing: none` included.")
            continue
        joined = references.impacts_for(a, icg)
        if joined.problems and a.meta.get("status") in AUTHORIZED:
            report.add("CHG003", a.rel,
                       f"{icg.id} cannot be joined to this change's candidates: " +
                       "; ".join(joined.problems) + ". A matching number in another "
                       "scope does not establish a classification for this candidate.")
        touches = joined.impacts

        status = a.meta.get("status")
        if "ai" in touches and status == "verified":
            evr = a.meta.get("verified_by")
            target = references.artifact(evr, kind="evaluation-report").target
            if target is None:
                named = f"{evr!r}, which is not an evaluation report in this repository" \
                    if evr else "nothing in `verified_by`"
                report.add("CHG001", a.rel,
                           f"{icg.id} says this touches an AI component, and the change is "
                           f"`verified` citing {named}. Touching a model, a prompt or a "
                           "retrieval index and calling it done without an evaluation "
                           "report means nobody measured what it did.")
        if "architecture" in touches and status in ("approved", "implemented", "verified"):
            decs = [r for r in as_list(a.meta.get("derives_from"))
                    if references.artifact(r, kind="decision-record").target is not None]
            if not decs:
                report.add("CHG002", a.rel,
                           f"{icg.id} says this touches the architecture, and the change is "
                           f"`{status}` without a decision record in `derives_from`. The "
                           "architecture moved and the reason it moved is written nowhere, "
                           "which is the question a `DEC` exists to answer.")


def check_policy(root: Path, report: Report, project: dict | None) -> None:
    """`CHG006`, from `POLICY_SPLIT_SINCE` pinned: what of the contribution policy on the disk
    no reader reads (`branches.merge_policy`), on the product's file that carries it -- a block
    of a change of another product, a key written in the root's file too, a key other than
    `schema` and `mandates`, a file that does not read. A warning, as the version's new checks
    are: `work.py` is what refuses it, at `join --finish` and `--merge`. A block of a product that
    names the code of another is legitimate, and nothing here says it: the strict profile writes
    it in its `limitations`."""
    if not rules_hold(project or {}, POLICY_SPLIT_SINCE):
        return
    try:
        data = json.loads((root / _branches.POLICY).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    files = {}
    for path in sorted((root / "products").glob(f"*/{_branches.PRODUCT_POLICY}")):
        try:
            files[path.parent.name] = _branches.read_json(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            files[path.parent.name] = None
    for rel, key, why in _branches.merge_policy(data, files)[1]:
        said = f"`{key}`: {why}" if key else why
        report.add("CHG006", rel,
                   f"{said}. No reader reads it -- the to-do, `join`, the strict profile -- and "
                   "`join --finish` and `--merge` refuse it: a change's block is written once, "
                   "in `.framework/contribution-policy.json` or in the "
                   "`products/<p>/contribution-policy.json` of its change's product, which holds "
                   "`schema` and `mandates` alone.")


def check_hotfixes(arts: list[Artifact], report: Report, project: dict | None, *,
                   references=None) -> None:
    """`CHG005`, from 4.12.0 pinned (`HOTFIX_SINCE`), in any mode: a hotfix routed past the
    product without the decision that says why, and the field on what is not a change.

    A hotfix is a cycle of its own, classified by its `ICG` like any change. Its lightning join
    is for one routed `none` or `product`; one the classification routes `architecture` or
    `both` wants a `DEC` in its `derives_from`, which the skill writes in the same join -- that
    it is of the same join the skill says, since outside the mode there is no join to look at.
    Where the classification's `impacts` say `architecture` too, `CHG002` says the same from
    `approved` on, and this check leaves it those states: in a draft is where the hotfix's one
    pass reads it. A change with no classification that reads is `CHG003`'s. A hotfix withdrawn,
    its code never reaching production, is not said: it moved nothing.
    """
    if not rules_hold(project or {}, HOTFIX_SINCE):
        return
    references = references or reference_index(arts)
    for a in arts:
        if "hotfix" not in a.meta:
            continue
        if a.type != "change-contract":
            report.add("CHG005", a.rel,
                       f"carries `hotfix`, and is a {a.type}: only a change contract is a "
                       "hotfix. A hotfix is a cycle of its own -- its `ICG`, its `CHG` with "
                       "`hotfix: true` -- and this field here says nothing anybody reads.")
            continue
        if a.meta.get("hotfix") is not True or a.meta.get("status") == "withdrawn":
            continue                     # withdrawn: never carried out, its routing moved nothing
        resolved = references.artifact(a.meta.get("icg"), kind="impact-classification")
        icg = resolved.target.artifact if resolved.target else None
        if icg is None:
            continue
        rows: dict = {}
        for key, value in as_map(icg.meta.get("routing")).items():
            candidate = references.normalize_candidate(key, icg)
            if candidate.identity is not None:
                rows.setdefault(candidate.identity, set()).add(str(value))
        routed: set[str] = set()
        for ref in as_list(a.meta.get("derives_from")):
            candidate = references.normalize_candidate(ref, a)
            if candidate.identity is not None:
                routed |= rows.get(candidate.identity, set())
        wide = sorted(routed & {"architecture", "both"})
        if not wide:
            continue
        if any(references.artifact(r, kind="decision-record").target is not None
               for r in as_list(a.meta.get("derives_from"))):
            continue
        status = a.meta.get("status")
        if status in ("approved", "implemented", "verified") \
                and "architecture" in references.impacts_for(a, icg).impacts:
            continue                     # `CHG002` says it
        report.add("CHG005", a.rel,
                   f"a hotfix, which {icg.id} routes to {' and '.join(wide)}, with no decision "
                   "record in `derives_from`. A lightning join is for a hotfix routed `none` or "
                   "`product`: one that moves the architecture wants a `DEC` in the same join, "
                   "which says why it moved.")


def check_withdrawals(arts: list[Artifact], report: Report, *, references=None) -> None:
    """`CHG004`: a `withdrawn` change names what withdrew it, and only a withdrawn one does.

    What withdraws a mandate is a decision taken -- a `DEC` accepted, or superseded since,
    which was taken all the same -- or another mandate, past the draft, that replaces or
    absorbs it: one withdrawn later still withdrew it then, and the increments pass along it
    to whatever it was withdrawn by in turn, within the change's product folder. A chain that comes back to itself withdrew
    nothing. Read on one tree, so it sees the shape and not the moment: whether the change was
    `approved` when it was withdrawn is `BR006`'s to say, against the main line.

    Not one of `check_change_contracts`, which the release gate runs, where any finding stops
    the release: what withdrew an old mandate is no reason to hold a new one.
    """
    references = references or reference_index(arts)
    changes = [a for a in arts if a.type == "change-contract"]
    by: dict[str, list] = {}
    for a in changes:
        status = a.meta.get("status")
        named = [str(x) for x in as_list(a.meta.get("withdrawn_by"))]
        if status != "withdrawn":
            if named:
                report.add("CHG004", a.rel,
                           f"is `{status}` and names {', '.join(named)} in `withdrawn_by`. The "
                           "field says what withdrew a `withdrawn` change: on any other it is "
                           "a withdrawal half written, or one undone without saying so.")
            continue
        if not named:
            report.add("CHG004", a.rel,
                       "is `withdrawn` and `withdrawn_by` names nothing. A mandate does not "
                       "lapse on its own: name the accepted `DEC`, or the `CHG` that replaces "
                       "or absorbs it, so that whoever finds it knows why it will never be "
                       "carried out.")
            continue
        for ref in named:
            target = references.artifact(ref).target
            other = target.artifact if target else None
            if other is None or other.type not in ("decision-record", "change-contract"):
                report.add("CHG004", a.rel,
                           f"`withdrawn_by` names {ref!r}, which is not a decision or a "
                           "change in this repository" + (f" but a {other.type!r}" if other
                                                           else "") + ".")
            elif other.type == "decision-record":
                if other.meta.get("status") not in ("accepted", "superseded"):
                    report.add("CHG004", a.rel,
                               f"is withdrawn by {ref}, a decision that is "
                               f"`{other.meta.get('status')}`: a decision not taken withdraws "
                               "nothing.")
            elif other is a:
                report.add("CHG004", a.rel, "names itself in `withdrawn_by`.")
            elif other.meta.get("status") == "draft":
                report.add("CHG004", a.rel,
                           f"is withdrawn by {ref}, a `draft`: a proposal authorizes nothing, "
                           "so it replaces nothing yet.")
            elif other.meta.get("status") == "withdrawn" and other.id:
                by.setdefault(a.id or a.rel, []).append(other.id)
    # Only between withdrawn changes: one that `withdrawn_by` leads back to.
    for start in sorted(by):
        seen, stack = set(), list(by[start])
        while stack:
            at = stack.pop()
            if at == start:
                rel = next(a.rel for a in changes if (a.id or a.rel) == start)
                report.add("CHG004", rel,
                           "is withdrawn by a chain of withdrawn changes that comes back to it: "
                           "nothing in a circle withdrew the others. Name what did.")
                break
            if at not in seen:
                seen.add(at)
                stack += by.get(at, [])


# ─────────────────────────────────────────────────────────────────────────────
# The pull request

CHG_IN_TEXT = re.compile(r"\bCHG-\d{3,}\b")

# The declared exception, and it is declared on purpose. A gate with no honest way out is
# a gate somebody deletes from the workflow file the first Friday it blocks a typo, and
# what goes with it is the check that mattered. `no-chg:` costs a sentence, appears in the
# pull request where a reviewer reads it, and stays in the history. What it must never be
# is silent: a reason is required, because "no-chg" alone is the same thing as deleting
# the check with extra steps.
# `>` is not in the leading set on purpose: a quoted line is somebody quoting, usually the
# template, and an exemption has to be somebody's own sentence. List markers stay, because a
# reason written as a bullet is still written.
NO_CHG = re.compile(r"^[ \t*-]*no-chg:[ \t]*(\S.*)$", re.M | re.I)

# WHAT A PULL REQUEST ACTUALLY SAYS, WITH THE PARTS NOBODY WROTE REMOVED. The template ships
# with `no-chg: typo in a comment` inside an HTML comment, as the instruction for how to
# write one -- and a pull request that keeps the template unedited carried that line into the
# body, matched the exemption, and turned `PR001` off. The gate was silent by default in
# every repository that used the template it comes with.
#
# Fenced blocks go for the same reason: `git log --grep CHG-041` in a snippet is not a change
# contract being cited, and it was being read as one.
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
FENCED = re.compile(r"^([ \t]*)(```|~~~).*?^\1\2.*?$", re.M | re.S)


def asserted(text: str) -> str:
    """A pull request body with the parts nobody typed taken out."""
    return FENCED.sub("", HTML_COMMENT.sub("", text))

# What each impact obliges the change set to touch. `ai` is deliberately absent: the `EVR`
# is written at the release gate, after the build, so demanding it in the pull request that
# builds the thing would forbid the order the framework prescribes. `CHG001` asks for it at
# `verified`, which is where it belongs.
IMPACT_OBLIGES = {
    "architecture": ("architecture", "an `ARC`"),
    "data": ("data-contract", "the `DC`"),
    "risk-compliance": ("risk-register", "`RSK`"),
}

AUTHORIZED_FOR_A_PR = ("approved", "implemented", "verified")


def check_pull_request(arts: list[Artifact], pr_text: str | None,
                       changed: set[str] | None, report: Report, *, references=None) -> None:
    """The change set against the contract that authorizes it.

    Everything else in this file reads the documents. This reads the documents against
    something outside them -- what a pull request says it is doing, and which files it
    touches -- and that is why it runs only when the caller supplies both, rather than on
    every invocation. A check that cannot see the change set has to stay quiet about it:
    reporting "no `CHG`" on a plain `--root` run would fire on every desk in the project.

    The join it makes is the one the framework already describes and nothing enforced. A
    `CHG` is what turns a signal into a mandate with boundaries; `status: approved` is what
    says the mandate exists. Until now the only thing standing between a `draft` and a
    merge was somebody remembering, and the template's own anti-pattern list says what that
    costs: "if this happens systematically, the `status` field is doing nothing".

    `PR004` is the other half, and it is the one that recovers a rule that had no home.
    "Touch data or schema and the `DC` is versioned" used to live in a process document of
    its own, which was folded into the cycle; the obligation survives here, as a question
    about the diff rather than about the prose. The `ICG` says what the candidate touches,
    the diff says what was touched, and the two disagreeing is a contract that moved
    without anybody versioning it.
    """
    if pr_text is None:
        return

    said = asserted(pr_text)
    ids = sorted(set(CHG_IN_TEXT.findall(said)))
    if not ids:
        exempt = NO_CHG.search(said)
        if not exempt:
            report.add("PR001", "pull request",
                       "names no change contract, and carries no `no-chg:` line saying "
                       "why. A signal, a request, an `RMP` increment and a good idea are "
                       "not authorizations: the one authorization this framework has is a "
                       "`CHG` with `status: approved`. Cite it, or write `no-chg: <reason>` "
                       "and let the reason be read.")
        return

    references = references or reference_index(arts)
    by_rel = {a.rel: a for a in arts}
    touched = {by_rel[p].type for p in (changed or set()) if p in by_rel}

    for cid in ids:
        resolved = references.artifact(cid)
        a = resolved.target.artifact if resolved.target else None
        if a is None or a.type != "change-contract":
            what = (f"is a {a.type!r} and not a change contract" if a is not None
                    else "is ambiguous in this repository" if resolved.status == "ambiguous"
                    else "is not in this repository")
            report.add("PR002", "pull request",
                       f"cites {cid}, which {what}. Either the identifier is a typo, or "
                       "the contract lives somewhere this repository cannot see -- and a "
                       "mandate nobody can read is not a mandate.")
            continue

        status = a.meta.get("status")
        if status not in AUTHORIZED_FOR_A_PR:
            withdrawer = ", ".join(str(x) for x in as_list(a.meta.get("withdrawn_by")))
            why = ("was rolled back: whatever it authorized has been taken out again, so "
                   "it cannot authorize this" if status == "rolled-back" else
                   f"was withdrawn{' by ' + withdrawer if withdrawer else ''}: approved, and "
                   "never to be carried out, so it cannot authorize this"
                   if status == "withdrawn" else
                   f"is `{status}`, which is a proposal and not a mandate. The boundary "
                   "between an idea and authorized work is this field, and merging across "
                   "it is how the field stops meaning anything")
            report.add("PR003", a.rel,
                       f"{cid} is cited by a change set that is being merged, and it {why}.")
            continue

        if changed is None:
            continue

        classified = references.artifact(a.meta.get("icg"), kind="impact-classification")
        if classified.target is None:
            continue
        icg = classified.target.artifact
        impacts = references.impacts_for(a, icg).impacts

        for impact in sorted(impacts):
            if impact not in IMPACT_OBLIGES:
                continue
            wanted_type, what = IMPACT_OBLIGES[impact]
            if wanted_type in touched:
                continue
            # WHAT THIS SEES AND WHAT IT DOES NOT, because the message used to claim the
            # second. It reads the change set: whether the document exists in the diff at
            # all. Whether a version moved inside it needs the base the branch came from,
            # which nothing here is given -- so the sentence about a version is written as
            # the reason to look, and not as a finding about what was found.
            extra = (" And touching it is not versioning it: a data contract that changed "
                     "with its version standing still is a promise broken quietly, because "
                     "the consumers are reading the old one and nothing tells them to stop. "
                     "That half is a reading somebody has to do -- the change set says "
                     "whether the file moved, not whether the number did."
                     if impact == "data" else "")
            report.add("PR004", a.rel,
                       f"{icg.id} classifies this change as touching `{impact}`, and the "
                       f"change set does not touch {what}. Either the classification was "
                       f"wrong, or the update is missing.{extra}")

SEMVER = _pin.SEMVER


def semver(v) -> tuple[int, int, int] | None:
    """`"1.2.3"` as a comparable triple, or None when it is not one.

    A string and never a number, which is the whole reason this exists. The framework's
    version and the plugin's are one number now, so it carries the plugin's shape: YAML
    turns `2` into an int and `1.1` into a float, and comparing either with `"1.1.0"` is
    either a crash or a silent False. Parsing to a triple makes `1.10.0` sort after
    `1.9.0`, which string comparison gets backwards and which is the first place this would
    have gone wrong without being noticed.

    The reading is `pin.triple`'s (`src/framework_data_ai/pin.py`), the one every reader of a
    pin has from 4.20.0; this name stays for the callers that have it.
    """
    return _pin.triple(v)


def rules_hold(project: dict, since: str) -> bool:
    """Whether a rule a version brought holds for this project: where it pins that version or a
    later one, and where it pins none that reads as three numbers.

    The one place that answers it. A rule follows the version the project pins, not the plugin
    a person happens to run: between a plugin updated and the adoption, two machines would
    otherwise read one repository by two sets of rules, and an annotation written for the old
    one would turn into an `AN001` on the machine that updated first. A project that pins
    nothing, or a number nobody can read, has the rules of this validator, as it has every
    other one. Under `--rules-version`, the version given stands for the one declared."""
    declared = semver(RULES_VERSION if RULES_VERSION is not None
                      else project.get("framework_version"))
    introduced = semver(since)
    return declared is None or introduced is None or declared >= introduced


def check_framework_version(root: Path, project: dict, registry: dict,
                            report: Report) -> None:
    """Which version of the framework this repository was written against.

    Without it, the day the framework moves under a project there is no way to tell "the
    rules changed" from "we did this wrong", and those two need opposite responses. The
    first is a migration and somebody else's fault; the second is a repair. Guessing
    between them is how a team decides the validator is unreliable and stops reading it.

    A mismatch warns rather than blocks, and that direction matters: the moment the
    registry moves is exactly when a project most needs to be able to run the validator
    and see what it says. A gate that fails closed on a version bump gets bypassed on the
    day it was supposed to help.
    """
    declared = project.get("framework_version")
    current = registry.get("version")
    if declared is None:
        report.add("FW002", "framework.yaml",
                   f"no `framework_version`. This repository does not record which "
                   f"version of the framework it was written against, so when the rules "
                   f"change nothing here will distinguish a migration from a mistake. "
                   f"The framework is at {current}.")
        return
    # Three numbers separated by dots, and YAML has a trap on each side of that. `2` comes
    # back an int and `1.1` comes back a float, so both of the shapes somebody reaches for
    # when shortening it stop being comparable to the registry's value -- and a version that
    # cannot be compared is reported as a skew, which sends somebody looking for a migration
    # that does not exist. That is the confusion this check exists to remove rather than
    # cause, so the shape is stated and the two near misses are named.
    want, got = semver(current), semver(declared)
    # ITS OWN CODE SINCE 4.12.0, `FW004`: this one is the document's, and CI sees it, while
    # `FW001` says which validator runs on a machine, and leaves `require_all` for that.
    if got is None:
        report.add("FW004", "framework.yaml",
                   f"framework_version is {declared!r}, which is not three numbers "
                   f"separated by dots. Write `framework_version: {current}`. In YAML a "
                   f"bare {current.split('.')[0]} reads as a whole number and a bare "
                   f"{'.'.join(current.split('.')[:2])} reads as a decimal, and neither can "
                   f"be compared with a version: until this line has all three parts it "
                   f"says nothing about which framework the repository was written against.")
        return
    # A PATCH IS SILENT, AND THAT IS THE WHOLE POINT OF HAVING THREE NUMBERS. This check
    # exists to tell "the rules moved" from "we did this wrong", and by the registry's own
    # definition a patch is wording, a message, a fixture -- nothing a repository has to do
    # anything about. Reporting it asked every project on earth to edit a line each time a
    # sentence was rephrased here, and a finding whose correct response is "change the number
    # to make it stop" is a finding people learn to clear without reading.
    if got[:2] != want[:2]:
        direction = "behind" if got < want else "ahead of"
        report.add("FW001", "framework.yaml",
                   f"declares framework_version {declared!r} and the framework is at "
                   f"{current!r}, so this repository is {direction} it. Findings below "
                   f"may be the rules having moved rather than the documents being "
                   f"wrong. Read the registry's `version` comment for what a bump means, "
                   f"then either migrate and update this line, or pin the framework.")


# Uppercase included, because git resolves `E4318E8` as readily as `e4318e8` and a field
# that rejects what the tool accepts is a finding about the writer's shift key. Compared
# case-insensitively for the same reason.
COMMIT = re.compile(r"^[0-9a-fA-F]{7,40}$")


def _framework_git(*args: str) -> subprocess.CompletedProcess | None:
    """git asked about the framework's own checkout, or None where the framework has none.

    ITS OWN, AND NOT THE ONE IT HAPPENS TO SIT IN. `git -C <framework>` answers for whatever
    repository holds that folder: a copy of the framework kept inside another repository -- a
    plugin folder under a project, a vendored tree -- gave that repository's commit, and under a
    hook, which exports `GIT_DIR`, the commit of the repository the hook runs for. Either is
    not the framework's, and compared with the pin it was a false `FW003`. So git is asked
    without what a hook exports (`GIT_REDIRECTS`), and only where the top of the repository it
    finds is the framework's folder itself; elsewhere there is nothing to ask, which is the
    answer a framework installed without history already gives."""
    env = {k: v for k, v in os.environ.items() if k not in _artifacts.GIT_REDIRECTS}
    try:
        top = subprocess.run(["git", "-C", str(FRAMEWORK), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=10, env=env)
        if top.returncode != 0 or not top.stdout.strip() \
                or not os.path.samefile(top.stdout.strip(), FRAMEWORK):
            return None
        return subprocess.run(["git", "-C", str(FRAMEWORK), *args], capture_output=True,
                              text=True, timeout=10, env=env)
    except (OSError, subprocess.SubprocessError):
        return None


def framework_head() -> str | None:
    """The commit this framework checkout is actually at, or None when it cannot be asked.

    None is not a failure and must not be reported as one: a framework installed as a plugin
    rather than cloned has no history, and the pin is unverifiable there in a way that says
    nothing about whether it is being honoured. Where the pin matters -- a CI job, which gets
    the framework by checking it out -- git is there.
    """
    r = _framework_git("rev-parse", "HEAD")
    if r is None:
        return None
    return r.stdout.strip() or None if r.returncode == 0 else None


def framework_has(commit: str) -> bool | None:
    """Whether this framework checkout contains that commit. None when it cannot be asked."""
    r = _framework_git("cat-file", "-e", f"{commit}^{{commit}}")
    return None if r is None else r.returncode == 0


def framework_is_shallow() -> bool:
    """Whether this framework checkout has had its history cut off.

    `actions/checkout` clones one commit by default, and the CI job that matters here checks
    the framework out that way. In a shallow clone every commit but one is absent, so "this
    framework does not contain your pin" is true of almost everything and means nothing.
    """
    r = _framework_git("rev-parse", "--is-shallow-repository")
    return r is not None and r.returncode == 0 and r.stdout.strip() == "true"


def agents_over_cap(text: str) -> list[str]:
    """What of `AGENTS.md` is over the ceiling, said for a person: its lines and its characters,
    each against its bound, and nothing where both are within. Read by `migrate.py`, which prints
    it apart, with the sections the project keeps."""
    lines, chars = len(text.splitlines()), len(text)
    over = []
    if lines > AGENTS_CAP_LINES:
        over.append(f"{lines} lines, over {AGENTS_CAP_LINES}")
    if chars > AGENTS_CAP_CHARS:
        over.append(f"{chars} characters, over {AGENTS_CAP_CHARS}")
    return over


def check_agents_cap(root: Path, report: Report, project: dict) -> None:
    """`AG001`: the project's `AGENTS.md` over the ceiling, from `AGENTS_CAP_SINCE` pinned. Every
    session and every subagent loads the file whole, so its size is paid on every turn of every
    one of them; the framework's sections say their rules in a line each and point to where the
    rest is, and what the project adds is the project's to move to a file read when needed."""
    if not rules_hold(project, AGENTS_CAP_SINCE):
        return
    path = root / "AGENTS.md"
    if not path.is_file():
        return
    try:
        over = agents_over_cap(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return
    if over:
        report.add("AG001", "AGENTS.md",
                   f"{' and '.join(over)}: every session and every subagent loads it whole. Keep "
                   "here the map and the rules, one line each, and move what explains them to a "
                   "file read when it is needed; `migrate.py` lists the sections.")


# What `AG002` reads as a path of the repository in `AGENTS.md`: a code span or the target of a
# link. What it never reads as one: an address, a glob or a placeholder, what leaves the
# repository, and the framework's own names (`framework_names`).
_CODE_SPAN = re.compile(r"`([^`\n]+)`")
_LINK = re.compile(r"\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_NOT_A_PATH = re.compile(r"[<>{}*?\[\]$%|\\]|NNN|YYYY|[A-Z]+_PATH")
_FENCE_LINE = re.compile(r"^\s*(```|~~~)")


def framework_names(registry: dict) -> tuple[frozenset, re.Pattern]:
    """The names `AG002` leaves to the framework, and the pattern of the paths of its documents.
    The names: the last parts of the paths its registry gives its documents, every path-like code
    span of `templates/AGENTS.md` -- what `start` copies names documents a project may not have
    yet, `PLATFORM.md`, `platform/OPEN.md` --, and the names of the files in its `references/`,
    its scripts and its hooks. The pattern: those paths with each placeholder for any name --
    `products/alpha/PBR.md` before the product has one is the registry's document, which other
    checks say missing, not a pointer of the project's. A path of the framework's checkout is
    the framework's too, read where it is met (`_agents_path`)."""
    names: set[str] = set()
    shapes: list[str] = []
    for spec in (registry.get("types") or {}).values():
        for p in as_list((spec or {}).get("path")):
            names.add(str(p).rsplit("/", 1)[-1])
            shapes.append(re.sub(r"<[^>/]+>|NNN|slug", lambda m: r"\d+" if m.group() == "NNN"
                                 else "[^/]+", re.escape(str(p)).replace(r"\<", "<")
                                 .replace(r"\>", ">")))
    try:
        template = (FRAMEWORK / "templates" / "AGENTS.md").read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        template = ""
    for span in _CODE_SPAN.findall(template):
        names.add(span.strip().split("#", 1)[0].rstrip("/"))
    for pattern in ("references/*", "skills/*/scripts/*.py", "skills/*/references/*", "hooks/*"):
        names |= {p.name for p in FRAMEWORK.glob(pattern) if p.is_file()}
    return (frozenset(n for n in names if n),
            re.compile("|".join(f"(?:{s})" for s in shapes) if shapes else r"(?!)"))


def _there(path: Path, folder: bool = False) -> bool:
    """Whether a path a text names is there: a name the system refuses -- too long, a byte it
    does not take -- is not, and stops nothing."""
    try:
        return path.is_dir() if folder else path.exists()
    except (OSError, ValueError):
        return False


def _agents_path(token: str, root: Path, names: tuple[frozenset, re.Pattern], link: bool,
                 beside: set = frozenset()) -> str | None:
    """`token` as a path of the repository relative to its root, or None where `AG002` does not
    read it as one. A code span is one where it holds a `/` and its first part is a folder of the
    root, or `regole`: `origin/main`, `application/json`, `github.com/org/repo.git` or the code of
    another repository are not paths of this one. A bare name in a code span is no path -- where
    it lives cannot be told --; the target of a link is a path, bare or not, with a file's suffix.
    The framework's names and the places `beside` the repository -- the exchange, the threads'
    folder, `.git` -- are not read."""
    t = token.strip().split("#", 1)[0]
    if not t or any(c.isspace() for c in t) or ":" in t or _NOT_A_PATH.search(t) \
            or t.startswith(("/", "~", "-")):
        return None
    while t.startswith("./"):
        t = t[2:]
    parts = PurePosixPath(t).parts
    if not parts or ".." in parts or t in ("", "."):
        return None
    bare = t.rstrip("/")
    if bare in names[0] or names[1].fullmatch(bare) or _there(FRAMEWORK / bare) \
            or parts[0] in (".git", "_scambio", _effects.THREADS) or parts[0] in beside:
        return None
    if "/" not in t:
        suffix = PurePosixPath(bare).suffix
        return t if link and suffix and not suffix[1:].isdigit() else None
    return t if parts[0] == RULES_FOLDER or _there(root / parts[0], folder=True) else None


def check_agents_pointers(root: Path, report: Report, project: dict, registry: dict,
                          exchange: Path | None = None) -> None:
    """`AG002`: what the project's `AGENTS.md` points to, from `RULES_FOLDER_SINCE` pinned. A path
    of the repository named in a code span or a link of its own sections -- outside the
    framework's and its front matter, outside fenced code -- that is not there; and a file of
    `regole/` the file names nowhere, a rule no session is sent to read. The framework's sections
    are its own, rewritten by `--adopt`, and its names are left to it (`framework_names`)."""
    if not rules_hold(project, RULES_FOLDER_SINCE):
        return
    path = root / "AGENTS.md"
    try:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
    except (OSError, UnicodeDecodeError):
        return
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((j + 1 for j in range(1, len(lines)) if lines[j].strip() == "---"), 0)
    inside = set(range(start))
    for s in _branches._sections(text):
        if s["id"]:
            inside.update(range(s["start"], s["end"]))
    names = framework_names(registry)
    # The exchange a project names by its folder, as `.framework/sessions.yaml` declares it; and
    # from `EFFECT_TEXT_SINCE` pinned the effects a join keeps waiting, whose files come and go
    # with the joins as the threads' do -- below, a folder of that name is the project's own.
    beside = {exchange.name} if exchange else set()
    if rules_hold(project, EFFECT_TEXT_SINCE):
        beside.add(_effects.PENDING)
    missing: dict[str, int] = {}
    named: set[str] = set()
    fence = None
    for n, line in enumerate(lines):
        if n < start:
            continue
        f = _FENCE_LINE.match(line)
        if f and (fence is None or f.group(1) == fence):
            fence = None if fence else f.group(1)
            continue
        for word in re.findall(r"[^\s`'\"()<>\[\]|,;]+", line):
            named.add(word.rstrip(".:;!?").removeprefix("./").split("#", 1)[0])
        if fence or n in inside:
            continue
        found = [(s, False) for s in _CODE_SPAN.findall(line)] \
            + [(s, True) for s in _LINK.findall(line)]
        for token, link in found:
            rel = _agents_path(token, root, names, link, beside)
            if rel is not None and not _there(root / rel) and rel not in missing:
                missing[rel] = n + 1
    for rel, at in missing.items():
        report.add("AG002", "AGENTS.md",
                   f"`{rel}`, named at line {at}, is not in the repository: a session sent there "
                   "finds nothing. Correct the path, or take the pointer away.")
    folder = root / RULES_FOLDER
    if not folder.is_dir():
        return
    for f in sorted(folder.rglob("*")):
        rel = f.relative_to(root).as_posix()
        if f.is_file() and not any(p.startswith(".") for p in f.relative_to(folder).parts) \
                and rel not in named:
            report.add("AG002", rel,
                       f"`AGENTS.md` names this file of `{RULES_FOLDER}/` nowhere: no session is "
                       f"sent to read it. Point to it in a line -- \"Read `{rel}` before <when>\" "
                       "--, or, for notes kept only as history, name it in a line that says no "
                       "session needs it; or take it away.")


# An import of a Claude Code instruction file: `@` and a path, not after a letter, a digit or
# another `@` -- an address is no import --, outside code spans and fenced code, which Claude Code
# does not read for imports.
_CLAUDE_IMPORT = re.compile(r"(?<![\w@`])@([^\s`'\"<>()\[\]{}]+)")


def claude_imports(text: str) -> list[str]:
    """The paths a Claude Code instruction file imports, as written: `@<path>` outside fenced code
    and code spans, the punctuation that ends a sentence taken off."""
    out, fence = [], None
    for line in text.split("\n"):
        f = _FENCE_LINE.match(line)
        if f and (fence is None or f.group(1) == fence):
            fence = None if fence else f.group(1)
            continue
        if fence:
            continue
        for m in _CLAUDE_IMPORT.finditer(_CODE_SPAN.sub(" ", line)):
            path = m.group(1).rstrip(".,;:!?")
            if path:
                out.append(path)
    return out


def _reaches_agents(start: Path, root: Path, agents: Path) -> bool:
    """Whether Claude Code, reading `start`, reads `agents`: `start` is a link to it, or imports
    it, directly or through the files it imports, within `CLAUDE_IMPORT_HOPS`. Only the files
    inside `root` are read along the way."""
    try:
        target = agents.resolve()
        if start.resolve() == target:
            return True
    except (OSError, RuntimeError):
        return False
    seen, level = set(), [start]
    for _ in range(CLAUDE_IMPORT_HOPS):
        following = []
        for f in level:
            try:
                where = f.resolve()
                if where in seen or not where.is_relative_to(root.resolve()):
                    continue
                seen.add(where)
                text = f.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError, RuntimeError, ValueError):
                continue
            for given in claude_imports(text):
                try:
                    named = Path(given).expanduser()
                    named = named if named.is_absolute() else f.parent / named
                    if named.resolve() == target:
                        return True
                except (OSError, RuntimeError, ValueError):
                    continue
                if named.is_file():
                    following.append(named)
        level = following
    return False


def check_claude_import(root: Path, report: Report, project: dict) -> None:
    """`AG003`: where the project has an `AGENTS.md` and one or more of `CLAUDE_FILES`, none of
    which imports it or is a link to it, from `CLAUDE_IMPORT_SINCE` pinned -- one finding on each.
    Claude Code then reads those files in its place, and no session loads `AGENTS.md`."""
    if not rules_hold(project, CLAUDE_IMPORT_SINCE):
        return
    agents = root / "AGENTS.md"
    if not _there(agents):
        return
    present = [name for name in CLAUDE_FILES if _there(root / name)]
    if not present or any(_reaches_agents(root / name, root, agents) for name in present):
        return
    for name in present:
        report.add("AG003", name,
                   f"`{name}` does not import `AGENTS.md`: where it is, Claude Code reads it in "
                   "the place of `AGENTS.md`, and no session loads the project's rules nor the "
                   "framework's sections. Write a line `@AGENTS.md` in it, outside code -- "
                   "`@../AGENTS.md` from `.claude/` --, or remove it if it holds nothing of its own.")


def harness_overrides(root: Path, scan: dict | None = None) -> list[str]:
    """Every `HARNESS_OVERRIDE` under `root`, relative to it, in order: at any depth, never inside
    a `.git` folder, and not one git ignores -- asked of git only where there is one to ask, so
    that a project with none pays no process. Given the scan (`load_scan`), not in a folder it
    leaves out either: the corpus holds the sources of a product, a repository among them, whose
    override is that repository's, and the tree the framework reads is one."""
    found = []
    for folder, dirs, files in os.walk(root):
        here = Path(folder).relative_to(root).parts
        dirs[:] = sorted(d for d in dirs if d != ".git" and not (
            scan is not None
            and ((scan["skip_hidden"] and d.startswith("."))
                 or _artifacts.skipped_dir((*here, d), scan["skip_dirs"]))))
        if HARNESS_OVERRIDE in files:
            found.append((Path(folder) / HARNESS_OVERRIDE).relative_to(root).as_posix())
    ignored = _artifacts.git_ignored(root, found) if found else set()
    return sorted(p for p in found if p not in ignored)


def check_harness_overrides(root: Path, report: Report, project: dict, scan: dict) -> None:
    """`AG004`: each `AGENTS.override.md` of the project, from `HARNESS_FILES_SINCE` pinned. Codex
    and pi read it in the place of its folder's `AGENTS.md`, and Claude Code does not read it."""
    if not rules_hold(project, HARNESS_FILES_SINCE):
        return
    for rel in harness_overrides(root, scan):
        report.add("AG004", rel,
                   f"`{rel}`: Codex and pi read it in the place of the `AGENTS.md` of its folder, "
                   "and Claude Code never reads it: the sessions of one harness run under rules "
                   "the other's do not have, and nothing says so. Bring what it says into "
                   "the root's `AGENTS.md`, or a file of `regole/` it names, and remove it, or "
                   "remove it if it holds nothing of its own.")


def check_framework_pin(project: dict, report: Report) -> None:
    """A repository that pins a commit, against the commit it is being checked by.

    `framework_version` answers "which rules was this written against". It does not bind:
    two machines can declare the same number and run different code, and the run that
    produced a green report cannot be reproduced from what the repository records. A project
    that wants that writes the commit down, and this is what makes writing it down mean
    something -- an unchecked pin is a comment.

    It stays optional, and silence when it is absent is the correct behaviour rather than a
    gap: pinning costs a deliberate bump for every fix, which is a price a project with one
    developer and no CI has no reason to pay yet.
    """
    pinned = project.get("framework_commit")
    if pinned is None:
        return
    # A hash made only of digits is a number to YAML: one written by hand without quotes, seven
    # characters long, is one about once in twenty-seven. Said as such, or "not a commit" sends
    # somebody to check a hash that is right.
    # ITS OWN CODE SINCE 4.12.0, `FW005`, for what is wrong with the line itself -- a number,
    # a name that is not a commit: the document's, and CI sees it, so `require_all` counts it.
    # `FW003` is left with the commit a machine runs, a checkout that moved or one without the
    # pinned commit, and leaves `require_all` for that, as `FW001` does. The new code follows
    # the version pinned (`PIN_LINE_CODE_SINCE`); below it the line is `FW003`, as before.
    def wrong_line(message: str) -> None:
        # Below that version the line is the `FW003` it was, and counted by `require_all` as it
        # was. The codes are written out, for the check that reads which codes are emitted.
        if rules_hold(project, PIN_LINE_CODE_SINCE):
            report.add("FW005", "framework.yaml", message)
        else:
            report.add("FW003", "framework.yaml", message, counted=True)

    if isinstance(pinned, int) and not isinstance(pinned, bool):
        wrong_line(f"framework_commit is {pinned}, a number: YAML reads a hash made only of "
                   "digits as one, and one that starts with 0 may not come back as written. "
                   'Write the hash in quotes, seven characters or more, `framework_commit: '
                   '"<hash>"`, as `migrate.py --adopt` writes it.')
        return
    if not isinstance(pinned, str) or not COMMIT.match(pinned.strip()):
        wrong_line(f"framework_commit is {pinned!r}, which is not a commit. It takes the "
                   "hash the framework is pinned at, seven characters or more. A branch or "
                   "a tag name is not enough: both move, and a pin that moves is the state "
                   "this field exists to leave.")
        return
    pinned = pinned.strip()
    head = framework_head()
    if head is None or head.lower().startswith(pinned.lower()):
        return
    # A COMMIT THAT IS NOT HERE IS NOT A CHECKOUT THAT MOVED. Both produce a hash that does
    # not match, and the two need opposite responses: one is a migration to read, the other
    # is a fetch, or a line that was never true. Sending somebody to look for the first when it
    # is the second is the trip that teaches them to stop making it. The same code, and outside
    # `require_all`: without a fetch, which the validator does not make, a commit absent here
    # cannot be told from one adopted elsewhere that this checkout has not fetched yet -- the
    # common case --, and CI, which checks the pin out, fails on one that does not exist before
    # the validator runs.
    if framework_has(pinned) is False and not framework_is_shallow():
        report.add("FW003", "framework.yaml",
                   f"pins the framework at {pinned}, and the framework being run has no such "
                   "commit. First fetch the framework, or update the plugin, and run again: "
                   "the pin may have been adopted after this checkout last fetched. If it is "
                   "still absent, it was written by hand and never checked, or it belongs to a "
                   "fork or a rewritten history: there is no migration to read, the pin has "
                   "never been true.")
        return
    shallow = (" This checkout is shallow, so whether it even contains the pinned commit "
               "cannot be answered here: `git fetch --unshallow` before reading the "
               "difference as a migration." if framework_is_shallow() else "")
    report.add("FW003", "framework.yaml",
               f"pins the framework at {pinned}, and the framework being run is at "
               f"{head[:12]}. Either the checkout moved under this repository -- in which "
               "case the report you are reading was not produced by the rules this project "
               "declares -- or the pin was left behind by a migration. "
               "`migrate.py --adopt` writes both lines together." + shallow)


def say_if_the_checkout_moved(root: Path, project: dict) -> None:
    """`FW003`, said at the moment the framework is invoked rather than at the end of a report.

    THE DEFECT THIS ANSWERS HIDES ITSELF, AND THAT IS STRUCTURAL RATHER THAN BAD LUCK. A
    project whose own gate runs the validator of the version it declares stops running that
    gate the moment the checkout moves past the pin -- correctly, because declared and
    present disagree and it will not proceed. So in the window where the fault is present,
    the report carrying `FW003` is the one nobody is running, and it is not being run
    *because* the fault is present. The check is inside the thing that stops running.

    This is not a second check and it takes no decision: the same fact, a pin that reads as a
    commit and is not the one running, said on stderr before anything is scanned -- whether
    or not the framework has the commit. It is not said on a shallow checkout, nor on a
    number or a name, which the report says: `FW005`, or `FW003` where the project pins a
    version before 4.12.0 (`PIN_LINE_CODE_SINCE`). Stderr and not stdout, which is not a
    preference: stdout carries the JSON that every caller parses, `migrate.py` included, and a
    line printed there would break the tool the message is telling somebody to run.
    """
    pinned = project.get("framework_commit")
    if not isinstance(pinned, str) or not COMMIT.match(pinned.strip()):
        return                      # the report says it: `FW005`, or `FW003` below 4.12.0
    pinned = pinned.strip()
    head = framework_head()
    if head is None or head.lower().startswith(pinned.lower()) or framework_is_shallow():
        return
    print(f"framework-data-ai: this checkout is at {head[:12]}, and "
          f"{root / 'framework.yaml'} pins {pinned[:12]}. What follows was not produced by "
          "the rules this project declares.", file=sys.stderr)


def check_triage(arts: list[Artifact], report: Report, *, references=None) -> None:
    """Which signals has nobody looked at.

    `LOG` is append-only, so a row cannot be marked handled and triage state was simply
    unrecorded: every cycle re-read the whole log and guessed which entries were new. It
    lives in the `ICG` now, where every candidate examined appears in `routing`, including
    the ones that turned out not to be candidates at all. So the question becomes a set
    difference, and the answer stops depending on who is doing the reading.

    One finding per log rather than one per signal. Adopting the framework on a project
    that already has a log means every entry predates the first `ICG`, and a wall of
    identical warnings on day one is how a check gets switched off before it is understood.
    """
    logs = [a for a in arts if a.type == "signal-log"]
    if not logs:
        return

    references = references or reference_index(arts)
    triaged = set()
    for a in arts:
        if a.type == "impact-classification":
            routing = a.meta.get("routing")
            if isinstance(routing, dict):
                for key in routing:
                    candidate = references.normalize_candidate(key, a)
                    if candidate.identity is not None:
                        triaged.add(candidate.identity)

    for log in logs:
        untriaged = sorted(i for i in log.ids if i.startswith("SIG-")
                           and references.normalize_candidate(i, log).identity not in triaged)
        if not untriaged:
            continue
        shown = ", ".join(untriaged[:8]) + (" ..." if len(untriaged) > 8 else "")
        never = "no impact classification exists in this repository" if not triaged \
            else "no impact classification lists them"
        report.add("ICG001", log.rel,
                   f"{len(untriaged)} signal(s) that {never}: {shown}. A signal nobody "
                   "triaged is not the same as one triaged and set aside, and only the "
                   "second is a decision. Route them in the next `ICG`, including as "
                   "`not-a-candidate`, which is what stops the next cycle re-reading them.")


def declared_products(arts: list[Artifact], project: dict | None) -> tuple[set, frozenset]:
    """The products the documents name in `products:`, and the words a check does not look up
    among them. From `RESERVED_WORDS_SINCE` pinned, or no version that reads, `all` and `none`
    are not products -- they say how many are bound -- and are not looked up as one: before,
    `products: [all]` on any document made `all` a product with no `PBR` (`XP003`), and made
    `used_by: [all]` match where, without it, the same line matched nothing. Below, as before:
    the two words among the products, and none passed over."""
    products = {p for a in arts for p in as_list(a.meta.get("products"))}
    if not rules_hold(project or {}, RESERVED_WORDS_SINCE):
        return products, frozenset()
    words = frozenset((ALL_PRODUCTS, NO_PRODUCTS))
    return products - words, words


def check_stack(arts: list[Artifact], report: Report, project: dict | None = None) -> None:
    """What a stack entry's `status` claims, against what it carries.

    The template says a `chosen` row names the decision that chose it and an `unratified`
    row is one nobody decided. The schema requires neither, so `status: chosen` with nothing
    behind it validates -- which is the ambiguity this artifact was added to remove, arriving
    back through the field that was supposed to remove it.

    From 4.16.0 pinned (`ROWS_SPLIT_SINCE`) a product's rows may live in
    `products/<p>/STACK.md`, and a key in a product's file and in the root's, where the root's
    row binds that product too -- its `used_by` names it, by its folder or by the name its
    manifest declares, names every product, or names none --, is a `REG017` on the product's:
    two rows on one capability for that product. Two products may each have a row on a
    capability, with tools of their own, one of them at the root: nobody resolves a key of
    `stack:` by its bare name.
    """
    accepted = {a.id for a in arts
                if a.type == "decision-record" and a.meta.get("status") == "accepted" and a.id}
    known_dec = {a.id for a in arts if a.type == "decision-record" and a.id}
    products, words = declared_products(arts, project)

    if rules_hold(project or {}, ROWS_SPLIT_SINCE):
        stacks = [a for a in arts if a.type == "operational-stack"]
        at_root = {cap: row for a in stacks if a.rel.replace("\\", "/") == "STACK.md"
                   for cap, row in as_map(a.meta.get("stack")).items()}
        names: dict[str, set[str]] = {}
        for name, where in product_dirs(arts).values():
            bits = where.replace("\\", "/").split("/")
            if len(bits) >= 2 and bits[0] == "products":
                names.setdefault(bits[1], set()).add(str(name))
        for a in sorted(stacks, key=lambda a: a.rel.replace("\\", "/")):
            parts = a.rel.replace("\\", "/").split("/")
            if not (len(parts) == 3 and parts[0] == "products" and parts[2] == "STACK.md"):
                continue
            mine = {parts[1]} | names.get(parts[1], set())
            for cap in sorted(set(as_map(a.meta.get("stack"))) & set(at_root)):
                row = at_root[cap]
                used = {str(n) for n in as_list(row.get("used_by") if isinstance(row, dict)
                                                 else None) if n is not None}
                if used and ALL_PRODUCTS not in used and not used & mine:
                    continue        # the root's row is another product's: a tool of its own
                report.add("REG017", a.rel,
                           f"{cap!r} is also a row of the root's STACK.md. For {parts[1]!r} "
                           "there are then two rows on one capability, and which tool it "
                           "reaches for depends on which file is read. Keep one: here when "
                           f"the row is {parts[1]!r}'s alone, and take {parts[1]!r} off the "
                           "root's `used_by`; else at the root.")

    for a in arts:
        if a.type != "operational-stack":
            continue
        for cap, row in sorted(as_map(a.meta.get("stack")).items()):
            if not isinstance(row, dict):
                continue
            # `as_list`, like `used_by` two blocks down, and for the same reason one version
            # later: 2.8.8 widened `decided_in` to a list, because a tool can be ratified by
            # more than one decision. This line kept reading the raw value and reached it
            # through `in` against a set, which hashes what it is given -- so the first
            # repository to write the field got a `TypeError` out of `main()` instead of a
            # report, and `--emit-index` went with it, since the generator shares this entry
            # point. The field was declared and nothing exercised it: it shipped as a patch
            # on the count that no repository carried one yet.
            status, decs = row.get("status"), as_list(row.get("decided_in"))
            named = ", ".join(repr(d) for d in decs)
            if status in ("chosen", "ruled-out") and not decs:
                report.add("STK001", a.rel,
                           f"{cap!r} is {status!r} and names no `decided_in`. It reads as a "
                           "decision and there is no record of one. `unratified` is for a "
                           "tool in use that nobody chose, and `dropped` for one that was "
                           "tried, is not in use, and that nobody decided against.")
            elif status == "dropped" and decs:
                # The word exists for the abandonment nobody ratified. With a decision
                # behind it the row is `ruled-out`, and calling it dropped files a decision
                # as an accident -- which is the direction that loses the reasoning.
                report.add("STK001", a.rel,
                           f"{cap!r} is `dropped` and names {named}. `dropped` is what was "
                           "abandoned without anybody deciding; with a decision behind it "
                           "the row is `ruled-out`, and the reasoning stays reachable.")
            elif status == "unratified" and decs:
                report.add("STK001", a.rel,
                           f"{cap!r} is `unratified` and names {named}. If the decision "
                           "exists the row is `chosen`; leaving it unratified hides a "
                           "decision that was taken.")
            for d in decs:
                if not isinstance(d, str):
                    # An id that is not a string is an `FM002`, reported by the schema and
                    # said better there. Hashing it here is what killed the run.
                    continue
                if d not in known_dec:
                    report.add("STK001", a.rel,
                               f"{cap!r} names {d!r}, which is not a decision in this "
                               "repository. The tool is presented as chosen and the "
                               "reasoning cannot be reached.")
                elif d not in accepted:
                    report.add("STK001", a.rel,
                               f"{cap!r} names {d!r}, which is not accepted. A tool chosen "
                               "on a decision still in draft or already superseded is a "
                               "tool whose reason has moved.")
            for p in as_list(row.get("used_by")):
                if products and p not in products and p not in words:
                    report.add("STK001", a.rel,
                               f"{cap!r} says it is used by {p!r}, which matches no product "
                               "here. Either the product is undocumented or the name is a "
                               "typo, and both leave the row addressed to nobody.")


def check_cross_product(arts: list[Artifact], report: Report,
                        project: dict | None = None) -> None:
    products, words = declared_products(arts, project)

    # A PRODUCT MAY NOT BE CALLED BY A WORD THAT ANSWERS A QUESTION ABOUT PRODUCTS. `all` and
    # `none` are reserved in `products:`, and a product carrying either name makes every use
    # of the field ambiguous in a way no reader can see. Reported at `warn` and not `error`
    # deliberately -- a repository that has such a product today validates and goes on
    # validating, and turning a name into an illegal state is a migration nobody asked for
    # in exchange for a collision nobody has had.
    #
    # WHICH PUTS THE WHOLE WEIGHT ON THE MESSAGE, so the message says what it costs rather
    # than that the name is reserved. Measured on a repository with a product called `none`
    # and a root entry naming it: the product gets no heading at all in the generated union,
    # and its own `open_decisions` comes back empty while the entry that named it is filed
    # under the entries that bind nothing. A warning whose damage is a silent disappearance
    # has to say so, or somebody reads "reserved word", decides the name is fine here, and
    # never connects the missing section to it.
    consequence = {
        ALL_PRODUCTS: "every entry naming it binds the whole suite instead of this product, "
                      "so it collects what was never meant for it",
        NO_PRODUCTS: "every entry naming it is read as binding no product at all: it gets "
                     "no heading in the generated union, and its own `open_decisions` "
                     "comes back empty while those entries are filed under the ones that "
                     "bind nothing",
    }
    for a in arts:
        if a.type != "product-manifest":
            continue
        # The name the product carries, and the folder a thread's name is read from.
        folder = a.rel.replace("\\", "/").split("/")
        names = list(as_list(a.meta.get("products"))) + (
            [folder[1]] if len(folder) > 2 and folder[0] == "products" else [])
        for name in dict.fromkeys(str(n) for n in names):
            slugged = re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-")
            if any(slugged == w or slugged.startswith(w + "-")
                   for w in ("parcheggio", "ricongiungimento")):
                report.add("XP009", a.rel,
                           f"this product is called {name!r}: the additive mode names a computed "
                           f"thread `<product>-<identifier>`, and `{name}-...` is the name of its "
                           "parking branches or of its joins, so a thread of this product would "
                           "read as one of them. Rename the product.")
            if name in (ALL_PRODUCTS, NO_PRODUCTS):
                report.add("XP008", a.rel,
                           f"this product is called {name!r}, which is a reserved word in "
                           f"`products:`: `[{ALL_PRODUCTS}]` means every product and "
                           f"`[{NO_PRODUCTS}]` means the subject is not a product at all. "
                           f"What that costs here, and it is not only ambiguity: "
                           f"{consequence[name]}. No check can tell the two readings apart, "
                           "because both are legal. Rename the product.")

    glossaries = [a for a in arts if a.type == "glossary"]
    if len(glossaries) > 1:
        report.add("XP001", ", ".join(g.rel for g in glossaries),
                   "more than one glossary: it is the file where the complementarity of "
                   "the products is either defined or lost, and it has to be single")

    for a in arts:
        if a.type != "data-contract":
            continue
        for c in as_list(a.meta.get("consumers")):
            if products and c not in products and c not in words:
                report.add("XP002", a.rel,
                           f"consumer {c!r} matches no known product")

    # A product still in Block A is not missing its brief, it has not reached it. Discovery
    # is elastic on purpose (FRAMEWORK.md §5), and a check that reports a product for being
    # early is the framework asking a project to backfill a document nobody had the grounds
    # to write. The stage the manifest declares is what tells the two apart; a product with
    # no manifest at all is reported, because then nothing said which it was.
    # A repository belongs to one product or to the substrate, never to both and never to
    # two products. The map is the answer to "where is the code", and two answers to one
    # question is the state this framework exists to prevent: the copies are written on the
    # same day and describe the same repository, and then one of them is updated.
    # Keyed on the canonicalised remote, never on the entry's key: the key is what this file
    # calls the repository and the URL is which repository it is.
    declared: dict[str, list[str]] = {}
    for a in arts:
        if a.type not in ("product-manifest", "platform-architecture"):
            continue
        code = a.meta.get("code")
        if not isinstance(code, dict):
            continue
        for key, entry in code.items():
            url = entry.get("url") if isinstance(entry, dict) else None
            if isinstance(url, str) and url.strip():
                declared.setdefault(canonical_repo(url), []).append(f"{a.rel} as {key!r}")
    for repo, where in sorted(declared.items()):
        if len(where) > 1:
            report.add("XP004", repo,
                       f"one repository declared in {len(where)} places: {'; '.join(sorted(where))}. "
                       "A repository shared by several products belongs to `code:` in "
                       "`PLATFORM.md`, and one that serves a single product to that "
                       "product's manifest. Two entries are two descriptions of one "
                       "repository, and only one of them gets corrected. The names differ "
                       "and the remote does not, which is how this arises: each side calls "
                       "it what it calls it.")

    # What `verified_code` is allowed to name, and what it must not leave out. Built from
    # both maps and qualified the way the field is keyed, because a product and the platform
    # may each own a `backend` and an attestation cannot be ambiguous about which it ran on.
    known: set[str] = set()
    # Per product, never global. Built globally, this asked the `ARC` of one product to
    # attest another product's backend -- a false positive on every repository holding more
    # than one product, which is the arrangement the code map exists for.
    owed: dict[str, set[str]] = {}
    for a in arts:
        if a.type == "product-manifest":
            scope = "product"
        elif a.type == "platform-architecture":
            scope = "platform"
        else:
            continue
        code = a.meta.get("code")
        if not isinstance(code, dict):
            continue
        for key, entry in code.items():
            qualified = f"{scope}.{key}"
            known.add(qualified)
            if not isinstance(entry, dict) or str(entry.get("release_relevant")).lower() != "true":
                continue
            if scope == "product":
                for p in as_list(a.meta.get("products")):
                    owed.setdefault(p, set()).add(qualified)
            else:
                # A shared repository has to say whose release it is part of. Nothing else
                # can: the substrate serves several products and only some of them may ship
                # against a given change. `used_by` is that statement, and without it no
                # attestation can be required -- which is a hole, so it is reported rather
                # than left to be discovered by the release it failed to cover.
                users = as_list(entry.get("used_by"))
                if not users:
                    report.add("VER003", a.rel,
                               f"{key!r} is `release_relevant` and names no `used_by`. No "
                               "product claims it, so no evaluation can be required to "
                               "attest it, and a shared component ships unmeasured while "
                               "every report reads as complete. List the products that go "
                               "through it.")
                for p in users:
                    # The names, not only their presence. A typo here reproduces exactly the
                    # failure `VER002` was written to prevent, and it arrives through the
                    # field that feeds `VER002`: `owed` gets a key no document will ever
                    # claim, so nothing is required of anybody and the report comes back
                    # clean. `STK001` already applies this test to `used_by` on a stack row,
                    # which is the same field answering the same question -- it was checked
                    # in one file and not in the other.
                    if products and p not in products and p not in words:
                        report.add("VER003", a.rel,
                                   f"{key!r} says it is used by {p!r}, which matches no "
                                   "product here. Either that product is undocumented or "
                                   "the name is a typo, and in both cases nothing owes this "
                                   "repository an attestation: it ships unmeasured while "
                                   "every report reads as complete, which is what "
                                   "`release_relevant` was supposed to prevent.")
                    owed.setdefault(p, set()).add(qualified)

    for a in arts:
        attested = a.meta.get("verified_code")
        if not isinstance(attested, dict):
            continue
        for key in sorted(set(attested) - known):
            report.add("VER001", a.rel,
                       f"{key!r} is attested here and is in no `code:` map. Either the "
                       "repository is not recorded anywhere, in which case the commit "
                       "points at something this repository cannot resolve, or the key is a "
                       "typo and a repository that was measured is not represented.")
        # Only what this document's own products owe. A project that has marked nothing
        # `release_relevant` owes nothing: the framework does not get to invent the standard
        # it then enforces.
        mine: set[str] = set()
        for p in as_list(a.meta.get("products")):
            mine |= owed.get(p, set())
        for key in sorted(mine - set(attested)):
            report.add("VER002", a.rel,
                       f"{key!r} is marked `release_relevant` for this product and carries "
                       "no commit here. The attestation covers part of the system and reads "
                       "as covering all of it, which is the failure a single hash had and "
                       "the reason this field became a map.")

    early = {p for a in arts if a.type == "product-manifest"
             for p in as_list(a.meta.get("products"))
             # `as_map` and not `or {}`: a `stage:` written as a string reached `.get` and
             # took the whole run down with an AttributeError, so a repository with one
             # malformed manifest got a traceback instead of a report about its other
             # documents. Same fault, same repair and the same idiom as the maps in 2.8.1.
             if str(as_map(a.meta.get("stage")).get("phase", "")).upper() in {"F1", "F2", "F3"}}
    with_pbr = {p for a in arts if a.type == "product-brief"
                for p in as_list(a.meta.get("products"))}
    folders = ({p: rel for p, rel in product_dirs(arts).values()}
               if rules_hold(project or {}, PRODUCT_FOLDER_SINCE) else {})
    for p in sorted(products - with_pbr - early):
        report.add("XP003", f"{folders.get(p, f'products/{p}')}/",
                   f"product {p!r} has no PBR: its definition exists only somewhere else")


# ─────────────────────────────────────────────────────────────────────────────
# The order of a roadmap

INC_HEADING = re.compile(r"^#{2,4}\s+[`*]*(INC-\d{3,})\b")
# A day and a month, the way a date is written in a milestone's name. Slash only: a dot
# would read the release in "the 1.0 demo" as a date.
DAY_MONTH = re.compile(r"(?<!\d)\d{1,2}/\d{1,2}(?![\d/])")


def _sequence(nodes: list[str], before: dict[str, list[str]]) -> tuple[list[str], set[str]]:
    """`nodes` in an order where each comes after everything in its `before`, and the cycles.

    Ties go to the order the document wrote them in, so a plan with no dependency at all
    reads back exactly as written. A node caught in a cycle cannot be placed after its
    predecessors; it goes where it was written, and the caller reports the cycle.
    """
    known = set(nodes)
    waiting = {n: {p for p in before.get(n, []) if p in known and p != n} for n in nodes}
    out: list[str] = []
    while len(out) < len(nodes):
        ready = [n for n in nodes if n not in out and not (waiting[n] - set(out))]
        if not ready:
            stuck = [n for n in nodes if n not in out]
            return out + stuck, set(stuck)
        out.append(ready[0])
    return out, set()


def roadmap_plan(meta: dict) -> dict:
    """The stages of a roadmap in their sequence, and the increments of each in theirs.

    One implementation, read by the validator to report and by the digest to draw: two
    copies of an ordering rule give two answers the day one of them is edited. The digest
    imports this module for discovery already.
    """
    stages = {str(k): v for k, v in as_map(meta.get("delivery_stages")).items()
              if isinstance(v, dict)}
    increments = {str(k): v for k, v in as_map(meta.get("increments")).items()
                  if isinstance(v, dict)}
    order, stage_cycle = _sequence(list(stages),
                                   {k: [str(x) for x in as_list(v.get("after"))]
                                    for k, v in stages.items()})
    where: dict[str, str] = {}
    for s in order:
        for inc in as_list(stages[s].get("increments")):
            where.setdefault(str(inc), s)
    rank = {s: n for n, s in enumerate(order)}
    deps = {i: [str(x) for x in as_list(v.get("depends_on"))] for i, v in increments.items()}
    per_stage: dict[str, list[str]] = {}
    inc_cycle: set[str] = set()
    for s in order:
        mine = [str(i) for i in as_list(stages[s].get("increments")) if where.get(str(i)) == s]
        seq, stuck = _sequence(mine, deps)
        per_stage[s] = seq
        inc_cycle |= stuck
    return {"stages": stages, "increments": increments, "order": order,
            "per_stage": per_stage, "stage_of": where, "rank": rank,
            "stage_cycle": stage_cycle, "increment_cycle": inc_cycle}


# Where `RMP004` stopped counting against an increment the changes of another product that
# derive from one with the same number. Increments are numbered per product, and a change is
# of the product of its folder, as the to-do and the carrying read it; a change another
# folder's roadmap lists in its `changes:` still counts, because that roadmap says so.
INCREMENTS_OF_THE_FOLDER_SINCE = "4.12.0"


def check_roadmap(arts: list[Artifact], report: Report, project: dict | None = None) -> None:
    """A roadmap's stages and increments against themselves and against the registers.

    Only a roadmap that declares the maps is read; one that does not is the roadmap of
    4.2.0 and has nothing to agree with. Every finding is a warning: the plan is what the
    digest draws from, and a plan with a hole in it should be drawn with the hole, not stop
    the morning's workbook.
    """
    dirs = product_dirs(arts)
    entries: dict[str, list[tuple[str, dict, str | None]]] = {}
    for o in arts:
        if o.type != "open-register":
            continue
        scope = dirs.get(o.path.parent, (None, None))[0]
        for key, row in as_map(o.meta.get("entries")).items():
            if isinstance(row, dict):
                entries.setdefault(str(key), []).append((o.rel, row, scope))
    changes = {a.id: a for a in arts if a.type == "change-contract" and a.id}
    # The work of an increment is with the changes that carry it, what a withdrawn one handed
    # on included; the chain of withdrawals follows the folder of each change, as the to-do
    # and the digest read it.
    folder = lambda rel: (rel.replace("\\", "/").split("/")[1]
                          if rel.replace("\\", "/").startswith("products/")
                          and rel.replace("\\", "/").count("/") >= 2 else None)
    carried = carried_increments({c: dict(chg.meta, product=folder(chg.rel))
                                  for c, chg in changes.items()})
    by_folder = rules_hold(project or {}, INCREMENTS_OF_THE_FOLDER_SINCE)
    codes_out = rules_hold(project or {}, CODES_NOT_DATES_IN_FIELDS_SINCE)

    def bare(ref) -> str:
        return str(ref).split(":", 1)[-1].strip()

    for a in arts:
        if a.type != "roadmap" or not (a.meta.get("delivery_stages")
                                       or a.meta.get("increments")):
            continue
        prod = dirs.get(a.path.parent, (None, None))[0] or next(
            iter(as_list(a.meta.get("products"))), None)
        plan = roadmap_plan(a.meta)
        stages, increments = plan["stages"], plan["increments"]
        headings: list[str] = []
        for line, fenced in _artifacts.fenced_lines(a.body, any_indent=True):
            if not fenced and (m := INC_HEADING.match(line)):
                headings.append(m.group(1))
        declared = set(increments) if increments else set(headings)

        # RMP001: who belongs where, and the two halves of the document.
        seen: dict[str, str] = {}
        for s, row in stages.items():
            for inc in (str(x) for x in as_list(row.get("increments"))):
                if inc not in declared:
                    report.add("RMP001", a.rel,
                               f"stage {s!r} names {inc}, which this roadmap does not "
                               "declare: the stage plans an increment nobody wrote, and the "
                               "digest has nothing to put under it")
                elif inc in seen and seen[inc] != s:
                    report.add("RMP001", a.rel,
                               f"{inc} is in stage {seen[inc]!r} and in stage {s!r}. An "
                               "increment is delivered once; the digest places it in the "
                               "first and the second reads as a stage with less work than "
                               "it has")
                seen.setdefault(inc, s)
        if increments:
            for inc in sorted(set(increments) - set(headings)):
                report.add("RMP001", a.rel,
                           f"{inc} is in `increments:` and has no `### {inc}` heading: the "
                           "row says it exists and nothing says what it is or why")
            for inc in sorted(set(headings) - set(increments)):
                report.add("RMP001", a.rel,
                           f"`### {inc}` has no row in `increments:`, so no state, no "
                           "dependency and no component of it can be read, and the digest "
                           "draws it as an increment with nothing in it")
            if stages:
                for inc in sorted(set(increments) - set(seen)):
                    report.add("RMP001", a.rel,
                               f"{inc} is in no stage: the timeline has no place for it, "
                               "and it falls after every stage that does")

        # RMP002: the sequence.
        for s, row in stages.items():
            for p in (str(x) for x in as_list(row.get("after"))):
                if p not in stages:
                    report.add("RMP002", a.rel,
                               f"stage {s!r} comes after {p!r}, which is not a stage of this "
                               "roadmap: the sequence starts from nothing")
        if plan["stage_cycle"]:
            report.add("RMP002", a.rel,
                       "the stages " + ", ".join(sorted(plan["stage_cycle"])) + " wait for "
                       "each other in a circle, so none of them can come first; they are "
                       "drawn in the order they are written")
        later: dict[str, set[str]] = {}
        for s in plan["order"]:
            later[s] = set()
        for s in reversed(plan["order"]):
            for t, row in stages.items():
                if s in (str(x) for x in as_list(row.get("after"))):
                    later[s] |= {t} | later.get(t, set())
        for inc, row in increments.items():
            for d in (str(x) for x in as_list(row.get("depends_on"))):
                if d not in declared:
                    report.add("RMP002", a.rel,
                               f"{inc} depends on {d}, which this roadmap does not declare")
                    continue
                si, sd = plan["stage_of"].get(inc), plan["stage_of"].get(d)
                if si and sd and sd in later.get(si, set()):
                    report.add("RMP002", a.rel,
                               f"{inc} is in stage {si!r} and depends on {d}, which is in "
                               f"{sd!r}, a stage that comes after it. Either the dependency "
                               "or the stage is wrong, and the timeline cannot honour both")
        if plan["increment_cycle"]:
            report.add("RMP002", a.rel,
                       "the increments " + ", ".join(sorted(plan["increment_cycle"]))
                       + " depend on each other in a circle")

        # RMP003: what composes an increment.
        grouping = rules_hold(project or {}, GROUPING_SINCE)
        listed: dict[str, str] = {}
        for inc, row in increments.items():
            for r in (str(x) for x in as_list(row.get("requires"))):
                hits = entries.get(r, [])
                if not any(prod is None or binds(prod, e, scope) for _, e, scope in hits):
                    report.add("RMP003", a.rel,
                               f"{inc} requires {r}, which no open register of "
                               f"{prod or 'this product'} declares: "
                               + ("a component nobody can find is one the increment is "
                                  "never measured by" if grouping else
                                  "a prerequisite nobody can find is one that never blocks "
                                  "anything"))
            for c in (str(x) for x in as_list(row.get("changes"))):
                chg = changes.get(c)
                if chg is None:
                    report.add("RMP003", a.rel, f"{inc} lists {c}, which does not exist")
                    continue
                if prod and prod not in as_list(chg.meta.get("products")):
                    report.add("RMP003", a.rel,
                               f"{inc} lists {c}, a change of "
                               f"{', '.join(map(str, as_list(chg.meta.get('products'))))}")
                own = [bare(x) for x in as_list(chg.meta.get("derives_from"))
                       if bare(x).startswith("INC-")]
                # Increments are numbered per product, and a change is of the product of its
                # folder: the same number in a change of another folder is another increment,
                # and "the two agree" would say the row repeats what the change never said.
                # Read so where `RMP004` counts by folder too, from the same version.
                ours, theirs = folder(a.rel), folder(chg.rel)
                if own:
                    report.add("RMP003", a.rel,
                               f"{inc} lists {c}, which names {', '.join(own)} in its own "
                               "`derives_from`. The change says where it belongs, and "
                               "`changes:` is only for the ones that do not: "
                               + (f"{c} is of {theirs}, so {', '.join(own)} is an increment of "
                                  f"{theirs}, and {inc} here is one of {ours}: increments are "
                                  "numbered per product, and the two are different, whatever "
                                  "the number"
                                  if by_folder and ours and theirs and ours != theirs else
                                  "the two agree, so the row repeats it"
                                  if own == [inc] else "the two disagree"))
                if c in listed and listed[c] != inc:
                    report.add("RMP003", a.rel,
                               f"{c} is listed under {listed[c]} and under {inc}: its hours "
                               "would be counted twice")
                listed.setdefault(c, inc)

        # RMP004: delivered, with work still open.
        for inc, row in increments.items():
            if row.get("state") != "delivered":
                continue
            still = []
            for r in (str(x) for x in as_list(row.get("requires"))):
                if any(e.get("status") in ("open", "parked") for _, e, _ in entries.get(r, [])):
                    still.append(r)
            mine = [c for c in changes
                    if (inc in carried.get(c, ())
                        and (not by_folder or folder(changes[c].rel) == folder(a.rel)))
                    or c in (str(x) for x in as_list(row.get("changes")))]
            still += [c for c in sorted(mine)
                      if changes[c].meta.get("status") in ("draft", "approved", "implemented")]
            if still:
                report.add("RMP004", a.rel,
                           f"{inc} is `delivered` and {', '.join(still)} "
                           f"{'is' if len(still) == 1 else 'are'} still open. Whatever "
                           "retells the roadmap shows it as done while its work is not")

        # RMP005: a date in the plan.
        for s, row in stages.items():
            for what in ("name", "milestone"):
                text = str(row.get(what) or "")
                read = CODE_LIKE.sub("", text) if codes_out else text
                if DATE_IN_TEXT.search(read) or DAY_MONTH.search(read):
                    report.add("RMP005", a.rel,
                               f"the {what} of stage {s!r} carries a date: {text!r}. The "
                               "roadmap has no dates by design; the date of a milestone "
                               "lives in the digest's state, where it is a declaration "
                               "about the work and not a fact about the product")


def delivery_findings(findings: list, folder: Path, declared: str | None,
                      place: Path | None) -> list:
    """The findings on one delivery folder, `in-arrivo/<ID>/` of the exchange the documentation
    declares, and those on the exchange as a whole -- the one that says it lies inside a git
    repository among them --: what `--delivery` prints (4.17.0), so that the code session that
    runs the validator before it delivers reads what is wrong in its delivery, and not every
    finding of the documentation, which is not its own."""
    if place is None or not place.is_dir():
        refuse(f"--delivery {folder}: the documentation declares no exchange here, and there is no "
               "delivery folder to read.")
    try:
        rel = folder.resolve().relative_to(place.resolve())
    except ValueError:
        rel = None
    if rel is None or len(rel.parts) != 2 or rel.parts[0] != _exchange.INCOMING \
            or not _exchange.ELEMENT.match(rel.parts[1]):
        refuse(f"--delivery {folder}: not a delivery folder of the exchange, "
               f"`{_exchange.INCOMING}/<ID>/` of {place}.")
    prefix = str(PurePosixPath(declared) / rel.as_posix())
    return [f for f in findings if f.path in (declared, prefix) or f.path.startswith(prefix + "/")]


def check_exchange(root: Path, declared: str | None, place: Path | None, arts: list[Artifact],
                   references: ReferenceIndex, repo: "Repository | None", work: dict | None,
                   report: Report, project: dict | None = None) -> str:
    """`EXC001`-`EXC008`, on the exchange `.framework/sessions.yaml` declares, where it is here.

    WHERE IT IS NOT, NOTHING RUNS AND NOTHING IS REPORTED but `EXC008`, which reads the value
    alone. The exchange lives beside the clone on the machines where sessions work, and nowhere
    else: a CI runner has the repository and not the place beside it. A finding for its absence
    would sound on every push, about a directory that is supposed to be absent there. The
    report says so in a line, as it does for a directory outside any history, and the JSON says
    which of the three it was.
    """
    if place is None:
        return "not-declared"
    if place.resolve() != (projects_folder(root) / "_scambio").resolve():
        report.add("EXC008", SESSIONS,
                   f"`exchange: {declared}` is not `_scambio` beside the repository. The "
                   "plugin's write guard lets a code session the person opens, which reads no "
                   "`sessions.yaml`, write only `_scambio` beside its repository: its "
                   "deliveries would stop at it, unless every person adds this place to the "
                   "plugin option `allowed_dirs`; the code session `exchange.py code` launches "
                   "writes its folder there all the same. `references/workstation.md` fixes "
                   "the name.")
    if not place.is_dir():
        return "absent"
    ex = _exchange.read(place, declared, report)

    # In the additive mode an integration is committed on a thread's branch, and the exchange is
    # one per machine: from the main checkout or another thread it is in no history of HEAD
    # until the join. The work branches of this clone hold it, local or fetched.
    prefix = str((work or {}).get("branch_prefix") or "work/")
    additive = (work or {}).get("mode") == "additive"

    def in_history(sha: str) -> bool:
        r = _git(["merge-base", "--is-ancestor", sha, "HEAD"], root)
        if r is not None and r.returncode == 0:
            return True
        if not additive:
            return False
        # Every branch, filtered here: a ref pattern matches a prefix only up to a `/`.
        held = _git(["for-each-ref", "--contains", sha, "--format=%(refname)", "refs/heads/",
                     "refs/remotes/"], root)
        names = held.stdout.split() if held is not None and held.returncode == 0 else []
        return any(n.startswith(f"refs/heads/{prefix}")
                   or (n.startswith("refs/remotes/") and n.split("/", 3)[-1].startswith(prefix))
                   for n in names)

    # From 4.13.0 an element integrated twice holds a block per integration, and one of them may
    # say nothing delivered: a launch closed without a delivery (`_exchange.check`).
    _exchange.check(ex, references.known, _exchange.standing(arts), projects_folder(root),
                    in_history if repo is not None and repo.has_head else None, report,
                    joined=rules_hold(project or {}, JOINED_SINCE))
    return "read"


def check_branch(root: Path, base: str, arts: list[Artifact], registry: dict, scan: dict,
                 repo: "Repository | None", work: dict | None, report: Report,
                 project: dict | None = None, *,
                 references: ReferenceIndex | None = None) -> None:
    """What this branch adds, against the main line it will land on: `BR001`-`BR006`.

    THREE TREES, OR MORE. The working tree, which is the branch as it stands; the tip of `base`,
    which is what it will meet; and every best common ancestor of the two, which together say
    what the branch created rather than inherited. They are read from git objects (`branches.snapshot`), by
    the discovery the rest of this file uses, so a document means one thing on all three.

    WHAT A BRANCH ADDS, AND NOTHING ELSE. A repository has history these checks cannot undo:
    open decisions closed by three accepted `DEC`s before anybody worked on branches, numbers
    declared twice in two products. Comparing whole trees would report those on every branch
    forever, and an error that can never clear is one that gets switched off. So `BR001` asks
    about identifiers the branch declares and its starting point did not, and `BR002` and
    `BR003` about what the branch has that the main line does not -- the second by state, so
    that both still hold after the branch has merged the main line into itself.
    """
    if repo is None:
        refuse(f"--base {base}: {root} is not inside a git repository, and a branch is "
               "compared with its main line through the history. Nothing was checked.")
    try:
        tip = _branches.resolve(root, base)
        head = _branches.View.of(arts, registry, references)
        main = _branches.view_at(root, tip, registry, scan)
        # Every common ancestor, not the one git picks: when the main line holds a commit of
        # another line this branch also holds -- an earlier commit of the branch landed by a pull
        # request, then the main line merged in -- there are two, and either alone would count
        # what the other declares as created here.
        bases, before = _branches.base_views(root, tip, "HEAD", registry, scan)
        start = _branches.declared_by(before)
    except _branches.BranchError as e:
        refuse(f"--base {base}: {e}. Name a ref this clone has -- `origin/main` after a "
               "fetch -- and a history that holds both it and HEAD. Nothing was checked.")
        return                           # unreachable: `refuse` exits
    id_form = ReferenceIndex([], registry).id_re

    def where(key: tuple[str, str]) -> str:
        return head.declared[key][0]

    def named(key: tuple[str, str]) -> str:
        scope, ident = key
        return ident if scope == "*" else f"{ident} ({scope.removeprefix('product:')})"

    def written(key: tuple[str, str]) -> str:
        # As `work.py renumber` takes it: bare, or `<product>:<ID>` for a family per product.
        scope, ident = key
        return ident if scope == "*" else f"{scope.removeprefix('product:')}:{ident}"

    # Whose branch this is, for the reservations and the threads: the branch checked out, or in
    # a pull request job, where the checkout is detached, the head the host names.
    current = _git(["rev-parse", "--abbrev-ref", "HEAD"], root)
    branch = current.stdout.strip() if current is not None and current.returncode == 0 else ""
    if branch in ("", "HEAD"):
        branch = os.environ.get("GITHUB_HEAD_REF", "")
    prefix = str((work or {}).get("branch_prefix") or "work/")
    on_join = (work is not None and branch.startswith(prefix)
               and branch[len(prefix):].startswith(_branches.JOIN))
    # On a join's branch, what `work.py renumber` refuses there, and what is done instead.
    # From 4.16.0 pinned, whoever runs the join leaves the thread out with `work.py join --drop`,
    # which resumes the join without it.
    at_join = ((" On a join's branch only a number the join itself wrote is renumbered: one a "
                "thread it merged created is for whoever runs the join, who leaves that thread "
                "out (`work.py join --drop <thread>`), which resumes the join without it."
                if rules_hold(project or {}, PARTIAL_LANDING_SINCE) else
                " On a join's branch only a number the join itself wrote is renumbered: one a "
                "thread it merged created is for whoever runs the join, who abandons it "
                "(`work.py join --abandon`) and opens it again without that thread.")
               if on_join else "")

    mine = {k for k in head.ids() - start if id_form.fullmatch(k[1])}
    for key in sorted(mine & main.ids()):
        report.add("BR001", where(key),
                   f"{named(key)} is declared here and did not exist where this branch left "
                   f"the main line, and {base} declares it as well, in "
                   f"{', '.join(main.declared[key])}. Two things now carry one name. Renumber "
                   "the one this branch created before it lands -- it is cited only in this "
                   f"branch's files --: `work.py renumber {written(key)}` reserves the next "
                   "number, renames and rewrites it where the branch names it, and commits."
                   + at_join)

    for rel, dec in sorted(head.decisions.items()):
        if rel in main.decisions or dec.meta.get("status") == "superseded":
            continue
        dec_id = dec.id if isinstance(dec.id, str) else rel
        replaced = {s for s in as_list(dec.meta.get("supersedes")) if isinstance(s, str)}
        for ref in as_list(dec.meta.get("derives_from")):
            if not isinstance(ref, str) or ref not in main.entries or not main.closed(ref):
                continue
            closers = main.closers(ref)
            if closers & replaced:
                continue                 # reopened on purpose: it supersedes the closer
            if dec_id in closers and ("*", dec_id) in start:
                continue                 # one the branch inherited, renamed or moved
            row = main.entries.get(ref, {})
            how = (f"by {', '.join(sorted(closers))}" if closers
                   else f"with status `{row.get('status')}`")
            report.add("BR002", dec.rel,
                       f"{dec_id} derives from {ref}, which {base} has already closed {how}. "
                       "The question was decided on another branch while this one was "
                       "deciding it. Put the two side by side: if they say the same thing, "
                       "this one goes and the cascade cites the decision already there; if "
                       "this one says something new, it is a new decision -- `supersedes` the "
                       "one it replaces, or derives from a new entry. Which of the two holds "
                       "is for whoever decides that matter, not for the branch.")

    check_approvers(root, bases, before, head, report)

    check_additive(root, bases, before, head, branch, report, project)
    check_mandate_moves(root, tip, bases, before, head, branch, report, project)

    if work is None:
        return
    # On the branch of a join, the threads it merged: their numbers were reserved for them.
    # Read on the join's line as `join` wrote them (`branches.join_line`): not a `joined:` line
    # written in a merge inside a thread.
    joined = ({n for n, _ in _branches.join_line(root, "HEAD", tip).joined()} if on_join
              else set())
    # From 4.16.0 pinned, the joins abandoned and kept that this one resumes (`join --from`): their
    # numbers are this join's own, reserved before it was abandoned.
    resuming = on_join and rules_hold(project or {}, PARTIAL_LANDING_SINCE)
    resumed = _branches.resumed_joins(root, "HEAD", tip, prefix) if resuming else set()
    fresh = {k for k in head.ids() - main.ids() - start if id_form.fullmatch(k[1])}
    for key in sorted(fresh):
        scope, ident = key
        tag = ident if scope == "*" else f"{scope.removeprefix('product:')}/{ident}"
        ref = f"{_branches.RESERVED_REF}{tag}"
        kind = _git(["cat-file", "-t", ref], root)
        if kind is None or kind.returncode != 0 or kind.stdout.strip() != "tag":
            # Absent, or a lightweight tag: a name somebody pushed, which says for whom nothing.
            report.add("BR003", where(key),
                       f"{named(key)} is new on this branch and no reservation for it is "
                       f"visible here ({ref}, an annotated tag `work.py reserve` makes). The "
                       f"project declares {_branches.WORK}, so every new number is reserved "
                       "before it is written, and git refuses a second tag with the same name, "
                       "which is what keeps two branches off one number. If it was reserved, "
                       "fetch the reservations: "
                       "`git fetch origin '+refs/tags/id/*:refs/tags/id/*'`; if it was not, "
                       f"`work.py renumber {written(key)}` gives it the next number, reserved."
                       + at_join)
            continue
        held = _git(["for-each-ref", "--format=%(contents)", ref], root)
        owner = _branches.message_fields(held.stdout if held is not None else "").get("branch")
        if owner and (owner in joined or owner in resumed):
            continue                 # reserved for a thread this join merged, or a join it resumes
        if not owner or (branch and owner != branch):
            # A reservation of a join, where this join may resume it: the saved tips are fetched
            # by every command of `work.py` from 4.16.0, and by nothing else.
            saved = (" If this join resumes that one (`work.py join --from`), fetch the saved "
                     "tips: `git fetch origin '+refs/tags/salvataggio/*:refs/tags/salvataggio/*'`."
                     if resuming and owner and owner.startswith(prefix)
                     and owner[len(prefix):].startswith(_branches.JOIN) else "")
            report.add("BR003", where(key),
                       f"{named(key)} is new on this branch, and its reservation ({ref}) was "
                       f"made for {owner or 'no branch it names'}. The number is somebody "
                       "else's, or nobody's: the likeliest way two branches meet on one number "
                       "is the second writing the next free one while the first holds it. "
                       f"`work.py renumber {written(key)}` reserves one of this branch's own "
                       "and renumbers." + saved + at_join)


# Where a change has gone once it is no longer only approved: carried out, verified, taken out
# again, or withdrawn. Its forecast is fixed from here on.
PAST_APPROVED = {"implemented", "verified", "rolled-back", "withdrawn"}


def check_mandate_moves(root: Path, tip: str, bases: list[str], before: list["_branches.View"],
                        head: "_branches.View", branch: str, report: Report,
                        project: dict | None = None) -> None:
    """`BR006`: what moves in place on a change contract moves when and where it may.

    Since 4.10.0 three fields of an immutable `CHG` move in place besides `status` and
    `verified_by`: `withdrawn_by`, with `status: withdrawn`, and `affects`. Each has its moment.
    A change is withdrawn from `approved` only -- a draft that will not be done stays a draft,
    and work built and taken out again is `rolled-back`. Its forecast is written or corrected
    while it is `approved`, and is fixed once it is past it. And whoever withdraws it is told
    which changes deriving from it stop waiting for it without being what withdrew it: they no
    longer wait, and one of them may have needed its work. Those three in any mode. From
    `CHANGE_DEPENDS_SINCE` pinned a fourth field moves as `affects` does, `depends_on`, what the
    mandate waits for: written or corrected while it is `approved`, fixed past it, an act of
    `join` in the additive mode; and the changes told of a withdrawal include those that wait
    for it in their `depends_on`.

    In the additive mode, two more. The withdrawal, what withdrew it and the forecast of an
    approved change are acts of `join`, written by whoever runs it on its branch: said on any other
    branch -- "not a join", the name a pull request job leaves empty included, as `BR005`
    reads it. And on a join, a change withdrawn that a thread this join merged has carried out,
    or that a thread still open holds: the thread first -- released or joined --, and work a
    thread carried out lands `implemented`, to be `rolled-back` if it must go.

    Against every point where the branch left the main line, as `BR004` and `BR005`: said only
    where each of them finds it, so that a branch that brought the main line in is not charged
    with what the main line did.

    FROM 4.12.0, A CHANGE WITHDRAWN STAYS WITHDRAWN (`WITHDRAWN_STAYS_SINCE`), in any mode. The
    states of a `CHG` go forward, and `withdrawn` is reached from `approved` only; nothing said
    one brought back out of it, unless its `withdrawn_by` or its `affects` moved too. What it
    would have done comes back as a new `CHG`, deriving from it or from the decision.

    FROM 4.12.0, A HOTFIX IS AN ACT OF `join` (`HOTFIX_SINCE`), in the additive mode: `hotfix:
    true` is written on the branch of a join -- the lightning one, or the one that regularises an
    emergency merge --, and written or taken off on any other branch, on a new change as on one
    the main line holds, it is said. A change written on a thread is a draft a join approves as
    a mandate; one marked a hotfix there would be no thread to take, with no brief and no code
    under way, and would hold the mandates on its code prefixes for code nobody writes.
    """
    try:
        works = [_branches.work_at(root, b) for b in bases]
    except _branches.BranchError as e:
        refuse(f"--base: {e}. Nothing was checked.")
        return
    additive = any(w.get("mode") == "additive" for w in works)
    prefix = str(next((w.get("branch_prefix") for w in works if w.get("branch_prefix")),
                      "work/"))
    name = branch[len(prefix):] if branch.startswith(prefix) else ""
    on_join = name.startswith(_branches.JOIN)
    norm = lambda a: a.rel.replace("\\", "/")
    olds = [{norm(a): a for a in view.arts if a.type == "change-contract"} for view in before]
    ids = lambda value: sorted(str(x).split(":", 1)[-1].strip() for x in as_list(value))
    changes = [a for a in head.arts if a.type == "change-contract"]

    joined: dict[str, str] = {}          # thread -> the commit of it this join merged
    if additive and on_join:
        for name, sha in _branches.join_line(root, "HEAD", tip).joined():
            joined[name] = sha

    depends = rules_hold(project or {}, CHANGE_DEPENDS_SINCE)
    for a in changes:
        rel, status = norm(a), a.meta.get("status")
        was = [o.get(rel) for o in olds]
        states = [o.meta.get("status") if o else None for o in was]
        said = []
        newly_withdrawn = status == "withdrawn" and "withdrawn" not in states
        if status != "withdrawn" and states and all(s == "withdrawn" for s in states) \
                and rules_hold(project or {}, WITHDRAWN_STAYS_SINCE):
            said.append(f"is brought back out of `withdrawn`, to `{status}`, withdrawn where this "
                        "branch left the main line. A mandate withdrawn stays withdrawn: what it "
                        "would have done comes back as a new `CHG`, deriving from it or from the "
                        "decision")
        if newly_withdrawn and "approved" not in states:
            said.append(f"is brought to `withdrawn` from "
                        f"{', '.join(sorted({str(s) for s in states if s})) or 'nothing'}, never "
                        "`approved` where this branch left the main line. A mandate is withdrawn "
                        "from `approved` only: a draft that will not be done stays a draft, and "
                        "work built and taken out again is `rolled-back`")
        if all(o is not None for o in was) and all(s in PAST_APPROVED for s in states) \
                and all(ids(a.meta.get("affects")) != ids(o.meta.get("affects")) for o in was):
            said.append(f"has its `affects` changed past `approved` "
                        f"({', '.join(sorted({str(s) for s in states}))} where the branch "
                        "left the main line). The forecast is written or corrected while the "
                        "change is approved, and is fixed once it has been carried out or "
                        "withdrawn")
        if depends and all(o is not None for o in was) and all(s in PAST_APPROVED for s in states) \
                and all(ids(a.meta.get("depends_on")) != ids(o.meta.get("depends_on")) for o in was):
            said.append(f"has its `depends_on` changed past `approved` "
                        f"({', '.join(sorted({str(s) for s in states}))} where the branch "
                        "left the main line). What a mandate waits for is written or corrected "
                        "while it is approved, and is fixed once it has been carried out or "
                        "withdrawn")
        if additive and not on_join and all(o is not None for o in was):
            moved = []
            if all(s == "approved" for s in states) and newly_withdrawn:
                moved.append("withdrawn")
            if all(s == "approved" for s in states) and \
                    all(ids(a.meta.get("affects")) != ids(o.meta.get("affects")) for o in was):
                moved.append("its `affects` changed")
            if depends and all(s == "approved" for s in states) and \
                    all(ids(a.meta.get("depends_on")) != ids(o.meta.get("depends_on")) for o in was):
                moved.append("its `depends_on` changed")
            if all(s == "withdrawn" for s in states) and all(
                    ids(a.meta.get("withdrawn_by")) != ids(o.meta.get("withdrawn_by")) for o in was):
                moved.append("its `withdrawn_by` changed")
            if moved:
                by = ", ".join(ids(a.meta.get("withdrawn_by")))
                said.append(f"is {' and '.join(moved)}"
                            f"{' (withdrawn by ' + by + ')' if status == 'withdrawn' and by else ''}"
                            " on a branch that is not a join. In the "
                            "additive mode a mandate is withdrawn, what withdrew it named and "
                            "the forecast of an approved one"
                            + (" and what it waits for" if depends else "")
                            + " written by whoever runs the join, "
                            "on its branch -- an act of `join` --: a thread or a parking branch "
                            "proposes a withdrawal as a `DEC`, and a forecast"
                            + (" or what it waits for" if depends else "")
                            + " on a parking line")
        if additive and not on_join and rules_hold(project or {}, HOTFIX_SINCE):
            marked = a.meta.get("hotfix") is True
            if was and all(marked != (o is not None and o.meta.get("hotfix") is True)
                           for o in was):
                said.append(f"{'is marked' if marked else 'has'} `hotfix: true`"
                            f"{'' if marked else ' taken off'} on a branch that is not a join. "
                            "A hotfix is an act of `join`: "
                            "the field is written on the branch of a join -- the "
                            "lightning one, or the one that regularises an emergency merge --, "
                            "and a change written on a thread or a parking line is a draft a "
                            "join approves as a mandate. "
                            + ("Marked there, it would be no thread to take, with no brief and "
                               "no code under way, and would hold the mandates on its code "
                               "prefixes for code nobody writes" if marked else
                               "Taken off there, an approved hotfix, its brief written and its "
                               "code under way, would land as a mandate a thread may take"))
        if additive and on_join and newly_withdrawn and a.id:
            for thread, sha in sorted(joined.items()):
                # `<commit>:<path>` reads from the top of the repository, and the documentation
                # may be a folder of it.
                shown = _git(["show", f"{sha}:{_branches.prefix(root)}{rel}"], root)
                meta = (parse_front_matter(shown.stdout)[0] or {}) \
                    if shown is not None and shown.returncode == 0 else {}
                if meta.get("status") in ("implemented", "verified"):
                    said.append(f"is withdrawn on the join that merges {thread}, which carried it "
                                f"to `{meta.get('status')}`. Work a thread carried out lands as "
                                "the thread left it, and is `rolled-back` if it must go")
            held = _git(["for-each-ref", "--format=%(contents)",
                         f"{_branches.CLAIM_REF}{a.id}"], root)
            owner = _branches.message_fields(held.stdout if held is not None else "").get("branch")
            if owner and owner not in joined:        # branch names, as `JOINED` writes them
                said.append(f"is withdrawn while {owner}, a thread this join does not merge, "
                            "holds it. The thread first: released (`work.py release`, or "
                            "`release --theirs` by whoever holds `join`) or joined, then the "
                            "withdrawal")
        if newly_withdrawn and a.id:
            by = set(ids(a.meta.get("withdrawn_by")))
            waiting = sorted(c.id for c in changes if c is not a and c.id and c.id not in by
                             and c.meta.get("status") != "withdrawn"
                             and (a.id in ids(c.meta.get("derives_from"))
                                  or (depends and a.id in ids(c.meta.get("depends_on")))))
            if waiting:
                said.append(f"is withdrawn, and {', '.join(waiting)} derive"
                            f"{'s' if len(waiting) == 1 else ''} from it"
                            + (" or wait" + ("s" if len(waiting) == 1 else "") + " for it"
                               if depends else "")
                            + " without being what "
                            "withdrew it: they no longer wait for it. Look at whether one of "
                            "them needed its work, before it lands")
        for line in said:
            report.add("BR006", a.rel, f"{a.id or rel} {line}.")


def _own_text(a: Artifact) -> list[str]:
    """The body of a document as its writers wrote it, read as `attested_text` reads it for
    `LC006`: the content of a region the generator owns, in the file and the type where it
    writes it, is left out, since `sync` regenerates it on a branch; its markers stay, because
    removing them is an edit; any other region is text like the rest."""
    kind, owned = GENERATED_REGIONS.get(a.rel.replace("\\", "/"), (None, ()))
    owned = owned if a.type == kind else ()
    return REGION.sub(lambda m: m.group("open") + m.group("close") if m.group("name") in owned
                      else m.group(0), a.body).splitlines()


# The keys of a row of an open register a thread's branch may change, as a state is written there
# and not as an effect (`BR005`): `status` and `closed_by`; from `KI_TRIGGERS_SINCE` pinned on the
# branch, or no version that reads, also `checked_on` and `measured_at`, which a reading of the
# entry against what is true writes -- the honest write that takes a known issue off the to-do's
# list to reread. The owner's decision (4.22.0): every other key, and the body, stay effects.
ROW_STATE = ("status", "closed_by")
ROW_CHECKED = ("checked_on", "measured_at")


def _not_additive(old: Artifact, new: Artifact, free=ROW_STATE) -> list[str]:
    """What a branch did to a living document that is not an addition: empty when all it did
    was add lines to the body, outside the regions the generator owns, add entries to a register
    that is a map, move a key of an entry among `free` -- `status` or `closed_by`, and
    from `KI_TRIGGERS_SINCE` `checked_on` and `measured_at` (`ROW_CHECKED`) --, or attest a
    reading."""
    out = []
    for key in sorted(set(old.meta) | set(new.meta), key=str):
        if key in ATTESTATION_FIELDS or old.meta.get(key) == new.meta.get(key):
            continue
        if key == "entries" and new.type == "open-register":
            was, now = as_map(old.meta.get(key)), as_map(new.meta.get(key))
            for entry in sorted(was, key=str):
                a, b = was[entry], now.get(entry)
                if b is None:
                    out.append(f"entry {entry} removed")
                elif isinstance(a, dict) and isinstance(b, dict):
                    moved = sorted({str(f) for f in set(a) | set(b) if a.get(f) != b.get(f)}
                                   - set(free))
                    if moved:
                        out.append(f"entry {entry}: {', '.join(moved)}")
                elif a != b:
                    out.append(f"entry {entry}")
            continue
        out.append(f"`{key}`")
    was, now = _own_text(old), _own_text(new)
    # THE BODY ALONE, AND NOTHING TO COMPARE WHERE THE BRANCH'S LINES BEGIN WITH THE MAIN LINE'S
    # (4.22.1): the same lines, or lines added after the last, which is the addition this check
    # lets through. `SequenceMatcher`, with no junk and `autojunk=False`, finds the longest block
    # earliest in `was` and then in `now`, so on such a pair it finds the whole of `was` at the
    # start of `now` and says nothing but `equal` and `insert`: 2,130 comparisons on the join of
    # ten threads of `tests/timing/`, most of the time `check_additive` took. On the lists of
    # lines and not the text: a last line lengthened where the body ends without a newline, or a
    # generated region the branch closes at the end, begin the text and not the lines.
    if now[:len(was)] == was:
        return out
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(None, was, now, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            line = next((l.strip() for l in was[i1:i2] if l.strip()), "")
            out.append(f"body: {'rewrote' if tag == 'replace' else 'removed'} "
                       f"{'a line' if i2 - i1 == 1 else f'{i2 - i1} lines'} of the main line's "
                       f"text{f', from {line[:60]!r}' if line else ''}")
    return out


def check_additive(root: Path, bases: list[str], before: list["_branches.View"],
                   head: "_branches.View", branch: str, report: Report,
                   project: dict | None = None) -> None:
    """`BR005`: in the additive mode, a thread's branch changes a living document only by adding.

    Against every point where it left the main line, and said only where the change is not an
    addition against each of them: two clones that have both brought the main line in have two
    such points, and what one of them already held is not this branch's. A living document the
    branch deleted or moved is not an addition either. Not on the branch of a join, which is
    where living documents are rewritten. After a `sync` resolved by hand the point is the main
    line merged in, so a resolution that drops lines the main line brought is said too.

    From 4.16.0 pinned on the branch (`ROWS_SPLIT_SINCE`), a product's `COMMITMENTS.md` or
    `STACK.md` the branch created is not an addition either: its rows are effects, as the
    root's, on a file the main line holds -- the root's while the product has none --, and the
    file is created by a join or by `migrate.py --split --apply`. Below, as before.

    From `KI_TRIGGERS_SINCE` pinned on the branch, or no version that reads, a row of an open
    register may change its `checked_on` and `measured_at` too, beside its `status` and
    `closed_by` (`ROW_CHECKED`). Below, those two are changes as any other key.
    """
    try:
        works = [_branches.work_at(root, b) for b in bases]
    except _branches.BranchError as e:
        refuse(f"--base: {e}. Nothing was checked.")
        return
    if not any(w.get("mode") == "additive" for w in works):
        return
    prefix = str(next((w.get("branch_prefix") for w in works if w.get("branch_prefix")),
                      "work/"))
    name = branch[len(prefix):] if branch.startswith(prefix) else ""
    if name.startswith(_branches.JOIN):
        return
    # A parking branch -- what belongs to no thread: new information, a new entry, a line in
    # `LOG`, parking lines -- is checked as a thread's is.
    norm = lambda a: a.rel.replace("\\", "/")
    rows = rules_hold(project or {}, ROWS_SPLIT_SINCE)
    free = ROW_STATE + (ROW_CHECKED if rules_hold(project or {}, KI_TRIGGERS_SINCE) else ())
    found: dict[str, list[str]] = {}
    for n, view in enumerate(before):
        here = {}
        now = {norm(a): a for a in head.arts}
        was = {norm(a): a for a in view.arts}
        for old in view.arts:
            if old.meta.get("lifecycle") != "living":
                continue
            new = now.get(norm(old))
            if new is None:
                here[norm(old)] = ["deleted or moved: a living document leaves the main line at "
                                   "a join"]
            else:
                here[norm(old)] = _not_additive(old, new, free)
        for rel in now:
            parts = rel.split("/")
            if rows and rel not in was and len(parts) == 3 and parts[0] == "products" \
                    and parts[2] in ("COMMITMENTS.md", "STACK.md"):
                here[rel] = [f"created: from {ROWS_SPLIT_SINCE} pinned the rows of a "
                             f"product's {parts[2]} are written as the root's, as effects on "
                             "a file the main line holds -- the root's while the product has "
                             "none of its own --, and the file is created by a join or by "
                             "`migrate.py --split --apply`"]
        # Said only where every point the branch left from finds something.
        found = here if n == 0 else {rel: found[rel] for rel in found if here.get(rel)}
    for rel, reasons in sorted(found.items()):
        if not reasons:
            continue
        said = f"{'; '.join(reasons[:4])}{f' and {len(reasons) - 4} more' if len(reasons) > 4 else ''}"
        report.add("BR005", rel, (
            f"changed on this branch other than by adding, against where it left the main line: "
            f"{said}. In the additive mode a thread writes new files, new entries, parking lines "
            "and states -- not a mandate withdrawn, which is a join's --"
            + (", and the day an entry was checked, `checked_on` and `measured_at`"
               if ROW_CHECKED[0] in free else "")
            + "; what a living document "
            "should say becomes an effect in "
            f"`{_effects.THREADS}/<thread>/{_effects.EFFECTS}`, and the join rewrites the "
            "document."))


def check_effects(root: Path, arts: list[Artifact], registry: dict, report: Report,
                  project: dict | None = None) -> None:
    """`EFF001`: the pending effects of every thread, in the format the to-do and the join read.

    Each effect names a living document of this tree and, where it has an anchor, the key of
    an entry of a register that is a map, or a section marker that labels a heading
    (`_anchor_problem`). Where it comes from is said, and not checked against anything: the
    plan fixes the lines, not what a source may be.

    From `EFFECT_TEXT_SINCE` pinned, or no version that reads, the format with the text
    (`effects.read`, full): each line read, and an effect written held to where it is anchored
    (`effects.fit`) -- with no `Prima`, `aggiunge` alone on the whole document, `sostituisce`
    alone on an entry of a register, `Campi` on an entry alone, nothing on a row of a table; a
    passage, `Prima`, anywhere its lines are, which the join finds --; `EFF004` an effect
    described, but on `RSK` and `STACK`, whose rows whoever runs the join writes; and the effects
    a join left waiting, in `_in-attesa/<area>/effetti.md`, read alike, with `EFF005` on one whose
    condition can no longer hold -- a change withdrawn or rolled back, a decision or a
    classification superseded. Below, the three lines alone, as before.
    """
    full = rules_hold(project or {}, EFFECT_TEXT_SINCE)
    files = sorted((root / _effects.THREADS).glob(f"*/{_effects.EFFECTS}")) \
        if (root / _effects.THREADS).is_dir() else []
    pending = sorted((root / _effects.PENDING).rglob(_effects.EFFECTS)) \
        if full and (root / _effects.PENDING).is_dir() else []
    if not files and not pending:
        return
    living = {a.rel.replace("\\", "/"): a for a in arts if a.meta.get("lifecycle") == "living"}
    states = {str(a.id): str(a.meta.get("status")) for a in arts
              if a.type in _effects.ACT_TYPES and isinstance(a.id, str)}
    for path in [*files, *pending]:
        rel = path.relative_to(root).as_posix()
        try:
            effects, problems = _effects.read(path.read_text(encoding="utf-8"), full=full)
        except (OSError, UnicodeError) as e:
            report.add("EFF001", rel, f"cannot be read: {e}")
            continue
        for line, problem in problems:
            report.add("EFF001", rel, f"line {line}: {problem}")
        for eff in effects:
            problem = _anchor_problem(eff.path, eff.anchor, living, registry)
            if problem:
                report.add("EFF001", rel, f"line {eff.line}: {problem}" + (
                    " An effect is what a living document should say; a new file or an immutable "
                    "one is written directly." if eff.path not in living else ""))
                continue
            if not full:
                continue
            # The anchor is there (`_anchor_problem`): what it names, by the maps of its type.
            where = _effects.key_class(living[eff.path].type, living[eff.path].meta, eff.anchor) \
                or _effects.SECTION
            unfit = _effects.fit(eff, where) if not _effects._format_problems(eff) else None
            if unfit:
                report.add("EFF001", rel, f"line {eff.line}: {eff.target} {unfit}")
            if not eff.written and where != _effects.ROW \
                    and living[eff.path].type not in _effects.ROW_MAPS:
                report.add("EFF004", rel, (
                    f"line {eff.line}: {eff.target} is described (`Diventa vero`), with no text: "
                    f"from {EFFECT_TEXT_SINCE} pinned an effect carries what the document will say, "
                    "`Tipo` and `Testo` -- or the passage it changes, `Prima` --, which `join "
                    "--effects` writes byte for byte, and it stops on one described until its text "
                    "is written in its place, on the yes of whoever runs the join. Only on `RSK` "
                    "and `STACK` does an effect stay described, for whoever runs the join to "
                    "write."))
            cond = eff.condition
            if path in pending and cond is not None:
                ident = cond[1].rsplit("/", 1)[-1]
                state = states.get(ident)
                if _effects.standing(cond, state) == _effects.DEAD:
                    report.add("EFF005", rel, (
                        f"line {eff.line}: {eff.target} waits for `{eff.when}`, and {ident} is "
                        f"`{state}`: its condition can no longer hold, and no join will write it. "
                        "Take it off this file, or rewrite it -- its `Quando` or its text -- for "
                        "what holds now, on the branch of a join that holds its area, committed "
                        "by `join --corrections`."))


# Where the choices of form a thread took by default are read: from this version, the file is one
# the skills write and the join shows.
CHOICES_SINCE = "4.12.0"


def check_choices(root: Path, report: Report, project: dict | None = None) -> None:
    """`EFF002`: the choices of form each thread took by default, in the table the join shows.

    A row that does not read is a choice the join does not show, and whoever runs it confirms
    what they never saw. What a choice may be, and whether its default is the right one, is
    not checked: that is the join's to read.
    """
    folder = root / _effects.THREADS
    if not folder.is_dir() or not rules_hold(project or {}, CHOICES_SINCE):
        return
    for path in sorted(folder.glob(f"*/{_effects.CHOICES}")):
        rel = path.relative_to(root).as_posix()
        try:
            _, problems = _effects.read_choices(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as e:
            report.add("EFF002", rel, f"cannot be read: {e}")
            continue
        for line, problem in problems:
            report.add("EFF002", rel, f"line {line}: {problem}")


def check_decisions(root: Path, report: Report, project: dict | None = None) -> None:
    """`EFF003`: the decisions a mandate's thread says its code rests on, in the lines the to-do
    and the join read -- `_filoni/<slug>/decisioni.md`, from `DECISIONS_SINCE` pinned.

    A line that does not read is a decision the join does not see, and the code that rests on it
    would be merged without it: a join that left out the thread holding it, or kept its decision
    `proposed`, would not keep the mandate out. Whether the decision exists, and on which branch,
    is not checked here: it is on another thread's branch until a join brings it, and `join`
    asks that thread for it.
    """
    folder = root / _effects.THREADS
    if not folder.is_dir() or not rules_hold(project or {}, DECISIONS_SINCE):
        return
    for path in sorted(folder.glob(f"*/{_effects.DECISIONS}")):
        rel = path.relative_to(root).as_posix()
        try:
            found, problems = _effects.read_decisions(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as e:
            report.add("EFF003", rel, f"cannot be read: {e}")
            continue
        for line, problem in problems:
            report.add("EFF003", rel, f"line {line}: {problem}")
        for dec, thread in found:
            if thread == path.parent.name:
                report.add("EFF003", rel, f"{dec}: {thread} is this thread. The file names the "
                           "decisions another thread holds; one this thread takes is on its own "
                           "branch, and lands with it.")


def _anchor_problem(path: str, anchor: str | None, living: dict, registry: dict) -> str | None:
    """Why `<path>#<anchor>` names nothing an effect or a forecast can meet on, or None: the
    path of a living document, and the key of an entry of a register that is a map, or a
    section marker that labels a heading, or no anchor for the whole document.

    A MARKER ON ANY LIVING DOCUMENT, SINCE 4.10.0, AND ONLY ONE THAT LABELS A HEADING. Before,
    only the types that declare their sections had anchors below the whole document, so a long
    document without them, cited by many entries, held all of them in one thread. Read as
    `locate_sections` reads a section -- the marker above a heading, with only blank lines
    between, outside a fenced block -- so that what an anchor is valid for and how far it
    reaches come from one reading: a marker written inline, after its heading or above a line
    of text covers nothing, and is not an anchor. Which anchor is inside which the to-do reads
    from the names (`todo.meet`): `delta-inc-17` is inside `delta`. So the name and the headings
    are held to each other, both ways, where an anchor is in use: a section inside another
    marked one by its heading is valid only named after it, and one named after another is
    valid only inside it."""
    target = living.get(path)
    if target is None:
        return f"{path} is not a living document of this tree."
    if not anchor:
        return None
    maps = _effects.ANCHOR_MAPS.get(target.type or "", ())
    keys = {str(k) for m in maps for k in as_map(target.meta.get(m))}
    spans = locate_sections(target.body)
    if anchor in keys:
        return None
    own = next((s for s in spans if s.marker == anchor), None)
    if own is not None:
        inside = lambda s: (s.level < own.level and s.start_line <= own.start_line
                            and own.end_line <= s.end_line)
        parents = [s for s in spans if s.marker and s is not own and inside(s)]
        parent = max(parents, key=lambda s: s.level).marker if parents else None
        # The name and the headings say the same thing, both ways: inside by the heading is
        # named after it, and named after a section is inside it. Each way a disagreement
        # costs something: two threads on the same lines that do not meet, or an effect a
        # join takes as within a forecast it is not within.
        named = max((s for s in spans if s.marker and s is not own
                     and anchor.startswith(s.marker + "-")),
                    key=lambda s: len(s.marker), default=None)
        declared = set(registry["types"].get(target.type or "", {}).get("sections") or [])
        fix = (" A section its type declares is not renamed: the level of a heading is what "
               "to correct." if anchor in declared else "")
        if parent and not anchor.startswith(parent + "-"):
            return (f"`#{anchor}` sits inside `#{parent}` by its heading and is not named after "
                    f"it: call it `{parent}-...`. The to-do reads one section inside another by "
                    f"its name, so two threads on `#{parent}` and on `#{anchor}` would rewrite "
                    "the same lines without meeting." + fix)
        if named is not None and not inside(named):
            return (f"`#{anchor}` is named after `#{named.marker}` and is not inside it by its "
                    f"heading: rename it, or move it under `#{named.marker}`. The to-do reads "
                    f"one section inside another by its name, so a join would take an effect "
                    f"on `#{anchor}` as within a forecast on `#{named.marker}`." + fix)
        return None
    unfenced = "\n".join(line for line, fenced in _artifacts.fenced_lines(target.body)
                         if not fenced)
    loose = anchor in set(SECTION_MARK.findall(unfenced))
    fenced = not loose and anchor in set(SECTION_MARK.findall(target.body))
    return (f"`#{anchor}` is neither a key of {path}"
            f"{' (' + ', '.join(maps) + ')' if maps else ''} nor a section marker that labels a "
            "heading"
            + (" -- the marker is there, but not above a heading with only blank lines between, "
               "so it covers nothing --" if loose else "")
            + (" -- the marker is inside a fenced block, which is an example --" if fenced else "")
            + ", so nothing could tell which pieces of work meet on it. Without an anchor, it is "
            "the whole document.")


def check_affects(arts: list[Artifact], registry: dict, report: Report, *,
                  references: ReferenceIndex | None = None) -> None:
    """`AFF001`: every anchor an open entry or a change forecasts in `affects` exists.

    The one input of the computed threads a person writes -- from 4.11.0 pinned, but for an
    approved change, which the code prefixes of its block place and whose `affects` the join's
    forecast still reads: two pieces of work are in one
    thread when they forecast one anchor, or one inside the other, so an anchor that names nothing separates what
    meets, or joins what does not. Read only where it can still compute a thread -- an entry
    `open` or `parked`, a change `draft` or `approved` -- since a join that rewrites a section
    must not leave a warning on a closed entry or an immutable change nobody may touch again."""
    living = {a.rel.replace("\\", "/"): a for a in arts if a.meta.get("lifecycle") == "living"}
    # Closed as the to-do reads it: by its row, or by a decision accepted.
    view = _branches.View.of(arts, registry, references)
    for a in sorted(arts, key=lambda a: a.rel):
        if a.type == "open-register":
            owners = [(f"entry {k}", row.get("affects")) for k, row
                      in as_map(a.meta.get("entries")).items()
                      if isinstance(row, dict) and row.get("status") in ("open", "parked")
                      and not view.closed(str(k))]
        elif a.type == "change-contract" and a.meta.get("status") in ("draft", "approved"):
            owners = [(a.id or a.rel, a.meta.get("affects"))]
        else:
            continue
        for who, anchors in owners:
            for anchor in as_list(anchors):
                if not isinstance(anchor, str):
                    continue
                path, _, mark = anchor.partition("#")
                problem = _anchor_problem(path, mark or None, living, registry)
                if problem:
                    report.add("AFF001", a.rel, f"{who}, `affects: {anchor}`: {problem}")


# What a decision or an approval leaves in the front matter: a `DEC` accepted, a `CHG` approved
# or any state past the approval, which a branch can reach without stopping at `approved`.
DECIDED = {"decision-record": {"accepted"},
           "change-contract": {"approved", "implemented", "verified", "rolled-back",
                               "withdrawn"}}


def check_approvers(root: Path, bases: list[str], before: list["_branches.View"],
                    head: "_branches.View", report: Report) -> None:
    """`BR004`: in the additive mode, a decision or an approval this branch brings names in
    `approvers` somebody who may take it.

    Only the decisions the branch brings to `accepted` and the changes it brings to `approved`
    or past it, against every point where it left the main line: one already there is not read
    again. A decision wants `decide`, whatever it derives from -- an open decision, or a change,
    which it may withdraw: the withdrawal is written on the change, at a join, and whoever runs
    it sees the decision apart before the merge --; a change approved, or past it, wants `join`.
    The mode and the roles are those of `.framework/work.yaml` at those points, read with the
    version each pins (`roles_read`), and the delegations those this clone holds now, so that a
    join which changes the roles does not authorize itself. Without `roles`, `decide` and `join`
    are both the admins', the deputies' and the delegates', as before. Declared, not proven, like
    `--who`: a warning, which a person reads.

    From `PRODUCT_ROLES_SINCE` pinned at a base, by product too: the action held by a role by
    product on every area of the file, read at the head and at every base that holds it, and
    summed (`_branches.path_areas`) -- so that a decision moved from `[all]` to `[p]` wants the
    role on every product, as its base reads it. The areas are read only for a file whose
    `approvers` name nobody who holds the action for the repository.
    """
    try:
        pins = [_branches.project_at(root, b) for b in bases]
        read = [(_branches.work_at(root, b), roles_read(pin)) for b, pin in zip(bases, pins)]
        if not any(w.get("mode") == "additive" for w, _ in read):
            return
        # The folders of `products/` at each base, read only in the additive mode: a project
        # outside it pays no listing of `products/` per base.
        works = [(w, on, _branches.product_dirs(root, b) if product_roles_read(pin)
                  else frozenset()) for (w, on), b, pin in zip(read, bases, pins)]
        delegated = _branches.delegates(root)
    except _branches.BranchError as e:
        refuse(f"--base: {e}. Nothing was checked.")
        return
    allowed = {action: set().union(*(_branches.holders(w, delegated, action, on)
                                     for w, on, _ in works))
               for action in ("decide", "join")}
    said_by = next((w, on, by) for w, on, by in works if w.get("mode") == "additive")
    sides: dict[int, "_branches.Side"] = {}

    def side(i: int) -> "_branches.Side":
        # The tree of a base, read once and only where a file asks for its areas; the head's
        # is the disk's.
        if i not in sides:
            sides[i] = (_branches.disk_side(root, head.arts) if i < 0 else
                        _branches.side_at(root, bases[i], before[i].arts))
        return sides[i]

    def areas(rel: str) -> frozenset:
        found = set(_branches.path_areas(rel, side(-1)))
        for i, view in enumerate(before):
            if any(b.rel.replace("\\", "/") == rel for b in view.arts):
                found |= _branches.path_areas(rel, side(i))
        return frozenset(found)

    for a in sorted(head.arts, key=lambda a: a.rel):
        decided = DECIDED.get(a.type, set())
        status = a.meta.get("status")
        if status not in decided:
            continue
        rel = a.rel.replace("\\", "/")
        if any(any(b.rel.replace("\\", "/") == rel and b.meta.get("status") in decided
                   for b in view.arts) for view in before):
            continue
        named = {str(n) for n in as_list(a.meta.get("approvers"))}
        action = "decide" if a.type == "decision-record" else "join"
        if named & allowed[action]:
            continue
        on = areas(rel) if any(by for _, _, by in works) else None
        if on is not None and named & set().union(*(
                _branches.holders(w, delegated, action, r, on, by) for w, r, by in works if by)):
            continue
        report.add("BR004", a.rel,
                   f"{a.id or a.rel} is `{status}` on this branch, and its `approvers` "
                   f"({', '.join(sorted(named)) or 'nobody'}) names nobody who may "
                   + ("accept a decision" if action == "decide" else "approve a change")
                   + (f" on {', '.join(f'`{x}`' for x in sorted(on)) or f'`{_branches.AREA_ALL}`'}"
                      if on is not None else "")
                   + f" where it left the main line: "
                   f"{_branches.holding(said_by[0], delegated, action, said_by[1], on, said_by[2])}"
                   f". Whoever does not hold `{action}` leaves "
                   + ("the decision `proposed`" if action == "decide" else "the change `draft`")
                   + ", for the join.")


def projects_folder(root: Path) -> Path:
    """The folder holding the documentation repository and its neighbours: the parent of the
    repository's top, which is the parent of `root` unless the documentation is a subfolder."""
    top = _git(["rev-parse", "--show-toplevel"], root)
    base = Path(top.stdout.strip()) if top is not None and top.returncode == 0 else root
    return base.resolve().parent


# ─────────────────────────────────────────────────────────────────────────────
# Generated indices

# The line that says a file at one of these paths was produced here. It is also the
# permission to overwrite it, which is why it has one definition and not three: a marker
# that drifts from the text it is matched against protects nothing. See the refusal in
# main().
GENERATED_MARK = "Generated by `validate.py --emit-index`"

# A region inside a document somebody else writes, rather than a file of its own. The
# markers are the boundary and they are also the permission: outside them the prose is
# untouched, and a file without them is not written to at all. `schemas/generate.py` reads
# the same shape for the catalog tables in `FRAMEWORK.md`, and the two forms agree on purpose
# -- a second marker convention is a second thing to learn before you can trust either. One
# definition between this and `branches.py`, which reads the root's `OPEN.md` without its
# region (4.16.0): there.
REGION = _branches.REGION

# The regions `build_regions` writes, by the file it writes them into, relative to the root,
# with the type that file has to declare for the generator to write there. `attested_text`
# leaves exactly these out of what a reading vouches for, `GEN001` compares them on every run,
# and the selfcheck holds this list and the generator to each other in both directions: a
# region the generator starts writing somewhere else is attested text until it is named here,
# and a name left here after the generator stops writing it is a failure, not a hole.
GENERATED_REGIONS = {"OPEN.md": ("open-register", ("open-union",))}

# `§1` is grouped by this and by nothing else, because it is the cost that says which entry
# to look at first. A view that reordered them would be a different file with the same
# content, and the ordering is the content.
COST_ORDER = {"high": 0, "medium": 1, "low": 2}


def binds(prod: str, row: dict, scope: str | None) -> bool:
    """Whether an open entry is one `prod` has to care about."""
    if scope is not None:
        return scope == prod
    named = as_list(row.get("products"))
    # Before every other test, because it is the one answer that is not about which products:
    # it says there are none. Read through the tests below it would fall to `prod in named`,
    # be false for every product, and reach the same verdict by accident -- until somebody
    # named a product `none`, at which point the accident would start binding it.
    if NO_PRODUCTS in named:
        return False
    # Silence still binds every product, and `REG011` reports it rather than this changing
    # its meaning: a repository written before the reserved word means what it meant, and a
    # composition rule that changes under a document nobody edited is the one kind of
    # migration that cannot be reviewed.
    return ALL_PRODUCTS in named or prod in named or not named


def carried_increments(changes: dict[str, dict]) -> dict[str, set[str]]:
    """The increments each change carries: `CHG` -> the `INC-NNN` whose work it takes.

    `changes` maps each `CHG` to its `status`, `derives_from`, `withdrawn_by` and `product`.
    A change carries the increments it derives from. A `withdrawn` one carries none: it hands
    them on along `withdrawn_by` -- through a change withdrawn after it, too -- to every change
    it reaches that is not withdrawn and is of its own product. A decision, a cycle or a
    change of another product receives nothing, and an increment nobody receives is carried
    by nobody: it is work again, for the to-do and for the digest alike, which is why this is
    one function they both call and not two readings of `derives_from`.
    """
    def ids(value) -> list[str]:
        return [str(x).split(":", 1)[-1].strip() for x in as_list(value)]

    own = {c: {x for x in ids(d.get("derives_from")) if x.startswith("INC-")}
           for c, d in changes.items()}
    out = {c: set() if d.get("status") == "withdrawn" else set(own[c])
           for c, d in changes.items()}
    for c, d in changes.items():
        if d.get("status") != "withdrawn" or not own[c]:
            continue
        seen, stack = {c}, [c]
        while stack:
            for nxt in ids(changes[stack.pop()].get("withdrawn_by")):
                if nxt in seen or nxt not in changes:
                    continue
                seen.add(nxt)
                if changes[nxt].get("product") != d.get("product"):
                    continue
                if changes[nxt].get("status") == "withdrawn":
                    stack.append(nxt)
                else:
                    out[nxt] |= own[c]
    return out


def build_regions(root: Path, arts: list[Artifact]) -> dict[Path, dict[str, str]]:
    """The generated regions, by the file that holds them and the name of the region.

    One region so far. The register at the root gathers every other one under a heading per
    product, because three registers ordered by cost to reverse do not compose into one
    ordered list and nothing else composes them: without this view there is no such thing
    as "the most expensive decision still open", there are three of them and nothing says
    which comes first. It is a view and not a register -- no `entries:`, no second copy of
    a row for a check to report twice -- and every line names the file that owns it.
    """
    opens = [a for a in arts if a.type == "open-register"]
    target = root / "OPEN.md"
    if not any(a.path == target for a in opens):
        return {}

    dirs = product_dirs(arts)
    rows = [(od, row, dirs.get(a.path.parent, (None, None))[0], a.rel)
            for a in opens
            for od, row in as_map(a.meta.get("entries")).items()
            if isinstance(row, dict) and row.get("status") == "open"]

    def cell(v) -> str:
        # An absent field reads as an em dash and never as `None`. A table saying a
        # trigger is `None` is a table nobody trusts the rest of.
        v = " ".join(str(v).split()).replace("|", "\\|") if v is not None else ""
        return (v[:57] + "...") if len(v) > 60 else (v or "—")

    def table(sel) -> list[str]:
        chosen = sorted((r for r in rows if sel(r)),
                        key=lambda r: (COST_ORDER.get(r[1].get("cost_to_reverse"), 3), r[0]))
        if not chosen:
            return ["Nothing open.", ""]
        out = ["| Entry | Cost to reverse | Default in force | Trigger | Register |",
               "|---|---|---|---|---|"]
        out += [f"| `{od}` | {cell(row.get('cost_to_reverse'))} "
                f"| {cell(row.get('default_in_force'))} | {cell(row.get('trigger'))} "
                f"| [`{rel}`]({rel}) |" for od, row, _, rel in chosen]
        return out + [""]

    # `all` is a word, not a product. It was reaching this set through the entries that
    # name it, and the generator emitted `## all` -- a heading for a product no repository
    # has. `binds` knew better and this did not, which is what happens when one rule is
    # written in two places.
    products = sorted(({scope for _, _, scope, _ in rows if scope} |
                       {p for _, row, scope, _ in rows if not scope
                        for p in as_list(row.get("products"))} |
                       {p for p, _ in dirs.values()}) - {ALL_PRODUCTS, NO_PRODUCTS})

    lines = [f"*{GENERATED_MARK}. Edit the register named in the last column, never this "
             "table: the next run overwrites whatever is between the markers.*", "",
             "One heading per product, holding **everything that binds it** wherever it is "
             "filed — its own register, the substrate's, and the entries below that name "
             "no product in particular. A shared entry appears under every product it "
             "binds, once per product, and the last column says which single file owns it. "
             "Ordered by cost to reverse, which is the order they have to be decided in.",
             ""]
    for p in products:
        lines += [f"## {p}", ""] + table(lambda r, p=p: binds(p, r[1], r[2]))
    lines += ["## Bound to no single product", "",
              "The substrate, and everything above the products: they appear under every "
              "heading above as well, and this is where they are counted once.", ""]
    # WHAT THIS SECTION IS FOR, AND THE STATE IT USED TO READ. It held the entries that
    # named no product, and `REG011` exists to get rid of exactly that silence: the more a
    # repository answers the new check, the emptier this got, until the section that holds
    # what binds everything said "Nothing open" in a repository where twenty entries bind
    # everything. `[all]` is the answer those entries now give, and it belongs here -- which
    # is what the sentence above it has always described.
    lines += table(lambda r: r[2] is None
                   and (not as_list(r[1].get("products"))
                        or ALL_PRODUCTS in as_list(r[1].get("products"))))
    # AND THE ENTRIES THAT BIND NOTHING, WHICH WOULD OTHERWISE APPEAR NOWHERE AT ALL. The
    # section above holds what binds every product and counts it once; `[none]` is the
    # opposite claim and belongs in neither that section nor a product heading. Without a
    # place of its own an entry saying "this is about the tooling" would validate, satisfy
    # every check, and be missing from the only composed view of what is open -- which is
    # the same disappearance `REG011` was added to stop, arrived from the other side.
    lines += ["## Bound to no product at all", "",
              "Open entries whose subject is not a product and will not become one: the "
              "repository itself, or the tooling it is checked with. They appear under no "
              "heading above, which is what `products: [none]` says and why it is not the "
              "same answer as the section before this one.", ""]
    lines += table(lambda r: r[2] is None
                   and NO_PRODUCTS in as_list(r[1].get("products")))
    return {target: {"open-union": "\n".join(lines).rstrip()}}


def check_generated_regions(root: Path, arts: list[Artifact], report: Report) -> None:
    """A region the generator owns whose body is not what the registers derive to: `GEN001`.

    ON EVERY RUN, BECAUSE THE READING NO LONGER COVERS IT. Since 4.8.0 the body of the union at
    the root is left out of the text an attestation vouches for, so that a branch adding an
    entry does not make every other branch reread the largest document in the repository.
    What stands in for the reading is this comparison. `--emit-index --check` makes the same
    one, and it runs only where somebody passes it; without this, a union edited by hand, or
    one left behind by a register that moved, would be checked by nothing on the ordinary path
    -- and the union is the list an agent is sent to first.
    """
    for path, regions in build_regions(root, arts).items():
        if not path.exists():
            continue
        current = path.read_text(encoding="utf-8")
        rel = str(path.relative_to(root)).replace("\\", "/")
        for m in REGION.finditer(current):
            name = m.group("name")
            if name in regions and current[m.end("open"):m.start("close")] != regions[name]:
                report.add("GEN001", rel,
                           f"the generated region `{name}` is not what the registers derive to "
                           "now. It is left out of what an attestation of this file vouches "
                           "for, because it is derived; this is the check that stands in for "
                           "the reading. Regenerate it with `validate.py --emit-index`, and if "
                           "somebody wrote in it by hand, that text belongs outside the markers.")


def build_indices(root: Path, arts: list[Artifact]) -> dict[Path, str]:
    out: dict[Path, str] = {}

    decs = sorted((a for a in arts if a.type == "decision-record"), key=lambda a: a.id or "")
    if decs:
        target = root / "decisions" / "INDEX.md"
        rows = ["# Decision index", "",
                f"{GENERATED_MARK}. Do not edit by hand.", "",
                "| ID | Scope | Status | Products | Title | Supersedes |",
                "|---|---|---|---|---|---|"]
        for d in decs:
            title = next((l.lstrip("# ").strip()
                          for l in d.body.splitlines() if l.startswith("# ")), "")
            try:
                href = str(d.path.relative_to(target.parent))
            except ValueError:
                href = "../" + d.rel
            rows.append(
                f"| [{d.id}]({href}) | {d.meta.get('scope', '')} | "
                f"{d.meta.get('status', '')} | "
                f"{', '.join(as_list(d.meta.get('products')))} | {title} | "
                f"{d.meta.get('supersedes') or ''} |")
        out[target] = "\n".join(rows) + "\n"

    # The derived half of `product.yaml`, in a file of its own rather than as sections
    # rewritten inside it. `product.yaml` is authoritative and full of comments carrying the
    # reasoning behind each field; rewriting parts of it while preserving those is a swamp,
    # and the sections marked GENERATED there were being kept by hand and going stale. A
    # separate file is the same answer the decision index already uses.
    #
    # Only what is derivable without judgement. `open_decisions` comes from the register's
    # own `entries:`, not from a list somebody maintains beside it, which is the duplication
    # this removes: two answers to "what is still open", and the stale one is the one an
    # agent reads first because `AGENTS.md` sends it to the manifest.
    # Scoped per product, and the scope comes from two places because the registers do.
    # An entry in `products/<p>/OPEN.md` is about `p` by virtue of sitting there, and the
    # `products:` field is left off: reading only the field put every entry of every
    # product's register into every product's view. Elsewhere -- the root, the substrate --
    # the field is what says who is bound, and naming nobody means all of them, which is
    # the common case: "do these products share a substrate" belongs to every one of them.
    dirs = product_dirs(arts)
    open_entries = [(od, row, dirs.get(a.path.parent, (None, None))[0])
                    for a in arts if a.type == "open-register"
                    for od, row in as_map(a.meta.get("entries")).items()
                    if isinstance(row, dict) and row.get("status") == "open"]

    for man in (a for a in arts if a.type == "product-manifest"):
        prod = next(iter(as_list(man.meta.get("products"))), None)
        if not prod:
            continue
        open_now = sorted(od for od, row, scope in open_entries
                          if binds(prod, row, scope))
        mine = [a for a in arts if prod in as_list(a.meta.get("products"))]
        unregistered = sorted(a.id for a in mine if a.type == "decision-record" and a.id
                              and a.meta.get("status") != "superseded"
                              and UNREGISTERED in as_list(a.meta.get("leaves_open")))
        changes = sorted(a.id for a in mine if a.type == "change-contract"
                         and a.meta.get("status") in ("approved", "implemented") and a.id)
        releases = sorted(a.id for a in mine if a.type == "release-note" and a.id)
        # THE PATHS, WITHOUT THE INSTANT OF THEIR LAST READING. The view used to carry it,
        # which made every attestation two commits: the reading, and the regeneration of a
        # view that only copied the reading's instant -- a quarter of a project's history in
        # the case that measured it. The instant has one home, the document's own front
        # matter, and what the copy was for is said there by `LC001` (never read), `LC002`
        # (read too long ago) and `LC004` (not an instant). Regenerating inside `attest.py`
        # instead would have put into the commit of a reading whatever else the working tree
        # held, including registers other sessions had edited and not committed.
        living = sorted(a.rel for a in mine if a.meta.get("lifecycle") == "living")
        lines = [f"# {GENERATED_MARK}. Do not edit by hand.",
                 "#",
                 "# The derived view of this product. `product.yaml` beside it is authoritative",
                 "# and hand written; everything here is recomputed from the artifacts, so a",
                 "# disagreement between the two is this file being out of date and never the",
                 "# other way round.",
                 "generated_by: validate.py --emit-index",
                 f"product: {prod}",
                 f"current_release: {releases[-1] if releases else 'null'}",
                 "open_decisions: [" + ", ".join(open_now) + "]",
                 # WHO ELSE READS THIS STATE. `leaves_open: [unregistered]` says a decision
                 # left something open that has no entry, and an open question with no entry
                 # cannot appear in a view built from registers -- which is precisely the
                 # complaint that produced the state: a question nobody counts. So the
                 # derived view carries the decisions that declare one, and "what is open
                 # for this product" stops meaning "what is open and already written down".
                 "open_unregistered: [" + ", ".join(unregistered) + "]",
                 "active_changes: [" + ", ".join(changes) + "]",
                 "living_artifacts:"]
        lines += [f"  - {x}" for x in living] or ["  []"]
        out[man.path.parent / "product.index.yaml"] = "\n".join(lines) + "\n"

    edges = sorted({(ref, a.id or a.rel)
                    for a in arts
                    for ref in as_list(a.meta.get("derives_from"))
                    if isinstance(ref, str)})
    if edges:
        rows = ["# Traceability index", "",
                f"{GENERATED_MARK}. Chain: PRB -> HYP -> EVD -> "
                "DEC -> SD -> CHG -> EVR -> RLM -> SIG -> DEC.", "",
                "| From | To |", "|---|---|"]
        rows += [f"| {s} | {t} |" for s, t in edges]
        out[root / "TRACEABILITY.md"] = "\n".join(rows) + "\n"

    return out


# The report as text groups the warnings of one code past this many (4.20.0): a person reads the
# first few and the count, and `--all` gives every line. `--json` and the exit code never change.
GROUPED_PAST = 3


def report_lines(findings: list, whole: bool) -> list[str]:
    """The lines of one part of the report as text. `whole`, every finding as it is (`--all`,
    the errors, the notes); otherwise a warning whose code has more than `GROUPED_PAST` findings
    in the part is said once, where the first of them stands: the code, how many, and the first
    `GROUPED_PAST` in full -- the rest are left to `--all`, which the line names."""
    if whole:
        return [f.line() for f in findings]
    counts = Counter(f.code for f in findings)
    out: list[str] = []
    said: set[str] = set()
    for f in findings:
        if counts[f.code] <= GROUPED_PAST:
            out.append(f.line())
        elif f.code not in said:
            said.add(f.code)
            out.append(f"! [{f.code}] {counts[f.code]} warnings of this code: the first "
                       f"{GROUPED_PAST} below, and `--all` prints them all")
            out += [g.line() for g in findings if g.code == f.code][:GROUPED_PAST]
    return out


# ─────────────────────────────────────────────────────────────────────────────

def run(argv: list[str], *, env: dict[str, str | None] | None = None,
        stderr: io.TextIOBase | None = None) -> tuple[int, str]:
    """The validator on `argv`, as `validate.py <argv>` in a process of its own, in this one
    (4.22.0): its exit code and what it printed. `env` the variables set for the run -- None
    takes one off --, as a caller passed them to the process; what it says on stderr goes to
    `stderr`, and nowhere without one, as it went to a pipe nobody read.

    WHY, AND WHAT KEEPS IT THE SAME RUN. `work.py` ran the validator eight times as a process,
    twice for each thread a join merges: a Python started, its modules imported and every
    document parsed again, each time, on a project of 2,000 documents. In this process the
    front matter already parsed is parsed once (`artifacts._PARSED`, keyed by the text, which
    no checkout can make stale), and nothing starts. What a run used to be given fresh it is
    given again at every call: `RULES_VERSION`, the one state of this module `main` sets, put
    back as it was; the variables of `env` set and put back, which the validator and the git it
    runs read when they are asked (`GITHUB_HEAD_REF`, read where HEAD is detached); the exit of
    `sys.exit` and of `refuse` read as the process's code -- a message, printed, and 1, as
    Python's --, and a run that breaks said on `stderr` with its traceback and 1, never in the
    caller's face. Output and code the same, byte for byte, as the process's."""
    global RULES_VERSION
    out, err = io.StringIO(), stderr if stderr is not None else io.StringIO()
    rules, saved = RULES_VERSION, {k: os.environ.get(k) for k in (env or {})}
    RULES_VERSION = None
    try:
        for k, x in (env or {}).items():
            if x is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = x
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = main(list(argv), prog=Path(__file__).name)
            except SystemExit as e:
                code = e.code
                if code is None:
                    code = 0
                elif not isinstance(code, int):
                    print(code, file=err)
                    code = 1
            except Exception:           # noqa: BLE001  (a run that breaks, as a process says it)
                import traceback
                traceback.print_exc(file=err)
                code = 1
    finally:
        RULES_VERSION = rules
        for k, x in saved.items():
            if x is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = x
    return code, out.getvalue()


def main(argv: list[str] | None = None, prog: str | None = None) -> int:
    # The Windows console is not UTF-8, and without this a character outside the codepage
    # ends the validator with a UnicodeEncodeError instead of with its verdict. A tool
    # that crashes when it has something to say is worse than an absent one. Run from the
    # command line only: in another's process (`run`) the streams are that process's.
    if argv is None:
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(errors="replace")

    ap = argparse.ArgumentParser(prog=prog, description="Validate a Data & AI framework repository")
    ap.add_argument("--root", default=".", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--all", action="store_true",
                    help="as text, every warning on its line: without it, the warnings of one "
                         "code past three are said as a group, the first three in full")
    ap.add_argument("--emit-index", action="store_true",
                    help="regenerate decisions/INDEX.md, TRACEABILITY.md, the "
                         "product.index.yaml beside each product's manifest, and the region "
                         "the root OPEN.md marks as generated")
    ap.add_argument("--check", action="store_true",
                    help="with --emit-index: do not write, exit 1 if they are out of date")
    ap.add_argument("--stale-days", type=int, default=None,
                    help="override the staleness threshold from checks.yaml")
    ap.add_argument("--list-checks", action="store_true",
                    help="print every check and the severity in force, then exit")
    # The pull request context. Supplied by CI, absent everywhere else, and the `PR*`
    # checks stay quiet without it: see check_pull_request.
    ap.add_argument("--pr-text",
                    help="the pull request's title and body, for the CHG it cites")
    ap.add_argument("--pr-text-file", type=Path,
                    help="the same, read from a file. `-` reads standard input")
    ap.add_argument("--changed-files", type=Path,
                    help="a file of paths the change set touches, one per line, relative "
                         "to --root. `-` reads standard input")
    # The main line a branch will land on. With it, `BR001`-`BR006` compare what this
    # branch adds; without it they do not run. See check_branch.
    ap.add_argument("--base",
                    help="the ref this branch will land on, e.g. origin/main")
    ap.add_argument("--profile", choices=("legacy", "strict-contribution", "strict-release"), default="legacy",
                    help="explicit opt-in; strict reads caller-trusted Git objects, not project worktrees")
    ap.add_argument("--trust-input", type=Path,
                    help="CI-authenticated contribution input, never a PR-supplied approval")
    # The main-line job of `ci/branches.yml` asks it of each merge a push brings: what it lands,
    # and who holds `join` there by product. See landing_report.
    ap.add_argument("--landing", metavar="COMMIT",
                    help="from 4.16.0 pinned at its first parent: print as JSON the areas the "
                         "merge COMMIT lands and who holds `join` on them by product -- `{}` "
                         "where the main-line job reads nothing more -- and exit")
    # The code session's look at what it delivers (4.17.0): the findings on its folder alone.
    ap.add_argument("--delivery", metavar="FOLDER", type=Path,
                    help="print only the findings on this delivery folder, in-arrivo/<ID>/ of "
                         "the exchange --root declares: what a code session checks before it "
                         "delivers")
    ap.add_argument("--rules-version", metavar="X.Y.Z",
                    help="read the project by the rules of this version, as if it declared it: "
                         "what `migrate.py` passes, with the version of arrival, so that what "
                         "the project will be told once it adopts is seen before; `FW001` still "
                         "compares the version declared")
    args = ap.parse_args(argv)
    # In Codex, the views written want the guard's mark of the session (the plugin's 4.23.0):
    # `--emit-index` but with `--check`, which writes nothing. Only the command the session runs
    # -- `argv` not given --, never the runs `work.py` makes in its own process (`run`), which
    # its own command was held to at its start.
    if argv is None and args.emit_index and not args.check:
        refuse_without_guard_mark("`validate.py --emit-index`")
    if args.rules_version is not None:
        if semver(args.rules_version) is None:
            ap.error(f"--rules-version {args.rules_version!r}: not three numbers")
        global RULES_VERSION
        RULES_VERSION = args.rules_version

    # Before the strict profiles, which would pass over it in silence.
    if args.delivery is not None and (args.emit_index or args.landing is not None
                                      or args.profile != "legacy"):
        ap.error("--delivery reads: it goes with neither --emit-index, --landing nor a strict "
                 "--profile")
    if args.profile == "strict-contribution":
        authority = importlib.import_module(f"{_CORE_NAME}.authority")
        return authority.main(args, sys.modules[__name__])
    if args.profile == "strict-release":
        release = importlib.import_module(f"{_CORE_NAME}.release_evidence")
        return release.main(args, sys.modules[__name__])
    if args.trust_input:
        ap.error("--trust-input requires --profile strict-contribution or strict-release")

    root = args.root.resolve()
    # The skill has said for as long as it has existed that "running it against the wrong
    # directory produces a clean report, and a clean report on the wrong repository is worse
    # than an error". Nothing enforced it: pointed at a path that is not there, the
    # validator scanned nothing, reported that the repository does not declare a framework
    # version, and exited 0. Every one of those sentences was true and the conclusion a
    # reader draws from them -- this repository is fine -- was not.
    if not root.is_dir():
        sys.exit(f"{root}: no such directory. `--root` is the project being checked, not "
                 "the framework and not a file.")
    registry = read_yaml_file(REGISTRY)
    project = load_project(root)
    # Before the warning on the checkout, which goes to stderr and changes nothing printed here:
    # the job reads stdout, and only this.
    if args.landing is not None:
        try:
            print(json.dumps(landing_report(root, args.landing, registry,
                                            load_scan(registry, project)), sort_keys=True))
        except _branches.BranchError as e:
            refuse(f"the areas of {args.landing} could not be read: {e}. Nothing was printed.")
        return 0
    # Before anything is read, and before any check decides whether it runs: see the
    # function for why the ordering is the whole point.
    say_if_the_checkout_moved(root, project)
    config, stale_days = load_config(project)
    scan = load_scan(registry, project)
    annotations, require_all, annotations_rel = load_annotations(
        root, split=rules_hold(project, ANNOTATIONS_SPLIT_SINCE))
    exchange_declared = load_exchange(root)
    if args.stale_days is not None:
        stale_days = args.stale_days

    def read(arg: Path | None) -> str | None:
        if arg is None:
            return None
        return sys.stdin.read() if str(arg) == "-" else arg.read_text(encoding="utf-8")

    pr_text = args.pr_text if args.pr_text is not None else read(args.pr_text_file)
    if pr_text is not None:
        print("PR profile: legacy; authority not verified against a trusted base.", file=sys.stderr)
    # Relative to `--root`, and normalised the two ways a diff writes them: `./` from find,
    # backslashes from a Windows checkout. A path that does not match an artifact is code,
    # and code is not what this reads. From `PLAIN_NAMES_SINCE` the list is decoded as git's
    # names are (`plain_git`), a name that is not of that encoding kept as escapes, it is split
    # at line breaks only, and a line is read as git writes it then (`as_listed`); below, as
    # it always was.
    plain = rules_hold(project, PLAIN_NAMES_SINCE)
    if args.changed_files is None:
        lines = None
    elif plain:
        data = (sys.stdin.buffer.read() if str(args.changed_files) == "-"
                else args.changed_files.read_bytes())
        lines = data.decode(sys.getfilesystemencoding(), "surrogateescape")
    else:
        lines = read(args.changed_files)
    changed_files = None if lines is None else {
        as_listed(l.strip(), plain).replace("\\", "/").removeprefix("./")
        for l in (lines.split("\n") if plain else lines.splitlines()) if l.strip()}

    if args.list_checks:
        for code in sorted(config):
            spec = config[code]
            print(f"{spec.get('level', 'warn'):<8} {code}  {spec.get('title', '')}")
        return 0

    report = Report(config)
    now = datetime.now()
    # Before anything is scanned: a history that cannot be read is a run that must not
    # report, and `Repository.open` says so with exit 2 rather than with a clean report.
    repo = Repository.open(root, plain=rules_hold(project, PLAIN_NAMES_SINCE),
                           endings=rules_hold(project, LINE_ENDINGS_SINCE))
    # Closed however the run ends -- a check that raises, a refusal --: the git it keeps open
    # for the run (`_batch`, `_check`) died with the process, and in another's (`run`, 4.22.0)
    # it would outlive the run.
    try:
        # Where a join waits for no reading: what the joins brought, read once.
        quiet = quiet_joins(root, repo, project, args.base)
        # A thread's or a parking branch, whose warnings the join counts (`WARNINGS_AT_THE_JOIN_SINCE`).
        at_the_join = rules_hold(project, WARNINGS_AT_THE_JOIN_SINCE)
        on_branch = mode_branch(root, read_work_quietly(root)) == "branch"

        def by_join(rel: str) -> bool:
            """On a branch of the mode read as one (`Quiet.branch`), or born in a join and last
            changed by one -- on a join's branch read with `--base`, by this join too --: owes no
            stamp. One that lacked it before a join changed it, or whose last change came outside a
            join, still does."""
            if quiet.branch:
                return True
            born, last = repo.commits_of(rel), last_text_change(repo, rel)
            return bool(born) and born[-1][0] in quiet.joins and last is not None \
                and last[0] in quiet.joins

        arts = discover(root, scan, registry, report)

        shapes_on = rules_hold(project, ID_SHAPE_SINCE)

        def run_checks(take_out: bool) -> tuple:
            """Every check on the documents, in their order. `take_out`: each list or mapping where
            one identifier goes is taken out of what the checks read, after the schema has seen it
            (`neutralise_ids`), and said -- an `FM007` from `ID_SHAPE_SINCE` pinned, an `FM002`
            below."""
            for a in arts:
                check_front_matter(a, registry, report)
                check_placeholders(a, registry, report)
                check_sections(a, registry, report)
                check_lifecycle(a, stale_days, now, report, by_join if quiet else None)
            for rel, where, what in neutralise_ids(arts) if take_out else ():
                said = (f"`{where}` holds {what}, where one identifier goes. It is not read: "
                        "nothing resolves it, and what it was written to bind or to wait for is "
                        "bound to nothing. Write the identifier alone, and the note in the body.")
                if shapes_on:
                    report.add("FM007", rel, said)
                else:
                    report.add("FM002", rel, said + " Until the plugin of 4.20.0 the validator "
                               "stopped on this value with a Python error and reported nothing.")
            references = ReferenceIndex(arts, registry)
            check_references(arts, registry, report, references=references,
                             depends=rules_hold(project, CHANGE_DEPENDS_SINCE))
            check_release(arts, report)
            importlib.import_module(f"{_CORE_NAME}.release_sets").check(arts, registry, report,
                                                                        references)
            check_change_contracts(arts, report, references=references)
            check_policy(root, report, project)
            check_withdrawals(arts, report, references=references)
            check_hotfixes(arts, report, project, references=references)
            check_pull_request(arts, pr_text, changed_files, report, references=references)
            check_framework_version(root, project, registry, report)
            check_framework_pin(project, report)
            check_agents_cap(root, report, project)
            check_agents_pointers(root, report, project, registry, exchange_declared[1])
            check_claude_import(root, report, project)
            check_harness_overrides(root, report, project, load_scan(registry, project))
            check_open_register(arts, report, project)
            check_short_registers(arts, repo, report, project, datetime.now().astimezone(),
                                  on_branch)
            check_known_issues(arts, registry, report, project, on_branch=on_branch)
            check_table_cells(arts, report, project)
            check_circles(arts, registry, report, project, references=references)
            check_manifest_derived_fields(arts, report)
            unanswerable = check_unanswerable(arts, registry, report, project)
            unenforced = check_placement(arts, registry, report, project)
            check_product_of_the_directory(arts, registry, report, project)
            attestations = read_attestations(arts, repo)
            uncommitted, gaps = check_review_gap(attestations, repo, report, changed_files, quiet)
            check_pr_review(gaps, changed_files, report)
            check_review_not_ahead(attestations, datetime.now().astimezone(), report)
            check_unread_joins(arts, attestations, repo, quiet, datetime.now().astimezone(), report)
            check_register_halves(arts, registry, report)
            check_body_repeats_a_field(arts, registry, report, project)
            check_key_typos(arts, registry, report)
            check_review_scope(attestations, repo, report)
            check_glossary_terms(arts, report)
            check_decisions_leave_open(arts, report, project)
            check_commitments_and_risks(arts, report, project)
            check_triage(arts, report, references=references)
            check_stack(arts, report, project)
            check_cross_product(arts, report, project)
            check_roadmap(arts, report, project)
            work = load_work(root, report, project)
            exchange = check_exchange(root, *exchange_declared, arts, references, repo, work, report,
                                      project)
            if not (args.emit_index and not args.check):
                check_generated_regions(root, arts, report)  # a run that rewrites them has the answer
            check_effects(root, arts, registry, report, project)
            check_choices(root, report, project)
            check_decisions(root, report, project)
            check_affects(arts, registry, report, references=references)
            if args.base is not None:
                check_branch(root, args.base, arts, registry, scan, repo, work, report, project,
                             references=references)
            return unanswerable, unenforced, uncommitted, exchange

        # BELOW `ID_SHAPE_SINCE` NOTHING IS TAKEN OUT UNLESS THE RUN WOULD HAVE DIED. A value of the
        # wrong shape in a field of identifiers did not stop every run: where no check put it in a
        # set, the project read as it reads now, and an error said on it there would turn red a
        # project that was green. So the documents are read as written, and only when that ends in
        # the Python error it always ended in are the values taken out, each said in one line as
        # an `FM002`, and the documents read again: a run that used to report nothing reports. A
        # run that still dies after that died of something else, and says so as it did.
        discovered = len(report.findings)
        try:
            unanswerable, unenforced, uncommitted, exchange = run_checks(shapes_on)
        except TypeError:
            if shapes_on:
                raise
            del report.findings[discovered:]
            unanswerable, unenforced, uncommitted, exchange = run_checks(True)
        # Last, and it has to be: an annotation is a statement about the set of findings, so it
        # cannot be joined until every check has finished producing them.
        if annotations or (root / ANNOTATIONS).exists():
            # On a thread's or a parking branch the warnings are the join's to count but the two
            # that can say an exposure on this machine (`EXPOSURES`), and an annotation on what
            # `rereading: optional` silences on this branch is not looked for -- nor on a join's
            # read without `--base`, silenced as a thread (`Quiet.branch`): it is read where the
            # text lands. Below `WARNINGS_AT_THE_JOIN_SINCE`, as before.
            silenced = ("LC006", "LC001", "PR005") \
                if at_the_join and quiet is not None and quiet.branch else ()
            apply_annotations(report, annotations, require_all, annotations_rel,
                              unread=(tuple(f"EXC00{n}" for n in range(1, 8))
                                      if exchange != "read" else ()) + silenced,
                              outside=OUTSIDE_REQUIRE_ALL,
                              only=EXPOSURES if at_the_join and on_branch else None,
                              misplaced=annotation_misplaced(root, arts))
    finally:
        if repo is not None:
            repo.close()
    if args.delivery is not None:
        report.findings[:] = delivery_findings(report.findings, args.delivery, *exchange_declared)

    index_written: list[str] = []
    index_stale: list[str] = []
    index_protected: list[str] = []

    def write_view(path: Path, text: str, rel: str) -> None:
        """A view written, or the run refused with which one and why -- its folder read only, as
        a sandbox keeps one outside the folder its session started in (Codex's, after the review
        of the final diff of 4.23.0) --, never a traceback; the views written before it said."""
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        except OSError as e:
            refuse(f"the view {rel} could not be written ({e.strerror or e})"
                   + (f"; written before it: {', '.join(index_written)}" if index_written
                      else "")
                   + ". Where a sandbox keeps this folder read only, run the command again "
                     "outside it: approved to leave the sandbox, or in a terminal of the person's.")
        index_written.append(rel)

    if args.emit_index:
        for path, text in build_indices(root, arts).items():
            rel = str(path.relative_to(root))
            # A file sitting at a generated path without the marker was written by a
            # person. Regenerating it is not an update, it is a deletion: the generator
            # reproduces only what it can derive from front matter, and the reason someone
            # kept the file by hand is precisely the part it cannot derive. Refuse, name
            # the file, and let a person decide. Calling this "out of date" under --check
            # would be worse than useless: it would push them towards the overwrite.
            if path.exists() and GENERATED_MARK not in path.read_text(encoding="utf-8"):
                index_protected.append(rel)
                continue
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != text:
                    index_stale.append(rel)
            else:
                write_view(path, text, rel)

        # Regions, not files. There is no refusal to make here and no `hand_maintained`
        # list: the markers are the opt in, and a document without them is left exactly as
        # it is. That asymmetry with the files above is the point -- a whole generated file
        # exists because a generator made it, and a region exists because somebody wrote
        # the two markers into a document that is theirs.
        for path, regions in build_regions(root, arts).items():
            if not path.exists():
                continue
            current = path.read_text(encoding="utf-8")
            if not REGION.search(current):
                continue
            rewritten = REGION.sub(
                lambda m: (m.group("open") + regions[m.group("name")] + m.group("close"))
                if m.group("name") in regions else m.group(0), current)
            if rewritten == current:
                continue
            rel = str(path.relative_to(root))
            if args.check:
                index_stale.append(rel)
            else:
                write_view(path, rewritten, rel)

    errors = [f for f in report.findings if f.level == "error"]
    warns = [f for f in report.findings if f.level == "warn"]
    infos = [f for f in report.findings if f.level == "info"]
    # STATED WHETHER OR NOT ANYBODY ASKED FOR IT, WHICH IS WHAT KEEPS THE PERMISSIVE
    # DEFAULT HONEST. `require_all` is off unless a repository turns it on, and a default
    # nobody changes is the behaviour of almost every project -- so if the report said
    # nothing here, the half of this mechanism that matters would be switched off nearly
    # everywhere by inaction. Two numbers instead: how many warnings there are, and how many
    # of them somebody has ruled on. Turning the strict form on is then a decision rather
    # than a discovery, and a repository that never writes the file is told the count exists.
    accepted = [f for f in warns if f.accepted]
    unannotated = [f for f in warns if not f.accepted]

    if args.json:
        print(json.dumps({
            "artifacts": len(arts),
            "contribution_profile": "legacy",
            "authority": "not-verified" if pr_text is not None else "not-requested",
            "errors": len(errors), "warnings": len(warns), "info": len(infos),
            # New keys, never a move: `warnings` still counts every warning, annotated or
            # not, and every finding is still in `findings` at the level it was reported at.
            "annotated": len(accepted), "unannotated": len(unannotated),
            # Counted and reported for the reason the annotation count is: a field left
            # empty on purpose is invisible by construction, and the number is what tells a
            # reader whether this repository has any and whether the mechanism exists at all.
            "unanswerable": unanswerable,
            # How many types the placement check does not run on. Always in the JSON and
            # printed only when it is not zero, which is an asymmetry with the two counts
            # above and a deliberate one: those are states a repository can put itself in, so
            # a zero tells a reader the mechanism is there to use. This one is a statement the
            # framework makes about its own registry, and a project can do nothing with it
            # except know that the check has a hole. A zero there is a line of noise about
            # somebody else's file.
            "placement_not_enforced": unenforced,
            "uncommitted_living": uncommitted,
            # Whether the history behind each attestation was read. `none` is a directory
            # outside any repository: `LC007` compared with the clock, `LC006` did not run and,
            # from `SHORT_REGISTERS_SINCE` pinned, `REG020` dated no line of a parking lot. A
            # shallow or unreadable history never reaches this line: it exits 2.
            "history": "read" if repo is not None else "none",
            # `not-declared`, `absent` (declared, and not on this machine) or `read`.
            "exchange": exchange,
            "generated": index_written, "out_of_date": index_stale,
            "hand_maintained": index_protected,
            "findings": [f.as_json() for f in report.findings],
        }, indent=2, ensure_ascii=False))
    else:
        if args.delivery is not None:
            print(f"Delivery: {args.delivery.resolve()}: only the findings on it, and on the "
                  "exchange as a whole.")
        print(f"Artifacts scanned: {len(arts)}")
        print(f"Fields declared unanswerable: {unanswerable}")
        # PRINTED ONLY WHEN IT IS NOT ZERO, AND THE ASYMMETRY WITH THE LINE ABOVE IS THE
        # POINT RATHER THAN AN OVERSIGHT. The two counts above are states a repository can
        # put itself in, so a zero tells a reader the mechanism is there to be used. This one
        # is the framework making a statement about its own registry, and a project can do
        # nothing with it except learn that the check has a hole. A zero there is a line of
        # noise about somebody else's file, printed on every run of every repository.
        # A NOTE AND NOT A FINDING, DELIBERATELY. An uncommitted change is a modification
        # nobody has recorded yet, which is a different claim from one the history carries,
        # and a finding that appeared and vanished with every save would teach people to
        # ignore the check between saves. But it is worth a line: `LC006` compares against
        # what is committed, so where these exist the real gap is larger than the one
        # measured, and in the case that produced that check the uncommitted edit was on a
        # living register.
        if uncommitted:
            print(f"Living documents with uncommitted changes: {uncommitted}. They are compared "
                  "against what is committed, so where one applies the real gap can be larger "
                  "than the one stated.")
        if repo is None:
            # REG020 dates the lines of a parking lot by the history, and says once that it did
            # not, rather than once per register (`SHORT_REGISTERS_SINCE`).
            dated = rules_hold(project, SHORT_REGISTERS_SINCE)
            print("History: none. This directory is not inside a git repository, so LC006 and "
                  "the history half of LC008 did not run, "
                  + ("REG020 dated no line of a parking lot, " if dated else "")
                  + "and LC007 compared every attestation with the current time.")
        if exchange == "absent":
            print(f"Exchange: {exchange_declared[0]} is not on this machine, so EXC001-EXC007 "
                  "did not run. Expected where the repository is a clone and no session works "
                  "beside it, as in CI.")
        if unenforced:
            print(f"Artifact types whose placement is not enforced: {unenforced}")
        if index_written:
            print(f"Indices regenerated: {', '.join(index_written)}")
        for rel in index_stale:
            print(f"x {rel}: out of date. Run --emit-index without --check")
        for rel in index_protected:
            print(f"x {rel}: not regenerated. It carries no \"{GENERATED_MARK}\" line, so "
                  "it is maintained by hand and regenerating it would drop whatever it "
                  "holds that front matter cannot express. Move that content elsewhere "
                  "first, or delete the file if it is genuinely derived.")
        for group, label in ((errors, "ERRORS"), (unannotated, "WARNINGS"),
                             (accepted, "EXAMINED AND LEFT STANDING"), (infos, "NOTES")):
            if group:
                print(f"\n-- {label} ({len(group)}) " + "-" * 40)
                # Errors and notes always whole; warnings grouped by code unless `--all`.
                for line in report_lines(group, args.all or group is errors or group is infos):
                    print(line)
        if not report.findings and not index_stale and not index_protected:
            print("\nNothing to report.")
        else:
            print(f"\nTotal: {len(errors)} errors | {len(warns)} warnings "
                  f"({len(accepted)} annotated) | {len(infos)} notes")

    # A refusal counts as a failure when a write was asked for and did not happen: a caller
    # that got exit 0 would carry on believing the file had been regenerated. Under
    # --check it does not, because a deliberately hand maintained index is a state a
    # project is allowed to be in, and a check that can never go green gets switched off.
    refused_a_write = index_protected and not args.check
    return 1 if errors or index_stale or refused_a_write else 0


if __name__ == "__main__":
    sys.exit(main())
