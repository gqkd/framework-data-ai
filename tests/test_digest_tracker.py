#!/usr/bin/env python3
"""The digest and the tracker (4.18.0): `ref` in a wait, `--wait-add`, `--wait-resolve`,
`--waits-send`, `--plan-json` and `--plan-send`, against the additive fixture and the fake tracker.

    python3 tests/test_digest_tracker.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DIGEST = ROOT / "skills" / "digest" / "scripts" / "digest.py"
GENERATOR = ROOT / "evals" / "fixtures" / "generators" / "additive.py"
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "src"))
import fake_tracker  # noqa: E402
from framework_data_ai import tracker as TRK  # noqa: E402

KEY = "test-key"
STATE = """\
format: 2
product: atlas
release: {name: "1.0", delivery: 2026-12-18, start: 2026-11-02, owner: Team}
items:
  OD-004: {size: M, scope: "1.0", theme: architettura}
  KI-005: {size: S, excluded: true, scope: "1.0", theme: sviluppo}
  KI-003: {size: L, scope: "1.0", theme: sviluppo}
# what was asked of others
waits:
  # the first one, written by hand
  - what: Il parere sul magazzino
    owner: team dati
    asked: 2026-12-01
    needed_by: 2026-12-10
    without: la scelta resta aperta
    missing: il magazzino
    blocks: [OD-004]
milestones:
  - {name: Demo, date: 2026-12-15}
"""
# With the first day of the project, asked once (4.21.0).
DATED = STATE.replace("product: atlas\n", "product: atlas\nproject: {start: 2026-09-01}\n")


def git(cwd: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout


def commit(repo: Path, message: str) -> None:
    git(repo, "add", "-A")
    git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", message)


class DigestTracker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="digest-tracker-"))
        cls.log = cls.tmp / "calls.jsonl"
        cls.srv, cls.url = fake_tracker.start(
            cls.log, {"atlas": {"id": "b1", "lead": True}}, key=KEY)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.case = Path(tempfile.mkdtemp(prefix="case-", dir=self.tmp))
        r = subprocess.run([sys.executable, str(GENERATOR), str(self.case / "team")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.docs = self.case / "team"
        self.pin("4.18.0")
        self.log.write_text("", encoding="utf-8")

    def pin(self, version: str, tracker: bool = True, depends: bool = True) -> None:
        d = self.docs
        (d / "framework.yaml").write_text(f"framework_version: {version}\n", encoding="utf-8")
        work = yaml.safe_load((d / ".framework" / "work.yaml").read_text(encoding="utf-8"))
        if tracker:
            work["tracker"] = {"url": self.url}
        (d / ".framework" / "work.yaml").write_text(yaml.safe_dump(work), encoding="utf-8")
        reg = d / "products" / "atlas" / "OPEN.md"
        text = reg.read_text(encoding="utf-8")
        if depends and "depends_on: [OD-004]" not in text:
            text = text.replace("    default_in_force: weekly\n",
                                "    default_in_force: weekly\n    depends_on: [OD-004]\n", 1)
            reg.write_text(text, encoding="utf-8")
        gi = d / ".gitignore"
        gi.write_text("_meta/digest/\n", encoding="utf-8")
        commit(d, f"pin {version}")
        git(d, "push", "-q", "origin", "HEAD:main")
        git(d, "fetch", "-q", "origin")
        if tracker:
            # What the person confirms once they have seen the address.
            TRK.confirm(d, tracker_url=self.url)
        store = d / "_meta" / "digest"
        if not store.exists():
            bare = self.case / "store.git"
            git(self.case, "init", "-q", "--bare", "-b", "main", str(bare))
            store.mkdir(parents=True)
            git(store, "init", "-q", "-b", "main")
            git(store, "remote", "add", "origin", str(bare))
            (store / "state-atlas.yaml").write_text(STATE, encoding="utf-8")
            commit(store, "state")
            git(store, "push", "-q", "-u", "origin", "main")

    def run_digest(self, *args: str, key: bool = True) -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if k != "FRAMEWORK_TRACKER_KEY"}
        if key:
            env["FRAMEWORK_TRACKER_KEY"] = KEY
        return subprocess.run([sys.executable, str(DIGEST), "--root", str(self.docs),
                               "--product", "atlas", *args],
                              capture_output=True, text=True, env=env)

    def calls(self) -> list[dict]:
        text = self.log.read_text(encoding="utf-8")
        return [json.loads(x) for x in text.splitlines() if x.strip()]

    def state_text(self) -> str:
        return (self.docs / "_meta" / "digest" / "state-atlas.yaml").read_text(encoding="utf-8")

    # ── the plan ───────────────────────────────────────────────────────────

    def test_plan_json_reads_and_writes_nothing(self):
        store = self.docs / "_meta" / "digest"
        head = git(store, "rev-parse", "HEAD")
        r = self.run_digest("--plan-json", "--now", "2026-12-13T10:00:00+00:00")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        plan = json.loads(r.stdout)
        self.assertEqual(git(store, "rev-parse", "HEAD"), head)
        self.assertEqual(git(store, "status", "--porcelain"), "")
        self.assertEqual(git(self.docs, "status", "--porcelain"), "")
        self.assertEqual(self.calls(), [], "--plan-json sends nothing")
        self.assertEqual(plan["generatedAt"], "2026-12-13T10:00:00+00:00")
        # What waits, with why, and the arc between the two decisions.
        waiting = {w["id"]: w for w in plan["waiting"]}
        self.assertIn("OD-012", waiting)
        self.assertEqual(waiting["OD-012"]["why"], "aspetta OD-004")
        self.assertIn({"from": "OD-004", "to": "OD-012", "kind": "depends_on"}, plan["edges"])
        self.assertNotIn("atlas-od-012", [t["name"] for t in plan["threads"]])
        # The estimate is the size's; the excluded item goes with its identifier alone.
        acts = {a["id"]: a for a in plan["activities"]}
        self.assertEqual(acts["OD-004"]["hours"], 4.0)
        self.assertEqual(acts["KI-003"]["hours"], 9.0)
        self.assertNotIn("KI-005", acts)
        nodes = {n["id"]: n for t in plan["threads"] for n in t["nodes"]}
        self.assertNotIn("title", nodes["KI-005"])
        self.assertIn("title", nodes["KI-003"])
        self.assertIn({"name": "Rilascio 1.0", "date": "2026-12-18", "owner": "Team"},
                      plan["milestones"])
        self.assertIn({"name": "Demo", "date": "2026-12-15"}, plan["milestones"])
        # Nothing of the hours worked.
        self.assertNotIn("days", json.dumps(plan))
        # Only the arguments the contract knows.
        self.assertLessEqual(set(plan) | {"boardId"}, fake_tracker.TOOLS["sync_framework_plan"])

    def test_plan_send(self):
        r = self.run_digest("--plan-send")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
        self.assertEqual(len(sent), 1, r.stderr)
        self.assertFalse(sent[0]["error"], r.stderr)
        self.assertEqual(sent[0]["arguments"]["boardId"], "b1")
        self.assertIn("tracker: sync_framework_plan sent", r.stderr)

    def test_plan_send_without_a_key_sends_nothing_and_succeeds(self):
        r = self.run_digest("--plan-send", key=False)
        self.assertEqual(r.returncode, 0)
        self.assertIn("FRAMEWORK_TRACKER_KEY is not set", r.stderr)
        self.assertEqual(self.calls(), [])

    # ── the first day of the project (4.21.0) ──────────────────────────────

    def dated(self, text: str | None = None) -> None:
        """The state file with the first day of the project, `project.start`, committed."""
        store = self.docs / "_meta" / "digest"
        (store / "state-atlas.yaml").write_text(text or DATED, encoding="utf-8")
        commit(store, "the first day of the project")

    def test_the_plan_carries_the_project_start_from_its_version(self):
        self.dated()
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("projectStart", json.loads(r.stdout), "below 4.21.0, the plan of before")
        self.pin("4.21.0")
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        plan = json.loads(r.stdout)
        # `project.start`: not `release.start`, not the delivery, not a day of work.
        self.assertEqual(plan["projectStart"], "2026-09-01")
        self.assertLessEqual(set(plan) | {"boardId"}, fake_tracker.TOOLS["sync_framework_plan"])
        r = self.run_digest("--plan-send")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
        self.assertEqual(len(sent), 1, r.stderr)
        self.assertFalse(sent[0]["error"], r.stderr)
        self.assertEqual(sent[0]["arguments"]["projectStart"], "2026-09-01")
        self.assertIn("tracker: sync_framework_plan sent\n", r.stderr)
        # Where the state file is not on the machine, nothing to say of it.
        (self.docs / "_meta" / "digest" / "state-atlas.yaml").unlink()
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("projectStart", json.loads(r.stdout))

    def test_without_the_project_start_none_is_sent_and_the_inventory_asks_it(self):
        # `release.start` is the first day of the hours, later than the project's where the
        # digest came to a project under way: never sent in its place.
        r = self.run_digest("--inventory", "--date", "2026-12-14")
        self.assertNotIn("project_start", yaml.safe_load(r.stdout) or {}, "below 4.21.0")
        self.pin("4.21.0")
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("projectStart", json.loads(r.stdout))
        r = self.run_digest("--inventory", "--date", "2026-12-14")
        self.assertIn("to ask once", (yaml.safe_load(r.stdout) or {}).get("project_start", ""),
                      r.stdout + r.stderr)
        self.dated()
        r = self.run_digest("--inventory", "--date", "2026-12-14")
        self.assertNotIn("project_start", yaml.safe_load(r.stdout) or {}, r.stdout + r.stderr)

    def test_a_tracker_that_does_not_take_the_project_start_gets_the_plan_without(self):
        self.pin("4.21.0")
        self.dated()
        known = fake_tracker.TOOLS["sync_framework_plan"]
        fake_tracker.TOOLS["sync_framework_plan"] = known - {"projectStart"}
        try:
            r = self.run_digest("--plan-send")
        finally:
            fake_tracker.TOOLS["sync_framework_plan"] = known
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
        self.assertEqual(len(sent), 2, r.stderr)
        self.assertTrue(sent[0]["error"])
        self.assertIn("projectStart", sent[0]["arguments"])
        self.assertFalse(sent[1]["error"], r.stderr)
        self.assertNotIn("projectStart", sent[1]["arguments"])
        self.assertEqual({k: v for k, v in sent[0]["arguments"].items() if k != "projectStart"},
                         sent[1]["arguments"])
        self.assertIn("tracker: sync_framework_plan sent without projectStart: the tracker "
                      "refused the plan with it", r.stderr)
        # One line: the refusal of the first is not a "not sent" for the person to report.
        self.assertNotIn("not sent", r.stderr)

    def broken(self, how: str, only_dated: bool = True) -> subprocess.CompletedProcess:
        """`--plan-send` against a tracker that breaks on the plan as `how` says, on the dated one
        alone or on every one."""
        fake_tracker.BROKEN["sync_framework_plan"] = how
        if only_dated:
            fake_tracker.BROKEN_WITH.add("projectStart")
        try:
            return self.run_digest("--plan-send")
        finally:
            fake_tracker.BROKEN.clear()
            fake_tracker.BROKEN_WITH.clear()

    def test_a_tracker_that_breaks_gets_no_second_plan(self):
        # No answer, or a failure of the server's, may come after the plan arrived: not again.
        self.pin("4.21.0")
        self.dated()
        for how, said in (("503", "not sent: HTTP 503"), ("drop", "not sent: no answer")):
            with self.subTest(how=how):
                self.log.write_text("", encoding="utf-8")
                r = self.broken(how)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
                self.assertEqual(len(sent), 1, r.stderr)
                self.assertIn("projectStart", sent[0]["arguments"])
                self.assertIn(f"tracker: sync_framework_plan {said}", r.stderr)

    def test_every_refusal_the_tracker_answers_gets_the_plan_without(self):
        self.pin("4.21.0")
        self.dated()
        for how in ("400", "rpc"):
            with self.subTest(how=how):
                self.log.write_text("", encoding="utf-8")
                r = self.broken(how)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
                self.assertEqual([("projectStart" in c["arguments"], c["error"]) for c in sent],
                                 [(True, True), (False, False)], r.stderr)
                self.assertIn("sync_framework_plan sent without projectStart", r.stderr)
                self.assertNotIn("not sent", r.stderr)

    def test_the_second_refusal_is_said(self):
        self.pin("4.21.0")
        self.dated()
        r = self.broken("rpc", only_dated=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
        self.assertEqual([("projectStart" in c["arguments"], c["error"]) for c in sent],
                         [(True, True), (False, True)], r.stderr)
        self.assertEqual(r.stderr.count("tracker: sync_framework_plan not sent: Invalid params"),
                         1, r.stderr)
        self.assertNotIn("sent without projectStart", r.stderr)

    def test_a_project_with_no_version_that_reads_sends_the_date(self):
        self.pin("4.21.0")
        self.dated()
        (self.docs / "framework.yaml").write_text("# no version written\n", encoding="utf-8")
        commit(self.docs, "no version")
        git(self.docs, "push", "-q", "origin", "HEAD:main")
        git(self.docs, "fetch", "-q", "origin")
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout).get("projectStart"), "2026-09-01")

    def test_the_project_start_is_checked(self):
        self.pin("4.21.0")
        # A valid one passes `--check` as a key of the state file.
        self.dated()
        r = self.run_digest("--check", "--date", "2026-12-14")
        self.assertNotIn("project", r.stdout + r.stderr)
        later = STATE.replace("product: atlas\n", "product: atlas\nproject: {start: 2026-12-01}\n")
        self.dated(later)
        r = self.run_digest("--check", "--date", "2026-12-14")
        self.assertIn("`project.start` is 2026-12-01, after `release.start` 2026-11-02",
                      r.stdout + r.stderr)
        self.dated(STATE.replace("product: atlas\n", "product: atlas\nproject: {start: soon}\n"))
        r = self.run_digest("--check", "--date", "2026-12-14")
        self.assertIn("`project` holds `start` alone", r.stdout + r.stderr)
        r = self.run_digest("--plan-json")
        self.assertNotIn("projectStart", json.loads(r.stdout))

    # ── the waits ──────────────────────────────────────────────────────────

    WAIT = {"what": "Le risposte del secondo giro", "owner": "team esterno",
            "asked": "2026-12-13", "needed_by": "2026-12-18",
            "without": "la voce resta aperta", "missing": "le risposte",
            "blocks": ["OD-012"], "ref": "giro:atlas/secondo"}

    def test_wait_add_keeps_the_file_commits_pushes_and_tells(self):
        r = self.run_digest("--wait-add", json.dumps(self.WAIT))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = self.state_text()
        self.assertIn("# the first one, written by hand", text)
        self.assertIn("# what was asked of others", text)
        self.assertIn("waits block edited", r.stdout)
        data = yaml.safe_load(text)
        self.assertEqual(data["waits"][-1]["ref"], "giro:atlas/secondo")
        self.assertEqual(str(data["waits"][-1]["asked"]), "2026-12-13")
        store = self.docs / "_meta" / "digest"
        self.assertEqual(git(store, "status", "--porcelain"), "")
        self.assertEqual(git(store, "rev-parse", "HEAD"), git(store, "rev-parse", "origin/main"))
        sent = [c for c in self.calls() if c["tool"] == "sync_framework_waits"]
        self.assertEqual(len(sent), 1, r.stderr)
        self.assertFalse(sent[0]["error"])
        waits = sent[0]["arguments"]["waits"]
        self.assertEqual(len(waits), 2)
        self.assertEqual(waits[1]["ref"], "giro:atlas/secondo")
        self.assertEqual(waits[1]["needed_by"], "2026-12-18")
        # Again, the same: nothing written, sent again.
        r = self.run_digest("--wait-add", json.dumps(self.WAIT))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("nothing to write", r.stdout)
        self.assertEqual(self.state_text(), text)
        # The same ref with other values is refused.
        other = {**self.WAIT, "needed_by": "2026-12-19"}
        r = self.run_digest("--wait-add", json.dumps(other))
        self.assertEqual(r.returncode, 1)
        self.assertIn("already in the state file", r.stdout)

    def test_wait_add_refuses_what_check_refuses(self):
        bad = {k: v for k, v in self.WAIT.items() if k != "needed_by"}
        bad["blocks"] = ["OD-999"]
        r = self.run_digest("--wait-add", json.dumps(bad))
        self.assertEqual(r.returncode, 1)
        self.assertIn("`needed_by` is a date", r.stdout)
        self.assertIn("names OD-999, which is not an item", r.stdout)
        r = self.run_digest("--wait-add", json.dumps({**self.WAIT, "resolved": True}))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.calls(), [])

    def test_wait_resolve(self):
        self.assertEqual(self.run_digest("--wait-add", json.dumps(self.WAIT)).returncode, 0)
        r = self.run_digest("--wait-resolve", "giro:atlas/secondo", "--date", "2026-12-19")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        data = yaml.safe_load(self.state_text())
        self.assertEqual(str(data["waits"][-1]["resolved"]), "2026-12-19")
        self.assertNotIn("resolved", data["waits"][0])
        self.assertIn("# the first one, written by hand", self.state_text())
        last = [c for c in self.calls() if c["tool"] == "sync_framework_waits"][-1]
        self.assertEqual(last["arguments"]["waits"][1]["resolved"], "2026-12-19")
        r = self.run_digest("--wait-resolve", "giro:atlas/secondo")
        self.assertEqual(r.returncode, 0)
        self.assertIn("already resolved", r.stdout)
        r = self.run_digest("--wait-resolve", "giro:atlas/nessuno")
        self.assertEqual(r.returncode, 1)

    def test_a_wait_on_an_excluded_item_tells_nothing_in_the_plan(self):
        w = {**self.WAIT, "what": "Il segreto del magazzino", "blocks": ["KI-005", "OD-004"],
             "ref": "giro:atlas/misto"}
        r = self.run_digest("--wait-add", json.dumps(w))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Il segreto del magazzino", r.stdout)

    def test_a_wait_on_an_excluded_item_is_not_sent(self):
        w = {**self.WAIT, "blocks": ["KI-005"], "ref": "giro:atlas/escluso"}
        r = self.run_digest("--wait-add", json.dumps(w))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("kept out of what is sent: not sent", r.stderr)
        waits = [c for c in self.calls() if c["tool"] == "sync_framework_waits"][-1]
        self.assertEqual([x["what"] for x in waits["arguments"]["waits"]],
                         ["Il parere sul magazzino"])
        r = self.run_digest("--waits-send")
        self.assertEqual(r.returncode, 0)

    def test_without_the_state_file_nothing_misleading_is_sent(self):
        store = self.docs / "_meta" / "digest"
        (store / "state-atlas.yaml").unlink()
        r = self.run_digest("--waits-send")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no state file of atlas on this machine: its waits not sent", r.stderr)
        self.assertEqual([c for c in self.calls() if c["tool"] == "sync_framework_waits"], [])
        r = self.run_digest("--plan-json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        plan = json.loads(r.stdout)
        self.assertNotIn("milestones", plan)
        self.assertTrue(plan["activities"])
        self.assertTrue(all("hours" not in a for a in plan["activities"]))
        # Without the state nothing says what is excluded: every item by its id alone.
        def titles(x):
            if isinstance(x, dict):
                return (["title"] if "title" in x else []) + [y for v in x.values()
                                                              for y in titles(v)]
            if isinstance(x, list):
                return [y for v in x for y in titles(v)]
            return []
        self.assertEqual(titles({k: plan[k] for k in ("threads", "open", "activities",
                                                       "waiting")}), [])
        # A plan without the state would take the board's titles and hours away: not sent (4.18.1).
        r = self.run_digest("--plan-send")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no state file of atlas on this machine: the plan is not sent", r.stderr)
        self.assertEqual([c for c in self.calls() if c["tool"] == "sync_framework_plan"], [])
        r = self.run_digest("--wait-add", json.dumps(self.WAIT))
        self.assertEqual(r.returncode, 1)
        self.assertIn("does not exist", r.stdout)

    def test_a_thread_worktree_reads_the_main_checkouts_store(self):
        # The plan sent from a thread's worktree, which has no `_meta/digest`, reads the state of
        # the main checkout's store, and is sent whole (4.18.1).
        git(self.docs, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit",
            "-qam", "pin", "--allow-empty")
        wt = self.case / "thread"
        git(self.docs, "worktree", "add", "-q", "-b", "work/atlas-od-009", str(wt))
        self.assertFalse((wt / "_meta" / "digest").exists())
        root = self.docs
        self.docs = wt
        try:
            r = self.run_digest("--plan-send")
        finally:
            self.docs = root
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sent = [c for c in self.calls() if c["tool"] == "sync_framework_plan"]
        self.assertEqual(len(sent), 1, r.stderr)
        self.assertTrue(any("hours" in a for a in sent[0]["arguments"].get("activities", [])),
                        r.stderr)

    def test_ref_below_its_version(self):
        self.pin("4.17.0")
        r = self.run_digest("--wait-add", json.dumps(self.WAIT))
        self.assertEqual(r.returncode, 1)
        self.assertIn("unknown key 'ref', read from 4.18.0 pinned", r.stdout)
        r = self.run_digest("--wait-resolve", "giro:atlas/secondo")
        self.assertEqual(r.returncode, 1)
        # And nothing is sent where the version does not read `tracker`.
        w = {k: v for k, v in self.WAIT.items() if k != "ref"}
        r = self.run_digest("--wait-add", json.dumps(w))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.calls(), [])


class RewriteWaits(unittest.TestCase):
    """The state file's text edited in its `waits` block alone, checked by reading it back."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("_digest_under_test", DIGEST)
        cls.d = importlib.util.module_from_spec(spec)
        sys.modules["_digest_under_test"] = cls.d
        spec.loader.exec_module(cls.d)

    W = {"what": "x", "owner": "o", "asked": "2026-12-13", "needed_by": "2026-12-18",
         "without": "w"}

    def check(self, text: str, change, waits) -> tuple[str, str]:
        state = yaml.safe_load(text)
        new, how = self.d.rewrite_waits(text, state, waits, change)
        self.assertEqual(self.d._norm(yaml.safe_load(new)),
                         self.d._norm({**state, "waits": waits}))
        return new, how

    def test_no_waits_key(self):
        text = "format: 2\n# keep me\nproduct: atlas\n"
        new, how = self.check(text, ("add", self.W), [self.W])
        self.assertIn("# keep me", new)
        self.assertIn("edited", how)

    def test_empty_flow_list(self):
        text = "format: 2\nwaits: []  # none yet\nproduct: atlas\n"
        new, how = self.check(text, ("add", self.W), [self.W])
        self.assertIn("edited", how)
        self.assertIn("asked: 2026-12-13", new)

    def test_inline_list_falls_back(self):
        text = "format: 2\nwaits: [{what: a, owner: o, asked: 2026-12-01, needed_by: " \
               "2026-12-02, without: w}]\n# after\nproduct: atlas\n"
        state = yaml.safe_load(text)
        new, how = self.check(text, ("add", self.W), state["waits"] + [self.W])
        self.assertIn("anew", how)
        self.assertIn("# after", new)

    def test_resolve_replaces_a_false_resolved(self):
        text = ("waits:\n- what: a\n  owner: o\n  ref: r1\n  resolved: false\n"
                "- what: b\n  owner: o\n  ref: r2\nproduct: atlas\n")
        state = yaml.safe_load(text)
        from datetime import date
        after = [dict(x) for x in state["waits"]]
        after[0]["resolved"] = date(2026, 12, 19)
        new, how = self.check(text, ("resolve", 0, "2026-12-19"), after)
        self.assertIn("edited", how)
        self.assertEqual(new.count("resolved"), 1)

    def test_resolve_inserts_in_the_right_item(self):
        text = ("waits:\n  - what: a\n    ref: r1\n\n  # between\n  - what: b\n    ref: r2\n"
                "# end\nproduct: atlas\n")
        state = yaml.safe_load(text)
        from datetime import date
        after = [dict(x) for x in state["waits"]]
        after[0]["resolved"] = date(2026, 12, 19)
        new, how = self.check(text, ("resolve", 0, "2026-12-19"), after)
        self.assertIn("edited", how)
        self.assertIn("# between", new)




class HomePlan(unittest.TestCase):
    """The plan of the threads of no product, from the to-do alone (`home_plan`)."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("_digest_home", DIGEST)
        cls.d = importlib.util.module_from_spec(spec)
        sys.modules["_digest_home"] = cls.d
        spec.loader.exec_module(cls.d)

    TODO = {
        "base": "abc1234",
        "threads": [
            {"name": "radice-od-002", "needs": "decide",
             "nodes": [{"ids": ["OD-002"], "kind": "OD", "titles": {"OD-002": "Where it lives"}}]},
            {"name": "platform-ki-004", "needs": "write",
             "nodes": [{"ids": ["KI-004"], "kind": "KI", "titles": {"KI-004": "Slow reads"}}]},
            {"name": "atlas-od-001", "needs": "decide",
             "nodes": [{"ids": ["OD-001"], "kind": "OD", "titles": {"OD-001": "A product's"}}]},
        ],
        "open": {"work/radice-ki-003": {"claims": ["KI-003"], "who": ["Ada"], "ready": True,
                                        "effects": 2}},
        "waiting_items": [{"ids": ["OD-005"], "home": "radice", "waits_for": ["OD-002"],
                           "titles": {"OD-005": "After the first"}},
                          {"ids": ["OD-006"], "home": "platform", "waits_for": []}],
        "edges": [{"from": "OD-002", "to": "OD-005"}, {"from": "OD-001", "to": "OD-005"}],
    }

    def plan(self, home, hidden=(), state=True):
        from datetime import date
        from types import SimpleNamespace
        self.d.products_of = lambda root: ["atlas"] if hidden or not state else []
        self.d.prepare = lambda *a, **k: SimpleNamespace(state={} if state else None)
        self.d.kept_out = lambda ctx: set(hidden)
        return self.d.home_plan(Path("."), home, self.TODO, date(2026, 12, 13),
                                "2026-12-13T10:00:00+00:00")

    def test_root_threads_only(self):
        p = self.plan("radice")
        self.assertEqual([t["name"] for t in p["threads"]], ["radice-od-002"])
        self.assertEqual([o["thread"] for o in p["open"]], ["radice-ki-003"])
        self.assertEqual([a["id"] for a in p["activities"]], ["KI-003", "OD-002"])
        self.assertEqual([w["id"] for w in p["waiting"]], ["OD-005"])
        self.assertEqual(p["waiting"][0]["why"], "aspetta OD-002")
        self.assertEqual(p["edges"], [{"from": "OD-002", "to": "OD-005", "kind": "depends_on"}])
        self.assertNotIn("milestones", p)
        self.assertEqual(p["people"], ["Ada"])

    def test_a_product_whose_state_is_not_read_leaves_ids_alone(self):
        p = self.plan("radice", state=False)
        self.assertEqual(p["threads"][0]["nodes"], [{"id": "OD-002", "kind": "OD"}])
        self.assertTrue(all("title" not in a for a in p["activities"]))
        self.assertTrue(all("title" not in w for w in p["waiting"]))

    def test_platform(self):
        p = self.plan("platform")
        self.assertEqual([t["name"] for t in p["threads"]], ["platform-ki-004"])
        self.assertEqual(p["waiting"], [{"id": "OD-006", "kind": "OD"}])

    def test_excluded_by_a_product_goes_by_id(self):
        p = self.plan("radice", hidden={"OD-002", "OD-005"})
        self.assertEqual(p["threads"][0]["nodes"], [{"id": "OD-002", "kind": "OD"}])
        self.assertEqual([a["id"] for a in p["activities"]], ["KI-003"])
        self.assertEqual(p["waiting"], [{"id": "OD-005"}])

    def test_payload_passes_the_fake_tracker(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import fake_tracker
        unknown = set(self.plan("radice")) - fake_tracker.TOOLS["sync_framework_plan"]
        self.assertEqual(unknown, set())


if __name__ == "__main__":
    unittest.main(verbosity=1)
