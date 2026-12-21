#!/usr/bin/env python3
"""Adopting a new version of the framework, as a difference rather than as an announcement.

`FW001` tells a repository that the rules moved. It does not tell it *which of the findings
in front of it moved with them*, and that is the whole question: one of them is a migration
and the other is a repair, they want opposite responses, and guessing wrong at it a few
times is how a validator stops being read.

So this runs both validators on the same project -- the one from the version the project
declares, and the one from the version it is moving to -- and splits the findings three
ways:

    already there      reported by both. Documents to repair. Not migration work.
    new                reported only by the new validator. This is the migration.
    gone               reported only by the old one. Cleared by the move.
    accepted           reported now, and annotated in the project with why it stays and
                       what removes it. Examined, so not outstanding, so not a reason to
                       refuse `--adopt`.

The old validator is not kept anywhere: it is reconstructed from this repository's git
history -- at the commit the project pins in `framework_commit` where it pins one, else at the
tag `v<version>`, else at the newest commit where `schemas/artifact-types.yaml` declared the
version the project declares. That is why nothing has to have been released: the history is
the archive.

The migration notes are not restated here either. They live beside the number they explain,
in the registry, and this reads them out of it -- so there is one copy, and it is the one
whoever bumps the version has to write.

`--split`, from 4.16.0 pinned, is a command of its own, after the adoption and never with it: it
says what the root holds of one product alone -- a block of its change in the policy, an
annotation on what is its alone, a row of the stack or of the commitments that names it alone --
and would move to its folder, and why the rest stays; `--split --apply` writes it, all or
nothing. It compares no validators.
"""

import argparse
from contextlib import contextmanager
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Needs pyyaml:  pip install pyyaml")

FRAMEWORK = Path(__file__).resolve().parents[3]
REGISTRY_REL = "schemas/artifact-types.yaml"
WORK_REL = ".framework/work.yaml"
VALIDATE_REL = "skills/audit/scripts/validate.py"
TODO_REL = "skills/audit/scripts/todo.py"
# The first version whose to-do answers `--lost-waits`: an older framework of arrival has
# no such question to ask, and is not asked it. Whether the move crosses the rule that makes
# the list -- `GROUPING_SINCE` -- is the to-do's to say, not this file's.
LOST_WAITS_SINCE = "4.15.0"

# The findings `--adopt` clears by writing a number, rather than by anybody editing a
# document. They are not migration work and are not repairs: they are the migration itself,
# stated as a finding.
#
# `FW003` was missing, and its absence deadlocked exactly the projects that took this
# framework most seriously. A project that pins gets `FW003` the moment the framework moves;
# `FW003` landed in NEW; `--adopt` refuses while NEW is non-empty; and the only thing that
# clears `FW003` is `--adopt` writing the pin. So pinning made adopting impossible, and the
# way out was to delete the pin -- the field's own purpose, undone by the tool that exists to
# move it.
# `FW004`, since 4.12.0, is the version line that is not three numbers, and `FW005` the pin
# line that is a number or not a commit at all: `--adopt` writes both.
ADOPT_CLEARS = ("FW001", "FW002", "FW003", "FW004", "FW005")
# `AG001`, from 4.19.0, is the project's `AGENTS.md` over the ceiling every session loads: a size
# the project brings down over time, not migration work. Filed apart, OVER THE CEILING, and
# `--adopt` does not wait for it -- under NEW it would refuse the adoption whose sections shorten
# the file, the deadlock `FW003` once made. `AG002`, from 4.20.0, is not here: a pointer of
# `AGENTS.md` to nothing, or a file of `regole/` nothing points to, is a repair of the project's
# own text that `--adopt` neither causes nor clears -- it reads the project's sections, never the
# framework's --, so it is NEW, as `FM007`, `REF009` and `REG018` are: repaired or annotated,
# then adopted.
# From 4.22.0 three more are a size or an age the project brings down over time, when a session
# touches what they name, and not migration work: `REG019`, a line of a parking lot over its
# length; `REG020`, one nobody touched for its days; `TBL001`, a cell of a table over its length.
# Under NEW, `--adopt` would wait for every long cell and every old line of a project rewritten,
# the rewrite of whole files the version does not ask for. `REG021`, an entry decided whose body
# is still in §1, is a repair of a rule older than the check, and NEW.
# From 4.22.0 two more are filed apart, and not under NEW: `REG022`, a known issue still open
# whose closing has already happened, and `REG023`, a key of a known issue that does not read.
# Each is a real entry to close or correct, one finding per entry, and cheap where the repair is
# whole; where it was partial, closing it wants a reading against the code -- what is left -- that
# an adoption must not wait for.
# `AG004`, from 4.23.0, an `AGENTS.override.md` that Codex and pi read in the place of a folder's
# `AGENTS.md`, is not here: one file to bring into `AGENTS.md` or remove, the project's own text,
# NEW as `AG002` and `AG003`.
OVER_CAP = ("AG001", "REG019", "REG020", "TBL001", "REG022", "REG023")

# `AN003` names the finding it is about in square brackets at the head of its message.
ANNOTATION_SUBJECT = re.compile(r"^\[([A-Z]{2,3}\d{3})\]")


def adopt_clears(finding: dict) -> bool:
    """True when `--adopt` removes this finding by writing the number, not by an edit.

    Kept out of the loop that uses it so a test can state the rule directly: the defect
    it encodes survived because nothing could name it. See the comment in the loop.
    """
    if finding.get("code") in ADOPT_CLEARS:
        return True
    about = ANNOTATION_SUBJECT.match(finding.get("message") or "")
    return (finding.get("code") == "AN003"
            and about is not None and about.group(1) in ADOPT_CLEARS)

VERSION_LINE = re.compile(r"^version:\s*['\"]?(\d[\d.]*)", re.M)
# `# 2.0.0 -> 2.1.0.` and the one that opens the history, `# 1 -> 1.1.0.`
NOTE_OPENS = re.compile(r"^#\s*(\d[\d.]*)\s*->\s*(\d+\.\d+\.\d+)\.")


def semver(v):
    """A version as a triple, by the one reading of it (`pin.triple`, 4.20.0), of this
    checkout's package: the same for the version declared, the one of the arrival and the one
    of a rule."""
    return _framework_module(FRAMEWORK, "pin").triple(v if isinstance(v, str) else str(v))


def git(args, cwd, **kw):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, **kw)


def declared_version(root: Path):
    """What the project says it was written against, where it says it, and why not.

    The third return value is what this used to lack. A `framework.yaml` that does not parse
    came back out of here as a `yaml` traceback -- the tool died on the one file it exists to
    read, having said nothing about the project -- and a file with no `framework_version` in
    it came back indistinguishable from a file that is not valid YAML at all. They are
    different repairs.
    """
    cfg = root / "framework.yaml"
    # Read by the one reader of the pin (`src/framework_data_ai/pin.py`, 4.20.0), of this
    # checkout: the file, and why it does not read where it does not.
    pin = _framework_module(FRAMEWORK, "pin").read(root)
    if pin.error is None:
        return pin.value, cfg, None
    kind, detail = pin.error
    if kind == "mapping":
        return None, cfg, f"{cfg}: the top level has to be a mapping."
    first = (detail.splitlines() or [""])[0]
    said = {"yaml": "does not parse as YAML",
            "file": "cannot be read"}.get(kind, "cannot be read as UTF-8 text")
    return None, cfg, (f"{cfg} {said}: {first}. Nothing can be read out "
                       "of it, including which version this repository was written "
                       "against, and the validator will stop on the same line.")


COMMIT = re.compile(r"^[0-9a-fA-F]{7,40}$")
# What points git at another repository than the one holding the folder it is asked about -- a
# hook exports them --: as `artifacts.GIT_REDIRECTS`, kept here as this tool keeps its own names.
GIT_REDIRECTS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE")


def say_if_the_checkout_moved(root: Path, framework: Path) -> None:
    """The same line `validate.py` prints, for the same reason, in the other entry point.

    Written here rather than imported, and the duplication is the established shape of this
    file: `VERSION_LINE` is here twice already, because this tool has to run against two
    validators and must not depend on either of them -- `semver` was too, up to 4.20.0, and is
    now the package's `pin.triple`, which is no validator's. Importing the current one to say a
    sentence about git would be a dependency bought for a message.

    Stderr, before anything is read. See `validate.py` for why the ordering is the point:
    the fault this reports is the one that stops the report carrying it from being produced.
    """
    try:
        cfg = read_yaml((root / "framework.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return                       # `declared_version` reports an unreadable config
    pinned = cfg.get("framework_commit") if isinstance(cfg, dict) else None
    if not isinstance(pinned, str) or not COMMIT.match(pinned.strip()):
        return
    pinned = pinned.strip()
    # The framework's own checkout, as `validate.py` asks for it (`_framework_git`): without what
    # a hook exports, and only where the repository git finds has the framework's folder for its
    # top -- a copy kept inside another repository would answer with that repository's commit.
    env = {k: v for k, v in os.environ.items() if k not in GIT_REDIRECTS}
    top = git(["rev-parse", "--show-toplevel"], framework, env=env)
    try:
        own = top.returncode == 0 and bool(top.stdout.strip()) \
            and os.path.samefile(top.stdout.strip(), framework)
    except OSError:
        own = False
    if not own:
        return
    head = git(["rev-parse", "HEAD"], framework, env=env)
    shallow = git(["rev-parse", "--is-shallow-repository"], framework, env=env)
    if head.returncode != 0 or shallow.stdout.strip() == "true":
        return
    at = head.stdout.strip()
    if at.lower().startswith(pinned.lower()):
        return
    print(f"framework-data-ai: this checkout is at {at[:12]}, and "
          f"{root / 'framework.yaml'} pins {pinned[:12]}. What follows was not produced by "
          "the rules this project declares.", file=sys.stderr)


def registry_version(text: str):
    m = VERSION_LINE.search(text)
    return m.group(1) if m else None


def migration_notes(text: str) -> list[tuple[str, str, str]]:
    """Every `X -> Y` note in the registry, as (from, to, prose).

    They are comments, which is the right place for them -- beside the number they explain,
    in the file that defines it -- and the cost is that they have to be read out rather than
    parsed. A note runs from its opening line until the comment block ends or the next note
    opens.
    """
    notes, cur = [], None
    for line in text.splitlines():
        m = NOTE_OPENS.match(line)
        if m:
            if cur:
                notes.append(cur)
            cur = [m.group(1), m.group(2), line.lstrip("# ").rstrip()]
            continue
        if cur is None:
            continue
        if line.startswith("#"):
            cur[2] += "\n" + line.lstrip("#").strip()
        else:
            notes.append(cur)
            cur = None
    if cur:
        notes.append(cur)
    return [tuple(n) for n in notes]


def commit_declaring(version: str, framework: Path):
    """The framework commit that shipped `version`: its tag `v<version>`, where there is one
    and its registry declares that number, and the newest commit whose registry declared it
    otherwise.

    Newest and not oldest: a version is current from the commit that introduced it until
    the one that replaced it, and the validator a project has been running all along is the
    last one that shipped under that number, not the first. THE TAG FIRST, because the next
    version is developed under the old number until the commit that bumps it, and a step of
    that work which touched the registry is the newest commit declaring a number it never
    shipped under.
    """
    # Asked before the log, because git's own answer to "not a repository" is
    # `Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set)`, which
    # names neither the directory nor what is wrong with it. A framework unpacked from an
    # archive rather than cloned is a real way to arrive here, and the whole comparison
    # rests on the history being present.
    if git(["rev-parse", "--git-dir"], framework).returncode != 0:
        return None, (f"{framework} is not a git checkout, so the validator of {version} "
                      "cannot be reconstructed: this tool reads it out of the framework's "
                      "own history. Point --framework at a clone. The migration notes above "
                      "are still the ones for this move.")

    tag = git(["rev-parse", "--verify", "-q", f"refs/tags/v{version}^{{commit}}"], framework)
    if tag.returncode == 0:
        show = git(["show", f"{tag.stdout.strip()}:{REGISTRY_REL}"], framework)
        if show.returncode == 0 and registry_version(show.stdout) == version:
            return tag.stdout.strip(), None
    log = git(["log", "--follow", "--format=%H", "--", REGISTRY_REL], framework)
    if log.returncode != 0:
        tail = log.stderr.strip().splitlines()
        return None, f"git could not read the history of {REGISTRY_REL}: " + (
            tail[-1] if tail else "no reason given")
    for sha in log.stdout.split():
        show = git(["show", f"{sha}:{REGISTRY_REL}"], framework)
        if show.returncode == 0 and registry_version(show.stdout) == version:
            return sha, None
    return None, (f"no commit of {REGISTRY_REL} ever declared {version!r}. Either the "
                  "project pins a version this checkout does not contain, or its history "
                  "is shallow: `git fetch --unshallow` and try again")


def export(sha: str, framework: Path, into: Path) -> Path:
    """That commit's whole tree, so the old validator finds its own schemas and catalog."""
    archive = into / "old.tar"
    with archive.open("wb") as fh:
        r = subprocess.run(["git", "archive", sha], cwd=framework, stdout=fh,
                           stderr=subprocess.PIPE, text=False)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace").strip())
    tree = into / "old"
    tree.mkdir()
    with tarfile.open(archive) as tar:
        # `filter="data"` is the default from 3.14 and a DeprecationWarning before it. Named
        # rather than left implicit so this prints nothing on 3.12, which is what CI runs:
        # a migration tool whose first output is a warning about itself gets distrusted
        # before it has said anything.
        tar.extractall(tree, filter="data")
    archive.unlink()
    return tree


def key(f: dict, seen: Counter) -> tuple:
    """What identifies one finding across two versions of the validator.

    (code, path) and not the message: a reworded message is a PATCH by this framework's own
    definition, and a diff that treated it as a new finding would report the whole
    repository as migration work the first time somebody fixed a sentence.

    The ordinal is what stops that from swallowing the interesting case. A check can report
    the same code on the same file many times -- one per entry of a register, one per
    unresolved citation -- and keyed on the pair alone, three findings and five findings are
    the same key: a version that made a check twice as noisy on a file it already reported
    would come out of this tool as "nothing new". Counting them keeps the two extra ones
    visible without making the diff sensitive to wording.
    """
    k = (f["code"], f["path"], *annotated(f))
    seen[k] += 1
    return (*k, seen[k])


# What an `AN001` or an `AN002` is about: the code and the path the annotation names, at the
# head of its message. Every such finding has the file that carries the row as its path -- the
# root's, or from 4.16.0 a product's `products/<p>/expected-findings.yaml` --, so keyed on
# the pair and an ordinal, the first `AN001` of one validator met the first of the other
# whatever each was about, and one annotation turning obsolete with the move could be filed as
# ALREADY THERE against another that was obsolete before it.
ANNOTATED = re.compile(r"^an annotation names \[([A-Z]{2,3}\d{3})\] (.+?), (?:and|which) ")


def annotated(f: dict) -> tuple:
    """The code and the path an annotation finding is about, or nothing for any other."""
    if f.get("code") not in ("AN001", "AN002"):
        return ()
    m = ANNOTATED.match(str(f.get("message") or ""))
    return (m.group(1), m.group(2)) if m else ()


def findings(validator: Path, root: Path, rules_version: str | None = None,
             env: dict | None = None) -> dict:
    """One validator's report on the project, keyed by `key`; by the rules of `rules_version`
    where it is given, which only the validator of the version of arrival knows."""
    r = subprocess.run([sys.executable, "-I", "-B", str(validator), "--root", str(root), "--json"]
                       + (["--rules-version", rules_version] if rules_version else []),
                       capture_output=True, text=True, env=env)
    if r.returncode not in (0, 1) or not r.stdout.strip():
        tail = (r.stderr or r.stdout).strip().splitlines()
        raise RuntimeError(tail[-1] if tail else "no output")
    out = json.loads(r.stdout)
    seen: Counter = Counter()
    return {key(f, seen): f for f in out["findings"]}


def lost_waits(framework: Path, tree: Path, at: str, declared: str, current: str,
               env: dict | None) -> dict:
    """What adopting takes from the waits of the approved changes on the commit compared, from
    the to-do of the framework of arrival, by the rules of `current`: from 4.15.0 the `requires`
    of an increment composes it and orders nothing, and what a change waited for through it
    alone it keeps only in its own `depends_on`. Said, never written: `--adopt` does not wait
    for the lines, because a known issue the change derives from may be meant to become what it
    repairs. But a list that cannot be computed is a problem, and `--adopt` refuses on it: the
    adoption would otherwise take waits from mandates without saying which."""
    if (semver(current) or (0, 0, 0)) < semver(LOST_WAITS_SINCE):
        return {}
    todo = framework / TODO_REL
    r = subprocess.run([sys.executable, "-I", "-B", str(todo), "--root", str(tree),
                        "--lost-waits", at, "--since", declared, "--rules-version", current],
                       capture_output=True, text=True, env=env)
    if r.returncode or not r.stdout.strip():
        tail = (r.stderr or r.stdout).strip().splitlines()
        raise RuntimeError(f"the to-do of the framework could not say what the move takes from "
                           f"the waits of the mandates: {tail[-1] if tail else 'no output'}")
    return json.loads(r.stdout)


@contextmanager
def compared_tree(root: Path):
    """Where the two validators read the project, and the commit they read, if one.

    OUTSIDE THE ADDITIVE MODE, THE PROJECT ITSELF. In it, `--adopt` runs on the branch of a
    join, and both validators read that branch's commit in a worktree of their own, detached,
    in a temporary folder: with no branch name and no `GITHUB_HEAD_REF` the validator does not
    read it as a branch of the mode, and reads it as the main line will be once the join lands
    -- on the join's branch itself, the texts `rereading: optional` silences would be left
    unread, and an annotation on them would not turn into the `AN001` the main line will
    report. No `--base` either: on a tree with no name it would set `BR005` and `BR006`
    talking in both. What is not committed is not read, and the report says which commit was.
    """
    if not additive_declared(root):
        yield root, None, None
        return
    top = git(["rev-parse", "--show-toplevel"], root)
    head = git(["rev-parse", "--verify", "-q", "HEAD^{commit}"], root)
    if top.returncode or head.returncode:
        raise RuntimeError("in the additive mode the comparison reads the commit the branch "
                           "names, and this project has none: commit, then compare")
    sha = head.stdout.strip()
    inside = root.resolve().relative_to(Path(top.stdout.strip()).resolve())
    with tempfile.TemporaryDirectory(prefix=_temporary().prefix("adopt")) as tmp:
        tree = Path(tmp) / "tree"
        r = git(["worktree", "add", "-q", "--detach", str(tree), sha], root)
        if r.returncode:
            raise RuntimeError(f"no worktree of {sha[:12]} to compare in: {r.stderr.strip()}")
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_HEAD_REF"}
        try:
            yield tree / inside, sha, env
        finally:
            # This worktree alone: `git worktree prune` would drop as well the entry of any
            # other whose folder is not there now, a thread's included.
            r = git(["worktree", "remove", "--force", str(tree)], root)
            if r.returncode:
                print(f"migrate.py: the comparison's worktree {tree} was not removed "
                      f"({r.stderr.strip()}); its entry stays in `git worktree list`, marked "
                      "prunable once the folder is gone", file=sys.stderr)


@contextmanager
def previous_framework(args, declared, root, framework):
    """Own complete tree in its own process; never import the new core into the old one.

    A package path is explicitly operator-trusted executable tooling, not project input.
    A package's version is checked, but is not proof that its bytes came from a Git pin.
    """
    if args.from_framework:
        tree = args.from_framework.resolve()
        for relative in (REGISTRY_REL, VALIDATE_REL, "skills/audit/checks.yaml"):
            if not (tree / relative).is_file():
                raise RuntimeError(f"previous framework lacks {relative}; supply a complete export")
        if registry_version((tree / REGISTRY_REL).read_text(encoding="utf-8")) != declared:
            raise RuntimeError("previous framework export does not declare the requested version")
        yield tree, {"kind": "explicit-export", "version": declared,
                     "commit_verified": False}
        return
    config = read_yaml((root / "framework.yaml").read_text(encoding="utf-8")) if (root / "framework.yaml").exists() else {}
    pin = args.from_commit or (config.get("framework_commit") if isinstance(config, dict)
                              and not args.from_version else None)
    if pin is not None:
        # A hash made only of digits is a number to YAML, and this is the first thing that
        # reads the pin in an adoption: said as such, as `FW005` says it.
        if isinstance(pin, int) and not isinstance(pin, bool):
            raise RuntimeError(f"framework_commit is {pin}, a number: YAML reads a hash made "
                               "only of digits as one, and one that starts with 0 may not "
                               "come back as written. Write the hash in quotes, seven "
                               'characters or more, `framework_commit: "<hash>"`')
        if not isinstance(pin, str) or not COMMIT.fullmatch(pin):
            raise RuntimeError("previous framework commit is not a valid Git commit ID")
        resolved = git(["rev-parse", "--verify", f"{pin}^{{commit}}"], framework)
        if resolved.returncode:
            raise RuntimeError("previous framework commit unavailable; supply its trusted complete export with --from-framework")
        sha = resolved.stdout.strip()
        old_registry = git(["show", f"{sha}:{REGISTRY_REL}"], framework)
        if old_registry.returncode or registry_version(old_registry.stdout) != declared:
            raise RuntimeError("previous framework commit and declared version disagree")
        origin = "explicit-commit" if args.from_commit else "project-pin"
    else:
        sha, why = commit_declaring(declared, framework)
        if sha is None:
            raise RuntimeError(why)
        origin = "version-history"
    with tempfile.TemporaryDirectory(prefix=_temporary().prefix("migrate")) as tmp:
        yield export(sha, framework, Path(tmp)), {"kind": origin, "version": declared,
                                                "commit": sha, "commit_verified": True}


def catalog(tree: Path) -> dict | None:
    """The `checks:` of a framework tree, or None where it cannot be read: then nothing is
    listed, because every check would read as new."""
    try:
        data = read_yaml((tree / "skills/audit/checks.yaml").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError):
        return None
    checks = data.get("checks") if isinstance(data, dict) else None
    return checks if isinstance(checks, dict) else None


def new_checks(old_catalog: dict, new_catalog: dict) -> list[dict]:
    """The checks the new catalog runs and the old one did not have, with level and title.

    READ OUT OF THE TWO CATALOGS, NOT OUT OF THE NOTE. The note says why a check arrived, and
    is written by hand; this says which ones did, and cannot forget one. A finding of a new
    check lands under NEW like any other, and only where the project gives it something to
    read: this is the list of what may, so that a NEW section with nothing from a check is
    read as the check having looked, rather than as the check not existing.
    """
    old = set(old_catalog or {})
    return [{"code": code, "level": str((spec or {}).get("level", "warn")),
             "title": str((spec or {}).get("title", ""))}
            for code, spec in sorted((new_catalog or {}).items())
            if code not in old and (spec or {}).get("level") != "retired"]


AGENTS_REL = "AGENTS.md"
TEMPLATE_REL = "templates/AGENTS.md"
SESSIONS_REL = ".framework/sessions.yaml"
SESSIONS_KEYS = {"exchange"}
# The line directly above a heading of `templates/AGENTS.md` that makes the section the
# framework's: above, as `<!-- section: ... -->` marks a mandatory section of a document, and
# a different word, because it means something else. It travels into the project with the
# section, so that the next migration finds the section under a heading somebody renamed.
SECTION_MARK = re.compile(r"^<!--\s*framework-section:\s*([a-z][a-z0-9-]*)"
                          r"((?:\s+requires=[a-z-]+)*)\s*-->\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
# What the template leaves to whoever fills it, and what this tool writes in. The exchange is
# declared in `.framework/sessions.yaml`, so that is where its value always comes from: a
# copy that says another place is out of date, not the project's choice. The framework's
# path is the project's to write, and a value it wrote is kept.
PLACEHOLDERS = ("FRAMEWORK_PATH", "EXCHANGE_PATH")
DECLARED = {"EXCHANGE_PATH"}


def sections(text: str) -> list[dict]:
    """The `## ` sections of a Markdown file: heading, marker, and the lines they span.

    A section starts at its marker when the line above its heading is one. The front matter
    and fenced code are not read for headings: `## ` is a YAML comment in the first, and
    anything at all in the second.
    """
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break
    out, fence = [], None
    for n in range(i, len(lines)):
        line = lines[n]
        f = FENCE.match(line)
        if f and (fence is None or f.group(1) == fence):
            fence = None if fence else f.group(1)
            continue
        if fence or not line.startswith("## "):
            continue
        mark = SECTION_MARK.match(lines[n - 1].strip()) if n > i else None
        begin = n - 1 if mark else n
        if out:
            out[-1]["end"] = begin
        out.append({"heading": line[3:].strip(), "start": begin, "end": len(lines),
                    "id": mark.group(1) if mark else None,
                    "requires": re.findall(r"requires=([a-z-]+)", mark.group(2)) if mark else []})
    for s in out:
        body = lines[s["start"]:s["end"]]
        while body and not body[-1].strip():
            body.pop()
        s["text"] = "\n".join(body)
    return out


def _normal(text: str) -> str:
    """Trailing spaces and runs of blank lines do not make two copies of a section differ."""
    return re.sub(r"\n{3,}", "\n\n",
                  "\n".join(line.rstrip() for line in text.strip().split("\n")))


def _flat(text: str) -> str:
    """The words of a section, for comparing two copies: the marker line, which a copy made by
    hand does not have, and where the lines break, which an editor changes, do not count."""
    kept = [line for line in text.split("\n") if not SECTION_MARK.match(line.strip())]
    return " ".join(" ".join(kept).split())


def render(text: str, fill: dict | None, quotes: bool = False) -> str:
    """A template section as it goes into a project: what the template says to whoever fills
    it -- its blockquotes, the only thing a marked section may put in one -- dropped, and the
    placeholders written in. `fill=None` leaves them; `quotes=True` keeps the blockquotes, for
    recognising a copy that `start` made by copying the body as it was."""
    kept = [line for line in text.split("\n") if quotes or not line.lstrip().startswith(">")]
    out = _normal("\n".join(kept))
    for name, value in (fill or {}).items():
        out = out.replace(name, value)
    return out


def written_values(template_section: str, project_section: str,
                   quotes_too: bool = True) -> dict | None:
    """What the project wrote for each placeholder, when its copy is this template's section
    and nothing else, however its lines break; None when somebody changed a word. A
    placeholder still written as itself comes back as itself: the copy was never filled.
    `quotes_too` also recognises a copy that kept the template's blockquotes, which is a copy
    still to clean, never one already in its final form."""
    flat = _flat(project_section)
    for quotes in ((False, True) if quotes_too else (False,)):
        pattern, seen = [], set()
        for piece in re.split(f"({'|'.join(PLACEHOLDERS)})",
                              _flat(render(template_section, None, quotes))):
            if piece in PLACEHOLDERS:
                pattern.append(f"(?P={piece})" if piece in seen else f"(?P<{piece}>[^`]+?)")
                seen.add(piece)
            else:
                pattern.append(re.escape(piece))
        m = re.fullmatch("".join(pattern), flat)
        if m:
            return m.groupdict()
    return None


def loose_values(template_sections: str | list[str], project_section: str) -> dict:
    """The placeholders a copy somebody edited still lets be read, by the code span around
    each: `FRAMEWORK_PATH/references/preamble.md` finds the path in any wording. A span that is
    the placeholder alone would match any code span, so it is not read. Given the section's text
    of this version and its earlier ones, in that order: a copy edited from an earlier text holds
    the spans of then -- `FRAMEWORK_PATH/agents/critic.md`, which the section on review named up
    to 4.18.2 -- and none of today's."""
    if isinstance(template_sections, str):
        template_sections = [template_sections]
    flat, found = _flat(project_section), {}
    for template_section in template_sections:
        for span in re.findall(r"`[^`]*`", _flat(render(template_section, None))):
            for name in PLACEHOLDERS:
                if name in span and span != f"`{name}`" and name not in found:
                    rx = re.escape(span).replace(re.escape(name), "([^`]+?)", 1)
                    m = re.search(rx, flat)
                    if m:
                        found[name] = m.group(1)
    return found


def template_history(framework: Path, limit: int = 80) -> list[str]:
    """Every text `templates/AGENTS.md` has had, newest first, out of the framework's history.

    A copy is unedited when it is the template's text of some version, not only of the one the
    project declares: the same number has shipped two templates, a run that repeats on the
    same version has no previous tree, and a project may have copied an older one. An export
    with no history gives nothing, and only the previous tree, when there is one, is known.
    """
    key = str(framework)
    if key in _HISTORY:
        return _HISTORY[key]
    shas = git(["log", "--format=%H", f"-n{limit}", "--", TEMPLATE_REL], framework)
    out = []
    if shas.returncode == 0 and shas.stdout.split():
        batch = subprocess.run(
            ["git", "cat-file", "--batch"], cwd=framework, capture_output=True,
            input="".join(f"{sha}:{TEMPLATE_REL}\n" for sha in shas.stdout.split()).encode())
        data, at = batch.stdout, 0
        while batch.returncode == 0 and at < len(data):
            eol = data.index(b"\n", at)
            head = data[at:eol].split()
            at = eol + 1
            if len(head) == 3 and head[1] == b"blob":
                size = int(head[2])
                out.append(data[at:at + size].decode("utf-8", "replace"))
                at += size + 1
    _HISTORY[key] = list(dict.fromkeys(out))
    return _HISTORY[key]


_HISTORY: dict[str, list[str]] = {}


def framework_path(root: Path, framework: Path) -> tuple[str, bool]:
    """The framework's path as `AGENTS.md` will say it, and whether it holds on this machine
    only. Relative when the two checkouts sit side by side, so that the line holds on every
    machine that keeps them that way; absolute otherwise, because `../../..` towards a plugin
    cache is a path nobody can read or check. Written where the project has none: a value it
    wrote is kept, and the report says when it leads to no framework on this machine."""
    try:
        rel = Path(os.path.relpath(framework, root)).as_posix()
    except ValueError:                  # two drives on Windows: there is no relative path
        return framework.as_posix(), True
    if rel.startswith("../") and ".." not in rel[3:]:
        return rel, False
    return framework.as_posix(), True


def additive_declared(root: Path) -> bool:
    """Whether `.framework/work.yaml` declares `mode: additive`, read as the validator reads it:
    a file that does not parse declares nothing here, and the validator says why."""
    try:
        data = read_yaml((root / WORK_REL).read_text(encoding="utf-8")) or {}
    except (OSError, UnicodeError, yaml.YAMLError):
        return False
    return isinstance(data, dict) and data.get("mode") == "additive"


def exchange_declared(root: Path, framework: Path) -> tuple[str | None, str | None]:
    """The `exchange:` value, or why there is none that can be written into `AGENTS.md`.

    The validator's reading, with its words: it stops on a file that is not a mapping or
    carries a key it does not know, and refuses a value that is a place on one machine or
    inside the documentation (`exchange.declared`, read from the framework's package rather
    than restated). What the validator stops on is not a place to write down.
    """
    path = root / SESSIONS_REL
    if not path.exists():
        return None, None
    try:
        data = read_yaml(path.read_text(encoding="utf-8")) or {}
    except (OSError, UnicodeError, yaml.YAMLError) as e:
        return None, f"{SESSIONS_REL} does not parse: {str(e).strip().splitlines()[0]}"
    if not isinstance(data, dict):
        return None, f"{SESSIONS_REL}: the top level has to be a mapping"
    unknown = sorted(set(data) - SESSIONS_KEYS)
    if unknown:
        return None, f"{SESSIONS_REL}: unknown key(s) {', '.join(map(repr, unknown))}"
    if data.get("exchange") is None:      # absent, or `exchange:` with nothing after it
        return None, None
    _, problem = _exchange_rule(framework).declared(data["exchange"], root)
    return (None, f"{SESSIONS_REL}: {problem}") if problem else (str(data["exchange"]).strip(), None)


def _exchange_rule(framework: Path):
    """`exchange.py` of the framework being adopted (`_framework_module`)."""
    return _framework_module(framework, "exchange")


def _framework_module(framework: Path, name: str):
    """A module of the package of the framework being adopted, `src/framework_data_ai/<name>.py`,
    in a namespace of its own, the way `validate.py` loads its package -- by the same name, so
    that the validator of that checkout loaded here reads the same modules: two checkouts in one
    process never share modules."""
    import hashlib
    import importlib
    import importlib.util
    space = "_framework_data_ai_" + hashlib.sha256(str(framework).encode()).hexdigest()[:16]
    if space not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            space, framework / "src/framework_data_ai/__init__.py",
            submodule_search_locations=[str(framework / "src/framework_data_ai")])
        core = importlib.util.module_from_spec(spec)
        sys.modules[space] = core
        spec.loader.exec_module(core)
    return importlib.import_module(f"{space}.{name}")


def read_yaml(text):
    """The framework's one YAML reader (`strict_yaml.safe_load`, 4.22.1), of this checkout:
    `yaml.safe_load`'s outcome, read by libyaml where it reads the text as the Python reader does."""
    return _framework_module(FRAMEWORK, "strict_yaml").safe_load(text)


def _temporary():
    """The framework's temporary folders (`src/framework_data_ai/temporary.py`), of this
    checkout: named with its prefix, and swept at the start of the command (4.16.1)."""
    return _framework_module(FRAMEWORK, "temporary")


def _find(have: list[dict], sid: str | None, heading: str) -> dict | None:
    """By the marker, else by the heading: a copy made by hand has no marker."""
    return (next((p for p in have if sid and p["id"] == sid), None)
            or next((p for p in have if p["heading"].lower() == heading.lower()), None))


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{4,}", _flat(text).lower()))


def _resembles(template_sections: list[str], have: list[dict]) -> dict | None:
    """An unmarked section of the project that reads like a copy of this one under another
    heading: most of the words of the template's text, of this version or an earlier one, are
    in it. Adding beside it would put the rule in the file twice. Every earlier text counts, as
    under the section's own heading: a rule the template rewrote shares fewer words with a copy
    of the old one. A rule elsewhere that only names the critic shares a handful of words, and
    is not mistaken for it; a copy translated whole shares almost none, and is not found.
    """
    for text in template_sections:
        words = _words(render(text, None)) - set(map(str.lower, PLACEHOLDERS))
        alike = words and next((p for p in have if not p["id"]
                                and len(words & _words(p["text"])) >= 0.6 * len(words)), None)
        if alike:
            return alike
    return None


def _leads_to_framework(root: Path, value: str, needs=()) -> bool:
    """Whether a path written in `AGENTS.md` reaches a framework on this machine: the one
    thing about it anything can check. Said in the report, and never rewritten where it is:
    the value is committed for every machine, and one where it does not hold -- a CI runner, a
    colleague with the plugin elsewhere -- is not the one to rewrite it for the others. A
    section added takes it only when it holds, and for the files that section names."""
    where = Path(value).expanduser()
    where = where if where.is_absolute() else root / where
    return all((where / rel).is_file() for rel in ("agents/critic.md", *needs))


def marked_ids(framework: Path) -> set[str]:
    return {s["id"] for s in sections((framework / TEMPLATE_REL).read_text(encoding="utf-8"))
            if s["id"]}


def section_plan(root: Path, framework: Path, old_template: str | None,
                 replace=()) -> dict:
    """What `--adopt` will do to the framework's sections of the project's `AGENTS.md`.

    THE FRAMEWORK'S SECTIONS ARRIVE WITH THE VERSION, NOT BY HAND. A rule the framework
    added to `templates/AGENTS.md` reached a project only if somebody copied it, with its
    path filled in, into the one file a session without a skill reads -- so it reached the
    projects whose people read the release notes. The sections marked in the template are the
    framework's: one missing from the project is added; one that is the template's text, of
    this version or any earlier one, with only the placeholders filled, is brought to the new
    text keeping the path the project wrote and taking the exchange from where it is declared;
    one somebody edited is left and named, because the edit is the project's -- which is also
    how a project declines one: keep the marker and the heading, and write why -- unless
    `replace` names it. Unmarked sections -- the commands, the table of sources -- are the
    project's, and are read only to place a section.
    """
    plan = {"path": AGENTS_REL, "exists": (root / AGENTS_REL).is_file(), "sections": []}
    if not plan["exists"]:
        return plan
    template = (framework / TEMPLATE_REL).read_text(encoding="utf-8")
    have = sections((root / AGENTS_REL).read_text(encoding="utf-8"))
    known = [sections(t) for t in dict.fromkeys(
        [*([old_template] if old_template else []), *template_history(framework)])]
    exchange, unusable = exchange_declared(root, framework)
    met = {"exchange": bool(exchange), "additive": additive_declared(root)}
    if exchange and exchange.replace("\\", "/").rstrip("/") != "../_scambio":
        plan.setdefault("notes", []).append(
            f"the exchange is {exchange}, not ../_scambio: code sessions, which read no "
            f"{SESSIONS_REL}, do not reach it, and the write guard lets them write only in "
            "../_scambio (references/workstation.md). The documentation sessions do.")
    path, local = framework_path(root, framework)
    fill = {"FRAMEWORK_PATH": path}
    if exchange:
        fill["EXCHANGE_PATH"] = exchange
    tpl = sections(template)

    def texts(section: dict) -> list[str]:
        """A section's text in this template and in every earlier one, newest first."""
        return [section["text"], *(old["text"] for old in (
            _find(k, section["id"], section["heading"]) for k in known) if old)]

    # A section added takes the framework's path the project already wrote in another of the
    # framework's sections, so that one AGENTS.md does not name two places for one framework.
    # An edited copy is read loosely; a path that leads to no framework here is not carried into
    # a new section, which takes this machine's, and `say_where` names the old one.
    for t in tpl:
        theirs = _find(have, t["id"], t["heading"]) if t["id"] and "FRAMEWORK_PATH" in t["text"] else None
        values = next((v for c in [t, *(_find(k, t["id"], t["heading"]) for k in known)]
                       if theirs and c and (v := written_values(c["text"], theirs["text"]))), None)
        if theirs and values is None:
            values = loose_values(texts(t), theirs["text"])
        given = (values or {}).get("FRAMEWORK_PATH")
        if given in (None, "FRAMEWORK_PATH"):
            continue
        if _leads_to_framework(root, given, ("references/additive.md",
                                             "skills/audit/scripts/todo.py")):
            path, local = given, False
            fill["FRAMEWORK_PATH"] = path
        else:
            plan.setdefault("notes", []).append(
                f"the framework's path in the section {t['heading']!r}, {given}, leads to no "
                f"framework of this version on this machine: a section added names {path} "
                "instead. If the old path is wrong, correct it by hand, so that one AGENTS.md "
                "names one place.")
        break
    for n, s in enumerate(tpl):
        if not s["id"]:
            continue
        entry = {"id": s["id"], "heading": s["heading"]}
        unmet = [r for r in s["requires"] if not met.get(r)]
        doubled = [p for p in have if p["id"] == s["id"]]
        mine = _find(have, s["id"], s["heading"])
        if unmet:
            unknown = [r for r in unmet if r not in met]
            entry.update(action="skipped", at="; ".join(
                ([unusable or "no exchange declared in " + SESSIONS_REL] if "exchange" in unmet else [])
                + ([f"`mode: additive` is not declared in {WORK_REL}"] if "additive" in unmet else [])
                + ([f"needs {', '.join(unknown)}, which this tool does not know"] if unknown else [])))
            if mine:
                entry["at"] += ("; the copy in AGENTS.md is left as it is" + (
                    ", and the template says to delete it where no exchange is declared"
                    if unmet == ["exchange"] and not unusable else ""))
            plan["sections"].append(entry)
            continue
        if len(doubled) > 1:
            entry.update(action="left", at=(
                f"the marker is above {len(doubled)} sections: "
                f"{', '.join(repr(p['heading']) for p in doubled)}. Keep it above one"))
            plan["sections"].append(entry)
            continue
        if mine is None:
            # A section of the project another of the framework's sections is found by is that
            # one's copy, not this one's: the section on review of 4.18.2, found by its heading
            # with no marker, holds the two rules that are a section of their own from 4.19.0,
            # and is not taken for it.
            others = [found for o in tpl if o["id"] and o["id"] != s["id"]
                      and (found := _find(have, o["id"], o["heading"]))]
            alike = _resembles(texts(s), [h for h in have
                                          if not any(h is found for found in others)])
            if alike and s["id"] in replace:
                kept = {k: v for k, v in loose_values(texts(s), alike["text"]).items()
                        if k not in DECLARED}
                entry.update(action="update", text=render(s["text"], {**fill, **kept}),
                             at=(f"replaces \"{alike['heading']}\", which read like a copy "
                                 "of it, as --replace-section asks: its own words are lost"),
                             anchor=alike["heading"], marker=None, where="replace",
                             forced=True)
                plan["sections"].append(entry)
                continue
            if alike:
                entry.update(action="left", at=(
                    f"\"{alike['heading']}\" reads like a copy of it under another heading, "
                    "so it is not added beside it. If it is this rule: `--adopt "
                    f"--replace-section {s['id']}` puts the template's text in its place, or "
                    f"`<!-- framework-section: {s['id']} -->` on the line above that heading "
                    "keeps its words as the project's edit"))
                plan["sections"].append(entry)
                continue
            after = next((p for t in tpl[n + 1:] if (p := _find(have, t["id"], t["heading"]))),
                         None)
            before = next((p for t in reversed(tpl[:n])
                           if (p := _find(have, t["id"], t["heading"]))), None)
            entry.update(action="add", text=render(s["text"], fill),
                         at=(f"before \"{after['heading']}\"" if after
                             else f"after \"{before['heading']}\"" if before else "at the end"),
                         anchor=(after or before or {}).get("heading"),
                         where="before" if after else "after" if before else "end")
            if local and "FRAMEWORK_PATH" in s["text"]:
                entry["at"] += f"; the framework's path is {path}, true on this machine only"
            plan["sections"].append(entry)
            continue

        def holds(values: dict) -> dict:
            """The values a new text keeps: what the project wrote in them."""
            return {k: v for k, v in values.items() if v != k and k not in DECLARED}

        def say_where(values: dict) -> None:
            given = values.get("FRAMEWORK_PATH")
            if given and given != "FRAMEWORK_PATH" and not _leads_to_framework(root, given):
                plan.setdefault("notes", []).append(
                    f"the framework's path in the section {s['heading']!r}, {given}, leads to "
                    "no framework on this machine. It is kept: it may hold where it was "
                    "written. If it holds nowhere, correct it by hand.")

        values = written_values(s["text"], mine["text"], quotes_too=False)
        if values is not None and mine["id"] and all(v != k for k, v in values.items()) and all(
                values[k] == fill.get(k) for k in values if k in DECLARED):
            say_where(values)
            continue                    # this version's text, with the project's values
        if values is None:
            for candidate in [s, *(_find(old, s["id"], s["heading"]) for old in known)]:
                values = (written_values(candidate["text"], mine["text"])
                          if candidate else None)
                if values is not None:
                    break
        forced = values is None and s["id"] in replace
        if forced:
            values = loose_values(texts(s), mine["text"])
        if values is None:
            entry.update(action="left", at=(
                f"\"{mine['heading']}\" is edited in the project: left as it is. "
                f"`--adopt --replace-section {s['id']}` puts the template's text in its place"))
            plan["sections"].append(entry)
            continue
        kept = holds(values)
        entry.update(action="update", text=render(s["text"], {**fill, **kept}),
                     at=(f"replaces \"{mine['heading']}\""
                         + (", an edited copy, as --replace-section asks: its own words are "
                            "lost" if forced else "")),
                     anchor=mine["heading"], marker=mine["id"], where="replace", forced=forced)
        say_where(values)
        if local and "FRAMEWORK_PATH" in s["text"] and "FRAMEWORK_PATH" not in kept:
            entry["at"] += f"; {path} holds on this machine only"
        plan["sections"].append(entry)
    # A section placed beside one the plan rewrites under another heading is said beside the
    # heading that one will have, which is the one `apply_sections` finds it by.
    renamed = {e["anchor"]: e["heading"] for e in plan["sections"]
               if e["action"] == "update" and e.get("anchor") and e["anchor"] != e["heading"]}
    for e in plan["sections"]:
        if e["action"] == "add" and e.get("anchor") in renamed:
            e["at"] = e["at"].replace(f'"{e["anchor"]}"', f'"{renamed[e["anchor"]]}"', 1)
    return plan


def agents_dirty(root: Path) -> str | None:
    """Why `AGENTS.md` cannot be written now, or None. Several sessions share one working
    tree: a line this tool writes beside one somebody has not committed is a line nobody can
    tell apart from theirs. Staged and untracked count; a project outside git has no commit
    to protect, and is written."""
    r = git(["status", "--porcelain", "--", AGENTS_REL], root)
    if r.returncode == 0 and r.stdout.strip():
        return (f"not adopted, and nothing written: {AGENTS_REL} has changes that are not "
                "committed. Commit them, or set them aside, and adopt again: what `--adopt` "
                "writes there has to be a change of its own, for a person to reread and attest.")
    return None


def uncommitted(root: Path) -> list[str]:
    """The files under the project with changes no commit holds -- staged, not staged,
    untracked --, relative to `--root` as the report's other paths are. In the additive mode
    the comparison reads a commit, and these are what it did not read. `-z`, so that a name
    with a space, a quote or an accented letter comes back as written and not quoted or
    escaped; the paths git gives are from the repository's top, and the project's own prefix
    is taken off them. Where git cannot answer -- a lock, a broken index -- it raises, as the
    comparison does: an empty list would read as nothing uncommitted, and let `--adopt` write
    the number over what it could not see."""
    r = git(["status", "--porcelain", "-z", "--untracked-files=all", "--", "."], root)
    prefix = git(["rev-parse", "--show-prefix"], root)
    if r.returncode or prefix.returncode:
        raise RuntimeError("git could not say which files have changes no commit holds: "
                           + ((r.stderr or prefix.stderr or "").strip() or "no answer"))
    prefix = prefix.stdout.strip()
    fields, names, i = r.stdout.split("\0"), set(), 0
    while i < len(fields):
        entry, i = fields[i], i + 1
        if len(entry) < 4:
            continue
        if "R" in entry[:2] or "C" in entry[:2]:
            i += 1          # a rename or a copy: the old name follows, in a field of its own
        name = entry[3:]
        names.add(name[len(prefix):] if prefix and name.startswith(prefix) else name)
    return sorted(names)


def bucket_of(f: dict, k, old: dict, new: dict) -> str:
    """Where the report files a finding of the comparison: THE VERSION LINE ITSELF, which
    `--adopt` clears; EXAMINED AND LEFT STANDING; OVER THE CEILING (`OVER_CAP`), a size or an
    age, a known issue to read again, and not migration work; ALREADY THERE; NEW, which `--adopt`
    waits for; GONE."""
    about = ANNOTATION_SUBJECT.match(f.get("message") or "") \
        if f.get("code") == "AN003" else None
    return ("version_line" if adopt_clears(f)
            else "accepted" if k in new and new[k].get("accepted")
            # An `AN003` on an `AG001`, under `require_all`, goes with its subject: under NEW
            # it would refuse the adoption as the finding it is about would have.
            else "over_cap" if f.get("code") in OVER_CAP
            or (about is not None and about.group(1) in OVER_CAP)
            else "already_there" if k in old and k in new
            else "new" if k in new else "gone")


def agents_cap(root: Path, framework: Path, plan: dict) -> dict | None:
    """`AGENTS.md` against the ceiling of the version adopted, as `--adopt` leaves it: the
    framework's sections written, what is over and every section with its size, the framework's
    apart from the project's. None where the file is missing or the version has no ceiling."""
    if not plan.get("exists"):
        return None
    try:
        measure = getattr(_framework_validator(framework), "agents_over_cap", None)
    except Exception:  # noqa: BLE001 -- a validator that does not load has no ceiling to say
        return None
    if measure is None:
        return None
    text = (root / AGENTS_REL).read_text(encoding="utf-8")
    after, _ = apply_sections(text, plan)
    lines = after.split("\n")
    return {"over": measure(after),
            "sections": [{"heading": s["heading"], "framework": bool(s["id"]),
                          "chars": len("\n".join(lines[s["start"]:s["end"]]))}
                         for s in sections(after)]}


# THE PROJECT'S OWN SECTIONS OF `AGENTS.md`, PARAGRAPH BY PARAGRAPH (`--agents-report`, 4.20.0).
# Read only. Where `AG001` stays after `--adopt`, what is over is the project's: paragraphs that
# say again a procedure of the framework, each with its version condition; notes in italics on
# what a rule said before; and the project's own rules. Each paragraph outside the framework's
# sections -- a list item with its block, a table, a fenced block, each one -- is classed by
# evidence a person can check, never by how its text resembles the framework's, which may be
# written in another language:
#
#     framework   it names the framework's identifiers -- its scripts, their subcommands and
#                 options, its `references/`, its finding codes, its skills, its agents, its
#                 sections, its files under `.framework/` -- two distinct ones at least, or one
#                 and a version condition ("from 4.16.0", "dalla 4.16.0"), and is not the text
#                 of `templates/AGENTS.md`. The evidence names each with the file of the
#                 framework that mentions it most, where the paragraph's place is.
#     history     a note in italics between parentheses, `*(...)*` or `_(...)_`, carrying a
#                 version, a date or the number of a join; a paragraph that is only notes is
#                 one, and the notes inside the other paragraphs are listed with them.
#     project     the rest.
#
# A plain word of the framework -- `join`, `check`, `status`, `review` -- counts only where it
# is attached: a subcommand in a code span with its script or one of its options, a section in
# its marker, a skill after the word "skill" or as `framework-data-ai:<name>`. An option counts
# in a code span that is the framework's command, not in `git push --force`; alone in its span,
# only where its name is compound (`--no-threads`), since `--merge` or `--theirs` is git's too.
# A version condition is three numbers: "dal 15.12" is a date.
#
# An option is its command's, never an identifier of its own: `join --merge` is one, the command;
# `exchange.py code --brief` is two, the script and its command. A project's rule that names a
# command of the framework -- "`join --merge` only after the person's yes" -- is not a copy of the
# framework's procedure for naming it; a paragraph that names the framework's script with it, or
# walks through a procedure with a version condition or a second identifier, may be.
# And `framework` is evidence, not a verdict: the paragraph is read against the file named before
# it goes, and a rule a session with no skill must always see stays as a line.
AGENTS_REPORT_TWO = 2


def identifier_count(found: dict[str, str], ids: dict) -> int:
    """How many of `paragraph_identifiers` count toward `AGENTS_REPORT_TWO`: an option is its
    command's and counts with it; an option of the framework's compound names alone counts one."""
    count = sum(1 for kind in found.values() if kind != "option")
    return count or (1 if found else 0)
_HISTORY_NOTE = re.compile(r"(?<![*_\w])([*_])\(((?:[^()]|\([^()]*\))*)\)\1(?![*_\w])", re.S)
_HISTORY_MARK = re.compile(r"\b\d+\.\d+\.\d+\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b"
                           r"|\b(?:join|ricongiungimento)\s+(?:n\.?\s*|#\s*)?\d+", re.I)
_VERSION_CONDITION = re.compile(
    r"\b(?:from|since|dalla|dal|da)\s+(?:(?:the|la)\s+)?(?:(?:version|versione)\s+)?v?"
    r"\d+\.\d+\.\d+\b"
    r"|\b\d+\.\d+\.\d+\s+(?:pinned|fissat[ao])\b", re.I)
_SPAN = re.compile(r"`([^`]+)`")
_TOKEN = re.compile(r"--[a-z][a-z0-9-]*|\.framework/[\w.-]+|[\w-]+(?:\.[\w-]+)*")
_HEADING = re.compile(r"^#{1,6}\s")
_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+")
_ROW = re.compile(r"^\s*\|")
_LAUNCHERS = {"python3", "python", "py", "uv", "run", "-I", "-B", "-u", "bash", "sh"}


def framework_identifiers(framework: Path) -> dict:
    """The identifiers of the framework a paragraph may name, gathered from the framework itself:
    the scripts of its skills and hooks with the subcommands and options their parsers define
    (read from the source, not run), the files of its `references/` -- the shared ones and those
    of each skill --, its finding codes (`checks.yaml`), its skills, its agents, the ids of the
    sections `templates/AGENTS.md` marks, and the files under `.framework/` its references
    name. With them, where each is documented: for every file of `references/` and every skill's
    `SKILL.md`, the words of its code spans, counted."""
    import ast
    ids = {"scripts": {}, "options": {}, "commands": {}, "references": {}, "codes": set(),
           "skills": set(), "agents": set(), "sections": set(), "config": set()}
    for path in sorted([*framework.glob("skills/*/scripts/*.py"), *framework.glob("hooks/*.py")]):
        rel = path.relative_to(framework).as_posix()
        ids["scripts"][path.name] = rel
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError, ValueError):
            continue
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
                continue
            said = [a.value for a in node.args
                    if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            if node.func.attr == "add_parser" and said:
                ids["commands"].setdefault(said[0], set()).add(path.name)
            elif node.func.attr == "add_argument" and said:
                for s in said:
                    if s.startswith("--") and s != "--help":
                        ids["options"].setdefault(s, set()).add(path.name)
                if not said[0].startswith("-"):
                    for kw in node.keywords:
                        if kw.arg == "choices" and isinstance(kw.value, (ast.List, ast.Tuple)):
                            for e in kw.value.elts:
                                if isinstance(e, ast.Constant) and isinstance(e.value, str):
                                    ids["commands"].setdefault(e.value, set()).add(path.name)
    docs = sorted([*framework.glob("references/*.md"), *framework.glob("skills/*/SKILL.md"),
                   *framework.glob("skills/*/references/*.md")])
    for path in docs:
        if path.parent.name == "references":       # the shared ones first, by the order
            ids["references"].setdefault(path.name, path.relative_to(framework).as_posix())
    ids["codes"] = {str(c) for c in catalog(framework) or {}}
    ids["skills"] = {p.parent.name for p in framework.glob("skills/*/SKILL.md")}
    ids["agents"] = {p.stem for p in framework.glob("agents/*.md")}
    try:
        ids["sections"] = marked_ids(framework)
    except (OSError, UnicodeError):
        pass
    counted: dict[str, Counter] = {}
    for path in docs:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        ids["config"] |= set(re.findall(r"\.framework/[\w-]+\.(?:yaml|json)", text))
        words = Counter(w for span in _SPAN.findall(text) for w in _TOKEN.findall(span))
        counted[path.relative_to(framework).as_posix()] = words
    ids["counted"] = counted
    return ids


def documented_in(ids: dict, name: str, kind: str) -> str:
    """The file of the framework that mentions `name` most in its code spans; where none does, the
    file that defines it: a reference itself, the script, the catalog."""
    if kind == "reference":
        return ids["references"][name]
    best = max(ids["counted"].items(), key=lambda kv: (kv[1].get(name, 0), -len(kv[0])),
               default=(None, Counter()))
    if best[0] and best[1].get(name, 0):
        return best[0]
    if kind == "script":
        return ids["scripts"][name]
    if kind in ("option", "command"):
        owner = sorted(ids["options" if kind == "option" else "commands"].get(name, ()))
        return ids["scripts"].get(owner[0], "") if owner else ""
    if kind == "code":
        return "skills/audit/checks.yaml"
    if kind == "skill":
        return f"skills/{name}/SKILL.md"
    if kind == "agent":
        return f"agents/{name}.md"
    return TEMPLATE_REL


def paragraph_identifiers(text: str, ids: dict) -> dict[str, str]:
    """The identifiers of the framework a paragraph names, each with its kind, by the rules above
    `AGENTS_REPORT_TWO`."""
    found: dict[str, str] = {}

    def distinct(words) -> None:
        for w in words:
            if w in ids["scripts"]:
                found[w] = "script"
            elif w in ids["references"]:
                found[w] = "reference"
            elif w in ids["codes"]:
                found[w] = "code"
            elif w in ids["config"]:
                found[w] = "config"

    for span in _SPAN.findall(text):
        words = [w.strip("'\"") for w in span.split()]
        bases = [w.rstrip("/").rsplit("/", 1)[-1] for w in words]
        distinct(_TOKEN.findall(span))
        opts = [w.split("=", 1)[0] for w in words if w.startswith("--")]
        lead = next((b for b in bases if b not in _LAUNCHERS), "")
        script = next((b for b in bases if b in ids["scripts"]), None)
        if script:
            for b in bases:
                if script in ids["commands"].get(b, ()):
                    found[b] = "command"
            for o in opts:
                if script in ids["options"].get(o, ()):
                    found[o] = "option"
        elif lead.startswith("--"):
            # Alone, an option of one word -- `--merge`, `--theirs`, `--json` -- is a plain word
            # git has too; one of the framework's compound names is not.
            for o in opts:
                if o in ids["options"] and "-" in o[2:]:
                    found[o] = "option"
        elif lead in ids["commands"]:
            owners = ids["commands"][lead]
            mine = [o for o in opts if owners & ids["options"].get(o, set())]
            if mine:
                found[lead] = "command"
                found.update((o, "option") for o in mine)
        if span.strip() in ids["agents"]:
            found[span.strip()] = "agent"
    plain = _SPAN.sub(" ", text)
    distinct(_TOKEN.findall(plain))
    for name in re.findall(r"framework-data-ai:([a-z-]+)", text):
        if name in ids["skills"]:
            found[name] = "skill"
        elif name in ids["agents"]:
            found[name] = "agent"
    for name in re.findall(r"\bskill\s+`([a-z-]+)`|`([a-z-]+)`\s+skill\b", text, re.I):
        name = name[0] or name[1]
        if name in ids["skills"]:
            found[name] = "skill"
    for name in re.findall(r"framework-section:\s*([a-z][a-z0-9-]*)", text):
        if name in ids["sections"]:
            found[name] = "section"
    return found


def agents_paragraphs(lines: list[str], begin: int, end: int) -> list[dict]:
    """The paragraphs of `lines[begin:end]`: a run of lines between blank ones, a list item with
    the lines it holds -- what follows it indented past its marker, blank lines between --, a
    table, a fenced block. Headings and the framework's markers are not paragraphs. Each with
    its first and last line, counted from 0, and its kind."""
    out, n = [], begin
    while n < end:
        line = lines[n]
        if not line.strip() or _HEADING.match(line) or SECTION_MARK.match(line.strip()):
            n += 1
            continue
        fence = FENCE.match(line)
        if fence:
            m = n + 1
            while m < end and not ((f := FENCE.match(lines[m])) and f.group(1) == fence.group(1)):
                m += 1
            m = min(m, end - 1)
            out.append({"start": n, "end": m, "kind": "code"})
            n = m + 1
            continue
        if _ROW.match(line):
            m = n
            while m + 1 < end and _ROW.match(lines[m + 1]):
                m += 1
            out.append({"start": n, "end": m, "kind": "table"})
            n = m + 1
            continue
        item = _ITEM.match(line)
        if item:
            indent, m = len(item.group(1)), n
            while m + 1 < end:
                nxt = lines[m + 1]
                if not nxt.strip():
                    k = m + 1
                    while k < end and not lines[k].strip():
                        k += 1
                    if k < end and len(lines[k]) - len(lines[k].lstrip()) > indent:
                        m = k
                        continue
                    break
                sub = _ITEM.match(nxt)
                if (sub and len(sub.group(1)) <= indent) or _HEADING.match(nxt) \
                        or (len(nxt) - len(nxt.lstrip()) <= indent
                            and (FENCE.match(nxt) or _ROW.match(nxt))):
                    break
                m += 1
            out.append({"start": n, "end": m, "kind": "item"})
            n = m + 1
            continue
        m = n
        while m + 1 < end:
            nxt = lines[m + 1]
            sub = _ITEM.match(nxt)
            if not nxt.strip() or _HEADING.match(nxt) or FENCE.match(nxt) or _ROW.match(nxt) \
                    or (sub and len(sub.group(1)) < 4):
                break
            m += 1
        out.append({"start": n, "end": m, "kind": "text"})
        n = m + 1
    return out


def _flat_words(text: str) -> str:
    return " ".join(text.split())


def _history_notes(text: str) -> list[re.Match]:
    return [m for m in _HISTORY_NOTE.finditer(text) if _HISTORY_MARK.search(m.group(2))]


def _first_words(text: str, most: int = 48) -> str:
    words = _flat_words(re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", text))
    return words if len(words) <= most else words[:most - 3].rstrip() + "..."


def template_paragraphs(framework: Path):
    """Whether a paragraph is the text of `templates/AGENTS.md`: "current", of this checkout's,
    "earlier", of a text the template had in the framework's history -- a project that copied
    the template of 4.18.2 holds its rules among its own sections, which the report must not
    class as the framework's, but bring to the current text --, or None. A placeholder of the
    template, `FRAMEWORK_PATH` or `EXCHANGE_PATH`, matches the path a project wrote for it."""
    def paragraphs(text: str) -> set[str]:
        lines = text.split("\n")
        return {_flat_words("\n".join(lines[p["start"]:p["end"] + 1]))
                for p in agents_paragraphs(lines, 0, len(lines))}
    current = paragraphs((framework / TEMPLATE_REL).read_text(encoding="utf-8"))
    earlier: set[str] = set()
    for text in template_history(framework):
        earlier |= paragraphs(text)
    earlier -= current
    holes = re.compile("|".join(PLACEHOLDERS))
    shapes = [(re.compile(r"\S+".join(re.escape(part) for part in holes.split(flat))), said)
              for said, group in (("current", current), ("earlier", earlier))
              for flat in sorted(group) if holes.search(flat)]

    def which(text: str) -> str | None:
        flat = _flat_words(text)
        if flat in current:
            return "current"
        if flat in earlier:
            return "earlier"
        return next((said for shape, said in shapes if shape.fullmatch(flat)), None)
    return which


def _taken_out(lines: list[str], dropped: set, cut: dict) -> str:
    """The file with the lines `dropped` taken out, a paragraph in `cut` written without its
    notes, and the blank line a paragraph taken out leaves beside another one blank dropped."""
    kept: list[str] = []
    removed = False
    for n, line in enumerate(lines):
        if n in cut:
            kept.extend(cut[n].split("\n"))
            continue
        if n in dropped:
            removed = True
            continue
        if removed and not line.strip() and kept and not kept[-1].strip():
            continue
        removed = False
        kept.append(line)
    return "\n".join(kept)


def agents_report(root: Path, framework: Path) -> dict:
    """`AGENTS.md` of the project, read and never written: each paragraph of its own sections with
    its section, its lines, its characters, its class and its evidence; the characters and lines
    of each class; and what the file would measure with the paragraphs of the framework and the
    notes of history taken out, against the ceiling of `AG001`."""
    report = {"project": str(root), "agents": AGENTS_REL, "problems": [], "sections": []}
    path = root / AGENTS_REL
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        report["problems"].append(f"{path}: not there, so there is nothing to report.")
        return report
    except (OSError, UnicodeError) as e:
        report["problems"].append(f"{path} does not read as UTF-8 text: {e}")
        return report
    try:
        validator = _framework_validator(framework)
        measure = validator.agents_over_cap
        ceiling = {"chars": validator.AGENTS_CAP_CHARS, "lines": validator.AGENTS_CAP_LINES}
    except Exception as e:  # noqa: BLE001 -- the report says the ceiling it could not read
        report["problems"].append(f"the validator of {framework} gives no ceiling: {e}")
        return report
    ids = framework_identifiers(framework)
    templated = template_paragraphs(framework)
    lines = text.split("\n")
    body = 0
    if lines and lines[0].strip() == "---":
        body = next((j + 1 for j in range(1, len(lines)) if lines[j].strip() == "---"), 0)
    secs = sections(text)
    parts = [{"heading": "", "begin": body, "end": secs[0]["start"] if secs else len(lines)}]
    parts += [{"heading": s["heading"], "begin": s["start"] + (2 if s["id"] else 1),
               "end": s["end"], "framework_section": bool(s["id"])} for s in secs]
    totals = {c: {"paragraphs": 0, "chars": 0, "lines": 0}
              for c in ("framework", "history", "project")}
    totals["history"].update(notes_inside=0, notes_inside_chars=0)
    dropped: set[int] = set()
    cut: dict[int, str] = {}           # the first line of a paragraph kept, and its text without notes
    for part in parts:
        if part.get("framework_section"):
            continue
        entry = {"heading": part["heading"], "start": part["begin"] + 1, "end": part["end"],
                 "paragraphs": []}
        for p in agents_paragraphs(lines, part["begin"], part["end"]):
            ptext = "\n".join(lines[p["start"]:p["end"] + 1])
            notes = _history_notes(ptext)
            rest = ptext
            for m in reversed(notes):
                at = m.start()
                while at and rest[at - 1] in " \t":
                    at -= 1
                rest = rest[:at] + rest[m.end():]
            evidence: dict = {}
            if notes and not re.sub(r"[\s\-*+>|.,;:()]|\d+[.)]", "", rest):
                klass = "history"
            elif seen := templated(ptext):
                klass, evidence = "project", {"template": seen}
            else:
                found = paragraph_identifiers(rest, ids)
                versions = [_flat_words(m.group()) for m in _VERSION_CONDITION.finditer(rest)]
                named = [{"name": n, "kind": k, "documented_in": documented_in(ids, n, k)}
                         for n, k in sorted(found.items())]
                files = Counter(i["documented_in"] for i in named if i["documented_in"])
                evidence = {"identifiers": named, "versions": versions,
                            "files": [f for f, _ in sorted(files.items(),
                                                           key=lambda kv: (-kv[1], kv[0]))]}
                counted = identifier_count(found, ids)
                klass = ("framework" if counted >= AGENTS_REPORT_TWO
                         or (counted and versions) else "project")
            size = {"start": p["start"] + 1, "end": p["end"] + 1,
                    "lines": p["end"] - p["start"] + 1, "chars": len(ptext)}
            row = {**size, "kind": p["kind"], "class": klass, "first_words": _first_words(ptext),
                   "evidence": evidence,
                   "notes": [] if klass == "history" else
                   [{"line": p["start"] + 1 + ptext.count("\n", 0, m.start()),
                     "chars": len(m.group()), "text": _first_words(m.group(), 80)}
                    for m in notes]}
            entry["paragraphs"].append(row)
            t = totals[klass]
            t["paragraphs"] += 1
            t["chars"] += size["chars"]
            t["lines"] += size["lines"]
            if klass == "project":       # those of a paragraph of the framework go with it
                totals["history"]["notes_inside"] += len(row["notes"])
                totals["history"]["notes_inside_chars"] += sum(n["chars"] for n in row["notes"])
            if klass in ("framework", "history"):
                dropped.update(range(p["start"], p["end"] + 1))
            elif row["notes"]:
                cut[p["start"]] = re.sub(r"[ \t]+\n", "\n", rest).rstrip()
                dropped.update(range(p["start"] + 1, p["end"] + 1))
        report["sections"].append(entry)
    after = _taken_out(lines, dropped, cut)
    report.update(file={"chars": len(text), "lines": len(text.splitlines())},
                  ceiling=ceiling, totals=totals,
                  after={"chars": len(after), "lines": len(after.splitlines()),
                         "over": measure(after)},
                  rule=(f"framework: at least {AGENTS_REPORT_TWO} distinct identifiers of the "
                        "framework, or one and a version condition, in a paragraph that is not "
                        "the text of templates/AGENTS.md; history: a note in italics between "
                        "parentheses with a version, a date or a join's number; project: the "
                        "rest"))
    return report


def print_agents_report(report: dict) -> None:
    """The report as text: short, one line a paragraph, grouped by section; `--json` has all."""
    for p in report["problems"]:
        print(f"! {p}")
    if report["problems"]:
        return
    f, c = report["file"], report["ceiling"]
    print(f"{report['agents']}: {f['chars']:,} characters and {f['lines']:,} lines; the ceiling, "
          f"{c['chars']:,} and {c['lines']:,}. Its own sections, a paragraph a line -- a list "
          "item or a table one paragraph --, the framework's sections left out:")
    for s in report["sections"]:
        if not s["paragraphs"]:
            continue
        print(f"\n## {s['heading']}" if s["heading"] else "\n(before the first section)")
        for p in s["paragraphs"]:
            where = f"L{p['start']}" + (f"-{p['end']}" if p["end"] != p["start"] else "")
            said = ""
            ev = p["evidence"]
            if p["class"] == "framework":
                names = [i["name"] for i in ev["identifiers"]]
                said = ", ".join(names[:3] + ([f"{len(names) - 3} more"] if len(names) > 3 else [])
                                 + ev["versions"][:1]) + " -> " + ev["files"][0]
            elif ev.get("template") == "earlier":
                said = "an earlier text of templates/AGENTS.md: bring it to the current one"
            elif ev.get("template"):
                said = "the text of templates/AGENTS.md"
            if p["notes"]:
                said += ("; " if said else "") + (f"{len(p['notes'])} note(s) of history, "
                                                  f"{sum(n['chars'] for n in p['notes'])} characters")
            print(f"  {where:<10}{p['chars']:>6}  {p['class']:<9}  {p['first_words']}"
                  + (f"  [{said}]" if said else ""))
    t = report["totals"]
    print("\nBY CLASS")
    what = {"framework": "read against the file named; remove where it says the same, keeping as "
                         "a line a rule a session with no skill must always see",
            "history": "out: git keeps them",
            "project": "one line each where a session with no skill needs it always, or a file "
                       "of regole/ with a line \"Read `regole/<file>.md` before <when>\""}
    for k in ("framework", "history", "project"):
        extra = (f", and {t[k]['notes_inside']} note(s) inside the project's paragraphs, "
                 f"{t[k]['notes_inside_chars']:,} characters" if k == "history" else "")
        print(f"  {k:<9}  {t[k]['chars']:>8,} characters  {t[k]['lines']:>5,} lines  "
              f"{t[k]['paragraphs']} paragraph(s){extra}: {what[k]}")
    a = report["after"]
    print(f"\nWITHOUT THE FRAMEWORK'S PARAGRAPHS AND THE NOTES OF HISTORY: {a['chars']:,} characters "
          f"and {a['lines']:,} lines, "
          + (f"still over the ceiling ({' and '.join(a['over'])}): the project's rules are next"
             if a["over"] else "within the ceiling"))
    print("Nothing written. --json gives every paragraph with its evidence.")


def apply_sections(text: str, plan: dict) -> tuple[str, list[str]]:
    """The plan applied to the text of `AGENTS.md`, one section at a time, rereading between
    them; and the headings written. Nothing is written to disk here, so that the number and
    the sections go in together or not at all. The front matter is not touched: `last_review`
    is a person's."""
    done = []
    # A section replaced under the template's heading is found by that heading after: one
    # added beside it was anchored to the heading the project wrote, and stopped on a lookup
    # that found nothing.
    renamed: dict[str, str] = {}
    for entry in plan["sections"]:
        if entry["action"] not in ("add", "update"):
            continue
        lines = text.split("\n")
        have = sections(text)
        block = entry["text"].split("\n")
        anchor = entry.get("anchor") or ""
        at = _find(have, entry.get("marker") or (entry["id"] if entry["where"] == "replace"
                                                 else None), renamed.get(anchor, anchor))
        if entry["where"] == "replace":
            if at["heading"] != entry["heading"]:
                renamed[at["heading"]] = entry["heading"]
            lines[at["start"]:at["start"] + at["text"].count("\n") + 1] = block
        elif entry["where"] == "before":
            lines[at["start"]:at["start"]] = block + [""]
        elif entry["where"] == "after":
            stop = at["start"] + at["text"].count("\n") + 1
            lines[stop:stop] = ["", *block]
        else:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", *block, ""]
        text = "\n".join(lines)
        done.append(entry["heading"])
    return text, done


def retired_codes(framework: Path) -> tuple[dict, str | None]:
    """The codes retired for a project that adopts `framework`, each with its entry in the
    catalog, and the version of arrival as its registry writes it.

    ONE RULE, READ ONCE (4.20.0). A code is retired where the catalog says `level: retired`, or
    where the version of arrival is the one its `retired_in` names or a later one. The rule and
    the reading of the catalog were written twice, for the pins and for the annotations, each
    with the file opened bare: a catalog that did not read was a Python error, and of the three
    calls the one `--adopt` makes was outside every `try`. Read by `catalog`, which says None
    where the file does not read: then nothing is retired, and nobody is stopped here."""
    try:
        arrival = registry_version((framework / REGISTRY_REL).read_text(encoding="utf-8"))
    except (OSError, UnicodeError):
        arrival = None
    at = semver(arrival) if arrival else None
    out = {}
    for code, spec in (catalog(framework) or {}).items():
        spec = spec if isinstance(spec, dict) else {}
        gone = semver(str(spec.get("retired_in") or ""))
        if spec.get("level") == "retired" or (at and gone and at >= gone):
            out[str(code)] = spec
    return out, arrival


def retired_pins(root: Path, framework: Path) -> list[dict]:
    """The `checks:` lines of the project that pin a code the new catalog has retired.

    A RETIRED CODE IS THE ONE THING A PIN CANNOT SURVIVE, and the project that pinned it is
    the project that took the check most seriously. The new validator ignores the line while
    the project still declares the older version and stops on it once the project declares
    the new one -- so a project that adopted by writing the number would be stopped before
    seeing any migration. This tool's job is to say what changes, not to refuse: the pin is
    filed under GONE, because the move is what makes it meaningless, and `--adopt` removes
    the line with the number so that nothing is left for the validator to stop on.

    Retired against the version of arrival, the registry's of `framework`: a code the catalog
    retires by the version pinned (`retired_in`, its level kept, since 4.12.0) is retired for a
    project adopting that version, though the validator, run while the project still declares
    the one before, reads it as it was.
    """
    cfg = root / "framework.yaml"
    if not cfg.exists():
        return []
    try:
        settings = read_yaml(cfg.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return []
    pins = settings.get("checks") if isinstance(settings, dict) else None
    if not isinstance(pins, dict):
        return []
    retired, _ = retired_codes(framework)
    out = []
    for code, override in pins.items():
        if str(code) not in retired:
            continue
        spec = retired[str(code)]
        level = override.get("level") if isinstance(override, dict) else override
        out.append({"code": code, "path": "framework.yaml", "level": "retired",
                    "message": (f"pinned at {level!r} in framework.yaml, and retired in "
                                f"{spec.get('retired_in', 'this version')}: the line switches "
                                "nothing on, and the validator of the new version stops on it "
                                "once the project declares that version. `--adopt` removes "
                                "the line with the number.")})
    return out


ANNOTATIONS_REL = ".framework/expected-findings.yaml"
# A product's annotations, `products/<p>/expected-findings.yaml`, read from 4.16.0 pinned by the
# validator: as `branches.PRODUCT_ANNOTATIONS`, kept here as this tool keeps its own names.
PRODUCT_ANNOTATIONS = "expected-findings.yaml"


def annotation_files(root: Path) -> list[tuple[Path, str]]:
    """The files of annotations of the project, the root's and the products', in the order the
    validator reads them, each with its path relative to the root."""
    files = [(root / ANNOTATIONS_REL, ANNOTATIONS_REL)]
    products = root / "products"
    if products.is_dir():
        files += [(f, f"products/{f.parent.name}/{PRODUCT_ANNOTATIONS}")
                  for f in sorted(products.glob(f"*/{PRODUCT_ANNOTATIONS}")) if f.is_file()]
    return files


def retired_annotations(root: Path, framework: Path) -> list[dict]:
    """The annotations of the project that name a code retired in the version of arrival.

    READ HERE, NOT LEFT TO THE COMPARISON. Once the project declares that version, such an
    annotation matches nothing that can ever be reported again, and the validator says so with
    an `AN001`, an error. But the validator only looks where the finding can be looked for:
    the annotations on the exchange's checks are skipped where no exchange is found, and the
    comparison of the additive mode runs in a temporary folder where none is. So `--adopt`
    reads the file itself, as `retired_pins` reads `framework.yaml`, and the annotation is
    work under NEW until it is removed -- whatever code it is, and whatever version retires
    it next.

    Every file: the root's and, at every version pinned, each product's, because the version of
    arrival, this one or a later one, reads them; each `AN001` with the file of its row."""
    files = []
    for path, rel in annotation_files(root):
        try:
            data = read_yaml(path.read_text(encoding="utf-8")) or {}
        except (OSError, UnicodeError, yaml.YAMLError):
            continue                  # missing, or the validator says why it does not read
        rows = data.get("expected") if isinstance(data, dict) else None
        if isinstance(rows, list):
            files.append((rel, rows))
    if not files:
        return []
    retired, arrival = retired_codes(framework)
    out = []
    for rel, row in ((rel, row) for rel, rows in files for row in rows):
        if not isinstance(row, dict):
            continue
        code, where = str(row.get("code") or ""), str(row.get("path") or "")
        if code not in retired:
            continue
        spec = retired[code]
        out.append({"code": "AN001", "path": rel, "level": "error",
                    "message": (f"an annotation names [{code}] {where}, and {code} was retired "
                                f"in {spec.get('retired_in', 'an earlier version')}: once the "
                                f"project declares {arrival}, nothing reports it any more, and "
                                "the annotation is an `AN001`, an error. Remove it before "
                                "adopting.")})
    return out


PIN_LINE = re.compile(r"^([ \t]+)([A-Z]{2,3}\d{3})\s*:")


def without_pins(text: str, codes) -> str:
    """`framework.yaml` without the `checks:` lines pinning `codes`, comments and all else kept.

    Line based, like `adopt`, for the reason given there. The long form -- a key with a
    nested `level:` under it -- goes with its nested lines, or the file would be left with an
    indented orphan that no longer parses.
    """
    codes = set(codes)
    lines = text.split("\n")
    kept: list[str] = []
    i = 0
    while i < len(lines):
        m = PIN_LINE.match(lines[i])
        if m and m.group(2) in codes:
            indent = len(m.group(1))
            # The nested lines of the long form, with the blank and comment lines among them,
            # up to the last line that is deeper than the key: a comment sitting between the
            # key and its `level:` goes with the key, a comment before the next key stays.
            end = i + 1
            j = i + 1
            while j < len(lines):
                stripped = lines[j].strip()
                deeper = len(lines[j]) - len(lines[j].lstrip()) > indent
                if stripped and not stripped.startswith("#") and not deeper:
                    break
                if stripped and not stripped.startswith("#") and deeper:
                    end = j + 1
                j += 1
            i = end
            continue
        kept.append(lines[i])
        i += 1
    return "\n".join(kept)


def adoption_problem(root, framework, current):
    """Never write a Git pin for a dirty/different tree or preserve a stale package pin."""
    cfg = read_yaml((root / "framework.yaml").read_text(encoding="utf-8")) if (root / "framework.yaml").exists() else {}
    top = git(["rev-parse", "--show-toplevel"], framework)
    if top.returncode or Path(top.stdout.strip()).resolve() != framework:
        if isinstance(cfg, dict) and "framework_commit" in cfg:
            return "pinned adoption requires a clean target Git checkout; an export cannot update framework_commit"
        return None
    state = git(["status", "--porcelain", "--untracked-files=all"], framework)
    registry = git(["show", f"HEAD:{REGISTRY_REL}"], framework)
    if state.returncode or state.stdout.strip() or registry.returncode or registry_version(registry.stdout) != current:
        return "adoption requires a clean committed target framework, not uncommitted implementation bytes"
    return None


def adopt(cfg: Path, version: str, commit: str | None, drop=()) -> str | None:
    """Write the new number, the pinned commit beside it when there is one, and no retired pin.

    Returns the reason nothing was written, or None when it was. The one reason is a retired
    pin the line based edit could not remove -- flow style, `checks: {LC005: warn}` -- because
    writing the number and leaving the pin would stop the validator of the version just
    adopted, which is the failure the removal exists to prevent.

    Both or neither, and that is the point of doing it here. A project that pins moves two
    facts at once; a migration that moved one of them would leave the pin naming the version
    it just stopped running, which `FW003` then reports for the rest of the week. The pin is
    only rewritten when the file already carries one: adding it to a project that never asked
    for it would be this tool taking a decision that costs a deliberate bump per fix.

    A rewrite through yaml.safe_dump would drop every comment in a project's own
    configuration, including the ones explaining why a check is switched off -- which is
    the reasoning this framework asks people to write down.
    """
    # Quoted, whenever it is written. A bare `2.7` is a decimal to YAML and a bare `3` a whole
    # number, and `FW004` reports both as unusable -- which would be this tool writing the
    # finding it exists to clear. A line that already says the version is left as it is.
    declared = f'framework_version: "{version}"'
    if not cfg.exists():
        cfg.write_text(declared + "\n", encoding="utf-8")
        return None
    text = cfg.read_text(encoding="utf-8")

    def written(text: str, key: str, value: str) -> str | None:
        """The line of `key` with `value`, quoted, keeping the comment beside it; the line as
        it is where it already says `value`; None where the file has no such line. A comment
        there is the project's reason for the value, and the next lines may go on with it."""
        line = re.compile(rf"^{key}:.*$", re.M)
        found = line.search(text)
        if found is None:
            return None
        parts = re.match(rf"^{key}:[ \t]*(\"[^\"]*\"|'[^']*'|[^\s#]*)([ \t]+#.*)?$", found.group(0))
        if parts and parts.group(1).strip("\"'") == value:
            return text
        comment = (parts.group(2) or "") if parts else ""
        return text[:found.start()] + f'{key}: "{value}"' + comment + text[found.end():]

    text = written(text, "framework_version", version) or declared + "\n" + text
    if commit:
        text = written(text, "framework_commit", commit) or text
    # A `checks:` line on a code this version retired: filed under GONE by the comparison,
    # removed here with the number, or the validator of the version just adopted stops on it.
    if drop:
        text = without_pins(text, drop)
        try:
            left = (read_yaml(text) or {}).get("checks") or {}
        except yaml.YAMLError:
            left = {}
        still = sorted(c for c in drop if isinstance(left, dict) and c in left)
        if still:
            return (f"not adopted: framework.yaml pins {', '.join(still)} in a form this tool "
                    "does not edit -- flow style, or a shape the line based removal does not "
                    "recognise. Remove the line by hand, then adopt: written with the pin in "
                    "place, the number would stop the validator it declares.")
    cfg.write_text(text, encoding="utf-8")
    return None


# ─────────────────────────────────────────────────────────────────────────────
# THE SPLIT (4.16.0, S7): what the root holds of one product alone, moved to its folder
#
# From 4.16.0 pinned three things of one product may live in its folder: the blocks of its
# changes in `products/<p>/contribution-policy.json`, its annotations in
# `products/<p>/expected-findings.yaml`, the rows of its stack and commitments in
# `products/<p>/STACK.md` and `products/<p>/COMMITMENTS.md`. Nothing asks to move them: a join
# that holds `p` alone writes the root only where they stay there. `--split` says what would
# move and why the rest stays, and writes nothing; `--split --apply` writes it all or nothing,
# after a check that every reader reads the same before and after. Apart from `--adopt`: first
# the version, then the split, two commands. It moves no decision and no parking line -- a
# parking line names a person's judgement, and a decision accepted keeps its annotation -- and
# the rows of the tables in `STACK.md`'s body, which have no cell with the key, are moved by
# hand: the report names them. The reading of the pin, of the annotations, of the policy and of
# the folders is that of the framework of `--framework`, loaded in this process.

SPLIT_SINCE = ("POLICY_SPLIT_SINCE", "ANNOTATIONS_SPLIT_SINCE", "ROWS_SPLIT_SINCE")
POLICY_REL = ".framework/contribution-policy.json"
PRODUCT_POLICY = "contribution-policy.json"
# The two registers whose rows move, by file: their type, their map and the field that names
# the products a row binds.
SPLIT_ROWS = (("STACK.md", "operational-stack", "stack", "used_by"),
              ("COMMITMENTS.md", "commitments", "commitments", "products"))
# What a product's file created by the split takes of the root's front matter: no `products:`
# of the document -- the folder says whose the file is, and `LOC002` reads that field against
# it --, no `last_review`, which a creation does not write.
SPLIT_KEEPS = ("schema", "artifact_type", "lifecycle", "status", "owners", "classification")
RESERVED_NAMES = ("all", "none")


def _framework_validator(framework: Path):
    """`validate.py` of the framework being adopted, loaded from its path in a namespace of its
    own: the reading of the pin and of the annotations is that version's. Its package is the one
    `_framework_module` gives, by the same name."""
    import hashlib
    import importlib.util
    name = "_framework_validate_" + hashlib.sha256(str(framework).encode()).hexdigest()[:16]
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, framework / VALIDATE_REL)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            sys.modules.pop(name, None)
            raise
    return sys.modules[name]


# The reading of a YAML text by its lines is one, in `src/framework_data_ai/yaml_lines.py`
# (4.22.0): `join --effects` rewrites the row of an entry with it. These names stay, delegating.
def _yaml_lines():
    return _framework_module(FRAMEWORK, "yaml_lines")


def _lead(line: str) -> int:
    return _yaml_lines().lead(line)


def _is_text(line: str) -> bool:
    """A line that is neither blank nor a comment."""
    return _yaml_lines().is_text(line)


def _children(lines: list[str], start: int, end: int, above: bool):
    """`yaml_lines.children`: the children of a collection in block style, `(head, begin, stop)`
    each, and their indentation; None where they are not written so."""
    return _yaml_lines().children(lines, start, end, above)


def _key_span(lines: list[str], key: str, start: int, end: int):
    """`yaml_lines.key_span`: the top-level `key:` between `start` and `end`, `(line, stop)`, or
    None."""
    return _yaml_lines().key_span(lines, key, start, end)


def _front(lines: list[str]):
    """The lines of a Markdown file's front matter, `(1, closing)`, or None."""
    if not lines or lines[0].strip() != "---":
        return None
    end = next((n for n in range(1, len(lines)) if lines[n].strip() == "---"), None)
    return (1, end) if end else None


def _shift(block: list[str], delta: int) -> list[str]:
    """`block` indented by `delta` more columns, or fewer."""
    if delta >= 0:
        return [(" " * delta + x) if x.strip() else x for x in block]
    return [x[min(-delta, _lead(x)):] for x in block]


def _key_of(line: str) -> str:
    return _yaml_lines().key_of(line)


def _empty_map(lines: list[str], at: int) -> bool:
    """Whether the line of a key says an empty mapping or list, `{}` or `[]`, or nothing."""
    value = lines[at].split(":", 1)[1].split("#", 1)[0].strip()
    return value in ("", "{}", "[]")


def _shifted(blocks: list[list[str]], indent: int) -> list[str]:
    """`blocks` one after the other, each moved to `indent` by its first line that is text."""
    return [x for b in blocks
            for x in _shift(b, indent - _lead(next((y for y in b if _is_text(y)), " " * indent)))]


def _put_children(lines: list[str], start: int, end: int, key: str, blocks: list[list[str]],
                  indent: int) -> list[str] | None:
    """`lines` with `blocks` added at the end of the collection `key` written between `start`
    and `end`, at the indentation of its children: the key written at `end` where there is none,
    and its `{}` or `[]` taken off, the blocks at `indent` then. None where the collection is not
    written in block style."""
    found = _key_span(lines, key, start, end)
    if found is None:
        return lines[:end] + [f"{key}:"] + _shifted(blocks, indent) + lines[end:]
    at, stop = found
    read = _children(lines, at + 1, stop, False)
    if read is None:
        return None
    have, have_indent = read
    inline = lines[at].split(":", 1)[1].split("#", 1)[0].strip()
    if have:
        if inline:
            return None
        last = have[-1][2]
        return lines[:last] + _shifted(blocks, have_indent) + lines[last:]
    if inline not in ("", "{}", "[]"):
        return None
    return lines[:at] + [f"{key}:"] + _shifted(blocks, indent) + lines[at + 1:]


def _split_rows(root: Path, V, B, registry: dict, arts, annotated: set, stamp: str,
                out: dict) -> dict:
    """The rows of the root's `STACK.md` and `COMMITMENTS.md` to move, with their blocks of the
    body: the new texts by path, `out` filled with what moves and what stays."""
    texts: dict[str, str] = {}
    for name, kind, field, named_by in SPLIT_ROWS:
        path = root / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        lines = text.replace("\r\n", "\n").split("\n")
        front = _front(lines)
        meta = V.parse_front_matter(text.replace("\r\n", "\n"))[0]
        if front is None or not isinstance(meta, dict) or meta.get("artifact_type") != kind:
            continue
        rows = meta.get(field) if isinstance(meta.get(field), dict) else {}
        span = _key_span(lines, field, *front)
        read = _children(lines, span[0] + 1, span[1], False) if span else ([], None)
        stay = lambda key, why: out["stayed"].append({"what": kind, "key": key, "file": name,
                                                      "why": why})
        if read is None:
            for key in rows:
                stay(key, f"the rows of `{field}:` are not written as a block mapping, which "
                          "this tool moves line by line")
            continue
        if name in annotated:
            for key in rows:
                stay(key, f"an annotation names {name} as its `path`: a finding of a row moved "
                          "would change file, and the annotation would apply to nothing")
            continue
        blocks = {_key_of(lines[h]): (b, s) for h, b, s in read[0]}
        body_at = front[1] + 1
        candidates: dict[str, tuple[str, tuple[int, int] | None, str | None]] = {}
        prose: set[str] = set()
        for key, row in rows.items():
            names = [str(n) for n in V.as_list(row.get(named_by) if isinstance(row, dict)
                                               else None)]
            folders = sorted(B.product_folders(names[0], arts)) if len(names) == 1 else []
            folder = folders[0] if len(folders) == 1 else None
            if len(names) != 1 or names[0] in RESERVED_NAMES:
                stay(key, f"its `{named_by}` names " + (
                    "no product" if not names else f"`[{names[0]}]`, not one product"
                    if names[0] in RESERVED_NAMES else "more than one product"))
            elif folder is None or not (root / "products" / folder).is_dir():
                stay(key, f"`{names[0]}` gives " + (f"the folders {', '.join(folders)}"
                                                    if len(folders) > 1 else
                                                    f"no folder products/{names[0]}/")
                     + ": a name is moved only where it gives one folder under products/")
            elif str(key) not in blocks:
                stay(key, "its key is not written on a line of its own")
            else:
                candidates[str(key)] = (folder, None, None)
        # The products' files as they are, and the keys they hold.
        theirs: dict[str, tuple[list[str] | None, dict]] = {}
        for folder in sorted({f for f, _, _ in candidates.values()}):
            there = root / "products" / folder / name
            if not there.exists():
                theirs[folder] = (None, {})
                continue
            other = there.read_text(encoding="utf-8").replace("\r\n", "\n")
            other_meta = V.parse_front_matter(other)[0]
            ok = isinstance(other_meta, dict) and other_meta.get("artifact_type") == kind \
                and _front(other.split("\n")) is not None
            theirs[folder] = (other.split("\n") if ok else [], other_meta if ok else {})
        for key in list(candidates):
            folder = candidates[key][0]
            have_lines, have_meta = theirs[folder]
            rel = f"products/{folder}/{name}"
            if have_lines == []:
                stay(key, f"{rel} does not read as a {kind} whose front matter this tool edits")
                del candidates[key]
            elif key in (have_meta.get(field) or {}):
                stay(key, f"it is in {rel} already: a `REG017` to settle by hand")
                del candidates[key]
        # A commitment goes with its block of the body: its heading and the table under it.
        if kind == "commitments":
            heading_rx = lambda key: re.compile(rf"^###\s+{re.escape(key)}(?![\w-])")
            for key in list(candidates):
                at = next((n for n in range(body_at, len(lines))
                           if heading_rx(key).match(lines[n])), None)
                table = next((n for n in range(at + 1, len(lines)) if lines[n].strip()),
                             None) if at is not None else None
                if at is None or table is None or not lines[table].lstrip().startswith("|"):
                    stay(key, "no `### " + key + "` heading in the body" if at is None else
                         f"its heading `{lines[at].strip()}` is not followed by its table")
                    del candidates[key]
                    continue
                stop = table
                while stop < len(lines) and lines[stop].lstrip().startswith("|"):
                    stop += 1
                section = next((lines[n] for n in range(at - 1, body_at - 1, -1)
                                if lines[n].startswith("## ")), None)
                candidates[key] = (candidates[key][0], (at, stop), section)
                after = next((n for n in range(stop, len(lines))
                              if lines[n].startswith("#")), len(lines))
                if any(x.strip() for x in lines[stop:after]):
                    prose.add(key)
        if kind == "operational-stack" and candidates and len(candidates) == len(rows):
            for key in candidates:
                stay(key, "every row of the root's `stack:` would leave it, and an empty "
                          "`stack:` does not validate (`FM002`): the root keeps them")
            candidates = {}
        # Each product's file, as it is with the rows added, or created.
        made_files: dict[str, list[str]] = {}
        for folder in sorted({c[0] for c in candidates.values()}):
            mine = [k for k, c in candidates.items() if c[0] == folder]
            rel = f"products/{folder}/{name}"
            fm_blocks = [lines[slice(*blocks[k])] for k in mine]
            have_lines = theirs[folder][0]
            if have_lines is None:
                made = _created(lines, front, field, fm_blocks, read[1], kind, registry, stamp)
            else:
                made = _put_children(have_lines, 1, _front(have_lines)[1], field, fm_blocks,
                                     read[1] or 2)
            if made is None:
                for k in mine:
                    stay(k, f"the `{field}:` of {rel} is not written as a block mapping")
                    del candidates[k]
                continue
            if kind == "commitments":
                made = _sections_added(made, [(candidates[k][2],
                                               lines[slice(*candidates[k][1])]) for k in mine])
            made_files[rel] = made
        if not candidates:
            continue
        # The root without the rows and their blocks of the body.
        gone: set[int] = set()
        for key, (_, block, _) in candidates.items():
            gone |= set(range(*blocks[key]))
            if block:
                gone |= set(range(*block))
        new_root = _without(lines, gone)
        left = _key_span(new_root, field, *_front(new_root))
        if left and not _children(new_root, left[0] + 1, left[1], False)[0]:
            new_root[left[0]] = f"{field}: {{}}"
        texts[name] = "\n".join(new_root)
        for rel, made in made_files.items():
            texts[rel] = "\n".join(made)
        for key, (folder, _, _) in candidates.items():
            rel = f"products/{folder}/{name}"
            out["moved"].append({"what": kind, "key": key, "from": name, "to": rel})
            if kind == "operational-stack":
                out["by_hand"].append({"what": kind, "key": key, "file": name, "to": rel,
                                       "why": "its row of the tables of the body, which have "
                                              "no cell with the key, in the same join"})
            if key in prose:
                out["left"].append({"what": kind, "key": key, "file": name,
                                    "why": "the text between its table and the next heading "
                                           "stays in the root's file"})
    return texts


def _without(lines: list[str], gone: set[int]) -> list[str]:
    """`lines` without those of `gone`; where a run taken out leaves two blank lines side by
    side, one of them. The rest of the text as it was."""
    out: list[str] = []
    seam = False
    for n, x in enumerate(lines):
        if n in gone:
            seam = True
            continue
        if seam and not x.strip() and out and not out[-1].strip():
            continue
        seam = False
        out.append(x)
    return out


def _created(lines: list[str], front: tuple[int, int], field: str, blocks: list[list[str]],
             indent: int | None, kind: str, registry: dict, stamp: str) -> list[str]:
    """A product's file the split creates, from the root's: the keys of `SPLIT_KEEPS` as the
    root writes them, `created` now, the rows; the title of the body, and for a stack the
    markers of its sections with their headings."""
    top = _children(lines, front[0], front[1], False)
    keys = {_key_of(lines[h]): lines[h:s] for h, _, s in (top[0] if top else [])}
    fm = [x for k in SPLIT_KEEPS if k in keys for x in keys[k]]
    fm += [f"created: {stamp}", f"{field}:"] + _shifted(blocks, indent or 2)
    body = lines[front[1] + 1:]
    title = next((x for x in body if x.startswith("# ")), None)
    made = ["---", *fm, "---", ""] + ([title, ""] if title else [])
    if kind == "operational-stack":
        wanted = (registry.get("types", {}).get(kind) or {}).get("sections") or []
        for sid in wanted:
            at = next((n for n, x in enumerate(body)
                       if re.match(rf"^<!--\s*section:\s*{re.escape(sid)}\s*-->\s*$", x)), None)
            heading = next((x for x in body[at + 1:] if x.strip()), None) \
                if at is not None else None
            if at is not None and heading and heading.startswith("#"):
                made += [body[at], heading, ""]
    return made


def _sections_added(made: list[str], blocks: list[tuple[str | None, list[str]]]) -> list[str]:
    """A commitments file with each block of the body moved, under the level-two heading it
    stood under in the root's: at the end of that section where the file has it, else the
    heading and the block at the end of the file."""
    out = list(made)
    while out and not out[-1].strip():
        out.pop()
    for section, block in blocks:
        at = next((n for n, x in enumerate(out) if section and x == section), None)
        if at is None:
            out += ([""] + [section] if section else []) + [""] + block
            continue
        end = next((n for n in range(at + 1, len(out)) if out[n].startswith(("## ", "# "))),
                   len(out))
        while end > at + 1 and not out[end - 1].strip():
            end -= 1
        out[end:end] = [""] + block
    return out + [""]


def _split_annotations(root: Path, B, side, rows_before: list[dict], out: dict) -> dict:
    """The root's annotations to move to the products' files, by `annotation_home`: the new
    texts by path, `out` filled. The move is on the text, an entry of `expected:` whole with the
    comments right above it, so that a block `>` and a comment stay as they were."""
    path = root / ANNOTATIONS_REL
    if not path.is_file():
        return {}
    lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    span = _key_span(lines, "expected", 0, len(lines))
    read = _children(lines, span[0] + 1, span[1], True) if span else ([], None)
    root_rows = [r for r in rows_before if r.get("file") == ANNOTATIONS_REL]
    stay = lambda key, why: out["stayed"].append({"what": "annotation", "key": key,
                                                  "file": ANNOTATIONS_REL, "why": why})
    label = lambda r: f"{r.get('code')} {r.get('path')}"
    if _key_span(lines, "require_all", 0, len(lines)):
        stay("require_all", "the root's alone: a product's file holds `expected` alone")
    if read is None or (read[0] and lines[span[0]].split(":", 1)[1].split("#", 1)[0].strip()) \
            or len(read[0]) != len(root_rows):
        for r in root_rows:
            stay(label(r), "`expected:` is not written as a block list, one entry for each "
                           "annotation, which this tool moves line by line")
        return {}
    moving: dict[str, list[int]] = {}
    for k, r in enumerate(root_rows):
        home = B.annotation_home(str(r.get("path") or ""), side)
        if home == B.ANNOTATIONS:
            stay(label(r), "its home is the root's (`annotation_home`): a path outside a "
                           "product's folder -- an initiative and `_meta/corpus/<p>/` among "
                           "them --, or a decision of several products, of every one, of none, "
                           "of the platform, or that does not read")
            continue
        folder = home.split("/")[1]
        if not (root / "products" / folder).is_dir():
            stay(label(r), f"no folder products/{folder}/ on the disk")
            continue
        moving.setdefault(home, []).append(k)
    texts: dict[str, str] = {}
    gone: set[int] = set()
    for home, ks in sorted(moving.items()):
        blocks = [lines[read[0][k][1]:read[0][k][2]] for k in ks]
        there = root / home
        have = there.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n") \
            if there.is_file() else None
        if have is None:
            made = ["expected:"] + [x for b in blocks for x in b]
        else:
            made = _put_children(have, 0, len(have), "expected", blocks, read[1] or 2)
        if made is None:
            for k in ks:
                stay(label(root_rows[k]), f"the `expected:` of {home} is not written as a block "
                                          "list")
            continue
        texts[home] = "\n".join(made)
        for k in ks:
            gone |= set(range(read[0][k][1], read[0][k][2]))
            out["moved"].append({"what": "annotation", "key": label(root_rows[k]),
                                 "from": ANNOTATIONS_REL, "to": home})
    if gone:
        left = _without(lines, gone)
        if not _children(left, span[0] + 1, _key_span(left, "expected", 0, len(left))[1],
                         True)[0]:
            left[span[0]] = "expected: []"
        texts[ANNOTATIONS_REL] = "\n".join(left)
    return texts


def _split_policy(root: Path, B, out: dict) -> tuple[dict, dict, dict]:
    """The blocks of the root's policy whose key is a change of `products/<f>/changes/`, moved to
    `products/<f>/contribution-policy.json`: the new texts by path, `out` filled; and the policy
    before and after, read as `merge_policy` reads them, for the check."""
    path = root / POLICY_REL
    if not path.is_file():
        return {}, {}, {}
    stay = lambda key, why: out["stayed"].append({"what": "mandate", "key": key,
                                                  "file": POLICY_REL, "why": why})
    try:
        data = B.read_json(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("mandates", {}), dict):
        out["stayed"].append({"what": "mandate", "key": "", "file": POLICY_REL,
                              "why": "it does not read as a JSON object whose `mandates` is a "
                                     "mapping"})
        return {}, {}, {}
    files: dict = {}
    for f in sorted((root / "products").glob(f"*/{PRODUCT_POLICY}")) \
            if (root / "products").is_dir() else []:
        try:
            files[f.parent.name] = B.read_json(f.read_text(encoding="utf-8"))
        except (ValueError, UnicodeError):
            files[f.parent.name] = None
    before = (data, dict(files))
    mandates = dict(data.get("mandates") or {})
    after_files = {k: (dict(v_, mandates=dict(v_.get("mandates") or {}))
                       if isinstance(v_, dict) and isinstance(v_.get("mandates", {}), dict)
                       else None) for k, v_ in files.items()}
    moved: dict[str, list[str]] = {}
    for key in list(mandates):
        parts = str(key).split("/")
        folder = parts[1] if len(parts) >= 4 and parts[0] == "products" \
            and parts[2] == "changes" and parts[1] not in ("", ".", "..") else None
        if folder is None:
            stay(key, "its key is not a change of a product's `changes/`")
            continue
        rel = f"products/{folder}/{PRODUCT_POLICY}"
        if not (root / "products" / folder).is_dir():
            stay(key, f"no folder products/{folder}/ on the disk")
            continue
        theirs = after_files.get(folder, {})
        if theirs is None:
            stay(key, f"{rel} does not read as a JSON object whose `mandates` is a mapping")
            continue
        if key in theirs.get("mandates", {}):
            stay(key, f"it is in {rel} already: a `CHG006` to settle by hand")
            continue
        if folder not in after_files:
            after_files[folder] = ({"schema": data["schema"]} if "schema" in data else {}) \
                | {"mandates": {}}
        after_files[folder]["mandates"][key] = mandates.pop(key)
        moved.setdefault(folder, []).append(key)
    if not moved:
        return {}, {}, {}
    after_root = dict(data, mandates=mandates)
    texts = {POLICY_REL: json.dumps(after_root, indent=2, ensure_ascii=False) + "\n"}
    for folder, keys in moved.items():
        rel = f"products/{folder}/{PRODUCT_POLICY}"
        texts[rel] = json.dumps(after_files[folder], indent=2, ensure_ascii=False) + "\n"
        out["moved"] += [{"what": "mandate", "key": k, "from": POLICY_REL, "to": rel}
                         for k in keys]
    return texts, before, (after_root, after_files)


def split(root: Path, framework: Path, apply: bool) -> dict:
    """`--split`, and with `apply` its writing: the report's `split`, and its problems."""
    out = {"moved": [], "stayed": [], "by_hand": [], "left": [], "written": []}
    report = {"project": str(root), "split": out, "problems": []}
    try:
        V = _framework_validator(framework)
        B = _framework_module(framework, "branches")
    except (OSError, ImportError, SyntaxError, AttributeError) as e:
        report["problems"].append(f"could not load the validator of {framework}: {e}")
        return report
    if not all(hasattr(V, n) for n in SPLIT_SINCE) or not hasattr(B, "annotation_home"):
        report["problems"].append(f"{framework} has no split of the root by product: it comes "
                                  "with 4.16.0. Point `--framework` at a checkout of 4.16.0 or "
                                  "later.")
        return report
    try:
        project = V.load_project(root)
        registry = read_yaml((framework / REGISTRY_REL).read_text(encoding="utf-8"))
        if not all(V.rules_hold(project, getattr(V, n)) for n in SPLIT_SINCE):
            report["problems"].append(
                f"not split, and nothing written: {root / 'framework.yaml'} pins "
                f"{project.get('framework_version')}, and what a product keeps in its folder "
                f"is read from {getattr(V, 'ROWS_SPLIT_SINCE')} pinned: adopt "
                f"{getattr(V, 'ROWS_SPLIT_SINCE')} first, with `--adopt`, then split.")
            return report
        arts = V.discover(root, V.load_scan(registry, project), registry, V.Report({}))
        side = B.disk_side(root, arts)
        rows_before = V.load_annotations(root, True)[0]
    except SystemExit as e:
        report["problems"].append(f"not split, and nothing written: {e}")
        return report
    stamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    texts: dict[str, str] = {}
    policy_texts, before, after = _split_policy(root, B, out)
    texts.update(policy_texts)
    texts.update(_split_annotations(root, B, side, rows_before, out))
    annotated = {str(r.get("path")) for r in rows_before}
    texts.update(_split_rows(root, V, B, registry, arts, annotated, stamp, out))
    texts = {rel: text if text.endswith("\n") else text + "\n" for rel, text in texts.items()}
    problem = _split_unchanged(root, V, B, texts, before, after, rows_before, side, out)
    if problem:
        report["problems"].append(f"not split, and nothing written: {problem}")
        return report
    if not apply or not texts:
        return report
    dirty = git(["status", "--porcelain", "--untracked-files=all", "--", *sorted(texts)], root)
    if dirty.returncode == 0 and dirty.stdout.strip():
        names = sorted({line[3:] for line in dirty.stdout.splitlines() if len(line) > 3})
        report["problems"].append(
            f"not split, and nothing written: {', '.join(names)} -- among the files the split "
            "writes -- have changes that are not committed. Commit them, or set them aside, and "
            "split again: what the split writes has to be a change of its own, for a person to "
            "reread and attest.")
        return report
    problem = _write_all(root, texts)
    if problem:
        report["problems"].append(problem)
    else:
        out["written"] = sorted(texts)
    return report


def _split_unchanged(root: Path, V, B, texts: dict, before, after, rows_before: list[dict],
                     side, out: dict) -> str | None:
    """Why the texts of the split would not read as what they replace, or None: the policy
    `merge_policy` reads -- the same `mandates`, no problem that was not there --, the
    annotations `load_annotations` reads -- the same rows, each moved one in the file
    `annotation_home` gives it --, the union of the rows of each register, each commitment moved
    with its heading in the body of its new file."""
    if after:
        old, old_problems = B.merge_policy(*before)
        new, new_problems = B.merge_policy(*after)
        if new.get("mandates") != old.get("mandates") or set(new_problems) - set(old_problems):
            return "the policy, read as its readers read it, would not be the same"
    moved = {(m["key"], m["to"]) for m in out["moved"] if m["what"] == "annotation"}
    if moved:
        with tempfile.TemporaryDirectory(prefix=_temporary().prefix("annotations")) as tmp:
            copy = Path(tmp)
            for f, rel in annotation_files(root):
                if f.is_file():
                    (copy / rel).parent.mkdir(parents=True, exist_ok=True)
                    (copy / rel).write_bytes(f.read_bytes())
            for rel, text in texts.items():
                if rel == ANNOTATIONS_REL or rel.endswith("/" + PRODUCT_ANNOTATIONS):
                    (copy / rel).parent.mkdir(parents=True, exist_ok=True)
                    (copy / rel).write_text(text, encoding="utf-8")
            try:
                rows_after = V.load_annotations(copy, True)[0]
            except SystemExit as e:
                return f"the annotations would not read: {e}"
        key = lambda r: json.dumps({k: v for k, v in r.items() if k != "file"}, sort_keys=True,
                                   default=str)
        if sorted(map(key, rows_before)) != sorted(map(key, rows_after)):
            return "the annotations, read as the validator reads them, would not be the same"
        for r in rows_after:
            if (f"{r.get('code')} {r.get('path')}", r.get("file")) in moved \
                    and B.annotation_home(str(r.get("path")), side) != r.get("file"):
                return f"the annotation {r.get('code')} {r.get('path')} would not be in its file"
    for name, _, field, _ in SPLIT_ROWS:
        changed = sorted(rel for rel in texts if rel == name or rel.endswith("/" + name))
        if not changed:
            continue
        union = {}
        for when in ("before", "after"):
            rows = []
            for rel in changed:
                text = texts[rel] if when == "after" else (
                    (root / rel).read_text(encoding="utf-8") if (root / rel).is_file() else "")
                meta = V.parse_front_matter(text.replace("\r\n", "\n"))[0] if text else {}
                if not isinstance(meta, dict):
                    return f"the front matter of {rel} would not read"
                rows += sorted(json.dumps([k, v], sort_keys=True, default=str)
                               for k, v in (meta.get(field) or {}).items())
            union[when] = sorted(rows)
        if union["before"] != union["after"]:
            return f"the rows of {name}, taken together, would not be the same"
        for m in out["moved"]:
            if m["from"] == name and name == "COMMITMENTS.md" and not re.search(
                    rf"(?m)^###\s+{re.escape(m['key'])}(?![\w-])",
                    texts[m["to"]].split("\n---", 1)[-1]):
                return f"{m['key']} would have no heading in the body of {m['to']}"
    return None


def _write_all(root: Path, texts: dict) -> str | None:
    """Every file of `texts` written, or none: each beside, as `<file>.migrate`, then moved over;
    at an error, what was replaced goes back, what was created goes, and no `.migrate` stays,
    the one being written when it came among them. What cannot be put back is named."""
    done: list[tuple[Path, bytes | None]] = []
    staged = None
    try:
        for rel, text in sorted(texts.items()):
            path = root / rel
            was = path.read_bytes() if path.exists() else None
            if was is not None and b"\r\n" in was:      # the file's line endings stay the file's
                text = text.replace("\r\n", "\n").replace("\n", "\r\n")
            staged = path.with_name(path.name + ".migrate")
            staged.write_bytes(text.encode("utf-8"))
            done.append((path, was))
            os.replace(staged, path)
            staged = None
    except OSError as e:
        stuck: list[str] = []
        if staged is not None and staged.exists():
            try:
                staged.unlink()
            except OSError:
                stuck.append(str(staged.relative_to(root)))
        for path, was in reversed(done):
            try:
                path.with_name(path.name + ".migrate").unlink(missing_ok=True)
                if was is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(was)
            except OSError:
                stuck.append(str(path.relative_to(root)))
        if stuck:
            return (f"not split: a file could not be written ({e}), and {', '.join(stuck)} could "
                    "not be put back: none had a change that was not committed, so `git checkout "
                    "-- <file>` gives back one the split replaced, and one it created, or a "
                    "`.migrate`, goes by hand.")
        return (f"not split: a file could not be written ({e}); the files written before it "
                "were put back as they were, and those created removed.")
    return None


def print_split(report: dict, apply: bool) -> None:
    out = report.get("split") or {}
    print(f"Project:   {report['project']}")
    for p in report["problems"]:
        print(f"\n! {p}")
    for key, label, why in (
            ("moved", "MOVED", "to the file of its product"),
            ("stayed", "STAYED", "at the root, each with why"),
            ("by_hand", "BY HAND", "in the same join: the rows of the tables of STACK.md's body"),
            ("left", "TEXT LEFT", "in the root's file, after a commitment moved")):
        group = out.get(key) or []
        if not group:
            continue
        print(f"\n-- {label} ({len(group)}) " + "-" * 20)
        print(f"   {why}")
        for e in group:
            print(f"   [{e['what']}] {e['key'] or '(the file)'}  "
                  + (f"{e['from']} -> {e['to']}" if key == "moved" else
                     f"{e['file']}" + (f" -> {e['to']}" if e.get("to") else "")
                     + f": {e['why']}"))
    if report["problems"]:
        print()
        return
    if out.get("written"):
        print(f"\nWritten: {', '.join(out['written'])}. In the additive mode, commit them on the "
              "branch of a join that holds everything -- the split writes `.framework/` --; "
              "outside it, as any other change. The living documents changed are reread and "
              "attested as any other.")
    elif not out.get("moved"):
        print("\nNothing to move.")
    elif not apply:
        print("\nNothing written: `--split --apply` writes it, all or nothing.")
    print()


def verdict(report: dict) -> int:
    """0 when there is nothing left to do, 1 when there is.

    An adopted migration is nothing left to do even though it reported findings a moment
    ago: they were the reason to run it.
    """
    if report["problems"]:
        return 1
    if report.get("adopted"):
        return 0
    if any(e["action"] in ("add", "update")
           for e in (report.get("agents") or {}).get("sections", [])):
        return 1
    if report["up_to_date"]:
        return 0
    return 1 if report["new"] or report["version_line"] or report["problems"] else 0


def main() -> int:
    # What it does, writes and leaves next, in `--help` (4.20.0): at most ten lines.
    ap = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter,
                                 description="""\
Compares a project against two versions of the framework: the one it pins and --framework's,
each validator run on it, the findings split into already there, new, gone and accepted.
--split, after an adoption, says what of the root is of one product alone; --agents-report,
each paragraph of the project's own sections of AGENTS.md with its class and its evidence.
Writes: nothing, but --adopt -- framework_version in framework.yaml and the framework's sections
of AGENTS.md -- and --split --apply, which moves what it said.
Then: repair or annotate what is new; `--adopt` once nothing new is left; commit; at a join, in the
additive mode.""")
    ap.add_argument("--root", default=".", type=Path, help="the project, not the framework")
    ap.add_argument("--framework", default=FRAMEWORK, type=Path,
                    help="the framework checkout to migrate towards")
    ap.add_argument("--from", dest="from_version",
                    help="override the version in the project's framework.yaml")
    previous = ap.add_mutually_exclusive_group()
    previous.add_argument("--from-framework", type=Path,
                          help="trusted complete previous export/checkout; version checked, commit provenance not authenticated")
    previous.add_argument("--from-commit", help="exact previous framework Git commit; overrides the project pin")
    ap.add_argument("--adopt", action="store_true",
                    help="write the new framework_version into the project, and the "
                         "framework's sections of its AGENTS.md")
    ap.add_argument("--replace-section", action="append", default=[], metavar="ID",
                    help="with --adopt: put the template's text in place of a section of "
                         "AGENTS.md the report lists as left (edited, or copied by hand)")
    ap.add_argument("--split", action="store_true",
                    help="from 4.16.0 pinned: say what of the root's policy, annotations, stack "
                         "and commitments is of one product alone and would move to its "
                         "folder, and why the rest stays; nothing written")
    ap.add_argument("--apply", action="store_true",
                    help="with --split: write it, all or nothing")
    ap.add_argument("--agents-report", action="store_true",
                    help="from 4.20.0: each paragraph of the project's own sections of AGENTS.md "
                         "-- framework, history or project, with the evidence -- and what the "
                         "file measures without the first two; nothing written")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root, framework = args.root.resolve(), args.framework.resolve()
    # Both are checked before anything is read, and they are checked apart: pointed at a
    # project that is not there, this reported "declares no framework_version" about a
    # `framework.yaml` inside a directory that does not exist, which sends somebody to write
    # a line into a file they cannot open.
    if not root.is_dir():
        sys.exit(f"{root}: no such directory. `--root` is the project being migrated.")
    if not (framework / REGISTRY_REL).exists():
        sys.exit(f"{framework}: no {REGISTRY_REL} here, so this is not a checkout of the "
                 "framework. `--framework` is the definition, `--root` is the project.")
    # In Codex, what writes wants the guard's mark of the session (the plugin's 4.23.0,
    # `hooks/harness.py`): `--adopt` and `--split --apply`, read by this checkout's validator.
    if not args.agents_report and (args.adopt or (args.split and args.apply)):
        why = _framework_validator(FRAMEWORK).guard_mark_refusal(
            "`migrate.py --adopt`" if args.adopt else "`migrate.py --split --apply`")
        if why:
            sys.exit(f"framework-data-ai: {why}")
    # THE SPLIT IS A COMMAND OF ITS OWN, after the adoption: it reads the project by the version
    # it pins, which has to be the one that brings it, and compares no validators.
    # THE REPORT ON `AGENTS.md` IS A COMMAND OF ITS OWN TOO: it reads the file and writes nothing.
    if args.agents_report:
        if args.adopt or args.split or args.apply or args.replace_section:
            report = {"project": str(root), "agents": AGENTS_REL, "sections": [],
                      "problems": ["nothing read, and nothing written: `--agents-report` goes "
                                   "alone, after `--adopt`."]}
        else:
            report = agents_report(root, framework)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print_agents_report(report)
        return 1 if report["problems"] else 0
    if args.apply and not args.split:
        sys.exit("--apply goes with --split: `--split` says what would move, `--split --apply` "
                 "writes it.")
    if args.split:
        if args.adopt or args.replace_section:
            report = {"project": str(root), "split": {"moved": [], "stayed": [], "by_hand": [],
                                                      "left": [], "written": []},
                      "problems": ["not split, and nothing written: `--split` goes alone. "
                                   "Adopt first, with `--adopt`, commit, then split, in a "
                                   "command of its own."]}
        else:
            report = split(root, framework, args.apply)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print_split(report, args.apply)
        return 1 if report["problems"] else 0
    say_if_the_checkout_moved(root, framework)

    registry = (framework / REGISTRY_REL).read_text(encoding="utf-8")
    current = registry_version(registry)
    declared, cfg, unreadable = declared_version(root)
    declared = args.from_version or declared
    compare_explicitly = bool(args.from_framework or args.from_commit)
    if not unreadable and not args.from_version and cfg.exists():
        settings = read_yaml(cfg.read_text(encoding="utf-8"))
        pin = settings.get("framework_commit") if isinstance(settings, dict) else None
        if pin is not None:
            head = git(["rev-parse", "HEAD"], framework)
            compare_explicitly |= (not isinstance(pin, str) or not COMMIT.fullmatch(pin)
                                   or head.returncode != 0 or not head.stdout.strip().lower().startswith(pin.lower()))

    report = {"project": str(root), "declared": declared, "current": current,
              "up_to_date": False, "notes": [], "already_there": [], "new": [], "gone": [],
              "version_line": [], "accepted": [], "problems": [], "new_checks": [],
              "over_cap": []}
    old_template = None

    if unreadable and not args.from_version:
        report["problems"].append(unreadable)
    elif declared is None:
        report["problems"].append(
            f"{cfg} declares no `framework_version`, so there is no version to migrate "
            "from. That is `FW002`, and the repair is to write the number the project has "
            "actually been validating against -- not today's, unless it really is.")
    elif semver(declared) is None:
        report["problems"].append(
            f"the project declares {declared!r}, which is not three numbers separated by "
            "dots. `2` and `1.1` are a whole number and a decimal to YAML, and neither "
            "compares with a version. Quote it, or complete it.")
    elif semver(declared) == semver(current) and not compare_explicitly:
        # Not a problem, and the distinction is the exit code. A repository already on the
        # current version is the state every repository is supposed to end up in, and a tool
        # that returns 1 for it cannot be put in a pipeline: the run that says "nothing to
        # do" and the run that says "the history is shallow and I could not compare" would
        # be indistinguishable to whoever wired it up. A section of `AGENTS.md` still to
        # write is something to do, and `verdict` says so: still not a failure to compare.
        report["up_to_date"] = True
    elif semver(declared) > semver(current):
        report["problems"].append(
            f"the project declares {declared} and this checkout is {current}: it is ahead "
            "of the framework it is being pointed at, which usually means `--framework` "
            "points at a stale checkout.")

    if declared and semver(declared) and (semver(declared) < (semver(current) or (0, 0, 0))
            or (semver(declared) == semver(current) and compare_explicitly)):
        lo, hi = semver(declared), semver(current)
        for frm, to, prose in migration_notes(registry):
            if semver(to) and lo < semver(to) <= hi:
                report["notes"].append({"from": frm, "to": to, "note": prose})

        try:
            with previous_framework(args, declared, root, framework) as (old_tree, origin):
                report["previous_source"] = origin
                before, now = (catalog(t) for t in (old_tree, framework))
                if before is not None and now is not None:
                    report["new_checks"] = new_checks(before, now)
                if (old_tree / TEMPLATE_REL).is_file():
                    old_template = (old_tree / TEMPLATE_REL).read_text(encoding="utf-8")
                # The new validator reads by the rules of the version of arrival: the rules a
                # version brings follow the version a project declares, and read with the one
                # still declared, what the move asks of the documents would show only after
                # `--adopt` had written the number.
                with compared_tree(root) as (tree, at, env):
                    old = findings(old_tree / VALIDATE_REL, tree, env=env)
                    new = findings(framework / VALIDATE_REL, tree, rules_version=current,
                                   env=env)
                    # In the additive mode, on the commit both validators read: what an
                    # approved change waited for through an increment's `requires` alone. A
                    # problem of its own, so that it names the to-do and not the validators,
                    # and the findings already read stay in the report.
                    if at:
                        try:
                            report["lost_waits"] = lost_waits(framework, tree, at, declared,
                                                              current, env)
                        except (RuntimeError, OSError, ValueError) as e:
                            report["problems"].append(str(e))
                if at:
                    report["compared_at"] = at[:12]
                    report["not_read"] = uncommitted(root)
                if origin.get("commit"):
                    report["commit"] = origin["commit"][:12]
                # The annotations on a code the move retires, read from the file: filed under
                # NEW unless one of the two validators already reported the same.
                said = {annotated(f) for f in (*old.values(), *new.values())}
                report["new"].extend(f for f in retired_annotations(root, framework)
                                     if annotated(f) not in said)
                # The pins on codes the move retires. Not a finding of either validator: the
                # old one applied the line, the new one ignores it and says so on stderr. It
                # is filed here, under GONE, because that is what the move does to it.
                report["gone"].extend(retired_pins(root, framework))
                for k in sorted(set(old) | set(new)):
                    f = new.get(k) or old[k]
                    # `FW001` and `FW002` are about the number this tool exists to move.
                    # They are new by construction on every migration, and what clears
                    # them is `--adopt` rather than an edit to any document -- so filing
                    # them under "this is the migration work" told the reader to go and
                    # fix something, while `--adopt` was ignoring them. One of the two
                    # was lying, and it was the report.
                    # A FINDING THE PROJECT HAS EXAMINED AND LEFT STANDING IS NOT
                    # MIGRATION WORK, AND FILING IT AS SUCH IS WHAT DEADLOCKED THIS
                    # TOOL. `--adopt` refuses while NEW is non-empty, which is right:
                    # the number it writes is the claim that the migration is done. But
                    # what landed under NEW was every finding the new validator reports
                    # and the old one did not, including the ones that are defects of
                    # the validator itself -- and no amount of work on the documents
                    # removes those. A project that had finished the migration and
                    # written down why two findings stay could not say so, because
                    # there was nowhere for that to be written and nothing here to read
                    # it. There is now, and the guard keeps its meaning: it blocks on
                    # work outstanding, and an examined finding is not outstanding.
                    # AND THE SAME DEADLOCK RETURNS ONE LEVEL UP, THROUGH THE
                    # ANNOTATION. A repository that asks for `require_all` got an
                    # `AN003` for every unannotated warning -- including the `FW001` and
                    # `FW003` that exist only because this migration has not happened
                    # yet; since 4.12.0 those two are outside `require_all`, and the
                    # `AN003`s left are on `FW004`, a version line that is not three
                    # numbers, and `FW005`, a pin line that is a number or not a commit at
                    # all. Such an `AN003` is not in `ADOPT_CLEARS`, so it landed
                    # under NEW and refused the adoption that would have removed the
                    # finding it was reporting about. The only ways out were to annotate
                    # a finding that is about to vanish -- which the next run reports as `AN001`,
                    # obsolete -- or to stop asking for all annotations. Both punish the
                    # project for taking the framework seriously, which is the sentence
                    # written above about the pin, word for word. An annotation finding
                    # whose subject `--adopt` clears is cleared by `--adopt` too.
                    where = bucket_of(f, k, old, new)
                    entry = {"code": f["code"], "path": f["path"], "level": f["level"],
                             "message": f["message"]}
                    if where == "accepted":
                        entry["accepted"] = new[k]["accepted"]
                    report[where].append(entry)
        except (RuntimeError, OSError, ValueError, KeyError, yaml.YAMLError) as e:
            report["problems"].append(f"could not compare the {declared} and {current} validators: {e}")

    # Read whether or not the version moved: a project that declares an exchange after
    # adopting is owed the section as much as one that crosses the version adding it.
    if not report["problems"]:
        try:
            unknown = sorted(set(args.replace_section) - marked_ids(framework))
            if unknown:
                report["problems"].append(
                    f"--replace-section {', '.join(unknown)}: not a section the template "
                    f"marks as the framework's ({', '.join(sorted(marked_ids(framework)))})")
            report["agents"] = section_plan(root, framework, old_template,
                                            replace=set(args.replace_section))
            report["agents_cap"] = agents_cap(root, framework, report["agents"])
        except (OSError, UnicodeError, ImportError, AttributeError) as e:
            report["problems"].append(f"could not read {AGENTS_REL}, its template or the "
                                      f"framework's reading of the exchange: {e}")
    pending = [e for e in (report.get("agents") or {}).get("sections", [])
               if e["action"] in ("add", "update")]

    if args.adopt:
        if not report["problems"] and pending:
            problem = agents_dirty(root)
            if problem:
                report["problems"].append(problem)
        # IN THE ADDITIVE MODE WHAT IS ADOPTED IS WHAT WAS READ. The comparison read a
        # commit; a text no commit holds, which a rule of the version of arrival would report,
        # would show only after the number is written -- the failure reading with that version
        # exists to remove. As for `AGENTS.md` above: commit, or set aside, and adopt again.
        if not report["problems"] and report.get("not_read"):
            names = report["not_read"]
            report["problems"].append(
                f"not adopted, and nothing written: in the additive mode the comparison read "
                f"commit {report['compared_at']}, and {len(names)} file(s) have changes no "
                f"commit holds ({', '.join(names[:5])}{', ...' if len(names) > 5 else ''}). "
                "Commit them, or set them aside, and adopt again: what `--adopt` adopts has to "
                "be what it read.")
        if not report["problems"]:
            problem = adoption_problem(root, framework, current)
            if problem:
                report["problems"].append(problem)
        if report["new"]:
            report["problems"].append(
                "not adopted. `--adopt` writes the new number, which is the claim that the "
                "migration is done; do it after the findings under NEW are gone. A finding "
                "that is not going to go -- a defect of the validator, a state the project "
                "has examined and decided to keep -- belongs in "
                "`.framework/expected-findings.yaml` -- or, from 4.16.0 pinned, for what is "
                "under `products/<p>/` and for the decisions of `p` alone, in "
                "`products/<p>/expected-findings.yaml` -- with the reason and the event that "
                "clears it, and it stops counting as outstanding. That file is the honest "
                "path through this guard, and it exists so that writing the number by hand "
                "is not.")
        elif report["problems"]:
            if not any(p.startswith("not adopted") for p in report["problems"]):
                report["problems"].append("not adopted, and nothing written, for the reason "
                                          "above.")
        else:
            head = git(["rev-parse", "HEAD"], framework)
            top = git(["rev-parse", "--show-toplevel"], framework)
            commit = (head.stdout.strip() if head.returncode == 0 and top.returncode == 0
                      and Path(top.stdout.strip()).resolve() == framework else None)
            # Both or neither. The sections are prepared before the number is written and
            # written only once it is; if they cannot be, the number goes back to what it was.
            original = (root / AGENTS_REL).read_bytes().decode("utf-8") if pending else ""
            agents_text, written = (apply_sections(original.replace("\r\n", "\n"),
                                                   report["agents"])
                                    if pending else (None, []))
            if written and "\r\n" in original:   # the file's line endings stay the file's
                agents_text = agents_text.replace("\n", "\r\n")
            before = cfg.read_bytes() if cfg.exists() else None
            problem = adopt(cfg, current, commit,
                            drop=[p["code"] for p in retired_pins(root, framework)])
            if problem:
                report["problems"].append(problem)
            elif written:
                staged = root / (AGENTS_REL + ".migrate")
                try:
                    # Written beside and moved over: an interruption leaves the old file.
                    staged.write_bytes(agents_text.encode("utf-8"))
                    os.replace(staged, root / AGENTS_REL)
                    report["adopted"] = current
                    report["agents_written"] = written
                except OSError as e:
                    # The number first (4.20.0): the file beside was removed before it, and
                    # where that could not be done -- a folder of that name -- the run ended
                    # there with a Python error and the number stayed written.
                    if before is None:
                        cfg.unlink(missing_ok=True)
                    else:
                        cfg.write_bytes(before)
                    try:
                        staged.unlink(missing_ok=True)
                    except OSError:
                        pass
                    report["problems"].append(
                        f"not adopted, and nothing written: {AGENTS_REL} could not be written "
                        f"({e}), so {cfg.name} was put back as it was.")
            else:
                report["adopted"] = current

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return verdict(report)

    print(f"Project:   {root}")
    print(f"Declared:  {declared}")
    print(f"Framework: {current}" + (f"  (old validator from {report['commit']})"
                                     if report.get("commit") else ""))
    if report.get("compared_at"):
        unread = report.get("not_read") or []
        print(f"Compared:  commit {report['compared_at']}, in a worktree of its own, read by the "
              f"rules of {current}; " + (f"{len(unread)} file(s) with changes no commit holds "
                                         f"were not read: {', '.join(unread[:5])}"
                                         f"{', ...' if len(unread) > 5 else ''}" if unread
                                         else "nothing uncommitted"))
    if report["up_to_date"]:
        print(f"\nAlready on {current}: nothing to migrate"
              + (f", and {len(pending)} of the framework's sections of {AGENTS_REL} to write, "
                 "below: `--adopt`." if pending and not report.get("adopted") else "."))
    for p in report["problems"]:
        print(f"\n! {p}")
    if report["notes"]:
        print("\n-- WHAT MOVED " + "-" * 40)
        for n in report["notes"]:
            print(f"\n{n['note']}")
    if report["new_checks"]:
        print(f"\n-- CHECKS NEW SINCE {declared} ({len(report['new_checks'])}) " + "-" * 20)
        print("   in the catalog now and not in the declared version's; their findings, if "
              "any, are under NEW")
        for c in report["new_checks"]:
            print(f"   {c['code']}  {c['level']:<6} {c['title']}")
    for key, label, why in (
            ("new", "NEW: reported only by the new validator",
             "this is the migration work"),
            ("version_line", "THE VERSION LINE ITSELF",
             "not a document to repair: `--adopt` writes it, once NEW is empty"),
            ("already_there", "ALREADY THERE: reported by both",
             "documents to repair, unrelated to the version"),
            ("accepted", "EXAMINED AND LEFT STANDING",
             "annotated in the project, with why and what clears each one: `--adopt` does "
             "not block on these"),
            ("over_cap", "OVER THE CEILING",
             "a size, or an age, to bring down over time, or a known issue to close or correct "
             "after reading it again, not migration work: `--adopt` does not wait for it, and "
             "what `AGENTS.md` keeps over is below"),
            ("gone", "GONE: reported only by the old one",
             "cleared by the move, nothing to do")):
        group = report[key]
        if not group:
            continue
        print(f"\n-- {label} ({len(group)}) " + "-" * 20)
        print(f"   {why}")
        for f in group:
            print(f"   [{f['code']}] {f['path']}\n       {f['message'].splitlines()[0]}")
            if f.get("accepted"):
                print(f"       why it stays: {f['accepted']['reason']}")
                print(f"       cleared by:   {f['accepted']['clears_when']}")
    lost = report.get("lost_waits") or {}
    if lost:
        print(f"\n-- MANDATES THAT STOP WAITING ({len(lost)}) " + "-" * 20)
        print("   from 4.15.0 the `requires` of an increment composes it and orders nothing: what "
              "an approved change waited for through it alone, it keeps only in its own "
              "`depends_on`, written on the join's branch before `--adopt`. `--adopt` does not "
              "wait for the lines")
        for c, w in lost.items():
            print(f"   {c} {w['path']}")
            hotfix = w.get("depends_on") is None
            if w.get("lost"):
                print(f"       no longer waits for {', '.join(w['lost'])}")
                print("       a hotfix: the to-do reads no `depends_on` of a hotfix, and nothing "
                      "keeps this wait" if hotfix
                      else f"       to keep it: depends_on: [{', '.join(w['depends_on'])}]")
            if w.get("repairs"):
                n = len(w["repairs"])
                print(f"       {', '.join(w['repairs'])}: "
                      + ("from the move what this hotfix repairs, which it derives from"
                         if hotfix else
                         f"it derives from {'it' if n == 1 else 'them'} too, and left out of "
                         "the line becomes what it repairs"))
            if w.get("at_once"):
                one = len(w["at_once"]) == 1
                print(f"       {', '.join(w['at_once'])}: it derives from "
                      f"{'it' if one else 'them'}, and with no line written it is to do at once "
                      f"and repairs {'it' if one else 'them'} from the move")
    agents = report.get("agents")
    if agents and agents["sections"]:
        print(f"\n-- THE FRAMEWORK'S SECTIONS OF {AGENTS_REL} ({len(agents['sections'])}) "
              + "-" * 20)
        print("   `--adopt` writes ADD and UPDATE with the number; LEFT and SKIPPED are not "
              "written")
        for e in agents["sections"]:
            print(f"   {e['action'].upper():<8}{e['heading']}\n       {e.get('at') or e.get('why')}")
            if e.get("text") and not report.get("agents_written"):
                for line in e["text"].split("\n"):
                    print(f"       | {line}".rstrip())
    cap = report.get("agents_cap")
    if cap and cap["over"]:
        print(f"\n-- {AGENTS_REL} OVER THE CEILING, AS `--adopt` LEAVES IT " + "-" * 20)
        print(f"   {' and '.join(cap['over'])}. The framework's sections are short already; "
              "what the project keeps is the project's to shorten, or to move to a file read "
              "when it is needed")
        for s in sorted(cap["sections"], key=lambda s: -s["chars"]):
            print(f"   {s['chars']:>7}  {'framework' if s['framework'] else 'project  '}  "
                  f"{s['heading']}")
    for note in (agents or {}).get("notes", []):
        print(f"\n{AGENTS_REL}: {note}")
    if agents and not agents["exists"]:
        print(f"\n{AGENTS_REL}: not in the project, so no section of it is written. `start` "
              "creates it from the template.")
    if report.get("adopted"):
        print(f"\nAdopted: {cfg} now declares {report['adopted']}")
    if report.get("agents_written"):
        print(f"\n{AGENTS_REL}: written {', '.join(repr(h) for h in report['agents_written'])}. "
              "It is a living document. Commit it with framework.yaml, as the adoption; then a "
              "person rereads it and attests it, and the attestation is committed on its own: "
              "the session keeps the sentence with `skills/audit/scripts/attest.py --root "
              f"<project> {AGENTS_REL} --propose --scope \"...\"`, which prints the lot and "
              "its code, and "
              "the person runs `attest.py --all <code>` from the project's root, which commits "
              "it; the command for one document, `attest.py --root <project> "
              f"{AGENTS_REL} --scope \"...\"` and `attest.py --commit` after it, still works. "
              "Until then the validator reports the change: `LC006` once it is committed, "
              "`PR005` on a pull request.")
    print()
    return verdict(report)


if __name__ == "__main__":
    if {"--adopt", "--apply"} & set(sys.argv[1:]):
        _temporary().sweep()      # where it writes: what an interrupted command left (4.16.1)
    sys.exit(main())
