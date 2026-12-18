"""What a process keeps instead of asking again (4.22.1): the answers stay what they were.

`Repository.head` once an instance, `last_text_change` and `git blame` kept across the validator
runs of one process, the view of a commit read once (`branches.view_at`) and the reference index
of a run handed to what built its own, and `_not_additive` comparing nothing where the branch's
lines begin with the main line's. Each kept answer is set against one asked again: on small
histories built here, step by step, and on a join of the project `tests/timing/` builds, small,
run with every kept answer checked against a fresh one.
"""
from __future__ import annotations

import contextlib
import difflib
import io
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from test_phase0 import ROOT

SCRIPTS = ROOT / "skills/audit/scripts"
sys.path.insert(0, str(SCRIPTS))
import validate as v  # noqa: E402
import attest  # noqa: E402

B = v._branches
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


class History:
    """A repository in a temporary folder, its commits dated one second apart."""

    def __init__(self, test: unittest.TestCase, root: Path | None = None, at: int = 0):
        if root is None:
            self.dir = Path(tempfile.mkdtemp(prefix="kept-"))
            test.addCleanup(shutil.rmtree, self.dir, True)
            self.root = self.dir / "repo"
            self.root.mkdir()
        else:
            self.dir, self.root = root.parent, root
        self.second = at
        if root is None:
            self.git("init", "-q", "-b", "main")

    def git(self, *args: str, check: bool = True) -> str:
        self.second += 1
        when = f"2026-01-01T10:{self.second // 60:02d}:{self.second % 60:02d}+01:00"
        r = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True,
                           env={**ENV, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})
        if check and r.returncode:
            raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
        return r.stdout.strip()

    def write(self, rel: str, lines: list[str]) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")


def forget() -> None:
    v._BLAMES.clear()
    v._TEXT_CHANGES.clear()
    B._VIEWS.clear()


class HeadTest(unittest.TestCase):
    def setUp(self):
        forget()

    def test_head_is_asked_once_an_instance(self):
        h = History(self)
        h.write("a.md", ["one"])
        sha = h.commit("one")
        repo = v.Repository.open(h.root)
        asked = []
        real = v._git

        def counting(args, cwd, plain=False):
            asked.append(args)
            return real(args, cwd, plain)

        v._git = counting
        try:
            self.assertEqual([repo.head() for _ in range(5)], [sha] * 5)
        finally:
            v._git = real
            repo.close()
        self.assertEqual(len([a for a in asked if a[:1] == ["rev-parse"]]), 1, asked)

    def test_head_after_the_commit_attest_makes_with_the_instance_open(self):
        h = History(self)
        doc = ["---", "artifact_type: product-brief", "lifecycle: living",
               "last_review: 2026-01-01T10:00:00+01:00", "review_scope: the whole document", "---",
               "", "# Brief", "", "It reads file Y."]
        h.write("brief.md", doc)
        first = h.commit("brief")
        repo = v.Repository.open(h.root)
        self.assertEqual(repo.head(), first)
        h.write("brief.md", [line.replace("2026-01-01T10:00", "2026-01-02T10:00") for line in doc])
        # The commit is git's, with the identity of the process: this test's.
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.dict(os.environ, ENV):
            attest.commit_attestations(h.root, repo)
        try:
            now = h.git("rev-parse", "HEAD")
            self.assertNotEqual(now, first)
            self.assertEqual(repo.head(), now)
        finally:
            repo.close()


class TextChangeTest(unittest.TestCase):
    def setUp(self):
        forget()

    def test_two_tips_in_one_process_and_a_start_given(self):
        h = History(self)
        h.write("doc.md", ["---", "lifecycle: living", "---", "first"])
        first = h.commit("first")
        h.write("doc.md", ["---", "lifecycle: living", "---", "first", "second"])
        second = h.commit("second")
        worktree = h.dir / "other"
        h.git("worktree", "add", "-q", "--detach", str(worktree), first)
        for root, tip in ((worktree, first), (h.root, second), (worktree, first)):
            repo = v.Repository.open(root)
            try:
                got = v.last_text_change(repo, "doc.md")
                self.assertEqual(got[0] if got else None, tip, root)
                again = v.last_text_change(repo, "doc.md", start=first)
                self.assertEqual(again[0] if again else None, first)
            finally:
                repo.close()

    def test_one_commit_read_by_other_rules_of_the_pin(self):
        # `endings` (`LINE_ENDINGS_SINCE`): a commit that changed only the line endings is stepped
        # over where they are read as a file's, and is the change where they are not. `plain`
        # (`PLAIN_NAMES_SINCE`): a name with an accent has no history below it, and one above.
        # The same commit and the same path, in one process, each as a fresh run reads it.
        h = History(self)
        h.write("doc.md", ["---", "lifecycle: living", "---", "text"])
        h.write("café.md", ["---", "lifecycle: living", "---", "text"])
        born = h.commit("born")
        doc = h.root / "doc.md"
        doc.write_bytes(doc.read_bytes().replace(b"\n", b"\r\n"))
        windows = h.commit("Windows line endings")
        cases = [({"endings": False}, "doc.md", (windows, "text")),
                 ({"endings": True}, "doc.md", (born, "born")),
                 ({"endings": False}, "doc.md", (windows, "text")),
                 ({"plain": True}, "café.md", (born, "born")),
                 ({"plain": False}, "café.md", None),
                 ({"plain": True}, "café.md", (born, "born"))]
        for rules, rel, expected in cases:
            repo = v.Repository.open(h.root, **rules)
            try:
                got = v.last_text_change(repo, rel)
                touching = repo.touching(rel)
                fresh = v._text_change_from(repo, rel, touching, repo.head()) if touching else None
                self.assertEqual(got, fresh, (rules, rel))
                self.assertEqual((got[0], got[2]) if got else None, expected, (rules, rel))
                self.assertEqual(repo.blame(rel, 4, rev=windows), repo._blame(rel, 4, windows))
            finally:
                repo.close()

    def test_a_commit_the_history_does_not_hold_is_not_kept(self):
        h = History(self)
        h.write("doc.md", ["one"])
        h.commit("one")
        repo = v.Repository.open(h.root)
        try:
            v.last_text_change(repo, "doc.md", start="main")
        finally:
            repo.close()
        self.assertFalse(v._TEXT_CHANGES)


class BlameTest(unittest.TestCase):
    """Every line blamed through what is kept, set against a blame asked again, after each step."""

    def setUp(self):
        forget()
        self.kept = 0

    def same(self, h: History, rel: str, revs=()) -> None:
        lines = len((h.root / rel).read_text(encoding="utf-8").splitlines())
        for rev in (None, *revs):
            for line in range(1, lines + 1):
                for _ in range(2):              # the second through what the first kept
                    repo = v.Repository.open(h.root)
                    try:
                        key = repo._blame_key(rel, line, rev)
                        hit = key is not None and key in v._BLAMES
                        got = repo.blame(rel, line, rev)
                        fresh = repo._blame(rel, line, rev)
                    finally:
                        repo.close()
                    self.kept += hit
                    self.assertEqual(got, fresh, f"{rel}:{line} at {rev or 'the working tree'}"
                                                 f" ({'kept' if hit else 'asked'})")

    def test_each_step_of_a_history(self):
        h = History(self)
        h.write("F.md", ["alpha", "beta", "gamma", "delta", "epsilon"])
        c1 = h.commit("born")
        self.same(h, "F.md")
        h.write("F.md", ["alpha", "gamma", "delta", "epsilon", "beta"])          # moved: -M
        c2 = h.commit("moved")
        self.same(h, "F.md", [c1, c2])
        h.git("mv", "F.md", "G.md")
        c3 = h.commit("renamed")
        self.same(h, "G.md", [c3])
        h.write("G.md", ["alpha", "GAMMA", "delta", "epsilon", "beta"])          # on the disk alone
        self.same(h, "G.md")
        c4 = h.commit("gamma")
        self.same(h, "G.md", [c4])
        # Two sides, merged with a line the merge alone writes: a merge that touches the file.
        h.git("checkout", "-q", "-b", "side")
        h.write("G.md", ["ALPHA", "GAMMA", "delta", "epsilon", "beta"])
        h.commit("side")
        h.git("checkout", "-q", "main")
        h.write("G.md", ["alpha", "GAMMA", "delta", "epsilon", "BETA"])
        m1 = h.commit("main")
        merged = ["ALPHA", "GAMMA", "delta", "written by the merge", "epsilon", "BETA"]

        def merge() -> str:
            h.git("merge", "-q", "--no-ff", "--no-commit", "side", check=False)
            h.write("G.md", merged)
            return h.commit("merge")

        first = merge()
        self.same(h, "G.md", [first])
        # The same merge again, another commit with the same text: the line the merge wrote is
        # the second one's.
        h.git("reset", "-q", "--hard", m1)
        second = merge()
        self.assertNotEqual(first, second)
        self.same(h, "G.md", [first, second])
        # Back to the text of an earlier commit, in a commit of its own.
        h.write("G.md", ["alpha", "GAMMA", "delta", "epsilon", "beta"])
        h.commit("back")
        self.same(h, "G.md", [c4])
        # A merge in progress: git blames the working tree against both sides. The same bytes
        # on the disk, written by hand before it, are a line not committed; a file the merge
        # does not touch is blamed as without it.
        with_other = ["alpha", "GAMMA", "delta", "epsilon", "beta", "other"]
        h.write("H.md", ["one", "two", "three"])
        h.commit("another file")
        h.git("checkout", "-q", "-b", "other", c4)
        h.write("G.md", with_other)
        h.write("H.md", ["one", "two", "three"])
        h.commit("other")
        h.git("checkout", "-q", "main")
        h.write("G.md", with_other)
        self.same(h, "G.md")
        self.same(h, "H.md")
        h.git("checkout", "-q", "--", "G.md")
        h.git("merge", "-q", "--no-ff", "--no-commit", "other", check=False)
        self.assertTrue((h.root / ".git" / "MERGE_HEAD").exists())
        self.assertEqual((h.root / "G.md").read_text(encoding="utf-8").splitlines(), with_other)
        kept = self.kept
        self.same(h, "G.md")
        self.same(h, "H.md")
        self.assertGreaterEqual(self.kept - kept, 6)     # H.md's three lines, twice
        self.assertGreater(self.kept, 0)

    def test_the_same_bytes_on_the_disk_over_two_heads_with_the_same_commits(self):
        # Two merges of the same sides, each taking one side whole: neither touches the file, and
        # the history of both lists the same commits for it; what differs is what HEAD holds, so
        # the same bytes on the disk are not committed in different lines.
        h = History(self)
        h.write("F.md", ["a", "b", "c"])
        h.commit("base")
        h.git("checkout", "-q", "-b", "side")
        h.write("F.md", ["A", "b", "c"])
        h.commit("side")
        h.git("checkout", "-q", "main")
        h.write("F.md", ["a", "b", "C"])
        main = h.commit("main")
        h.git("merge", "-q", "--no-ff", "-s", "ours", "side")
        h.write("F.md", ["A", "b", "C"])
        self.same(h, "F.md")
        h.git("checkout", "-q", "--", "F.md")
        h.git("reset", "-q", "--hard", main)
        h.git("merge", "-q", "--no-ff", "--no-commit", "side", check=False)
        h.git("checkout", "-q", "side", "--", "F.md")
        h.commit("merge, the side's file")
        h.write("F.md", ["A", "b", "C"])
        self.same(h, "F.md")

    def test_one_change_on_both_sides_and_two_merges_that_order_them_apart(self):
        # The same change on two sides, the second a cherry-pick of the first, and two merges of
        # them, each with its own side first: neither merge touches the file, the history of both
        # lists the same commits for it with the same parents, HEAD holds one object and the disk
        # one text. Git gives the line to the first parent that holds the same object: the first
        # merge's to one side's commit, the second's to the other's. Read in one process.
        h = History(self)
        h.write("F.md", ["a", "b"])
        h.commit("base")
        h.git("checkout", "-q", "-b", "one")
        h.write("F.md", ["a", "b", "c"])
        first = h.commit("c")
        h.git("checkout", "-q", "-b", "two", "main")
        h.git("cherry-pick", first)
        second = h.git("rev-parse", "HEAD")
        self.assertNotEqual(first, second)
        h.git("checkout", "-q", "one")
        h.git("merge", "-q", "--no-ff", "-m", "two into one", "two")
        h.git("checkout", "-q", "two")
        h.git("merge", "-q", "--no-ff", "-m", "one into two", first)
        tree = h.dir / "tree"
        h.git("worktree", "add", "-q", "--detach", str(tree), "one")
        other = History(self, tree, h.second)
        self.same(other, "F.md")                       # line 3 is the first side's
        self.same(h, "F.md")                           # and here the second side's
        # Each side alone, after the merges that hold it.
        for at, name in ((second, "at-second"), (first, "at-first")):
            h.git("worktree", "add", "-q", "--detach", str(h.dir / name), at)
            self.same(History(self, h.dir / name, h.second), "F.md")
        repo = v.Repository.open(h.root)
        try:
            self.assertEqual(repo._blame("F.md", 3)[0], second)
        finally:
            repo.close()

    def test_a_worktree_of_the_same_repository(self):
        h = History(self)
        h.write("F.md", ["one", "two"])
        h.commit("one")
        h.git("branch", "side")
        h.write("F.md", ["one", "two", "three"])
        h.commit("three")
        tree = h.dir / "tree"
        h.git("worktree", "add", "-q", str(tree), "side")
        self.same(h, "F.md")
        self.same(History(self, tree, h.second), "F.md")
        self.assertGreater(self.kept, 0)


class ViewTest(unittest.TestCase):
    def setUp(self):
        forget()

    def test_the_view_of_a_commit_and_the_index_of_a_run(self):
        registry = v.yaml.safe_load(v.REGISTRY.read_text(encoding="utf-8"))
        h = History(self)
        h.write("products/p/product.yaml", ["products: [p]"])
        h.write("products/p/OPEN.md", [
            "---", "schema: framework/open-register/v1", "artifact_type: open-register",
            "lifecycle: living", "entries:", "  OD-001:", "    status: open", "  KI-002:",
            "    status: decided", "    closed_by: DEC-001", "---", "", "# Open", "",
            "### OD-001 · One", "", "### KI-002 · Two"])
        h.write("decisions/DEC-001.md", [
            "---", "schema: framework/decision-record/v1", "artifact_type: decision-record",
            "id: DEC-001", "status: accepted", "derives_from: [KI-002]", "---", "", "# DEC-001"])
        h.write("decisions/DEC-002.md", [
            "---", "schema: framework/decision-record/v1", "artifact_type: decision-record",
            "id: DEC-002", "status: proposed", "---", "", "# DEC-002"])
        h.write("notes.md", ["---", "artifact_type: product-brief", "lifecycle: living", "---",
                             "", "# Notes", "", "See OD-001 and DEC-001."])
        sha = h.commit("tree")
        scan = v.load_scan(registry, {})
        kept = B.view_at(h.root, sha, registry, scan)
        self.assertIs(B.view_at(h.root, sha, registry, scan), kept)
        fresh = B.View.of(B.snapshot(h.root, sha, registry, scan), registry)
        self.assertTrue(fresh.arts and fresh.declared)
        self.assertEqual((kept.declared, kept.entries, sorted(kept.decisions)),
                         (fresh.declared, fresh.entries, sorted(fresh.decisions)))
        self.assertEqual([(a.rel, a.meta, a.body) for a in kept.arts],
                         [(a.rel, a.meta, a.body) for a in fresh.arts])
        # Another registry is another view.
        other = {**registry, "id_prefixes": [p for p in registry["id_prefixes"] if p != "DEC"]}
        self.assertIsNot(B.view_at(h.root, sha, other, scan), kept)
        arts = list(fresh.arts)
        index = v.ReferenceIndex(arts, registry)
        given = B.View.of(arts, registry, index)
        self.assertEqual((given.declared, given.entries), (fresh.declared, fresh.entries))
        # An index built on other artifacts is not taken.
        self.assertNotEqual(B.View.of(arts[:1], registry).declared, fresh.declared)
        apart = B.View.of(arts, registry, v.ReferenceIndex(arts[:1], registry))
        self.assertEqual((apart.declared, apart.entries), (fresh.declared, fresh.entries))


def _reference_not_additive(old, new, free=v.ROW_STATE) -> list[str]:
    """`_not_additive` as it was before 4.22.1: `SequenceMatcher` on every body."""
    out = []
    for key in sorted(set(old.meta) | set(new.meta), key=str):
        if key in v.ATTESTATION_FIELDS or old.meta.get(key) == new.meta.get(key):
            continue
        if key == "entries" and new.type == "open-register":
            was, now = v.as_map(old.meta.get(key)), v.as_map(new.meta.get(key))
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
    was, now = v._own_text(old), v._own_text(new)
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(None, was, now, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            line = next((l.strip() for l in was[i1:i2] if l.strip()), "")
            out.append(f"body: {'rewrote' if tag == 'replace' else 'removed'} "
                       f"{'a line' if i2 - i1 == 1 else f'{i2 - i1} lines'} of the main line's "
                       f"text{f', from {line[:60]!r}' if line else ''}")
    return out


class NotAdditiveTest(unittest.TestCase):
    OPEN = "<!-- generated: open-union -->"
    CLOSE = "<!-- /generated -->"

    def art(self, rel: str, kind: str, body: str, meta: dict | None = None):
        return v.Artifact(Path(rel), rel, {"artifact_type": kind, "lifecycle": "living",
                                           **(meta or {})}, body)

    def agree(self, rel: str, kind: str, was: str, now: str, meta=(None, None)) -> list[str]:
        old, new = self.art(rel, kind, was, meta[0]), self.art(rel, kind, now, meta[1])
        expected = _reference_not_additive(old, new)
        self.assertEqual(v._not_additive(old, new), expected, (rel, kind, was, now))
        return expected

    def test_the_cases_the_text_would_get_wrong(self):
        # A last line lengthened where the body ends without a newline.
        self.assertTrue(self.agree("a.md", "product-brief", "one\ntwo", "one\ntwo, and more"))
        # A generated region left open at the end, closed by the branch.
        self.assertTrue(self.agree("OPEN.md", "open-register", f"x\n{self.OPEN}\nfoo",
                                   f"x\n{self.OPEN}\nfoo\nbar\n{self.CLOSE}\n"))
        self.assertEqual(self.agree("a.md", "product-brief", "one\ntwo\n", "one\ntwo\nthree\n"),
                         [])
        self.assertEqual(self.agree("a.md", "product-brief", "", ""), [])
        self.assertEqual(self.agree("a.md", "product-brief", "", "new\n"), [])

    def test_random_pairs_agree_with_the_comparison_it_replaces(self):
        rng = random.Random(4221)
        words = ["a", "b", "c", "", "  ", "a b", "- row", "### KI-001", self.OPEN, self.CLOSE]

        def body() -> list[str]:
            return [rng.choice(words) for _ in range(rng.randrange(0, 9))]

        def text(lines: list[str], end: bool) -> str:
            return "\n".join(lines) + ("\n" if end and lines else "")

        shortcut = 0
        for _ in range(5000):
            rel, kind = rng.choice([("OPEN.md", "open-register"), ("OPEN.md", "product-brief"),
                                    ("products/p/OPEN.md", "open-register"),
                                    ("a.md", "product-brief")])
            was = body()
            now = list(was)
            for _ in range(rng.randrange(0, 3)):
                op = rng.randrange(9)
                if op == 0 and now:
                    del now[rng.randrange(len(now))]
                elif op == 1:
                    now.insert(rng.randrange(len(now) + 1), rng.choice(words))
                elif op == 2 and now:
                    now[rng.randrange(len(now))] = rng.choice(words)
                elif op == 3 and now:
                    now[-1] += rng.choice(["", " more", "x"])
                elif op == 4:
                    now.append(self.CLOSE)
                elif op == 5:
                    now += body()
                elif op == 6 and now:
                    i = rng.randrange(len(now))
                    now = now[:i] + now[i + 1:] + now[i:i + 1]
                elif op == 7:
                    now = list(was) + [rng.choice(words)]
                else:
                    now = body()
            meta = (None, None)
            if rng.random() < 0.1:
                meta = ({"title": "x"}, {"title": rng.choice(["x", "y"])})
            a, b = text(was, rng.random() < 0.6), text(now, rng.random() < 0.6)
            old, new = self.art(rel, kind, a), self.art(rel, kind, b)
            shortcut += v._own_text(new)[:len(v._own_text(old))] == v._own_text(old)
            self.agree(rel, kind, a, b, meta)
        self.assertGreater(shortcut, 1000)


# The proof on a join: work.py run with every kept answer checked against one asked again.
CHECKING = r'''
import atexit, json, os, runpy, sys
scripts, out = sys.argv[1], sys.argv[2]
sys.argv = sys.argv[3:]
sys.path.insert(0, scripts)
import validate as v
B = v._branches
seen = {"blame": [0, 0], "text": [0, 0], "view": [0, 0], "index": 0, "wrong": []}

def keep():
    with open(out, "w") as f:
        json.dump(seen, f)

def wrong(what):
    seen["wrong"].append(what)
    keep()
    os._exit(97)

blame = v.Repository.blame
def checked_blame(self, rel, line, rev=None):
    key = self._blame_key(rel, line, rev)
    seen["blame"][key is not None and key in v._BLAMES] += 1
    got = blame(self, rel, line, rev)
    fresh = self._blame(rel, line, rev)
    if got != fresh:
        wrong(f"blame {rel}:{line} at {rev}: {got} != {fresh}")
    return got
v.Repository.blame = checked_blame

walks = [0]
walk = v._text_change_from
def counted_walk(*args):
    walks[0] += 1
    return walk(*args)
v._text_change_from = counted_walk

import subprocess
def tip_now(repo):
    # Asked of git at each call, never of the instance, which keeps what it asked once.
    r = subprocess.run(["git", "-C", str(repo.root), "rev-parse", "--verify", "-q", repo.tip],
                       capture_output=True, text=True)
    return r.stdout.strip() or None

text = v.last_text_change
def checked_text(repo, rel, start=None):
    before = walks[0]
    got = text(repo, rel, start)
    touching = repo.touching(rel)
    walked = walks[0] > before or not touching    # a file no commit touched: nothing to keep
    fresh = walk(repo, rel, touching, start or tip_now(repo)) if touching else None
    if got != fresh:
        wrong(f"last_text_change {rel} from {start}: {got} != {fresh}")
    seen["text"][not walked] += 1
    return got
v.last_text_change = checked_text

reads = [0]
snapshot = B.snapshot
def counted_snapshot(*args, **kwargs):
    reads[0] += 1
    return snapshot(*args, **kwargs)
B.snapshot = counted_snapshot

view_at = B.view_at
def checked_view(root, sha, registry, scan):
    before = reads[0]
    got = view_at(root, sha, registry, scan)
    read = reads[0] > before
    fresh = B.View.of(snapshot(root, sha, registry, scan), registry)
    if (got.declared, got.entries, sorted(got.decisions)) != \
            (fresh.declared, fresh.entries, sorted(fresh.decisions)) or \
            [(a.rel, a.meta, a.body) for a in got.arts] != \
            [(a.rel, a.meta, a.body) for a in fresh.arts]:
        wrong(f"view of {sha}")
    seen["view"][not read] += 1
    return got
B.view_at = checked_view

of = B.View.of.__func__
def checked_of(cls, arts, registry, index=None):
    got = of(cls, arts, registry, index)
    if index is not None:
        seen["index"] += 1
        fresh = of(cls, arts, registry)
        if (got.declared, got.entries, sorted(got.decisions)) != \
                (fresh.declared, fresh.entries, sorted(fresh.decisions)):
            wrong("a view with the run's index")
    return got
B.View.of = classmethod(checked_of)

atexit.register(keep)
sys.path.insert(0, os.path.dirname(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name="__main__")
'''


class JoinTest(unittest.TestCase):
    """A join of the project `tests/timing/large_project.py` builds, small: `join`, `join
    --effects` and the rehearsal's `check`, each answer kept checked against one asked again."""

    def test_a_join_with_every_kept_answer_checked(self):
        tmp = Path(tempfile.mkdtemp(prefix="kept-join-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        dest = tmp / "project"
        r = subprocess.run([sys.executable, str(ROOT / "tests/timing/large_project.py"), str(dest),
                            "--documents", "40", "--products", "2", "--register-lines", "300",
                            "--threads", "3"], capture_output=True, text=True, env=ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        wrapper = tmp / "checking.py"
        wrapper.write_text(CHECKING, encoding="utf-8")
        gh = tmp / "gh"
        gh.write_text("#!/bin/sh\necho no forge >&2\nexit 1\n")
        gh.chmod(0o755)
        env = {**ENV, "FRAMEWORK_DATA_AI_GH": str(gh)}
        work = [str(SCRIPTS / "work.py"), "--retries", "1", "--pause", "0"]
        docs = dest / "docs"
        total = {"blame": [0, 0], "text": [0, 0], "view": [0, 0], "index": 0}

        def run(name: str, *argv: str) -> str:
            out = tmp / f"{name}.json"
            p = subprocess.run([sys.executable, str(wrapper), str(SCRIPTS), str(out), *argv],
                               capture_output=True, text=True, env=env, cwd=dest)
            seen = json.loads(out.read_text()) if out.is_file() else {}
            self.assertEqual(seen.get("wrong", []), [], name)
            self.assertEqual(p.returncode, 0, f"{name}: {p.stdout[-2000:]}{p.stderr[-2000:]}")
            for k in ("blame", "text", "view"):
                total[k] = [a + b for a, b in zip(total[k], seen[k])]
            total["index"] += seen["index"]
            return p.stdout

        said = run("join", *work, "--root", str(docs), "join", "--who", "Owner")
        where = next(line.split(", in ", 1)[1].split(". What is left", 1)[0]
                     for line in said.splitlines() if line.startswith("Join: "))
        run("effects", *work, "--root", str(docs), "join", "--who", "Owner", "--effects")
        run("check", *work, "--root", where, "check")
        # Each kept answer was used, and each was the fresh one.
        self.assertGreater(total["blame"][1], 0, total)
        self.assertGreater(total["text"][1], 0, total)
        self.assertGreater(total["view"][1], 0, total)
        self.assertGreater(total["index"], 0, total)


if __name__ == "__main__":
    unittest.main()
