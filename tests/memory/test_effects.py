"""The effects with their text (4.22.0): the one reader, and the pure function that applies them,
`effects.apply` / `effects.outcome`, which `join --effects` runs with git around it. No git here:
texts in, texts out."""
from __future__ import annotations

import importlib.util
import sys
import unittest

from test_phase0 import ROOT


def _validator():
    spec = importlib.util.spec_from_file_location("effects_validator",
                                                  ROOT / "skills/audit/scripts/validate.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["effects_validator"] = module
    spec.loader.exec_module(module)
    return module


v = _validator()
E = v._effects

BRIEF = """---
schema: framework/product-brief/v1
artifact_type: product-brief
lifecycle: living
---

# Brief

<!-- section: what -->
## What it does

It reads file Y.

<!-- section: what-today -->
### Today

Old today.

<!-- section: later -->
## Later

Later text.
"""

REGISTER = """---
schema: framework/open-register/v1
artifact_type: open-register
lifecycle: living
entries:
  # the first decision, above its row
  OD-012:
    status: open   # still open
    affects: [products/a/BRIEF.md#what]
  OD-013:
    status: open
---

# Open

## §1 · Cost high

The guidance of the group.

### OD-012 · Which catalog

The old body of 12.

### OD-013 · Other

The body of 13.

---

# §2 · Known issues
"""


def effect(block: str) -> "E.Effect":
    found, problems = E.read("# Effetti\n\n" + block)
    if problems:
        raise AssertionError(problems)
    (one,) = found
    return one


def written(target: str, kind: str, text: str | None = None, fields: str | None = None,
            when: str = "") -> "E.Effect":
    rows = [f"## {target}", "- Da: DEC-001", f"- Tipo: {kind}"]
    if when:
        rows.append(f"- Quando: {when}")
    if text is not None:
        rows += ["- Testo:", "  ```", *(f"  {x}" if x else "" for x in text.split("\n")), "  ```"]
    if fields is not None:
        rows += ["- Campi:", "  ```yaml", *(f"  {x}" for x in fields.split("\n")), "  ```"]
    rows.append("- Perché: p")
    return effect("\n".join(rows) + "\n")


def described(target: str, becomes: str = "something else") -> "E.Effect":
    return effect(f"## {target}\n- Da: DEC-001\n- Diventa vero: {becomes}\n- Perché: p\n")


class Reading(unittest.TestCase):
    def test_the_text_is_word_for_word(self):
        e = effect("## products/a/BRIEF.md#what\n- Da: DEC-110, CHG-031\n- Tipo: sostituisce\n"
                   "- Quando: dopo il merge di CHG-031\n- Testo:\n  ````markdown\n  ### Catalogo\n"
                   "  Il catalogo.\n\n      code, indented\n  ```inner\n  ```\n  ````\n"
                   "- Perché: DEC-110 §2;\n  atlas@abc src/\n")
        self.assertEqual(e.text, "### Catalogo\nIl catalogo.\n\n    code, indented\n```inner\n```\n")
        self.assertEqual((e.kind, e.condition, e.sources), (E.REPLACE, ("merge", "CHG-031"),
                                                             ["DEC-110", "CHG-031"]))
        self.assertEqual(e.why, "DEC-110 §2; atlas@abc src/")
        self.assertEqual(e.end, 17)

    def test_below_the_pin_the_three_lines_alone(self):
        text = "# Effetti\n\n" + "\n".join(
            ["## products/a/BRIEF.md#what", "- Da: DEC-1", "- Tipo: toglie", "- Perché: p"]) + "\n"
        _, problems = E.read(text, full=False)
        self.assertTrue(any("`Tipo` is not one of the three lines" in p for _, p in problems))
        self.assertTrue(any("has no `Diventa vero`" in p for _, p in problems))
        self.assertEqual(E.read(text)[1], [])

    def test_what_does_not_read(self):
        cases = {
            "## d.md#s\n- Da: x\n- Tipo: aggiunge\n- Diventa vero: y\n- Testo:\n  ```\n  t\n  ```\n- Perché: p\n":
                "one or the other",
            "## d.md#s\n- Da: x\n- Tipo: toglie\n- Testo:\n  ```\n  t\n  ```\n- Perché: p\n":
                "carries a `Testo` or `Campi`: nothing",
            "## d.md#s\n- Da: x\n- Tipo: aggiunge\n- Perché: p\n": "adds (`aggiunge`) and has no `Testo`",
            "## d.md\n- Da: x\n- Tipo: sostituisce\n- Testo:\n  ```\n  t\n  ```\n- Perché: p\n":
                "there only `aggiunge`",
            "## d.md#s\n- Da: x\n- Tipo: rifà\n- Testo:\n  ```\n  t\n  ```\n- Perché: p\n": "`Tipo: rifà`",
            "## d.md#s\n- Da: x\n- Diventa vero: y\n- Quando: domani\n- Perché: p\n": "`Quando: domani`",
            "## d.md#K\n- Da: x\n- Tipo: sostituisce\n- Campi:\n  ```yaml\n  - a\n  ```\n- Perché: p\n":
                "not a mapping",
            "## d.md#K\n- Da: x\n- Tipo: sostituisce\n- Campi:\n  ```yaml\n  a: [\n  ```\n- Perché: p\n":
                "not YAML",
            "## d.md#s\n- Da: x\n- Tipo: aggiunge\n- Testo:\n  ```\n  t\n- Perché: p\n": "never closed",
            "## d.md#s\n- Da: x\n- Tipo: aggiunge\n- Testo: inline\n- Perché: p\n": "nothing after the colon",
        }
        for text, said in cases.items():
            _, problems = E.read(text)
            self.assertTrue(any(said in p for _, p in problems), (text, problems))


class Applying(unittest.TestCase):
    def run_one(self, e, text=BRIEF, path="products/a/BRIEF.md"):
        texts, stops = E.apply({path: text}, [("work/x", e)])
        self.assertEqual(stops, [])
        return texts[path]

    def test_replace_a_section_and_what_is_inside_it(self):
        after = self.run_one(written("products/a/BRIEF.md#what", E.REPLACE, "It reads service X."))
        self.assertIn("## What it does\n\nIt reads service X.\n\n<!-- section: later -->", after)
        self.assertNotIn("Today", after)

    def test_add_at_the_end_of_the_section_s_own_lines(self):
        after = self.run_one(written("products/a/BRIEF.md#what", E.ADD, "And service Z."))
        self.assertIn("It reads file Y.\n\nAnd service Z.\n\n<!-- section: what-today -->", after)

    def test_add_with_no_anchor_at_the_end(self):
        after = self.run_one(written("products/a/BRIEF.md", E.ADD, "At the end."))
        self.assertTrue(after.endswith("Later text.\n\nAt the end.\n"), after)

    def test_take_a_section_off_with_its_marker(self):
        after = self.run_one(written("products/a/BRIEF.md#what-today", E.REMOVE))
        self.assertNotIn("what-today", after)
        self.assertIn("It reads file Y.\n\n<!-- section: later -->", after)

    def test_crlf_kept(self):
        after = self.run_one(written("products/a/BRIEF.md#later", E.ADD, "More."),
                             text=BRIEF.replace("\n", "\r\n"))
        self.assertIn("Later text.\r\n\r\nMore.\r\n", after)
        self.assertNotIn("\n\n", after.replace("\r\n", "|"))

    def test_an_entry_its_section_to_the_rule_and_its_row_with_its_comments(self):
        e = written("products/a/OPEN.md#OD-013", E.REPLACE,
                    "### OD-013 · Other, decided\n\nDecided by DEC-001.",
                    "status: decided  # by the join\nclosed_by: DEC-001")
        after = self.run_one(e, REGISTER, "products/a/OPEN.md")
        self.assertIn("  OD-013:\n    status: decided  # by the join\n    closed_by: DEC-001\n---",
                      after)
        self.assertIn("  # the first decision, above its row\n  OD-012:\n    status: open   # still open",
                      after)
        self.assertIn("### OD-013 · Other, decided\n\nDecided by DEC-001.\n\n---\n\n# §2", after)
        self.assertIn("The guidance of the group.", after)
        # A row that does not read back as `Campi` with the rest as it was is not written: here
        # another row aliases the one replaced.
        aliased = REGISTER.replace("  OD-013:\n    status: open\n",
                                   "  OD-013: &row\n    status: open\n  OD-014: *row\n")
        _, stops = E.apply({"products/a/OPEN.md": aliased},
                           [("work/x", written("products/a/OPEN.md#OD-013", E.REPLACE,
                                               fields="status: decided"))])
        self.assertEqual([s.kind for s in stops], [E.UNFIT])
        self.assertIn("does not read back", stops[0].why)
        # A region the validator generates is not an effect's to write.
        union = ("# Open\n\n<!-- section: parking -->\n## Parking\n\n- a line\n\n"
                 "<!-- generated: open-union -->\nx\n<!-- /generated -->\n")
        _, stops = E.apply({"OPEN.md": union},
                           [("work/x", written("OPEN.md#parking", E.REPLACE, "## Parking\n\n- y"))])
        self.assertEqual([s.kind for s in stops], [E.UNFIT])
        self.assertIn("generates", stops[0].why)
        after, stops = E.apply({"OPEN.md": union},
                               [("work/x", written("OPEN.md", E.ADD, "At the end."))])
        self.assertEqual(stops, [])
        self.assertTrue(after["OPEN.md"].endswith("<!-- /generated -->\n\nAt the end.\n"))
        # Its heading at the level of the one there, naming the entry.
        for head in ("## OD-013 · x\n\nt", "### OD-014 · x\n\nt"):
            _, stops = E.apply({"products/a/OPEN.md": REGISTER},
                               [("work/x", written("products/a/OPEN.md#OD-013", E.REPLACE, head))])
            self.assertEqual([s.kind for s in stops], [E.UNFIT], head)

    def test_what_an_anchor_allows(self):
        rsk = ("---\nartifact_type: risk-register\nrisks:\n  RSK-001: {grade: high}\n---\n\n"
               "# Risks\n\n| RSK-001 | high |\n")
        cases = [("products/a/OPEN.md", REGISTER, written("products/a/OPEN.md#OD-013", E.ADD, "t")),
                 ("RSK.md", rsk, written("RSK.md#RSK-001", E.REPLACE, "| RSK-001 | low |")),
                 ("products/a/BRIEF.md", BRIEF, written("products/a/BRIEF.md#what", E.REPLACE,
                                                        "t", "a: 1"))]
        for path, text, e in cases:
            _, stops = E.apply({path: text}, [("work/x", e)])
            self.assertEqual([s.kind for s in stops], [E.UNFIT], e.target)
        # A row described is left, for whoever runs the join to write.
        done = E.outcome({"RSK.md": rsk}, [("work/x", described("RSK.md#RSK-001"))])
        self.assertEqual((done.stops, [(s, e.target) for s, e, _, _ in done.left]),
                         ([], [("work/x", "RSK.md#RSK-001")]))


class Stopping(unittest.TestCase):
    texts = {"products/a/BRIEF.md": BRIEF}

    def test_two_sources_that_meet_stop_and_a_choice_settles_them(self):
        outer = written("products/a/BRIEF.md#what", E.REPLACE, "Outer.")
        inner = written("products/a/BRIEF.md#what-today", E.REPLACE, "Inner.")
        effects = [("work/x", outer), ("work/y", inner)]
        texts, stops = E.apply(self.texts, effects)
        self.assertEqual([(s.kind, s.sources) for s in stops], [(E.MEETING, ("work/x", "work/y"))])
        self.assertEqual(texts, self.texts)
        done = E.outcome(self.texts, effects, take={"products/a/BRIEF.md#what": "work/x"})
        self.assertEqual(done.stops, [])
        self.assertEqual([(s, e.target, chosen) for s, e, _, chosen in done.left],
                         [("work/y", "products/a/BRIEF.md#what-today", "work/x")])
        self.assertIn("Outer.", done.texts["products/a/BRIEF.md"])
        # A choice that names a source with nothing there.
        _, stops = E.apply(self.texts, effects, take={"products/a/BRIEF.md#what": "work/z"})
        self.assertIn(E.TAKE, [s.kind for s in stops])

    def test_the_whole_document_and_a_section_meet(self):
        _, stops = E.apply(self.texts, [
            ("work/x", written("products/a/BRIEF.md", E.ADD, "End.")),
            ("work/y", written("products/a/BRIEF.md#later", E.ADD, "Later."))])
        self.assertEqual([s.kind for s in stops], [E.MEETING])
        self.assertIn("the whole document and a section of it", stops[0].why)

    def test_one_source_in_its_order(self):
        made = written("products/a/BRIEF.md", E.ADD,
                       "<!-- section: new -->\n## New\n\nNew text.")
        then = written("products/a/BRIEF.md#new", E.REPLACE, "Rewritten.")
        texts, stops = E.apply(self.texts, [("work/x", made), ("work/x", then)])
        self.assertEqual(stops, [])
        self.assertTrue(texts["products/a/BRIEF.md"].endswith("## New\n\nRewritten.\n"))

    def test_keys_of_a_map_do_not_nest(self):
        glossary = ("---\nartifact_type: glossary\nterms:\n  cliente: {}\n  cliente-attivo: {}\n"
                    "---\n\n# G\n\n### cliente\n\nA.\n\n### cliente-attivo\n\nB.\n")
        _, stops = E.apply({"GLOSSARY.md": glossary}, [
            ("work/x", written("GLOSSARY.md#cliente", E.REPLACE, "### cliente\n\nA2.")),
            ("work/y", written("GLOSSARY.md#cliente-attivo", E.REPLACE, "### cliente-attivo\n\nB2."))])
        self.assertEqual(stops, [])

    def test_described_absent_and_waiting(self):
        texts, stops = E.apply(self.texts, [("work/x", described("products/a/BRIEF.md#what"))])
        self.assertEqual([s.kind for s in stops], [E.DESCRIBED])
        _, stops = E.apply(self.texts, [("work/x", written("products/a/BRIEF.md#gone", E.ADD, "t"))])
        self.assertEqual([s.kind for s in stops], [E.ABSENT])
        late = written("products/a/BRIEF.md#later", E.ADD, "Late.", when="dopo il merge di CHG-007")
        done = E.outcome(self.texts, [("work/x", late)], holds=lambda e: False)
        self.assertEqual((done.stops, [e.target for _, e in done.waiting]),
                         ([], ["products/a/BRIEF.md#later"]))
        self.assertEqual(done.texts, self.texts)
        # Waiting, it still meets: two texts for one place are chosen at the join that has both.
        other = written("products/a/BRIEF.md#later", E.REPLACE, "Now.")
        _, stops = E.apply(self.texts, [("work/x", late), ("work/y", other)], holds=lambda e: False)
        self.assertEqual([s.kind for s in stops], [E.MEETING])


if __name__ == "__main__":
    unittest.main()


class FrontMatterOnce(unittest.TestCase):
    """A front matter read once for one text of it (step 9), a copy of its own at every call."""

    def test_read_once_and_copied(self):
        text = REGISTER
        E._METAS.clear()
        calls = []
        load = E.strict_yaml.load
        E.strict_yaml.load = lambda raw: (calls.append(raw), load(raw))[1]
        try:
            first = E._meta(text)
            first["entries"]["OD-013"]["status"] = "changed by a caller"
            second = E._meta(text.replace("Open", "Open, its body changed"))
        finally:
            E.strict_yaml.load = load
        self.assertEqual(len(calls), 1)
        self.assertEqual(second["entries"]["OD-013"]["status"], "open")



def passage(target: str, kind: str, before: str, text: str | None = None, when: str = "",
            da: str = "DEC-001") -> "E.Effect":
    rows = [f"## {target}", f"- Da: {da}", f"- Tipo: {kind}"]
    if when:
        rows.append(f"- Quando: {when}")
    rows += ["- Prima:", "  ```", *(f"  {x}" if x else "" for x in before.split("\n")), "  ```"]
    if text is not None:
        rows += ["- Testo:", "  ```", *(f"  {x}" if x else "" for x in text.split("\n")), "  ```"]
    rows.append("- Perché: p")
    return effect("\n".join(rows) + "\n")


STATE = """---
artifact_type: risk-register
lifecycle: living
risks:
  RSK-001:
    state: open
  RSK-002:
    state: open
---

# Risks

<!-- section: state -->
# §state

| ID | Risk | Owner |
|---|---|---|
| RSK-001 | one | a |
| RSK-002 | two | b |

<!-- section: events -->
# §events

| Date | `RSK` | Event |
|---|---|---|
| 2026-01-02 | RSK-001 | it happened |
"""


class Passages(unittest.TestCase):
    """The form with `Prima` (4.22.0, after the gate G-E1): a passage of whole lines, found once."""
    path = "products/a/OPEN.md"

    def test_read_word_for_word_and_below_the_pin_no_line(self):
        e = passage(self.path, E.REPLACE, "  OD-013:\n    status: open\n", "  OD-013:\n    status: x")
        self.assertEqual((e.before, e.text), ("  OD-013:\n    status: open\n\n",
                                              "  OD-013:\n    status: x\n"))
        self.assertNotEqual(e.key, e.target)
        self.assertTrue(e.key.startswith(f"{self.path} ~"))
        # A line replaced and a line added after it, by one thread: two keys.
        self.assertNotEqual(passage(self.path, E.ADD, "a", "b").key,
                            passage(self.path, E.REPLACE, "a", "b").key)
        text = "# Effetti\n\n## d.md\n- Da: x\n- Prima:\n  ```\n  a\n  ```\n- Diventa vero: y\n- Perché: p\n"
        _, problems = E.read(text, full=False)
        self.assertTrue(any("`Prima` is not one of the three lines" in p for _, p in problems))

    def test_what_does_not_read(self):
        cases = {
            "## d.md\n- Da: x\n- Tipo: toglie\n- Prima:\n  ```\n\n  ```\n- Perché: p\n": "an empty `Prima`",
            "## d.md#K\n- Da: x\n- Tipo: sostituisce\n- Prima:\n  ```\n  a\n  ```\n- Campi:\n  ```yaml\n  a: 1\n  ```\n- Perché: p\n":
                "has `Prima` and `Campi`",
            "## d.md\n- Da: x\n- Tipo: aggiunge\n- Prima:\n  ```\n  a\n  ```\n- Perché: p\n":
                "after its `Prima` and has no `Testo`",
            "## d.md\n- Da: x\n- Prima:\n  ```\n  a\n  ```\n- Diventa vero: y\n- Perché: p\n":
                "one or the other",
            "## d.md#s\n- Da: x\n- Tipo: aggiunge\n- Quando: dopo il merge di CHG-1 e dopo l'atto su DEC-2\n- Testo:\n  ```\n  t\n  ```\n- Perché: p\n":
                "has two conditions",
        }
        for text, said in cases.items():
            _, problems = E.read(text)
            self.assertTrue(any(said in p for _, p in problems), (text, problems))
        # On the whole document a passage is replaced or taken off, as an anchor is not.
        for kind, text in ((E.REPLACE, "b"), (E.REMOVE, None)):
            self.assertEqual(E._format_problems(passage("d.md", kind, "a", text)), [])
        for act in ("DEC-2", "CHG-31", "ICG-4", "beta/ICG-4"):
            e = written("d.md#s", E.ADD, "t", when=f"dopo l'atto su {act}")
            self.assertEqual(e.condition, ("act", act))

    def test_replace_take_off_and_add_after_word_for_word(self):
        front = passage(self.path, E.REPLACE, "  OD-013:\n    status: open",
                        "  OD-013:\n    status: closed\n    closed_by: DEC-001")
        body = passage(self.path, E.REMOVE, "### OD-013 · Other\n\nThe body of 13.\n")
        after = passage(self.path, E.ADD, "The old body of 12.", "A line right under it.")
        texts, stops = E.apply({self.path: REGISTER}, [("work/x", front), ("work/x", body),
                                                       ("work/x", after)])
        self.assertEqual(stops, [])
        out = texts[self.path]
        self.assertIn("  OD-013:\n    status: closed\n    closed_by: DEC-001\n---", out)
        self.assertIn("The old body of 12.\nA line right under it.\n\n---", out)
        self.assertNotIn("The body of 13.", out)

    def test_not_there_or_twice_is_absent_and_nothing_is_written(self):
        gone = passage(self.path, E.REPLACE, "Not a line of it.", "x")
        twice = passage(self.path, E.ADD, "---", "x")
        for e, said in ((gone, "is not in the document"), (twice, "3 times, at lines 1, 12, 28")):
            texts, stops = E.apply({self.path: REGISTER}, [("work/x", e)])
            self.assertEqual([s.kind for s in stops], [E.ABSENT])
            self.assertIn(said, stops[0].why)
            self.assertEqual(texts[self.path], REGISTER)
        # Within its anchor, lines the document holds twice are found once: the row of the entry.
        twin = REGISTER.replace("    status: open   # still open", "    status: open")
        _, stops = E.apply({self.path: twin}, [("work/x", passage(
            self.path, E.ADD, "    status: open", "    note: y"))])
        self.assertEqual([s.kind for s in stops], [E.ABSENT])
        texts, stops = E.apply({self.path: twin}, [("work/x", passage(
            f"{self.path}#OD-013", E.ADD, "    status: open", "    note: y"))])
        self.assertEqual(stops, [])
        self.assertIn("  OD-013:\n    status: open\n    note: y\n---", texts[self.path])

    def test_an_entry_anchor_holds_the_lines_that_name_it(self):
        index = REGISTER.replace("# §2 · Known issues\n", "# §2 · Known issues\n\n# §4 · Index\n\n"
                                 "- OD-012 · open\n- OD-013 · open\n")
        texts, stops = E.apply({self.path: index}, [("work/x", passage(
            f"{self.path}#OD-013", E.REMOVE, "- OD-013 · open"))])
        self.assertEqual(stops, [])
        self.assertIn("- OD-012 · open\n", texts[self.path])
        self.assertNotIn("- OD-013 · open", texts[self.path])

    def test_a_front_matter_or_a_yaml_that_would_not_read_is_unfit(self):
        broken = passage(self.path, E.REPLACE, "  OD-013:\n    status: open", "  OD-013: [\n")
        _, stops = E.apply({self.path: REGISTER}, [("work/x", broken)])
        self.assertEqual([s.kind for s in stops], [E.UNFIT])
        self.assertIn("front matter would no longer read", stops[0].why)
        plan = "lifecycle: living\nthresholds:\n  recall: 0.8\n"
        texts, stops = E.apply({"evals/plan.yaml": plan}, [("work/x", passage(
            "evals/plan.yaml", E.REPLACE, "  recall: 0.8", "  recall: 0.85"))])
        self.assertEqual((stops, texts["evals/plan.yaml"]), ([], plan.replace("0.8", "0.85")))
        _, stops = E.apply({"evals/plan.yaml": plan}, [("work/x", passage(
            "evals/plan.yaml", E.REPLACE, "  recall: 0.8", "  recall: [0.8"))])
        self.assertEqual([s.kind for s in stops], [E.UNFIT])
        self.assertIn("YAML would no longer read", stops[0].why)

    def test_a_row_added_to_a_table(self):
        row = "| 2026-02-03 | RSK-002 | it happened too |"
        texts, stops = E.apply({"RSK.md": STATE}, [
            ("work/x", passage("RSK.md#events", E.ADD, "| 2026-01-02 | RSK-001 | it happened |", row)),
            ("work/y", passage("RSK.md#RSK-002", E.REPLACE, "| RSK-002 | two | b |",
                               "| RSK-002 | two, mitigated | b |"))])
        self.assertEqual(stops, [])
        self.assertIn("| 2026-01-02 | RSK-001 | it happened |\n" + row + "\n", texts["RSK.md"])
        self.assertIn("| RSK-002 | two, mitigated | b |\n\n<!-- section: events -->", texts["RSK.md"])
        # On an anchor, a text opening with `|` goes on under a section that ends with a table.
        texts, stops = E.apply({"RSK.md": STATE}, [("work/x", written("RSK.md#events", E.ADD, row))])
        self.assertEqual(stops, [])
        self.assertTrue(texts["RSK.md"].endswith("| it happened |\n" + row + "\n"), texts["RSK.md"])


class Meetings(unittest.TestCase):
    """Where two sources meet with a passage: by the lines each holds on the texts before any is
    applied (4.22.0, after the gate G-E1)."""

    def test_two_threads_on_one_document_meet_only_on_one_paragraph(self):
        x = passage("products/a/BRIEF.md", E.REPLACE, "It reads file Y.", "It reads service X.")
        y = passage("products/a/BRIEF.md", E.REPLACE, "Later text.", "Later, rewritten.")
        texts, stops = E.apply({"products/a/BRIEF.md": BRIEF}, [("work/x", x), ("work/y", y)])
        self.assertEqual(stops, [])
        self.assertIn("It reads service X.", texts["products/a/BRIEF.md"])
        self.assertIn("Later, rewritten.", texts["products/a/BRIEF.md"])
        # The same paragraph: a meeting, not the second finding it gone.
        z = passage("products/a/BRIEF.md", E.REPLACE, "It reads file Y.", "It reads file W.")
        _, stops = E.apply({"products/a/BRIEF.md": BRIEF}, [("work/x", x), ("work/z", z)])
        self.assertEqual([s.kind for s in stops], [E.MEETING])
        self.assertIn("the passage at line", stops[0].why)

    def test_a_passage_inside_a_section_another_source_anchors(self):
        inside = passage("products/a/BRIEF.md", E.ADD, "Old today.", "More today.")
        on = written("products/a/BRIEF.md#what", E.REPLACE, "Outer.")
        apart = written("products/a/BRIEF.md#later", E.ADD, "Later still.")
        _, stops = E.apply({"products/a/BRIEF.md": BRIEF}, [("work/x", inside), ("work/y", on)])
        self.assertEqual([s.kind for s in stops], [E.MEETING])
        _, stops = E.apply({"products/a/BRIEF.md": BRIEF}, [("work/x", inside), ("work/y", apart)])
        self.assertEqual(stops, [])

    def test_a_choice_leaves_what_meets_nothing_of_the_source_taken(self):
        x = passage("products/a/BRIEF.md", E.REPLACE, "It reads file Y.", "X.")
        z = passage("products/a/BRIEF.md", E.REPLACE, "It reads file Y.", "Z.")
        z2 = passage("products/a/BRIEF.md", E.REPLACE, "Later text.", "Z later.")
        done = E.outcome({"products/a/BRIEF.md": BRIEF}, [("work/x", x), ("work/z", z),
                                                          ("work/z", z2)],
                         take={"products/a/BRIEF.md": "work/x"})
        self.assertEqual(done.stops, [])
        self.assertEqual([(s, e.before) for s, e, _, _ in done.left], [("work/z", z.before)])
        self.assertIn("Z later.", done.texts["products/a/BRIEF.md"])


class RisksAndStack(unittest.TestCase):
    """On `RSK` and `STACK` what is described is left to whoever runs the join, with an anchor or
    none (4.22.0, after the gate G-E1); what is written, the script writes."""

    def test_described_is_left_anywhere_on_them(self):
        for target in ("RSK.md", "RSK.md#events", "RSK.md#RSK-001"):
            done = E.outcome({"RSK.md": STATE}, [("work/x", described(target))])
            self.assertEqual((done.stops, [e.target for _, e, _, _ in done.left]), ([], [target]))
        done = E.outcome({"products/a/BRIEF.md": BRIEF},
                         [("work/x", described("products/a/BRIEF.md"))])
        self.assertEqual([s.kind for s in done.stops], [E.DESCRIBED])

    def test_two_sources_on_one_of_them_still_meet(self):
        # Left as it was, and said: two threads describing on one target of `RSK` meet by name,
        # as two rows did; one describing on the whole of it meets the passage of another.
        _, stops = E.apply({"RSK.md": STATE}, [("work/x", described("RSK.md#events")),
                                               ("work/y", described("RSK.md#events"))])
        self.assertEqual([s.kind for s in stops], [E.MEETING])
        # Chosen by `--take`, the one not taken is the person's to write all the same, said so.
        pair = [("work/x", described("RSK.md#events")), ("work/y", described("RSK.md#events"))]
        done = E.outcome({"RSK.md": STATE}, pair, take={"RSK.md#events": "work/x"})
        self.assertEqual((done.stops, [(s, c) for s, _, c in E.rows_left({"RSK.md": STATE}, done.left)]),
                         ([], [("work/y", "work/x"), ("work/x", None)]))
        # The effect taken in its place, by which the join commits the choice.
        self.assertIs(done.taken_by[id(pair[1][1])][1], pair[0][1])
        # Elsewhere a source not taken is nobody's to write.
        on_brief = [("work/x", written("products/a/BRIEF.md#later", E.REPLACE, "x")),
                    ("work/y", written("products/a/BRIEF.md#later", E.REPLACE, "y"))]
        done = E.outcome({"products/a/BRIEF.md": BRIEF}, on_brief,
                         take={"products/a/BRIEF.md#later": "work/x"})
        self.assertEqual((len(done.left), E.rows_left({"products/a/BRIEF.md": BRIEF}, done.left)),
                         (1, []))
        _, stops = E.apply({"RSK.md": STATE}, [
            ("work/x", described("RSK.md")),
            ("work/y", passage("RSK.md#RSK-002", E.REPLACE, "| RSK-002 | two | b |",
                               "| RSK-002 | two, low | b |"))])
        self.assertEqual([s.kind for s in stops], [E.MEETING])

    def test_written_on_a_row_only_as_a_passage(self):
        _, stops = E.apply({"RSK.md": STATE}, [("work/x", written("RSK.md#RSK-001", E.REPLACE,
                                                                   "| RSK-001 | one | c |"))])
        self.assertEqual([s.kind for s in stops], [E.UNFIT])
        self.assertIn("there the script writes a passage", stops[0].why)
        texts, stops = E.apply({"RSK.md": STATE}, [("work/x", passage(
            "RSK.md#RSK-001", E.REPLACE, "  RSK-001:\n    state: open", "  RSK-001:\n    state: closed"))])
        self.assertEqual(stops, [])
        self.assertIn("  RSK-001:\n    state: closed\n  RSK-002:", texts["RSK.md"])


class Behind(unittest.TestCase):
    """A `sostituisce` or a `toglie` on an anchor held to what its thread read (`seen`)."""
    path = "products/a/BRIEF.md"

    def test_changed_after_the_thread_read_it(self):
        e = written(f"{self.path}#later", E.REPLACE, "Later, rewritten.")
        read = BRIEF.replace("Later text.", "Later text, as it was.")
        texts, stops = E.apply({self.path: BRIEF}, [("work/x", e)], seen={"work/x": {self.path: read}})
        self.assertEqual([s.kind for s in stops], [E.BEHIND])
        self.assertIn("changed after its thread read it", stops[0].why)
        self.assertEqual(texts[self.path], BRIEF)
        # Not changed, read elsewhere in the document, not read at all, or rewritten at the join.
        elsewhere = BRIEF.replace("It reads file Y.", "It read file Y.")
        for seen in ({"work/x": {self.path: BRIEF}}, {"work/x": {self.path: elsewhere}},
                     {"work/x": {}}, {}, None):
            _, stops = E.apply({self.path: BRIEF}, [("work/x", e)], seen=seen)
            self.assertEqual(stops, [], seen)
        fresh = written(f"{self.path}#later", E.REPLACE, "Later, rewritten.")
        fresh.fresh = True
        _, stops = E.apply({self.path: BRIEF}, [("work/x", fresh)], seen={"work/x": {self.path: read}})
        self.assertEqual(stops, [])

    def test_only_what_writes_over(self):
        read = BRIEF.replace("Later text.", "Later text, as it was.")
        for e in (written(f"{self.path}#later", E.ADD, "More."),
                  passage(self.path, E.REPLACE, "Later text.", "x")):
            _, stops = E.apply({self.path: BRIEF}, [("work/x", e)], seen={"work/x": {self.path: read}})
            self.assertEqual(stops, [], e.kind)
        e = written(f"{self.path}#what-today", E.REMOVE)
        _, stops = E.apply({self.path: BRIEF}, [("work/x", e)], seen={"work/x": {
            self.path: BRIEF.replace("Old today.", "Older today.")}})
        self.assertEqual([s.kind for s in stops], [E.BEHIND])
        # An entry: its row where `Campi` writes it.
        row = written("products/a/OPEN.md#OD-013", E.REPLACE, fields="status: decided")
        _, stops = E.apply({"products/a/OPEN.md": REGISTER}, [("work/x", row)], seen={"work/x": {
            "products/a/OPEN.md": REGISTER.replace("  OD-013:\n    status: open",
                                                   "  OD-013:\n    status: parked")}})
        self.assertEqual([s.kind for s in stops], [E.BEHIND])
        # What its thread did not have it did not read: a section, a row, not there then.
        cases = [(self.path, BRIEF, written(f"{self.path}#later", E.REPLACE, "x"),
                  BRIEF.replace("<!-- section: later -->\n", "")),
                 ("products/a/OPEN.md", REGISTER, row,
                  REGISTER.replace("  OD-013:\n    status: open\n", ""))]
        for path, now, e, then in cases:
            _, stops = E.apply({path: now}, [("work/x", e)], seen={"work/x": {path: then}})
            self.assertEqual(stops, [], e.target)


class Waited(unittest.TestCase):
    """What `--finish` keeps waiting, a `sostituisce` or a `toglie` on an anchor, with `Visto`, the
    fingerprint of what its anchor held as its thread read it, held to it at a later join."""
    path = "products/a/BRIEF.md"

    def test_held_to_what_it_saw(self):
        e = written(f"{self.path}#later", E.REPLACE, "Later, rewritten.")
        read = BRIEF.replace("Later text.", "Later text, as it was.")
        e.seen_as = E.fingerprint(read, e)
        self.assertRegex(e.seen_as, r"^[0-9a-f]{12}$")
        texts, stops = E.apply({self.path: BRIEF}, [(E.WAITING, e)], seen={})
        self.assertEqual(([s.kind for s in stops], texts[self.path]), ([E.BEHIND], BRIEF))
        self.assertIn("while it waited (`Visto`)", stops[0].why)
        # As it saw it, rewritten at the join, or kept with no `Visto`: written.
        same = written(f"{self.path}#later", E.REPLACE, "Later, rewritten.")
        same.seen_as = E.fingerprint(BRIEF, same)
        fresh = written(f"{self.path}#later", E.REPLACE, "Later, rewritten.")
        fresh.seen_as, fresh.fresh = e.seen_as, True
        for x in (same, fresh, written(f"{self.path}#later", E.REPLACE, "Later, rewritten.")):
            _, stops = E.apply({self.path: BRIEF}, [(E.WAITING, x)], seen={})
            self.assertEqual(stops, [], x.seen_as)
        # Only beside a `sostituisce` or a `toglie` on an anchor, twelve digits.
        self.assertIsNone(E.fingerprint(BRIEF, written(f"{self.path}#later", E.ADD, "x")))
        self.assertIsNone(E.fingerprint(BRIEF, passage(self.path, E.REPLACE, "Later text.", "x")))
        ok = "## products/a/BRIEF.md#later\n- Da: DEC-001\n- Tipo: toglie\n- Visto: 0123456789ab\n- Perché: p\n"
        self.assertEqual(E.read("# Effetti\n\n" + ok)[1], [])
        for bad in (ok.replace("0123456789ab", "later"), ok.replace("#later", ""),
                    ok.replace("- Tipo: toglie", "- Tipo: aggiunge\n- Testo:\n  ```\n  x\n  ```")):
            self.assertTrue(any("`Visto" in why for _, why in E.read("# Effetti\n\n" + bad)[1]), bad)


class OnceEach(unittest.TestCase):
    """An effect's key once in its file: the join settles by it (`Effect.key`)."""

    def test_a_key_twice(self):
        anchored = written("products/a/BRIEF.md#later", E.REPLACE, "x")
        twice = "# Effetti\n\n" + "\n".join(
            [_block(written("products/a/BRIEF.md#later", E.REPLACE, "x")),
             _block(written("products/a/BRIEF.md#later", E.REPLACE, "y"))])
        _, problems = E.read(twice)
        self.assertEqual([why[:39] for _, why in problems],
                         ["products/a/BRIEF.md#later is said again"])
        self.assertEqual(problems[0][0], 12)
        # Two passages: by their `Tipo` and their `Prima`.
        def two(kind_b, before_b):
            return "# Effetti\n\n" + "\n".join(
                [_block(passage("products/a/BRIEF.md", E.ADD, "Later text.", "a")),
                 _block(passage("products/a/BRIEF.md", kind_b, before_b, "b"))])
        self.assertEqual(len(E.read(two(E.ADD, "Later text."))[1]), 1)
        self.assertEqual(E.read(two(E.REPLACE, "Later text."))[1], [])
        self.assertEqual(E.read(two(E.ADD, "Old today."))[1], [])
        # Below the format, as it was.
        self.assertEqual(E.read(twice.replace("- Tipo: sostituisce\n", "").replace(
            "- Testo:\n  ```\n  x\n  ```\n", "- Diventa vero: x\n").replace(
            "- Testo:\n  ```\n  y\n  ```\n", "- Diventa vero: y\n"), full=False)[1], [])
        self.assertTrue(anchored.key)


def _block(e: "E.Effect") -> str:
    """An effect said again as a block of a file, as `read` read it."""
    rows = [f"## {e.target}", f"- Da: {', '.join(e.sources)}"]
    if e.kind:
        rows.append(f"- Tipo: {e.kind}")
    for label, value in (("Prima", e.before), ("Testo", e.text)):
        if value is not None:
            rows += [f"- {label}:", "  ```", *(f"  {x}" if x else "" for x in value.rstrip("\n").split("\n")), "  ```"]
    if e.becomes:
        rows.append(f"- Diventa vero: {e.becomes}")
    rows.append(f"- Perché: {e.why}")
    return "\n".join(rows) + "\n"


class Tabs(unittest.TestCase):
    """A fenced block keeps what is past its indentation byte for byte (4.22.0, after G-E1)."""

    def test_a_tab_and_a_line_of_spaces_kept(self):
        block = ("# Effetti\n\n## products/a/BRIEF.md#later\n- Da: DEC-001\n- Tipo: sostituisce\n"
                 "- Testo:\n  ```\n  a\tb\n      \n  \tc\n\t  d\n  ```\n- Perché: p\n")
        (e,), problems = E.read(block)
        self.assertEqual((e.text, problems), ("a\tb\n    \n\tc\n    d\n", []))
        texts, stops = E.apply({"products/a/BRIEF.md": BRIEF}, [("work/x", e)])
        self.assertIn("\na\tb\n    \n\tc\n", texts["products/a/BRIEF.md"])

    def test_a_passage_with_a_tab_said_so(self):
        doc = BRIEF.replace("Later text.", "Later\ttext.")
        e = passage("products/a/BRIEF.md", E.REPLACE, "Later   text.", "x")
        _, stops = E.apply({"products/a/BRIEF.md": doc}, [("work/x", e)])
        self.assertEqual([s.kind for s in stops], [E.ABSENT])
        self.assertIn("a tab where the document has spaces", stops[0].why)
        tabbed = passage("products/a/BRIEF.md", E.REPLACE, "Later\ttext.", "x")
        texts, stops = E.apply({"products/a/BRIEF.md": doc}, [("work/x", tabbed)])
        self.assertEqual((stops, "\nx\n" in texts["products/a/BRIEF.md"]), ([], True))


class Conditions(unittest.TestCase):
    """With no `Quando`, the act a `Da` names that the join means (`implied`)."""

    def test_two_acts_stop_one_is_the_condition(self):
        e = written("products/a/BRIEF.md#later", E.ADD, "t")
        e.sources = ["DEC-001", "beta/ICG-002"]
        asked = []
        done = E.outcome({"products/a/BRIEF.md": BRIEF}, [("work/x", e)],
                         implied=lambda x: [a for a in E.acts_named(x) if a != "ICG-002"],
                         holds=lambda x: asked.append(x) or False)
        self.assertEqual((done.stops, [x.target for _, x in done.waiting], len(asked)),
                         ([], ["products/a/BRIEF.md#later"], 1))
        done = E.outcome({"products/a/BRIEF.md": BRIEF}, [("work/x", e)], implied=E.acts_named,
                         holds=lambda x: True)
        self.assertEqual([s.kind for s in done.stops], [E.CONDITION])
        self.assertIn("DEC-001, ICG-002", done.stops[0].why)
        e.when = "dopo l'atto su DEC-001"
        done = E.outcome({"products/a/BRIEF.md": BRIEF}, [("work/x", e)], implied=E.acts_named,
                         holds=lambda x: True)
        self.assertEqual(done.stops, [])

    def test_where_a_condition_stands(self):
        H, D = E.HOLDS, E.DEAD
        cases = [(("merge", "CHG-1"), "withdrawn", D), (("act", "CHG-1"), "rolled-back", D),
                 (("act", "ICG-1"), "superseded", D), (("act", "DEC-1"), "superseded", D),
                 (("act", "DEC-1"), "proposed", None), (("act", "CHG-1"), "superseded", None),
                 (("merge", "CHG-1"), "implemented", H), (("merge", "CHG-1"), "verified", H),
                 (("merge", "CHG-1"), "approved", None), (("act", "CHG-1"), "approved", H),
                 (("act", "CHG-1"), "draft", None), (("act", "ICG-1"), "accepted", H),
                 (("act", "beta/DEC-1"), "accepted", H), (("act", "DEC-1"), None, None),
                 (None, "accepted", None)]
        for cond, state, want in cases:
            self.assertEqual(E.standing(cond, state), want, (cond, state))
        # The one reader of `Quando`, which a known issue's `closes_when` is read by too.
        self.assertEqual([E.condition_of(x) for x in ("dopo il merge di CHG-3.", "dopo l’atto su ICG-2",
                                                      "dopo l'atto su beta/CHG-4", "domani", None)],
                         [("merge", "CHG-3"), ("act", "ICG-2"), ("act", "beta/CHG-4"), None, None])


class Entries(unittest.TestCase):
    def test_a_closed_entry_keeps_its_body_under_a_heading_below(self):
        closed = REGISTER.replace("### OD-013 · Other\n\nThe body of 13.\n",
                                  "### OD-013 · Other, closed\n\nClosed.\n\n#### OD-013 · the body\n\n"
                                  "The body of 13.\n")
        e = written("products/a/OPEN.md#OD-013", E.REPLACE, "### OD-013 · Other, closed\n\nRewritten.")
        texts, stops = E.apply({"products/a/OPEN.md": closed}, [("work/x", e)])
        self.assertEqual(stops, [])
        self.assertIn("### OD-013 · Other, closed\n\nRewritten.\n\n---", texts["products/a/OPEN.md"])
        twice = REGISTER.replace("### OD-012 · Which catalog", "### OD-013 · again")
        _, stops = E.apply({"products/a/OPEN.md": twice}, [("work/x", e)])
        self.assertEqual([s.kind for s in stops], [E.ABSENT])
        self.assertIn("2 headings of the entry OD-013 of level 3", stops[0].why)


class Located(unittest.TestCase):
    """Where a passage is, for what reads anchors by name: the finest anchor holding its lines."""

    def test_the_finest_anchor_that_holds_it(self):
        cases = [(REGISTER, "products/a/OPEN.md", "  OD-013:\n    status: open", "products/a/OPEN.md#OD-013"),
                 (REGISTER, "products/a/OPEN.md", "### OD-013 · Other", "products/a/OPEN.md#OD-013"),
                 (BRIEF, "products/a/BRIEF.md", "It reads file Y.", "products/a/BRIEF.md#what"),
                 (BRIEF, "products/a/BRIEF.md", "Old today.", "products/a/BRIEF.md#what-today"),
                 (BRIEF, "products/a/BRIEF.md", "# Brief", "products/a/BRIEF.md"),
                 (BRIEF, "products/a/BRIEF.md", "Not there.", "products/a/BRIEF.md")]
        for text, path, before, want in cases:
            self.assertEqual(E.located(text, passage(path, E.REMOVE, before)), want, before)
        self.assertEqual(E.located(BRIEF, written("products/a/BRIEF.md#later", E.ADD, "t")),
                         "products/a/BRIEF.md#later")
        # Anchored, read from the lines alone: no front matter parsed for a thread's text.
        on_key = passage("products/a/OPEN.md#OD-013", E.REMOVE, "    status: open")
        e = written("products/a/OPEN.md#OD-013", E.REPLACE, fields="status: x")
        thread = REGISTER.replace("lifecycle: living\n", "lifecycle: living\nreview_scope: a thread's\n")
        load, calls = E.strict_yaml.load, []
        E._METAS.clear()
        E.strict_yaml.load = lambda raw: (calls.append(raw), load(raw))[1]
        try:
            self.assertEqual(E.located(thread, on_key), "products/a/OPEN.md#OD-013")
            self.assertIsNotNone(E._replaced(thread, e, E.ENTRY, "open-register"))
        finally:
            E.strict_yaml.load = load
        self.assertEqual(calls, [])
