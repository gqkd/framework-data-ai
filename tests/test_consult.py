"""`skills/consult/scripts/consult.py`: a round of questions to a team outside the project.

Run by `tests/selfcheck.py`, or alone: `python3 -m unittest tests/test_consult.py`. A documentation
repository and a team's site are made in a temporary folder: the site is a handful of tiny Python
scripts that do what the project's commands do -- print the draft, publish it, prepare the
invitations, give the status as JSON --, the tracker is `tests/fake_tracker.py`, and `digest.py`,
which keeps the waits, is replaced by a recorder: what the round asks of it is the arguments.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import fake_tracker  # noqa: E402

_spec = importlib.util.spec_from_file_location("consult", ROOT / "skills/consult/scripts/consult.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

SITE = {
    "print.py": """
        import sys, pathlib
        text = pathlib.Path(sys.argv[1]).read_text()
        if "BROKEN" in text:
            print("form error"); sys.exit(1)
        print("# PRINT of", sys.argv[3]); print(text)
    """,
    "publish.py": """
        import sys, pathlib
        mark = pathlib.Path("published.log")
        mark.write_text(mark.read_text() + sys.argv[1] + "\\n" if mark.exists() else sys.argv[1] + "\\n")
        if pathlib.Path("FAIL_PUBLISH").exists():
            print("push failed: run `git push` again"); sys.exit(1)
        print("published")
    """,
    "invites.py": """
        import sys, os
        print("invites ready in", os.path.abspath("out/invites.html"))
        print("key seen:", "FRAMEWORK_TRACKER_KEY" in os.environ, "extra:", os.environ.get("SITE_EXTRA"))
    """,
    "status.py": """
        import json, sys
        print(json.dumps([{"project": sys.argv[1].split("/")[0], "qid": sys.argv[1].split("/")[1],
                           "ready": False}]))
    """,
    "register.py": """
        print("registered")
    """,
    "close.py": """
        import sys
        print("closed", sys.argv[1])
    """,
}

CONFIG = """
teams:
  business:
    guide: "{checkout}/GUIDE.md"
    ref: "round:{product}/{id}"
    commands:
      print: python3 scripts/print.py {file} --project {product}
      publish: python3 scripts/publish.py {file}
      invites: python3 scripts/invites.py {product}/{id} --secret {secret}
      status: python3 scripts/status.py {product}/{id}
      register: python3 scripts/register.py {product}/{id}
      close: python3 scripts/close.py {issue}
"""

# From 4.24.0 pinned (`CONSULT_EXCHANGE_SINCE`): the two optional commands of the site as an
# exchange both ways. The pins are built from the validator's constant, never written as numbers.
CONFIG_EXCHANGE = CONFIG + """\
      proposals: python3 scripts/proposals.py {product}
      decisions: python3 scripts/decisions.py {file} --project {product}
"""
EXCHANGE_PIN = C.v.CONSULT_EXCHANGE_SINCE
_major, _minor, _ = (int(n) for n in EXCHANGE_PIN.split("."))
BELOW_EXCHANGE = f"{_major}.{_minor - 1}.0"


def git(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)]))
        self.site = self.tmp / "site"
        (self.site / "scripts").mkdir(parents=True)
        for name, body in SITE.items():
            (self.site / "scripts" / name).write_text(textwrap.dedent(body))
        self.log = self.tmp / "calls.jsonl"
        self.srv, self.url = fake_tracker.start(self.log, {"atlas": {"id": "b1", "lead": True}},
                                                key="k1")
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.docs = self.tmp / "docs"
        self.docs.mkdir()
        git(self.docs, "init", "-q", "-b", "main")
        git(self.docs, "remote", "add", "origin", "git@github.com:acme/atlas-docs.git")
        self.commit_main(pin="4.18.0", config=CONFIG)
        self.digest_calls = []

        def fake_digest(root, product, *args):
            self.digest_calls.append((product, *args))
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
        p = mock.patch.object(C, "digest", fake_digest)
        p.start()
        self.addCleanup(p.stop)
        e = mock.patch.dict(os.environ, {"FRAMEWORK_TRACKER_KEY": "k1"})
        e.start()
        self.addCleanup(e.stop)

    def commit_main(self, pin, config):
        (self.docs / "framework.yaml").write_text(f'framework_version: "{pin}"\n')
        (self.docs / ".framework").mkdir(exist_ok=True)
        (self.docs / ".framework/work.yaml").write_text(f"mode: additive\ntracker:\n  url: {self.url}\n")
        (self.docs / ".framework/consult.yaml").write_text(config)
        git(self.docs, "add", "-A")
        git(self.docs, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")

    def consult(self, *argv, stdin: bytes = b""):
        out, err = io.StringIO(), io.StringIO()
        fake_in = io.TextIOWrapper(io.BytesIO(stdin))
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(sys, "stdin", fake_in):
            code = C.main(["--root", str(self.docs), *argv])
        return code, out.getvalue(), err.getvalue()

    def setup_machine(self, *extra, trust=True):
        code, out, err = self.consult("setup", "--checkout", str(self.site), "--secret",
                                      str(self.tmp / "secret.txt"), *extra)
        self.assertEqual(code, 0, err)
        if trust:
            # What the person confirms once they have read it: the team's commands and the
            # tracker's address.
            code, out, err = self.consult("trust", "--team", "business")
            self.assertEqual(code, 0, err)
            C.TR.confirm(self.docs, tracker_url=self.url)

    def print_round(self, draft=b'{"id": "r1", "title": "How long"}\n'):
        return self.consult("print", "--team", "business", "--product", "atlas", "--id", "r1",
                            "--what", "how long the answers are", "--needed-by", "2026-12-20",
                            "--blocks", "OD-042", "--without", "the decision on the format",
                            "--missing", "the team's answers", stdin=draft)

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(x) for x in self.log.read_text().splitlines()]


class Configuration(Base):
    def test_problems(self):
        bad = {"teams": {"Business": {"guide": 1, "ref": "no-id", "extra": 1,
                                      "commands": {"print": "x {nope}", "deploy": "y"}}},
               "other": 1}
        text = " | ".join(C.config_problems(bad))
        for want in ("unknown key `other`", "lowercase letters", "unknown key `extra`",
                     "unknown command `deploy`", "`{nope}`", "`ref`, the wait's reference", "`guide`"):
            self.assertIn(want, text)
        self.assertEqual(C.config_problems({"teams": {"business": {"ref": "r:{id}", "commands": {
            "print": "node p.mjs {file} --project {product}"}}}}), [])
        # `register` resolves the wait by its `ref`: a team without one is refused.
        self.assertIn("`ref`", " ".join(C.config_problems({"teams": {"business": {"commands": {
            "print": "node p.mjs {file}"}}}})))

    def test_pin_before_418_refused(self):
        self.commit_main(pin="4.17.0", config=CONFIG)
        with self.assertRaises(C.Refusal) as cm:
            C.team_config(self.docs, "business")
        self.assertIn("4.18.0", str(cm.exception))

    def test_read_from_the_main_line(self):
        (self.docs / ".framework/consult.yaml").write_text(
            CONFIG.replace("scripts/print.py", "scripts/evil.py"))
        team = C.team_config(self.docs, "business")
        self.assertIn("scripts/print.py", team["commands"]["print"])

    def test_store_in_the_main_checkout(self):
        wt = self.tmp / "docs--thread"
        git(self.docs, "worktree", "add", "-q", "-b", "work/thread", str(wt))
        self.assertEqual(C.main_checkout(wt).resolve(), self.docs.resolve())
        self.assertEqual(C.main_checkout(self.docs).resolve(), self.docs.resolve())
        # The machine's setup is the clone's, from any of its worktrees.
        self.assertEqual(C.local_path(wt), C.local_path(self.docs))

    def test_unknown_team(self):
        with self.assertRaises(C.Refusal):
            C.team_config(self.docs, "finance")

    def test_local_env_refused(self):
        for name in ("FRAMEWORK_TRACKER_KEY", "PATH", "LD_PRELOAD", "lower"):
            probs = C.local_problems({"checkout": str(self.tmp), "env": {name: "x"}})
            self.assertTrue(probs, name)
        self.assertTrue(C.local_problems({"checkout": "relative/dir"}))


class ExchangeContract(Base):
    """4.24.0: `proposals` and `decisions` from the pin, their placeholders, `ready`, and the
    patterns every value of the site is held to."""

    def test_below_the_pin_refused(self):
        self.commit_main(pin=BELOW_EXCHANGE, config=CONFIG_EXCHANGE)
        with self.assertRaises(C.Refusal) as cm:
            C.team_config(self.docs, "business")
        said = str(cm.exception)
        self.assertIn(f"unknown command `proposals`, read from {EXCHANGE_PIN} pinned", said)
        self.assertIn(f"unknown command `decisions`, read from {EXCHANGE_PIN} pinned", said)
        # The eight of a round alone stay as they were, below the pin.
        self.commit_main(pin=BELOW_EXCHANGE, config=CONFIG)
        self.assertIn("status", C.team_config(self.docs, "business")["commands"])

    def test_from_the_pin_accepted(self):
        self.commit_main(pin=EXCHANGE_PIN, config=CONFIG_EXCHANGE)
        team = C.team_config(self.docs, "business")
        self.assertIn("proposals", team["commands"])
        self.assertIn("decisions", team["commands"])

    def test_show_prints_them(self):
        self.commit_main(pin=EXCHANGE_PIN, config=CONFIG_EXCHANGE)
        self.setup_machine(trust=False)
        code, out, err = self.consult("show", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)
        self.assertIn("proposals: python3 scripts/proposals.py atlas", out)
        self.assertIn("decisions: python3 scripts/decisions.py '<file>' --project atlas", out)

    def test_adding_proposals_asks_again(self):
        self.commit_main(pin=EXCHANGE_PIN, config=CONFIG)
        self.setup_machine()
        before = C.team_sha(C.team_config(self.docs, "business"))
        self.commit_main(pin=EXCHANGE_PIN, config=CONFIG_EXCHANGE)
        self.assertNotEqual(C.team_sha(C.team_config(self.docs, "business")), before)
        code, out, err = self.consult("status", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertIn("changed since", err)
        self.consult("trust", "--team", "business")
        code, out, err = self.consult("status", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)

    def test_placeholders(self):
        def said(step, line):
            return " | ".join(C.config_problems({"teams": {"business": {
                "ref": "r:{id}", "commands": {step: line}}}}, True))
        self.assertIn("`proposals` names `{issue}`, which is not given",
                      said("proposals", "x {product} {issue}"))
        self.assertIn("`proposals` names `{id}`, which is not given",
                      said("proposals", "x {product} {id}"))
        self.assertIn("`proposals` does not name `{product}`, which it wants",
                      said("proposals", "x --all"))
        self.assertIn("`decisions` does not name `{file}`, which it wants",
                      said("decisions", "x --project {product}"))
        self.assertIn("`decisions` names `{issue}`, which is not given",
                      said("decisions", "x {file} {issue}"))
        self.assertEqual(said("proposals", "x {product} --c {checkout} --s {secret}"), "")
        self.assertEqual(said("decisions", "x {file} --project {product} --s {secret}"), "")
        # The eight keep every value a step gives.
        self.assertEqual(said("close", "gh issue close {issue} --c {checkout}"), "")

    def test_ready(self):
        for data, want in (([{"ready": True}, {"ready": True}], True),
                           ([{"ready": True}, {"ready": False}], False),
                           ([{"ready": False}, {}], False),
                           ([{"qid": "r1"}], None), ([], None), ([{"ready": "yes"}], None),
                           ([{"ready": 1}], None), ([{"ready": True}, {}], None),
                           (["text"], None)):
            self.assertIs(C.ready_of(data), want, data)

    def test_site_values(self):
        good = {"id": "P-7", "on": "2026-12-20", "title": "A column in the report",
                "text": "The monthly report wants a column.", "link": "https://site.example/p/7",
                "by": "somebody"}
        bad = [dict(good, id="P 8"), dict(good, id="P-9\n"), dict(good, id="P-10", on="2026-02-30"),
               dict(good, id="P-11", link="http://site.example/p/11"),
               dict(good, id="P-12", link="https://user:token@site.example/p/12"),
               dict(good, id="P-13", link="https://site.example/a|b"),
               dict(good, id="P-14", link="https://site.example/" + "x" * C.LINK_MAX),
               dict(good, id="P-15", title="two\nlines"),
               dict(good, id="P-16", title="x" * (C.TITLE_MAX + 1)),
               dict(good, id="P-17", link="https://site.example/<b>"),
               dict(good, id="P-7"), "not an object"]
        long = dict(good, id="P-18", text="y" * (C.TEXT_MAX + 5))
        items, said = C.proposal_items([good, *bad, long])
        self.assertEqual([x["id"] for x in items], ["P-7", "P-18"])
        self.assertNotIn("by", items[0])
        self.assertEqual(len(items[1]["text"]), C.TEXT_MAX)
        self.assertTrue(items[1]["cut"])
        text = " | ".join(said)
        for pid in ("P-10", "P-11", "P-12", "P-13", "P-14", "P-15", "P-16", "P-17"):
            self.assertIn(f"proposal {pid}:", text)
        self.assertIn("proposal P-7: given twice", text)
        self.assertIn(f"proposal P-18: its text is over {C.TEXT_MAX} characters, cut there", text)
        self.assertEqual(len(said), len(bad) + 1)
        self.assertEqual(C.proposal_items({"x": 1})[0], [])
        self.assertTrue(C.proposal_items("nope")[1])


class Commands(Base):
    def test_argv_per_word(self):
        team = {"commands": {"print": "tool {file} --project {product} --flag={id}"}}
        argv = C.command(team, "print", {"file": "/a b/c.json", "product": "atlas", "id": "r1"})
        self.assertEqual(argv, ["tool", "/a b/c.json", "--project", "atlas", "--flag=r1"])

    def test_values_checked(self):
        local = {"checkout": str(self.tmp)}
        for product, rid, issue in (("Atlas", "r1", None), ("atlas", "r1;rm", None),
                                    ("atlas", "r1", "12 && x"), ("atlas", "../x", None)):
            with self.assertRaises(C.Refusal):
                C.checked_values(product, rid, local, issue=issue)

    def test_missing_placeholder_value(self):
        with self.assertRaises(C.Refusal):
            C.command({"commands": {"close": "gh issue close {issue}"}}, "close", {"issue": None})


class TheRound(Base):
    def test_print_then_publish(self):
        self.setup_machine("--env", "SITE_EXTRA=yes")
        code, out, err = self.print_round()
        self.assertEqual(code, 0, err)
        self.assertIn("# PRINT of atlas", out)
        self.assertIn('"ref": "round:atlas/r1"', out)
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)
        self.assertIn("key seen: False extra: yes", out)
        self.assertEqual(len(self.digest_calls), 1)
        product, flag, payload = self.digest_calls[0]
        wait = json.loads(payload)
        self.assertEqual((product, flag), ("atlas", "--wait-add"))
        self.assertEqual(wait["owner"], "business")
        self.assertEqual(wait["ref"], "round:atlas/r1")
        self.assertEqual(wait["blocks"], ["OD-042"])
        for k in ("what", "asked", "needed_by", "without", "missing"):
            self.assertIn(k, wait)
        tools = [c["tool"] for c in self.calls()]
        self.assertIn("sync_questionnaires", tools)
        sent = [c for c in self.calls() if c["tool"] == "sync_questionnaires"][0]
        self.assertEqual(sent["arguments"]["questionnaires"][0]["qid"], "r1")
        # Again: nothing done twice.
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)
        self.assertEqual((self.site / "published.log").read_text().count("\n"), 1)
        self.assertEqual(len(self.digest_calls), 1)

    def test_publish_without_print_refused(self):
        self.setup_machine()
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertIn("never printed", err)

    def test_changed_draft_refused(self):
        self.setup_machine()
        self.assertEqual(self.print_round()[0], 0)
        draft = C.Round(self.docs, "atlas", "r1").draft
        draft.write_text('{"id": "r1", "title": "changed"}\n')
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertIn("not the one printed", err)
        self.assertFalse((self.site / "published.log").exists())

    def test_print_refused_by_the_site(self):
        self.setup_machine()
        code, out, err = self.print_round(b'{"BROKEN": 1}\n')
        self.assertEqual(code, 1)
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertIn("refused this draft", err)

    def test_publish_failed_then_by_hand(self):
        self.setup_machine()
        self.assertEqual(self.print_round()[0], 0)
        (self.site / "FAIL_PUBLISH").write_text("")
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertEqual(self.digest_calls, [])
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1", "--published")
        self.assertEqual(code, 0, err)
        self.assertEqual((self.site / "published.log").read_text().count("\n"), 1)
        self.assertEqual(len(self.digest_calls), 1)

    def test_register_resolves_the_wait_once(self):
        self.setup_machine()
        self.print_round()
        self.consult("publish", "--team", "business", "--product", "atlas", "--id", "r1")
        code, out, err = self.consult("register", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.digest_calls[-1], ("atlas", "--wait-resolve", "round:atlas/r1"))
        self.consult("register", "--team", "business", "--product", "atlas", "--id", "r1")
        self.assertEqual(len(self.digest_calls), 2)

    def test_close_and_status(self):
        self.setup_machine()
        code, out, err = self.consult("close", "--team", "business", "--product", "atlas",
                                      "--id", "r1", "--issue", "42")
        self.assertEqual(code, 0, err)
        self.assertIn("closed 42", out)
        code, out, err = self.consult("status", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)
        self.assertGreaterEqual([c["tool"] for c in self.calls()].count("sync_questionnaires"), 2)

    def test_not_declared_step(self):
        self.setup_machine()
        code, out, err = self.consult("read", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertIn("no `read` command", err)

    def test_guide_on_this_machine(self):
        self.setup_machine()
        code, out, err = self.consult("guide", "--team", "business")
        self.assertEqual((code, out.strip()), (0, f"{self.site}/GUIDE.md"), err)

    def test_no_machine_setup(self):
        code, out, err = self.print_round()
        self.assertEqual(code, 1)
        self.assertIn("setup", err)


class LineToPaste(Base):
    def test_print_line_carries_the_draft(self):
        code, out, err = self.consult("print", "--team", "business", "--product", "atlas", "--id",
                                      "r1", "--what", "x", "--needed-by", "2026-12-20",
                                      "--blocks", "OD-042", "--line",
                                      stdin=b'{"id": "r1"}\nCONSULT_DRAFT\n')
        self.assertEqual(code, 0)
        self.assertIn(f"--root {self.docs}", out)
        self.assertIn("<<'CONSULT_DRAFT_'", out)
        self.assertNotIn("--line", out)
        self.assertFalse(C.Round(self.docs, "atlas", "r1").state_file.exists())


class Confirmation(Base):
    """No command of a team runs on a machine until its person confirmed it as it is."""

    def test_unconfirmed_refused_and_shown(self):
        self.setup_machine(trust=False)
        code, out, err = self.print_round()
        self.assertEqual(code, 1)
        self.assertIn("not yet confirmed", err)
        self.assertFalse((self.site / "printed").exists())
        code, out, err = self.consult("show", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 0, err)
        self.assertIn("print: python3 scripts/print.py", out)
        self.assertIn("close: python3 scripts/close.py '<issue>'", out)
        self.assertIn("not confirmed", out)

    def test_a_change_on_the_main_line_asks_again(self):
        self.setup_machine()
        self.commit_main(pin="4.18.0", config=CONFIG.replace("scripts/status.py",
                                                             "scripts/other.py"))
        code, out, err = self.consult("status", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertEqual(code, 1)
        self.assertIn("changed since", err)
        self.consult("trust", "--team", "business")
        code, out, err = self.consult("show", "--team", "business", "--product", "atlas",
                                      "--id", "r1")
        self.assertIn("confirmed on this machine as they are", out)

    def test_the_line_to_paste_says_what_it_runs(self):
        self.setup_machine()
        code, out, err = self.consult("publish", "--team", "business", "--product", "atlas",
                                      "--id", "r1", "--line")
        self.assertEqual(code, 0, err)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("# it runs"), out)
        self.assertTrue(any("publish: python3 scripts/publish.py" in x for x in lines), out)
        self.assertTrue(any("invites: python3 scripts/invites.py" in x for x in lines), out)
        self.assertIn("consult.py", lines[-1])

    def test_rounds_do_not_collide_by_hyphen(self):
        a = C.Round(self.docs, "a-b", "c")
        b = C.Round(self.docs, "a", "b-c")
        self.assertNotEqual(a.dir, b.dir)

    def test_tracker_address_confirmed(self):
        self.setup_machine(trust=False)
        self.consult("trust", "--team", "business")
        err = io.StringIO()
        C.TR.notify(self.docs, [("framework_thread_ready", {"thread": "atlas-od-1"})], "atlas",
                    err=err)
        self.assertIn("not yet confirmed", err.getvalue())
        self.assertEqual(self.calls(), [])
        C.TR.confirm(self.docs, tracker_url=self.url)
        err = io.StringIO()
        C.TR.notify(self.docs, [("framework_thread_ready", {"thread": "atlas-od-1"})], "atlas",
                    err=err)
        self.assertIn("framework_thread_ready sent", err.getvalue())

if __name__ == "__main__":
    unittest.main()
