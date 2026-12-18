"""The one YAML reader (4.22.1): `strict_yaml.safe_load` and `strict_yaml.load` give the pure
Python reader's outcome on every text -- the value with its types and its order, or the type of
the exception and its whole message --, reading with libyaml only where it reads as Python does.
Compared with the Python reader itself, never through `artifacts._PARSED`.

The texts: every YAML file and every front matter of the repository and of the fixtures, the
forms libyaml and PyYAML read apart, and thousands of front matters mutated at random with a
fixed seed. A divergence the reader does not send to the Python reader fails here, and the
routing is widened (`strict_yaml._risky`, `strict_yaml._doubtful`). And the readers that stay
in Python: the strict profiles, and the two that read a value back to decide how to write it."""
from __future__ import annotations

from contextlib import contextmanager
import importlib
import importlib.util
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

from test_phase0 import ROOT
from test_references import v

S = v._strict_yaml
A = v._artifacts
authority = importlib.import_module(v._CORE_NAME + ".authority")
models = importlib.import_module(v._CORE_NAME + ".memory.models")

BUILD = ROOT / "evals" / "fixtures" / "build"
SKIP = {".git", "__pycache__", "node_modules"}


def _python(text):
    return yaml.load(text, Loader=yaml.SafeLoader)


def _python_unique(text):
    return yaml.load(text, Loader=S._Unique)


def canon(value, seen=None):
    """The value as a comparable form that keeps its types and its order: `1` is not `True`,
    `{a, b}` is not `{b, a}`, a NaN is its `repr`, a value that holds itself says where."""
    seen = {} if seen is None else seen
    if isinstance(value, (dict, list, tuple, set)):
        if id(value) in seen:
            return ("itself", seen[id(value)])
        seen[id(value)] = len(seen)
        if isinstance(value, dict):
            form = ("dict", tuple((canon(k, seen), canon(x, seen)) for k, x in value.items()))
        elif isinstance(value, set):
            form = ("set", tuple(sorted(repr(canon(x, seen)) for x in value)))
        else:
            form = (type(value).__name__, tuple(canon(x, seen) for x in value))
        del seen[id(value)]
        return form
    return (type(value).__name__, repr(value))


def outcome(read, text):
    try:
        return ("value", canon(read(text)))
    except Exception as e:           # noqa: BLE001  (every exception is an outcome to compare)
        return ("raised", type(e).__name__, str(e))


@contextmanager
def through_c():
    """Counts the texts libyaml read (`_in_c` entered) and those whose value it gave."""
    real, seen = S._in_c, {"entered": 0, "gave": 0}

    def counted(text, twin):
        seen["entered"] += 1
        value = real(text, twin)
        seen["gave"] += value is not S._AGAIN
        return value
    S._in_c = counted
    try:
        yield seen
    finally:
        S._in_c = real


def divergences(texts, unique=True):
    """The texts on which the one reader's outcome is not the Python reader's."""
    found = []
    for text in texts:
        if outcome(S.safe_load, text) != outcome(_python, text):
            found.append(("safe_load", text))
        if unique and outcome(S.load, text) != outcome(_python_unique, text):
            found.append(("load", text))
    return found


def _texts_under(root: Path, skip: set[str]) -> list[str]:
    """Every `.yaml`/`.yml` file under `root`, whole, and every front matter of a `.md` file, as
    `artifacts.split_front_matter` hands it to the reader."""
    texts = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in skip)
        for name in sorted(files):
            if not name.endswith((".yaml", ".yml", ".md")):
                continue
            try:
                text = (Path(folder) / name).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue
            if name.endswith(".md"):
                raw, _, error = A.split_front_matter(text)
                if error is None and raw is not None:
                    texts.append(raw)
            else:
                texts.append(text)
    return texts


_FIXTURES: list[str] = []


def fixture_texts() -> list[str]:
    """The texts of the built fixtures: `evals/fixtures/build` where it is built, else every
    generated fixture built here into a temporary folder, as the selfcheck builds them."""
    if _FIXTURES:
        return _FIXTURES
    if BUILD.is_dir() and any(BUILD.iterdir()):
        _FIXTURES.extend(_texts_under(BUILD, SKIP))
        return _FIXTURES
    spec = importlib.util.spec_from_file_location("yaml_reader_make", ROOT / "evals/fixtures/make.py")
    make = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make)
    built = Path(tempfile.mkdtemp(prefix="yaml-reader-fixtures-"))
    try:
        for name, (script, dest) in make.GENERATED.items():
            target = built / (dest or name)
            target.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([sys.executable, str(ROOT / "evals/fixtures/generators" / script),
                            str(target)], capture_output=True, text=True, check=True)
        _FIXTURES.extend(_texts_under(built, SKIP))
    finally:
        shutil.rmtree(built, ignore_errors=True)
    return _FIXTURES


# The forms the two readers read apart, and their neighbours. libyaml 0.2.5 against PyYAML 6.0.3,
# 2026-12-18: libyaml reads a tab inside or after a value, a `?` in a plain scalar inside
# brackets, a tag followed by `,` in a flow collection, hundreds of nested brackets; it reads `a: !`
# as `''`; it refuses a BOM that does not open the text and the escape of a lone surrogate, which
# Python reads; and words otherwise an error both see.
FORMS = [
    "k: a\tb", "k: a\t# nota", "k:\ta", "\tk: a", "k: [a,\tb]", "k: 'a\tb'", 'k: "a\\tb"',
    "k: [perché?]", "k: [?x]", "k: [a?b, c]", "k: {a?: b}", "k: [a, ? b]", "? a\n: b", "k: a?b",
    "k: [?]", "k: [?]]", "k: [? ]]", "k: [a, ?]]", "k: {?}}", "k: [?,]]", "k: [&a?]", "k: [*a?]",
    "a: &x 1\nk: [*x?]", "k: [&a ?]", "k: &a? x", "k: ?x", "k: [a, ?b]", '"a"?: b', "k: [\"a\"?]",
    "k: [a:1]", "k: {a:1}", 'k: {"a":1}', "k: [a: 1]", "k: [a:]", "k: [a:,b]", "k: {a:,b}",
    "k: [a#c]", "k: [a #c]\n]", "k: [a, # c\n  b]", "k: a#c", "k: a #c",
    "a: !\n", "a: ! x", "k: [!!str,a]", "k: [!!str a,b]", "k: !!str 1", "k: !foo x",
    "k: <!-- x -->", "k: a!", "k: [a!, b]", "k: {a!: b}", "k: (!x)", "k: x!!str y", "k: [x!!str,a]",
    "k: '<!x'", 'k: "a"!x', "k: &a!x", "k: *a!x", "k: `!x", "k: =!x", "k: #!x", "k: .!x",
    "a: 1\n\ufefflast_review: 2", "\ufeffa: 1", "a: 1\n\ufeff",
    "k: a\rb", "k: a\r\nb: c", "a: 1\r\nb: 2\r\n", "k: a\x85b", "k: a\u2028b", "k: a\u2029b",
    "%YAML 1.1\n---\na: 1", "%YAML 1.2\n---\na: 1", "%YAML 2.0\n---\na: 1", "%FOO bar\n---\na: 1",
    "%TAG ! tag:x,2000:\n---\nk: !a b",
    "k: a\x07b", "k: a\x00b", "k: a\x7fb", "k: a\x9fb", "k: a\x1bb", "k: \ud800",
    'k: "\\ud800"', 'k: "\\uDFFF"', 'k: "\\x41\\u00e9\\U0001F600"', 'k: "\\N\\_\\L\\P"', 'k: "\\q"',
    'k: "\\U00110000"', "k: \U0001F600", "\U0001F600: 1", "k: \u00a0x", "k: \ufffd",
    "x" * 1020 + ": 1", "x" * 1023 + ": 1", "x" * 1024 + ": 1", "x" * 1025 + ": 1",
    "x" * 1030 + ": 1", "x" * 2000 + ": 1", "é" * 1023 + ": 1", "é" * 1025 + ": 1",
    "[" + "x" * 1030 + ": 1]", "{" + "x" * 1023 + ": 1}", "? " + "x" * 1030 + "\n: 1",
    "a: 1\n---\nb: 2", "--- a\n...\n", "a: 1\n...\n", "a: 1\n--- \n", "---", "", "   ", "#only\n",
    "k: 2024-02-30", "k: 2024-02-29", "k: 2023-02-29", "k: 2026-13-01", "k: 2001-12-14t21:59:43.10-05:00",
    "k: 2001-12-14 21:59:43.10 -5", "k: 2001-12-14T21:59:43.1234567Z", "k: 2026-09-31 10:00",
    "k: 0o17", "k: 0x1F", "k: 1_000", "k: 1:20", "k: .nan", "k: -.inf", "k: ~", "k: Yes", "k: 012",
    "k: &a x\nj: *a", "k: &a [1, 2]\nj: *a", "k: *undefined", "k: &a x\nj: &a y\nl: *a",
    "- &a [*a]", "a: &x {c: 1}\nb:\n  <<: *x\n  d: 2", "<<: {a: 1}\nb: 2",
    "a: 1\na: 2", "a:\n  b: 1\n  b: 2", "- a: 1\n  c: 2\n- a: 1\n  a: 3", "{a: 1, a: 2}",
    "a: |\n  x\n   y\n  z\n", "a: |2\n   x\n", "a: >-\n  x\n\n  y\n", "a: |\n   \n  x\n",
    "a: |+\n  x\n\n\n", "a: 'x\n\n  y'", 'a: "x\\\n  y"', "a: x\n# c\n  y",
    "k: 'unterminated", 'k: "x" y', 'k: "x"y', 'k: ["x"y]', "a\n b: c", "a: b: c", "a: - x",
    "k: [a", "k: [a]b", "k: {a: b}c", "k: @x", "k: `x", "k: %x", "k: =",
    "k: " + "[" * 120 + "x" + "]" * 120, "k: " + "[" * 300 + "x" + "]" * 300,
    "k: " + "[" * 600 + "x" + "]" * 600,
    "".join("  " * j + "a:\n" for j in range(120)) + "  " * 120 + "b: 1\n",
    "".join("  " * j + "- a:\n" for j in range(150)) + "  " * 150 + "b: 1\n",
    "- " * 150 + "x\n",
    "".join("  " * j + "a:\n" for j in range(200)) + "  " * 200 + "k: " + "[" * 200 + "x" + "]" * 200 + "\n",
]

TOKENS = ["\t", "?", "? ", "\ufeff", "[", "]", "{", "}", ":", ": ", ",", "#", " #", "!", "!!str ",
          "&a ", "*a", "|", ">", "'", '"', "-", "- ", "%", "@", "`", "\x85", "\u2028", "\r", "\r\n",
          "\n", " ", "  ", "\n  ", "\x00", "\x07", "\x1b", "\x7f", "\x9f", "é", "\U0001F600",
          "\\x41", "\\u00e9", "\\ud800", "\\", "---", "...", "<<: ", "2024-02-30", "~", ".nan", "=",
          "\n---\n", "\n%YAML 1.1\n", "x" * 1025, "é" * 1025, " " * 60]
# What libyaml is handed, the forms sent to the Python reader before it left out; a `?` often.
CLEAN = [t for t in TOKENS if not S._risky(t)] + ["?", "[?", "?]", "{?", "? ", "a?b", ":?",
                                                          ",?", "?:"] * 3 + [
    "<!--", "<!-- section: a -->", "x!", "(!", "`!", "a!b", ".!", "=!", "#!", "x!!str", "<!",
    "[?]", "?]]", ", ?]", "&a?", "*a?", "x?", "-?", "#?", ".?"] * 2


def mutated(text: str, rnd: random.Random, tokens: list[str]) -> str:
    text = text[:2000]
    for _ in range(rnd.randint(1, 4)):
        op, at = rnd.random(), rnd.randint(0, len(text))
        if op < 0.55:
            text = text[:at] + rnd.choice(tokens) + text[at:]
        elif op < 0.65:
            text = text[:at] + text[at + rnd.randint(1, 5):]
        elif op < 0.75:
            lines = text.split("\n")
            n = rnd.randrange(len(lines))
            lines[n] = " " * rnd.choice([1, 2, 3, 4, 8, 40]) + lines[n]
            text = "\n".join(lines)
        elif op < 0.85:
            depth = rnd.choice([3, 10, 50, 120, 300])
            text = text[:at] + "[" * depth + "x" + "]" * depth + text[at:]
        elif op < 0.92:
            lines = text.split("\n")
            n = rnd.randrange(len(lines))
            lines.insert(n, lines[n])
            text = "\n".join(lines)
        else:
            depth = rnd.choice([5, 60, 150])
            text = text[:at] + "".join("  " * j + "- a:\n" for j in range(depth)) + text[at:]
    return text


@unittest.skipUnless(S._IN_C, "PyYAML without libyaml: the Python reader alone, nothing to compare")
class SameOutcome(unittest.TestCase):

    def test_every_yaml_text_of_the_repository_and_of_the_fixtures(self):
        repository = _texts_under(ROOT, SKIP | {"build"})
        fixtures = fixture_texts()
        self.assertGreater(len(fixtures), 200, "the fixtures hold no texts: nothing compared")
        texts = repository + fixtures
        with through_c() as seen:
            self.assertEqual(divergences(texts)[:5], [])
        # libyaml reads what the framework writes: the front matters of the fixtures went through
        # it, not past it.
        self.assertGreater(seen["gave"], 0.8 * 2 * len(texts), seen)

    def test_the_forms_the_two_read_apart(self):
        self.assertEqual(divergences(FORMS)[:5], [])
        # The corpus holds what it is for: forms libyaml alone would read otherwise.
        apart = [t for t in FORMS if outcome(_python, t)[0] == "value"
                 and outcome(lambda x: yaml.load(x, Loader=yaml.CSafeLoader), t) != outcome(_python, t)
                 or outcome(_python, t)[0] == "raised"
                 and outcome(lambda x: yaml.load(x, Loader=yaml.CSafeLoader), t)[0] == "value"]
        for form in ("k: a\tb", "k: [perché?]", "k: [?]]", "a: !\n", "k: [!!str,a]", 'k: "\\ud800"',
                     "a: 1\n\ufefflast_review: 2"):
            self.assertIn(form, apart)

    def test_python_reads_what_nests_deep(self):
        """Where the Python reader runs out of recursion turns on how deep the caller's stack is,
        and libyaml's limit is not the same: from `DEPTH` levels the Python reader reads."""
        deep = [t for t in FORMS if t.count("[") >= S.DEPTH or t.count("\n") >= S.DEPTH
                or t.count("- ") >= S.DEPTH]
        self.assertEqual(len(deep), 7)
        with through_c() as seen:
            self.assertEqual(divergences(deep), [])
        self.assertEqual(seen["gave"], 0, seen)
        with through_c() as seen:
            S.safe_load("k: " + "[" * (S.DEPTH - 2) + "x" + "]" * (S.DEPTH - 2))
        self.assertEqual(seen["gave"], 1, seen)
        # What could nest some hundreds of levels never reaches libyaml, whose recursion an older
        # interpreter may not bound: brackets, a line indented that far.
        huge = ["k: " + "[" * 100_000 + "x" + "]" * 100_000, "k: " + "{a: " * 600 + "x" + "}" * 600,
                "".join(" " * j + "- \n" for j in range(0, 1200, 2)) + " " * 1200 + "x\n",
                "- " * 300 + "x\n"]
        with through_c() as seen:
            self.assertEqual(divergences(huge, unique=False), [])
        self.assertEqual(seen["entered"], 0, seen)

    def test_thousands_of_mutated_front_matters(self):
        rnd = random.Random(4221)
        seeds = [t for t in _texts_under(ROOT, SKIP | {"build"}) + fixture_texts() if len(t) < 6000]
        texts = [mutated(rnd.choice(seeds), rnd, CLEAN if n % 3 else TOKENS) for n in range(5000)]
        apart = sum(1 for t in texts if outcome(_python, t)[0] == "raised"
                    and outcome(lambda x: yaml.load(x, Loader=yaml.CSafeLoader), t)[0] == "value")
        with through_c() as seen:
            found = [d for n, t in enumerate(texts) for d in divergences([t], unique=n % 3 == 0)]
        self.assertEqual(found[:5], [])
        # Not a comparison of texts libyaml never saw: most reach it, some two thousand of the
        # readings take its value, and some of the texts it would have read where Python refuses.
        self.assertGreater(seen["entered"], 4000, seen)
        self.assertGreater(seen["gave"], 1500, seen)
        self.assertGreater(apart, 20)

    def test_the_characters_the_two_read_apart(self):
        """`_ODD`, one class, is the plan's characters and `NON_PRINTABLE`, on every code point."""
        every = "".join(map(chr, range(0x110000)))
        plan = re.compile("[\t\r\x85\u2028\u2029\ufeff]|" + yaml.reader.Reader.NON_PRINTABLE.pattern)
        self.assertEqual([m.start() for m in S._ODD.finditer(every)],
                         [m.start() for m in plan.finditer(every)])

    def test_the_forms_sent_straight_to_python(self):
        """Each form of `_risky` sends its text to the Python reader before libyaml sees it --
        those whose divergence a fall back would also undo among them."""
        forms = ["k: a\tb", "k: a\rb", "a: 1\n\ufeffb: 2", "%YAML 1.1\n---\na: 1", "k: a\x07b",
                 "k: a\u2028b", "a: !\n", "k: [?]]", "k: [&a?]", "a: &x {c: 1}\nb:\n  <<: *x\n",
                 "k: " + "[" * S.DEEP + "x" + "]" * S.DEEP, " " * S.DEEP + "k: x\n"]
        with through_c() as seen:
            for text in forms:
                self.assertTrue(S._risky(text), text[:40])
                self.assertEqual(outcome(S.safe_load, text), outcome(_python, text))
        self.assertEqual(seen["entered"], 0, seen)

    def test_the_framework_files_read_by_libyaml(self):
        """The registry and `checks.yaml`, read by every command, go through libyaml: what a
        comment of theirs holds -- a `<!--`, a `?` in a sentence -- does not send them away."""
        with through_c() as seen:
            for path in (v.REGISTRY, v.CHECKS):
                S.safe_load(path.read_text(encoding="utf-8"))
        self.assertEqual(seen["gave"], 2, seen)

    def test_the_python_reader_when_asked(self):
        os.environ[S.FORCE] = "python"
        try:
            with through_c() as seen:
                S.safe_load("a: 1\n")
                S.load("a: [1, 2]\n")
        finally:
            del os.environ[S.FORCE]
        self.assertEqual(seen["entered"], 0)
        with through_c() as seen:
            S.safe_load("a: 1\n")
        self.assertEqual(seen["gave"], 1)

    def test_no_exception_chained_to_the_one_of_python(self):
        for text in ('k: "x" y', "a: 1\na: 2", "k: 2024-02-30"):
            for read in (S.safe_load, S.load):
                try:
                    read(text)
                except Exception as e:   # noqa: BLE001
                    self.assertIsNone(e.__context__, (text, read))
                    self.assertIsNone(e.__cause__, (text, read))


class PythonAlone(unittest.TestCase):
    """The readers that keep the Python parser: libyaml is never entered."""

    def test_strict_profiles(self):
        models._read_contract.cache_clear()
        with through_c() as seen:
            self.assertEqual(authority.mapping("a: 1\n"), {"a": 1})
            self.assertEqual(authority.mapping(b"a: 2\n"), {"a": 2})
            self.assertEqual(models._read_contract("b: [1]\n"), {"b": [1]})
            models.contract()
            with self.assertRaises(ValueError):
                models._read_contract("c: 1\nc: 2\n")
        models._read_contract.cache_clear()
        self.assertEqual(seen["entered"], 0)
        # And no other reader is reached from them: they read with `load_pure` alone.
        for rel in ("src/framework_data_ai/authority.py", "src/framework_data_ai/release_evidence.py",
                    "src/framework_data_ai/memory/models.py"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"strict_yaml\.(?:safe_)?load\(|read_yaml|yaml\.safe_load\(|"
                                        r"yaml\.load\(", text), rel)

    def test_the_readers_that_decide_how_to_write(self):
        exchange = _script("exchange", ROOT / "skills/audit/scripts/exchange.py")
        digest = _script("digest", ROOT / "skills/digest/scripts/digest.py")
        with through_c() as seen:
            self.assertEqual(exchange._plain("plain words"), "plain words")
            self.assertEqual(exchange._plain("a: b"), '"a: b"')
            new, how = digest.rewrite_waits("product: a\nwaits: []\n", {"product": "a", "waits": []},
                                            [{"what": "x"}], ("add", {"what": "x"}))
        self.assertEqual(how, "the waits block edited")
        self.assertEqual(seen["entered"], 0)

    def test_the_readers_that_decide_whether_join_effects_writes(self):
        """`effects._still_reads` and `effects._on_row` read with the Python reader alone: whether
        `join --effects` writes a passage or a row, or stops, turns on what they read back."""
        import test_effects as TE
        E = v._effects
        E._METAS.clear()
        callers = {"load": set(), "safe_load": set(), "load_pure": set()}
        real = {name: getattr(S, name) for name in callers}

        def spy(name):
            def read(text):
                callers[name].add(sys._getframe(1).f_code.co_name)
                return real[name](text)
            return read
        for name in callers:
            setattr(S, name, spy(name))
        try:
            plan = "lifecycle: living\nthresholds:\n  recall: 0.8\n"
            texts, stops = E.apply({"evals/plan.yaml": plan}, [("work/x", TE.passage(
                "evals/plan.yaml", E.REPLACE, "  recall: 0.8", "  recall: 0.85"))])
            self.assertEqual((stops, texts["evals/plan.yaml"]), ([], plan.replace("0.8", "0.85")))
            path = "products/a/OPEN.md"
            texts, stops = E.apply({path: TE.REGISTER}, [("work/x", TE.written(
                f"{path}#OD-013", E.REPLACE, fields="status: decided"))])
            self.assertEqual(stops, [])
            self.assertIn("  OD-013:\n    status: decided", texts[path])
        finally:
            for name, read in real.items():
                setattr(S, name, read)
            E._METAS.clear()
        self.assertTrue({"_still_reads", "_on_row"} <= callers["load_pure"], callers)
        self.assertFalse({"_still_reads", "_on_row"} & (callers["load"] | callers["safe_load"]), callers)

    def test_every_other_reading_goes_through_the_one_reader(self):
        """`yaml.safe_load` and `yaml.load` on the path of a command only where they are meant."""
        allowed = {"src/framework_data_ai/strict_yaml.py": 2,
                   "skills/audit/scripts/exchange.py": 1,      # `_plain`
                   "skills/digest/scripts/digest.py": 1,       # `rewrite_waits.same`
                   # A copy of the script alone runs with PyYAML and nothing else (requirements.txt).
                   "skills/presentation/scripts/render.py": 1}
        found = {}
        for path in sorted([*(ROOT / "src/framework_data_ai").rglob("*.py"),
                            *(ROOT / "skills").glob("*/scripts/*.py")]):
            n = len(re.findall(r"(?<!`)\byaml\.(?:safe_)?load\(", path.read_text(encoding="utf-8")))
            if n:
                found[str(path.relative_to(ROOT))] = n
        self.assertEqual(found, allowed)


@contextmanager
def without_libyaml():
    """libyaml refused outright: any text the one reader would hand it raises, never falls back."""
    real = S._in_c

    def refuse(text, twin):
        raise AssertionError("libyaml reached from a strict profile")
    S._in_c = refuse
    try:
        yield
    finally:
        S._in_c = real


def _case(base, name):
    """One case of a test class of `test_authority`, set up in a class of its own, which the
    loader of this module never sees and whose class cleanups are its own."""
    cls = type(f"InPython{base.__name__}", (base,), {})
    cls.setUpClass()
    case = cls(name)
    try:
        case.setUp()
    except BaseException:
        case.doCleanups()
        cls.doClassCleanups()
        raise
    return cls, case


class StrictProfilesInPython(unittest.TestCase):
    """The gates of a pull request -- `authority.evaluate`, `release_evidence.evaluate` -- give
    their result with libyaml refused: every text they read goes to the Python reader."""

    def test_the_contribution_gate(self):
        import test_authority as TA
        cls, case = _case(TA.ContributionAuthority,
                          "test_positive_control_joins_specific_contract_and_exact_two_repository_set")
        try:
            with without_libyaml():
                result = case.run_gate()
        finally:
            case.doCleanups()
            cls.doClassCleanups()
        self.assertEqual(result["findings"], [], result)
        self.assertEqual(result["gate"], "passed")
        self.assertNotIn("libyaml reached", repr(result))

    def test_the_release_gate(self):
        import test_authority as TA
        cls, case = _case(TA.ReleaseRules, "test_unrelated_change_on_the_approved_branch_passes_the_rules")
        try:
            (case.docs / "notes.txt").write_text("An unrelated file.\n")
            case.control["documents"]["approved_tip"] = case.commit_docs("An unrelated change")
            with without_libyaml():
                result = case.gate()
        finally:
            case.doCleanups()
            cls.doClassCleanups()
        self.assertIn("regole/", result["rules"], result)
        self.assertNotIn("libyaml reached", repr(result))


@unittest.skipUnless(getattr(yaml, "__with_libyaml__", False), "PyYAML without libyaml")
class LibyamlVersion(unittest.TestCase):
    """libyaml reads only in the version the two readers were proven the same on."""

    def fresh(self):
        spec = importlib.util.spec_from_file_location(
            "yaml_reader_fresh", ROOT / "src/framework_data_ai/strict_yaml.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_another_libyaml_reads_in_python(self):
        from yaml import _yaml
        self.assertEqual(tuple(_yaml.get_version()), S.LIBYAML)
        self.assertTrue(self.fresh()._IN_C)
        real = _yaml.get_version
        _yaml.get_version = lambda: (0, 2, 2)
        try:
            other = self.fresh()
        finally:
            _yaml.get_version = real
        self.assertEqual(other._IN_C, {})
        other._in_c = lambda text, twin: self.fail("libyaml read with a version not proven")
        self.assertEqual(other.safe_load("a: [1, 2]\n"), {"a": [1, 2]})
        with self.assertRaises(other.DuplicateKey):
            other.load("a: 1\na: 2\n")


_SCRIPTS: dict[str, object] = {}


def _script(name: str, path: Path):
    if name not in _SCRIPTS:
        sys.path.insert(0, str(path.parent))
        spec = importlib.util.spec_from_file_location(f"yaml_reader_{name}", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        _SCRIPTS[name] = module
    return _SCRIPTS[name]


class FileOnce(unittest.TestCase):
    """The registry and `checks.yaml` read once a process, a copy to every caller (4.22.1)."""

    def test_read_once_and_copied(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "registry.yaml"
            path.write_text("scan:\n  skip_files: [a, b]\nid_prefixes: [OD]\n", encoding="utf-8")
            written = {"scan": {"skip_files": ["a", "b"]}, "id_prefixes": ["OD"]}
            parsed, real = [], S.safe_load
            S.safe_load = lambda text: (parsed.append(text), real(text))[1]
            try:
                first = S.load_file(path)
                first["scan"]["skip_files"].append("written by a caller")
                second = S.load_file(path)
                self.assertEqual(second, written)
                second["id_prefixes"].append("and by another")
                third = S.load_file(path)
                self.assertEqual(third, written)
                stat = path.stat()
                path.write_text("scan:\n  skip_files: [a, b, c]\nid_prefixes: [OD]\n", encoding="utf-8")
                os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
                resized = S.load_file(path)          # the same time, another size: read again
                path.write_text("scan:\n  skip_files: [a, b, d]\nid_prefixes: [OD]\n", encoding="utf-8")
                os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000))
                touched = S.load_file(path)          # the same size, another time: read again
            finally:
                S.safe_load = real
        self.assertEqual(len(parsed), 3)
        self.assertEqual(resized["scan"]["skip_files"], ["a", "b", "c"])
        self.assertEqual(touched["scan"]["skip_files"], ["a", "b", "d"])

    def test_a_missing_file_raises_as_it_did(self):
        missing = Path(tempfile.gettempdir()) / "yaml-reader-no-such-file.yaml"
        with self.assertRaises(FileNotFoundError) as got:
            S.load_file(missing)
        with self.assertRaises(FileNotFoundError) as was:
            yaml.safe_load(missing.read_text(encoding="utf-8"))
        self.assertEqual(str(got.exception), str(was.exception))

    def test_the_registry_and_the_checks(self):
        for path in (v.REGISTRY, v.CHECKS):
            self.assertEqual(canon(v.read_yaml_file(path)),
                             canon(yaml.safe_load(path.read_text(encoding="utf-8"))))


if __name__ == "__main__":
    unittest.main()
