"""What `--adopt` clears by writing a number, and what it refuses to write over.

`migrate.py` refuses to adopt while NEW is non-empty, which is right: the number it
writes is the claim that the migration is done. `FW001` to `FW005` are excluded because
they are not migration work: they are about the lines `--adopt` writes -- `FW004` and `FW005`
since 4.12.0, the version and the pin lines that are wrong --, and the absence of `FW003`
from that list once deadlocked every project that pinned.

The same deadlock returned one level up and nothing here saw it: a repository that asks
for `require_all` gets an `AN003` for each of those warnings, and `AN003` was not on the
list. The adoption that would have removed the subject was refused by the annotation
about it. These are the cases that were missing on 19/09/2026.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "_migrate_under_test", ROOT / "skills/audit/scripts/migrate.py")
migrate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(migrate)


def finding(code: str, message: str = "") -> dict:
    return {"code": code, "path": "framework.yaml", "level": "warn", "message": message}


class AdoptClears(unittest.TestCase):

    def test_the_version_line_itself_is_not_migration_work(self):
        for code in ("FW001", "FW002", "FW003", "FW004", "FW005"):
            self.assertTrue(migrate.adopt_clears(finding(code, "declares an older version")))

    def test_an_annotation_about_the_version_line_is_cleared_with_it(self):
        # The regression. Without this the adoption is refused by a finding that exists
        # only because the adoption has not happened, and the two ways out are to annotate
        # something about to vanish -- reported as AN001 next run -- or to stop asking for
        # all annotations. Both punish the project for taking the framework seriously.
        for code in ("FW001", "FW002", "FW003", "FW004", "FW005"):
            f = finding("AN003", f"[{code}] carries no annotation, and this repository "
                                 "asked for all of them with `require_all`")
            self.assertTrue(migrate.adopt_clears(f), code)

    def test_an_annotation_about_anything_else_is_still_outstanding_work(self):
        f = finding("AN003", "[REG014] carries no annotation, and this repository "
                             "asked for all of them with `require_all`")
        self.assertFalse(migrate.adopt_clears(f))

    def test_an_ordinary_finding_is_not_cleared_by_writing_a_number(self):
        for code in ("REG014", "REG016", "VER002", "XP003", "AN001"):
            self.assertFalse(migrate.adopt_clears(finding(code, "something to repair")))

    def test_a_message_that_merely_mentions_a_code_is_not_a_subject(self):
        # The subject is named at the head, in brackets. Prose that happens to contain
        # FW003 further along is not an annotation about it.
        f = finding("AN003", "carries no annotation; see FW003 for the pin")
        self.assertFalse(migrate.adopt_clears(f))

    def test_an_empty_or_absent_message_does_not_crash_the_rule(self):
        self.assertFalse(migrate.adopt_clears({"code": "AN003"}))
        self.assertFalse(migrate.adopt_clears(finding("AN003", "")))


class OverTheCeiling(unittest.TestCase):
    """`AG001`, from 4.19.0: `AGENTS.md` over the ceiling is a size the project brings down over
    time. Under NEW it would refuse the adoption whose sections shorten the file -- the
    deadlock `FW003` once made -- so it is filed apart, and `--adopt` does not wait for it."""

    def test_the_ceiling_is_filed_apart_and_not_as_migration_work(self):
        f = finding("AG001", "13000 characters, over 12000")
        f["path"] = "AGENTS.md"
        k = ("AG001", "AGENTS.md")
        self.assertEqual(migrate.bucket_of(f, k, {}, {k: f}), "over_cap")
        self.assertEqual(migrate.bucket_of(f, k, {k: f}, {k: f}), "over_cap")
        self.assertFalse(migrate.adopt_clears(f))

    def test_an_annotation_about_the_ceiling_goes_with_it(self):
        # Under `require_all` the warning brings an `AN003`; under NEW it would refuse the
        # adoption the warning itself does not.
        f = finding("AN003", "[AG001] carries no annotation, and this repository asked for "
                             "all of them with `require_all`")
        k = ("AN003", "AGENTS.md")
        self.assertEqual(migrate.bucket_of(f, k, {}, {k: f}), "over_cap")
        other = finding("AN003", "[REG014] carries no annotation")
        self.assertEqual(migrate.bucket_of(other, k, {}, {k: other}), "new")

    def test_the_rest_is_filed_as_before(self):
        k = ("REG014", "OPEN.md")
        f = finding("REG014", "something to repair")
        self.assertEqual(migrate.bucket_of(f, k, {}, {k: f}), "new")
        self.assertEqual(migrate.bucket_of(f, k, {k: f}, {k: f}), "already_there")
        self.assertEqual(migrate.bucket_of(f, k, {k: f}, {}), "gone")
        self.assertEqual(migrate.bucket_of(finding("FW001", "x"), ("FW001", "framework.yaml"),
                                           {}, {}), "version_line")
        accepted = dict(f, accepted={"reason": "r", "clears_when": "c"})
        self.assertEqual(migrate.bucket_of(f, k, {}, {k: accepted}), "accepted")


class PointersOfAgents(unittest.TestCase):
    """`AG002`, from 4.20.0: a pointer of `AGENTS.md` to nothing, or a file of `regole/` nothing
    points to. A repair of the project's own text, which nothing in the adoption waits for and
    `--adopt` does not change -- it reads the project's sections, not the framework's --, so it
    is NEW, as `FM007`, `REF009` and `REG018` are: not a size brought down over time."""

    def test_the_pointers_are_migration_work(self):
        f = finding("AG002", "`docs/runbook.md`, named at line 12, is not in the repository")
        f["path"] = "AGENTS.md"
        k = ("AG002", "AGENTS.md")
        self.assertNotIn("AG002", migrate.OVER_CAP)
        self.assertEqual(migrate.bucket_of(f, k, {}, {k: f}), "new")
        self.assertFalse(migrate.adopt_clears(f))
        about = finding("AN003", "[AG002] carries no annotation")
        self.assertEqual(migrate.bucket_of(about, ("AN003", "AGENTS.md"), {},
                                           {("AN003", "AGENTS.md"): about}), "new")


if __name__ == "__main__":
    unittest.main()
