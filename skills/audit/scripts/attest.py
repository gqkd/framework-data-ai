#!/usr/bin/env python3
"""Attest a reading of a living document, as a person.

    python3 attest.py --root path/to/project products/atlas/PBR.md --scope "the whole file"
    python3 attest.py --root . OPEN.md --scope "the two entries of §3 changed today; not §1, §2 or §4"
    python3 attest.py --root . --commit
    python3 attest.py --root . products/atlas/PBR.md --propose --scope "the whole file"  # a run
    python3 attest.py --list                      # a run: the proposals, and the code of the lot
    python3 attest.py --all 3f9a1c2e              # the person: the lot of that code, one command
    python3 attest.py --clear                     # a run: the proposals of this copy forgotten

THE PROCEDURE IT BELONGS TO, IN THREE STEPS. Commit the content. Run this, once per document
you have reread, with one sentence per document saying what the reading covered. Commit the
attestations on their own: a commit that changes only `last_review` and `review_scope` is a
reading and not a change, and `LC006` steps over it. Several documents attested in one commit
are fine; what separates them is the sentence, not the minute.

`--commit` IS THE THIRD STEP, since 4.12.0. Alone, it commits the files whose only change from
`HEAD` is their attestation block, and nothing else -- a file that changes more is left out and
named, what is staged of other files stays staged --, with a message made of their paths and
their sentences, so that nobody writes it by hand. With a document and `--scope`, it attests
that one first. It writes no stamp of its own, and it checks nothing of who wrote the ones it
commits: that they are a person's holds because it is run once the person has attested.

WHAT IT WRITES, AND WHY THE INSTANT IS THE CLOCK'S. `last_review` becomes the moment this
runs, at the minute, with its offset (`2026-09-25 10:15 +02:00`): an instant and not a wall
clock reading, so that the validator compares instants wherever the tree is validated from.
It is not chosen and it is not the content commit's date. The link to the text that was read
is not in the value: it is the commit that will carry this attestation, whose parent is the
text as it stood, and `git blame` on the line finds both. The content commit is printed here so
that whoever commits knows what they are attesting, and it is not written into the document.
`review_scope` becomes the sentence given, as a plain scalar when it is short and safe and as a
folded block otherwise. Nothing else in the front matter moves: comments, order and spacing
stay where they were, because this edits lines and does not reserialise YAML.

WHAT IT REFUSES, WITH EXIT 2. A root outside any git repository, or a shallow one: the instant
written here is bound to the commit that will carry it, and there has to be a history for that
commit to enter. A document that is not `living`, or not tracked. An empty `--scope`, or the
sentence already in `review_scope`, which `LC008` would report as copied forward. And the one
that matters most: attested text in the working tree or in the index that differs from `HEAD`.
Attesting uncommitted content would bind the reading to a text that no commit holds yet, and
the commit that follows would carry both the change and the stamp, which `LC006` correctly
counts as a change. Commit the content first.

AN AGENT DOES NOT RUN THIS. The rule in `references/preamble.md` is that an agent proposes
`last_review` and never writes it, and this command is the way a person writes it. The
instant it produces is "already in the repository" only in the sense that a clock is: the
fact it records is that a named person finished reading, which no run can supply. A run that
has read a document lists it, prints the text the sentence covers, offers the sentence for
`review_scope`, and stops. `--commit`
alone, `--propose`, `--list` and `--clear` are the exceptions, and none of them writes a stamp:
the session that used to write that commit by hand runs `--commit`, once the person has attested
-- the script does not tell their stamp from anybody else's --, and `--propose`, `--list` and
`--clear` below.

ONE COMMAND FOR EVERY DOCUMENT, from the plugin's 4.17.0. A join that brings five to thirteen
documents asked for as many commands, each with two absolute paths and a sentence between
quotes, which broke when pasted. `--propose` is the run's, and writes no stamp either: with a
document and `--scope`, it makes every check an attestation would make, and keeps the sentence
with a fingerprint of the text it covers in this copy's git folder (`git rev-parse --git-path
framework-data-ai-attest.json`, one file per worktree, which no commit carries and removing the
worktree removes); a sentence another document of the same copy is proposed with is refused,
since `LC008` would report it shared. It prints the lot proposed so far, each document with its
sentence, and its code -- eight characters of the sha-256 of the documents, the sentences and the
fingerprints --, which `--list` prints again and writes nothing. `--all <code>` is the person's:
run from the documentation's root, or any folder of that copy, with the code and nothing else, it
attests the lot of that code, at one instant, each document with its sentence, and commits what
it stamped on their own -- no other stamp found written; one written and not committed on a
document of the lot it writes over --, or none: where the code is not the lot's of now -- a
proposal made or changed after the message the person read --, it prints the lot of now; where
one document would be refused, or its text changed after it was proposed, which binds the reading
to the text the proposal printed. It then says the living documents the branch changed since it
left the main line that it did not attest, and forgets what it attested. `--clear`, the run's
too, forgets every proposal of the copy, writing nothing else: a run begins each message that
proposes with it, so that the lot is the one in front of the person, and none stays refused on a
document nobody reads any more. The session gives the person the lot and the command with its
code in one message.

Requires the same environment as `validate.py`, whose helpers it uses.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shlex
import sys
import textwrap
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as v  # noqa: E402  (the validator's helpers, not its main)


PLAIN_SCALAR = re.compile(r"[A-Za-zÀ-ɏ][^:#]*")
# Words YAML reads as something other than a string, and would hand `LC008` as a boolean or
# a null: `review_scope: no` is an empty note to the validator. Written as a block instead.
YAML_WORDS = {"yes", "no", "true", "false", "on", "off", "null", "y", "n", "~"}
INLINE_COMMENT = re.compile(r"\s+#.*$")


def scope_lines(scope: str) -> list[str]:
    """`review_scope` as YAML lines: a plain scalar when that is safe, a folded block otherwise.

    A plain scalar cannot carry `: ` or ` #`, should not start with an indicator or a digit,
    and must not be a word YAML reads as a boolean or a null, so anything longer than a line,
    containing either, or spelled like one of those goes into `>-`, which folds the wrapped
    lines back into one sentence when read.
    """
    if (len(scope) <= 80 and PLAIN_SCALAR.fullmatch(scope)
            and scope.casefold() not in YAML_WORDS):
        return [f"review_scope: {scope}"]
    # Never at a hyphen nor inside a word: the block folds its lines back with a space, and
    # `cost-to-reverse` split there came back `cost- to-reverse`, a sentence that no longer
    # matched itself when proposed again.
    return ["review_scope: >-"] + ["  " + line for line in textwrap.wrap(
        scope, 88, break_on_hyphens=False, break_long_words=False)]


def rewrite(text: str, stamp: str, scope: str) -> str:
    """The document with its attestation block replaced, and nothing else moved.

    The block is found with the validator's own `attestation_spans`, so what this replaces is
    exactly what `LC006` will step over. A comment on the `last_review` line itself survives
    on the new line: it is text, and the command does not delete text.
    """
    lines = text.split("\n")
    lo, hi = v._front_matter_lines(text)
    if hi == 0:
        raise ValueError("no front matter")
    spans = v.attestation_spans(lines, lo, hi)
    review_at = next((s for s, e in spans if v.REVIEW_KEY.match(lines[s])), None)
    comment = ""
    if review_at is not None:
        m = INLINE_COMMENT.search(lines[review_at])
        comment = m.group(0) if m else ""
    new_block = [f"last_review: {stamp}{comment}"] + scope_lines(scope)
    if review_at is None:
        # No stamp yet (`LC001`): after `created`, or at the end of the front matter.
        created_at = next((i for i in range(lo, hi) if lines[i].startswith("created:")), None)
        at = created_at + 1 if created_at is not None else hi
        drop = {i for s, e in spans for i in range(s, e)}
        kept = [line for i, line in enumerate(lines) if i not in drop]
        at -= sum(1 for i in drop if i < at)
        kept[at:at] = new_block
        return "\n".join(kept)
    out: list[str] = []
    i = 0
    while i < len(lines):
        span = next(((s, e) for s, e in spans if s == i), None)
        if span is None:
            out.append(lines[i])
            i += 1
            continue
        if span[0] == review_at:
            out.extend(new_block)
        i = span[1]                      # the other key's block goes: it is rewritten here
    return "\n".join(out)


def content_commit(repo: v.Repository, rel: str) -> tuple[str, datetime, str] | None:
    """The newest commit that changed the attested text of `rel`, or brought the file in.

    Found by the walk `LC006` uses, so the commit named here is the one a finding would name.
    """
    change = v.last_text_change(repo, rel)
    if change is None:
        return None
    sha, when, kind = change
    return sha, when, {"born": "brought the file into the history",
                       "merge": "put two versions of it together (a merge)"}.get(
                           kind, "last changed its text")


def repository(root: Path) -> "v.Repository | None":
    """The history of `root`, read by the rules of the version it pins, as the validator reads
    the same tree: git's names as they are (`v.PLAIN_NAMES_SINCE`) -- a document with an accent in
    its name is otherwise one whose history this cannot find --, and a text's line endings as a
    file's (`v.LINE_ENDINGS_SINCE`) -- a document saved with Windows line endings otherwise
    differs from `HEAD` everywhere. Exits 2 on a shallow or unreadable history."""
    project = v.load_project(root)
    return v.Repository.open(root, plain=v.rules_hold(project, v.PLAIN_NAMES_SINCE),
                             endings=v.rules_hold(project, v.LINE_ENDINGS_SINCE))


def refuse_in_a_merge(root: Path) -> None:
    """NOT IN THE MIDDLE OF A MERGE. The stamp would be written into the merge commit, which
    records no reading: `LC006` counts what a merge produced as a change at the merge's own
    instant, so the reading would be reported as not done. Finish the merge, then attest."""
    merging = v._git(["rev-parse", "--verify", "-q", "MERGE_HEAD"], root)
    if merging is not None and merging.returncode == 0:
        v.refuse("a merge is in progress. Commit it first -- `work.py sync --continue`, or "
                 "`git commit` -- then reread and attest: a stamp written into a merge commit "
                 "is not a reading, because a merge records none.")


def attestations_only(root: Path, repo: v.Repository) -> tuple[list[tuple[str, str]], list[str]]:
    """The tracked files whose only change from `HEAD` is the attestation block, each with its
    `review_scope` sentence; and the changed files that change more, which are not committed.

    The working tree is what `git commit --only` takes, so it is what is read: a file whose
    text differs from `HEAD` anywhere outside the block is a change and not a reading, as
    `LC006` would count it, and stays out.

    `--relative`, OR A DOCUMENTATION IN A SUBFOLDER COMMITS NOTHING: git names the changed
    files from the top of the repository, and the paths read here, and given to the commit, are
    the project's, as `Repository.blob` takes them. A file that is not text is a change too."""
    changed = v._git(["diff", "--name-only", "-z", "--relative", "HEAD"], root, repo.plain)
    if changed is None or changed.returncode != 0:
        v.refuse("git could not say which files differ from HEAD. Nothing is committed.")
    readings: list[tuple[str, str]] = []
    others: list[str] = []
    for rel in sorted(r for r in changed.stdout.split("\0") if r):
        path = root / rel
        head = repo.blob("HEAD", rel)
        try:
            text = path.read_text(encoding="utf-8") if path.is_file() else None
        except (OSError, UnicodeDecodeError):
            text = None
        if head is None or text is None:
            others.append(rel)
            continue
        meta, _, err = v.parse_front_matter(text)
        same = v.split_attestation(text)[0] == v.split_attestation(head)[0]
        scope = " ".join(str((meta or {}).get("review_scope") or "").split())
        if err or meta is None or meta.get("lifecycle") != "living" or not same or not scope:
            others.append(rel)
            continue
        readings.append((rel, scope))
    return readings, others


def commit_attestations(root: Path, repo: v.Repository, only: set[str] | None = None,
                        kept: str = "") -> None:
    """Commit the attestations written and not committed, on their own, with a message made of
    their paths and sentences. Exit 2 when there is none: an empty commit records no reading.

    `only`, for `--all`: the documents it attested, and no other stamp found written -- what the
    person did not have in front of them is named and left for `--commit`. `kept`, what a refused
    commit leaves behind, said with the refusal."""
    readings, others = attestations_only(root, repo)
    aside = [rel for rel, _ in readings if only is not None and rel not in only]
    readings = [(rel, scope) for rel, scope in readings if only is None or rel in only]
    if not readings:
        v.refuse("no file differs from HEAD only in `last_review` and `review_scope`: there is no "
                 "attestation to commit. Attest first, one document at a time, then `--commit`."
                 + (f" Changed, and more than their attestation: {', '.join(others)}."
                    if others else ""))
    title = (f"Attest the reading of {readings[0][0]}" if len(readings) == 1
             else f"Attest the readings of {len(readings)} documents")
    body = "\n".join(f"- {rel}: {scope}" for rel, scope in readings)
    message = (f"{title}\n\n{body}\n\nOnly `last_review` and `review_scope` change: a reading, "
               "not a change.\n")
    r = v._git(["commit", "-q", "--only", "-m", message, "--", *(rel for rel, _ in readings)],
               root)
    repo.moved()                         # HEAD is another commit now, if git made it
    if r is None or r.returncode != 0:
        v.refuse("git refused the commit: "
                 + ((r.stderr or r.stdout).strip() if r is not None else "git did not run")
                 + ". Nothing is committed." + kept)
    sha = v._git(["rev-parse", "--short=12", "HEAD"], root)
    print(f"Committed {sha.stdout.strip() if sha is not None else 'the attestations'}: {title}.")
    for rel, scope in readings:
        print(f"  {rel}: {scope}")
    if others:
        print("Not committed, because they change more than their attestation: "
              + ", ".join(others) + ".")
    if aside:
        print("Not committed, attested and not proposed in this copy: " + ", ".join(aside)
              + ". `--commit` commits them, once the person has attested them.")


class Refused(Exception):
    """A document this run does not attest, with the sentence that says why."""


def located(root: Path, doc: Path, scope: str) -> tuple[Path, str]:
    """The document and its path from the root, where it is a file under the root and the
    sentence is not empty: what is refused before the history is read."""
    doc = doc if doc.is_absolute() else root / doc
    doc = doc.resolve()
    try:
        rel = doc.relative_to(root).as_posix()
    except ValueError:
        raise Refused(f"{doc} is not under {root}.")
    if not doc.is_file():
        raise Refused(f"{rel}: no such file under {root}.")
    if not scope:
        raise Refused("`--scope` is empty. The sentence is the attestation: what did the reading "
                      "cover, and what did it not? Without it the stamp is a stamp, and `LC008` "
                      "says so.")
    return doc, rel


def checked(root: Path, repo: v.Repository, doc: Path, scope: str,
            committed: bool = False) -> tuple[str, str, str]:
    """The document's path from the root, its text and its committed text, once every refusal
    of an attestation has passed: the same for one document, for a proposal and for `--all`,
    so that what is proposed is what would be attested. `committed`, for `--all`: the sentence
    compared with the one `HEAD` holds, since a stamp written and not committed -- by a run of
    `--all` whose commit git refused, or by anybody -- is written over at this run's instant."""
    doc, rel = located(root, doc, scope)
    text = doc.read_text(encoding="utf-8")
    meta, _, err = v.parse_front_matter(text)
    if err or meta is None:
        raise Refused(f"{rel}: {err or 'no front matter'}. Only a living document is attested.")
    if meta.get("lifecycle") != "living":
        raise Refused(f"{rel} is `{meta.get('lifecycle')}`, not `living`. An immutable is not "
                      "reviewed, it is superseded; there is nothing to attest.")
    if not repo.is_tracked(rel):
        raise Refused(f"{rel} is not tracked. Commit the content first: the reading is attested "
                      "over the text as committed, and this file has no committed text.")
    head = repo.blob("HEAD", rel)
    if head is None:
        raise Refused(f"{rel} is tracked but has no committed version. Commit the content first.")
    staged = repo.blob("", rel)          # `:path` is the index
    for where, version in (("the working tree", text), ("the index", staged)):
        if version is not None and v.split_attestation(version)[0] != v.split_attestation(head)[0]:
            raise Refused(f"{rel}: the attested text in {where} differs from HEAD. Commit the "
                          "content first, then attest. The instant written here covers the text "
                          "as committed and nothing else; a commit carrying both the change and "
                          "the stamp is counted by `LC006` as a change, correctly.")
    was = (v.parse_front_matter(head)[0] or {}) if committed else meta
    if same_sentence(was.get("review_scope"), scope):
        raise Refused(f"{rel}: `--scope` is the sentence already there. `LC008` would report the "
                      "note copied forward, because the same sentence describes two readings. A "
                      "reading that covered the same parts still happened at another time, over "
                      "text that had a chance to change: say so in the sentence.")
    return rel, text, head


def same_sentence(a, b) -> bool:
    return " ".join(str(a or "").split()).casefold() == " ".join(str(b or "").split()).casefold()


def write_stamp(root: Path, rel: str, text: str, stamp: str, scope: str) -> str:
    """The attestation written into the document, in its own line endings; the new text."""
    doc = root / rel
    new_text = rewrite(text, stamp, scope)
    # The file's own line endings, on every platform: written with the platform's, a document
    # saved with Windows line endings came back with Linux ones, and one with Linux ones with
    # Windows ones on Windows -- the whole file changed, and called an attestation.
    newline = "\r\n" if b"\r\n" in doc.read_bytes() else "\n"
    doc.write_bytes(new_text.replace("\n", newline).encode("utf-8"))
    return new_text


def said_written(rel: str, text: str, new_text: str, attests) -> None:
    diff = difflib.unified_diff(text.split("\n"), new_text.split("\n"),
                                fromfile=f"a/{rel}", tofile=f"b/{rel}", lineterm="")
    print("\n".join(diff))
    if attests is not None:
        sha, when, what = attests
        print(f"\n{rel}: attests the text as of commit {sha[:12]} "
              f"({when:%Y-%m-%d %H:%M} {v._offset(when)}), which {what}. The commit is not "
              "written into the document: the attestation commit and its parent carry it.")


def now_stamp() -> str:
    now = datetime.now().astimezone().replace(second=0, microsecond=0)
    return f"{now:%Y-%m-%d %H:%M} {v._offset(now)}"


# The proposals of a copy (4.17.0): in its git folder, one file per worktree, which no commit
# carries and nobody reads but this script -- `sync` keeps its own record the same way.
PROPOSALS = "framework-data-ai-attest.json"


def proposals_file(root: Path) -> Path:
    r = v._git(["rev-parse", "--path-format=absolute", "--git-path", PROPOSALS], root)
    if r is None or r.returncode != 0 or not r.stdout.strip():
        v.refuse(f"{root} is not inside a git repository: a proposal is kept in the copy's git "
                 "folder, and the attestation is bound to the commit that will carry it.")
    return Path(r.stdout.strip())


def read_proposals(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        v.refuse(f"{path} does not read: the proposals of this copy are lost. Have each "
                 "document proposed again (`--propose`), then `--all` with the code it prints.")
    return data if isinstance(data, dict) else {}


def write_proposals(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, path)


def fingerprint(text: str, rel: str) -> str:
    """What a reading of `rel` vouches for, as `LC006` reads it, in one value."""
    return hashlib.sha256(v.attested_text(text, rel).encode("utf-8")).hexdigest()


def current_branch(root: Path) -> str:
    r = v._git(["rev-parse", "--abbrev-ref", "HEAD"], root)
    return r.stdout.strip() if r is not None and r.returncode == 0 else ""


def left_out(root: Path, repo: v.Repository, attested: set[str]) -> list[str] | None:
    """The living documents whose attested text this branch changed since it left the main line
    (`origin/main`, else `main`), and that are not in `attested`: said, never refused -- where
    `rereading: optional` holds, a join's text owes no reading. None where neither ref is here,
    a main line of another name: then it is said that they are not told."""
    for ref in ("refs/remotes/origin/main", "refs/heads/main"):
        base = v._git(["merge-base", ref, "HEAD"], root)
        if base is not None and base.returncode == 0 and base.stdout.strip():
            break
    else:
        return None
    base_sha = base.stdout.strip()
    changed = v._git(["diff", "--name-only", "-z", "--relative", "--no-renames", base_sha,
                      "HEAD"], root, repo.plain)
    if changed is None or changed.returncode != 0:
        return []
    out = []
    for rel in sorted(r for r in changed.stdout.split("\0") if r):
        if rel in attested or not rel.endswith((".md", ".yaml", ".yml")):
            continue
        head = repo.blob("HEAD", rel)
        if head is None:
            continue
        meta, _, err = v.parse_front_matter(head)
        if err or meta is None or meta.get("lifecycle") != "living":
            continue
        before = repo.blob(base_sha, rel)
        if before is None or v.attested_text(before, rel) != v.attested_text(head, rel):
            out.append(rel)
    return out


NO_MAIN_LINE = ("Neither `origin/main` nor `main` is here: the living documents this branch "
                "changed and left out are not told -- `LC006` names those that owe a reading.")


def lot_code(proposed: dict) -> str:
    """The code of the lot proposed now: eight characters of the sha-256 of every document, its
    sentence and the fingerprint of the text it covers. The person's `--all <code>` attests this
    lot or nothing, so a proposal made or changed after the message they read is not stamped."""
    rows = sorted((rel, " ".join(str((e or {}).get("scope") or "").split()),
                   str((e or {}).get("text") or "")) for rel, e in proposed.items())
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode("utf-8")).hexdigest()[:8]


def lot_said(proposed: dict) -> str:
    """The lot as the person reads it: each document with its sentence, and the code."""
    return ("\n".join(f"  - {rel}: {' '.join(str((e or {}).get('scope') or '').split())}"
                      for rel, e in sorted(proposed.items()))
            + f"\nThe code of this lot: {lot_code(proposed)}.")


def copies_with_proposals(start: Path, path: Path) -> list[str]:
    """The other worktrees of the repository `start` is in that hold proposals: where `--all`
    run in the wrong copy finds nothing, it names them."""
    r = v._git(["worktree", "list", "--porcelain"], start)
    if r is None or r.returncode != 0:
        return []
    out = []
    for row in r.stdout.splitlines():
        if not row.startswith("worktree "):
            continue
        there = Path(row[len("worktree "):])
        g = v._git(["rev-parse", "--path-format=absolute", "--git-path", PROPOSALS], there)
        if g is not None and g.returncode == 0 and g.stdout.strip() \
                and Path(g.stdout.strip()) != path and Path(g.stdout.strip()).is_file():
            out.append(str(there))
    return out


def clear(root: Path) -> int:
    """`--clear`: the run's. Every proposal of this copy forgotten; nothing else written."""
    path = proposals_file(root)
    names = sorted((read_proposals(path).get("proposed") or {})) if path.exists() else []
    path.unlink(missing_ok=True)
    print(f"Forgotten, proposed in this copy: {', '.join(names)}." if names else
          "Nothing was proposed in this copy.")
    return 0


def command_for_all(root: Path, code: str) -> str:
    """The person's one command: the script's own path, already resolved, and the lot's code;
    nothing to say where -- it is run from the documentation's root, or any folder of that
    copy."""
    return f"python3 {shlex.quote(str(Path(__file__).resolve()))} --all {code}"


def list_proposals(root: Path) -> int:
    """`--list`: the run's. The lot proposed in this copy, its code and the person's command;
    nothing written."""
    data = read_proposals(proposals_file(root))
    proposed = data.get("proposed") if isinstance(data.get("proposed"), dict) else {}
    if not proposed:
        print("Nothing is proposed in this copy.")
        return 0
    print(f"Proposed in this copy, on {data.get('branch')}, {len(proposed)}:\n"
          + lot_said(proposed))
    print(f"The person attests them all, each with its sentence, by one command run in "
          f"{data.get('root')}: {command_for_all(root, lot_code(proposed))}")
    return 0


def propose(root: Path, doc: Path, scope: str) -> int:
    """`--propose`: the run's. Every refusal of an attestation, then the sentence kept with the
    fingerprint of the text it covers; nothing written in the document, nothing committed."""
    repo = repository(root)
    if repo is None:
        v.refuse(f"{root} is not inside a git repository. The instant written here is bound "
                 "to the commit that will carry it, and there is no history for that commit "
                 "to enter.")
    refuse_in_a_merge(root)
    try:
        rel, _, head = checked(root, repo, doc, scope)
    except Refused as e:
        v.refuse(str(e))
    path = proposals_file(root)
    data = read_proposals(path)
    branch = current_branch(root)
    dropped = ""
    if data and (data.get("root") != str(root) or data.get("branch") != branch):
        dropped = (f"The proposals kept for {data.get('branch') or 'another branch'} in "
                   f"{data.get('root')} are dropped: a copy keeps the proposals of one branch "
                   "and one root.")
        data = {}
    proposed = data.get("proposed") if isinstance(data.get("proposed"), dict) else {}
    twin = next((r for r, e in proposed.items()
                 if r != rel and same_sentence((e or {}).get("scope"), scope)), None)
    if twin:
        v.refuse(f"{rel}: `--scope` is the sentence {twin} is proposed with. `LC008` would report "
                 "the note shared across the documents one commit attests: each reading says "
                 "what it covered of its own document.")
    proposed[rel] = {"scope": scope, "text": fingerprint(head, rel),
                     "commit": (v._git(["rev-parse", "HEAD"], root).stdout.strip())}
    write_proposals(path, {"root": str(root), "branch": branch, "proposed": proposed})
    names = sorted(proposed)
    others = left_out(root, repo, set(proposed))
    repo.close()
    if dropped:
        print(dropped)
    print(f"{rel}: proposed, with the sentence `{scope}`. Nothing is written in the document "
          "and nothing is committed: the person attests.")
    print(f"Proposed in this copy, {len(names)}:\n" + lot_said(proposed))
    if others:
        print("Changed on this branch since it left the main line, living, and not proposed: "
              f"{', '.join(others)}.")
    elif others is None:
        print(NO_MAIN_LINE)
    print(f"The person attests them all, each with its sentence, by one command run in {root}: "
          f"{command_for_all(root, lot_code(proposed))}")
    return 0


def attest_all(start: Path, code: str) -> int:
    """`--all <code>`: the person's. Every document of the lot of that code, or none."""
    path = proposals_file(start)
    data = read_proposals(path)
    proposed = data.get("proposed") if isinstance(data.get("proposed"), dict) else {}
    if not proposed:
        elsewhere = copies_with_proposals(start, path)
        v.refuse("nothing is proposed in this copy: the session proposes each document it asks "
                 "you to reread (`--propose`), in the copy where you run this."
                 + (" Proposals wait in " + ", ".join(elsewhere) + ": run it there, `cd` to that "
                    "folder first." if elsewhere else ""))
    root = Path(str(data.get("root") or ""))
    if not root.is_dir() or proposals_file(root) != path:
        v.refuse(f"the proposals of this copy name {root} as the documentation, which is not "
                 "here any more: have each document proposed again, then `--all` with the code it "
                 "prints.")
    if code.strip().casefold() != lot_code(proposed):
        v.refuse((f"`{code}` is not the code of the lot proposed now, {lot_code(proposed)}: the "
                  "proposals changed after the message you read." if code.strip() else
                  "`--all` takes the code of the lot in front of you, which binds the command to "
                  "it.") + " Nothing is attested. Proposed now:\n" + lot_said(proposed))
    repo = repository(root)
    if repo is None:
        v.refuse(f"{root} is not inside a git repository.")
    refuse_in_a_merge(root)
    branch = current_branch(root)
    if data.get("branch") != branch:
        v.refuse(f"the documents were proposed on {data.get('branch')}, and this copy is on "
                 f"{branch}: what they say was read is not this branch's. Nothing is attested.")
    problems: list[str] = []
    ready: list[tuple[str, str, str, str]] = []
    done: list[str] = []
    for rel, entry in sorted(proposed.items()):
        scope = " ".join(str((entry or {}).get("scope") or "").split())
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            text = None
        head = repo.blob("HEAD", rel)
        committed = v.parse_front_matter(head)[0] if head is not None else None
        if (committed is not None and text == head
                and same_sentence(committed.get("review_scope"), scope)):
            # Attested and committed since with this sentence: said, and nothing written. The
            # text it covers checked as for the others.
            if fingerprint(head, rel) != (entry or {}).get("text"):
                problems.append(f"{rel}: its text changed after it was proposed, and the sentence "
                                "covers the text the proposal printed. The session prints it "
                                "again and proposes it again.")
                continue
            done.append(rel)
            continue
        try:
            # A stamp written and not committed -- by a run whose commit git refused, or by
            # anybody -- is written over here, at this run's instant: this command commits only
            # what it stamped.
            rel, text, head = checked(root, repo, Path(rel), scope, committed=True)
        except Refused as e:
            problems.append(str(e))
            continue
        if fingerprint(head, rel) != (entry or {}).get("text"):
            problems.append(f"{rel}: its text changed after it was proposed, and the sentence "
                            "covers the text the proposal printed. The session prints it again "
                            "and proposes it again.")
            continue
        ready.append((rel, text, head, scope))
    seen: dict[str, str] = {}
    for rel, _, _, scope in ready:
        key = " ".join(scope.split()).casefold()
        if key in seen:
            problems.append(f"{rel} and {seen[key]} are proposed with one sentence, which `LC008` "
                            "reports shared.")
        seen.setdefault(key, rel)
    if problems:
        v.refuse("nothing is attested, since one refusal stops them all:\n  - "
                 + "\n  - ".join(problems)
                 + "\nThe session proposes again what changed -- or, a proposal nobody reads any "
                   "more, forgets them all with `attest.py --clear` and proposes those of the "
                   "message in front of you.")
    stamp = now_stamp()
    stamped: list[str] = []
    for rel, text, _, scope in ready:
        try:
            new_text = write_stamp(root, rel, text, stamp, scope)
        except OSError as e:
            v.refuse(f"{rel} could not be written ({e}). "
                     + (f"Stamped already, and not committed: {', '.join(stamped)}. "
                        if stamped else "")
                     + "The proposals stay: once the file writes, the same command stamps them "
                       "all again and commits them.")
        stamped.append(rel)
        said_written(rel, text, new_text, content_commit(repo, rel))
    if done:
        print(f"Attested already with the sentence proposed, and committed: {', '.join(done)}.")
    repo.close()
    if stamped:
        repo = repository(root)
        commit_attestations(root, repo, only=set(stamped),
                            kept=" The stamps stay written in the documents and the proposals "
                                 "stay: once git accepts the commit, the same command stamps "
                                 "them again and commits them.")
        repo.close()
    path.unlink(missing_ok=True)
    repo = repository(root)
    others = left_out(root, repo, set(proposed))
    repo.close()
    if others:
        print("Changed on this branch since it left the main line, living, and not attested "
              f"here: {', '.join(others)}. Where one owes a reading -- `LC006` names it --, the "
              "session proposes it, and this command attests it.")
    elif others is None:
        print(NO_MAIN_LINE)
    return 0


def main() -> int:
    # What it does, writes and leaves next, in `--help` (4.20.0): at most ten lines.
    ap = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter,
                                 allow_abbrev=False, description="""\
Attests a reading of a living document, as the person who read it: the instant, and one sentence
of what the reading covered. A run proposes (--propose, --list); the person attests (--all).
Writes: last_review and review_scope of the document; --commit, --all, a commit of the
attestations alone; --propose keeps the sentence in this copy, and writes no stamp.
Then: commit the attestations on their own, `--commit`, after the content's commit; push.""")
    ap.add_argument("--root", default=".", type=Path,
                    help="the project being attested, not the framework")
    ap.add_argument("document", type=Path, nargs="?",
                    help="the living document you have just reread")
    ap.add_argument("--scope",
                    help="one sentence: what the reading covered, and what it did not")
    ap.add_argument("--commit", action="store_true",
                    help="commit, on their own, the attestations written and not committed, "
                         "with a message made of their paths and sentences")
    ap.add_argument("--propose", action="store_true",
                    help="with a document and --scope: keep the sentence for the person's "
                         "--all, after every check an attestation makes; writes no stamp")
    ap.add_argument("--all", metavar="CODE", dest="every", nargs="?", const="",
                    help="attest every document of the lot proposed in this copy whose code "
                         "--propose and --list print, each with its sentence, and commit them "
                         "on their own: the person's one command")
    ap.add_argument("--list", action="store_true", dest="listing",
                    help="print the lot proposed in this copy, its code and the person's "
                         "command; writes nothing")
    ap.add_argument("--clear", action="store_true",
                    help="forget every proposal of this copy; writes nothing else")
    args = ap.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        v.refuse(f"{root}: no such directory. `--root` is the project being attested.")
    alone = [f for f, on in (("--clear", args.clear), ("--list", args.listing),
                             ("--all", args.every is not None)) if on]
    if alone and (len(alone) > 1 or args.document is not None or args.scope is not None
                  or args.commit or args.propose):
        ap.error(f"{alone[0]} goes alone, with the code for --all")
    # In Codex every form but `--list` wants the guard's mark of the session (the plugin's
    # 4.23.0, `hooks/harness.py`): each writes, a proposal kept or forgotten included.
    if not args.listing:
        v.refuse_without_guard_mark("`attest.py`")
    if args.clear:
        return clear(root)
    if args.listing:
        return list_proposals(root)
    if args.every is not None:
        return attest_all(root, args.every)
    if args.propose:
        if args.document is None or args.scope is None:
            ap.error("--propose goes with a document and its --scope")
        if args.commit:
            ap.error("--propose writes no stamp, and there is nothing to commit")
        return propose(root, args.document, " ".join(args.scope.split()))
    if args.document is None:
        if not args.commit:
            ap.error("a document with --scope, or --commit")
        if args.scope is not None:
            ap.error("--scope goes with the document it attests")
        repo = repository(root)
        if repo is None:
            v.refuse(f"{root} is not inside a git repository: there is nothing to commit to.")
        refuse_in_a_merge(root)
        commit_attestations(root, repo)
        repo.close()
        return 0
    if args.scope is None:
        ap.error("--scope is required with a document")
    scope = " ".join(args.scope.split())
    try:
        located(root, args.document, scope)
    except Refused as e:
        v.refuse(str(e))

    repo = repository(root)
    if repo is None:
        v.refuse(f"{root} is not inside a git repository. The instant written here is bound "
                 "to the commit that will carry it, and there is no history for that commit "
                 "to enter.")

    refuse_in_a_merge(root)

    try:
        rel, text, _ = checked(root, repo, args.document, scope)
    except Refused as e:
        v.refuse(str(e))

    attests = content_commit(repo, rel)
    new_text = write_stamp(root, rel, text, now_stamp(), scope)
    repo.close()

    said_written(rel, text, new_text, attests)
    if args.commit:
        repo = repository(root)
        commit_attestations(root, repo)
        repo.close()
        return 0
    print("Nothing is committed. Commit the attestations on their own -- `--commit` does it, "
          "after the last one: a commit that changes only `last_review` and `review_scope` is a "
          "reading, not a change. No derived view needs regenerating: none of them carries "
          "`last_review`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
