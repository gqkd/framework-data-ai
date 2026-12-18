#!/usr/bin/env python3
"""Time the commands on a project `large_project.py` built (gate G-V), once, offline.

    python3 tests/timing/measure.py <dest> [--limit SECONDS] [--json]

On `<dest>/docs`, in this order, each timed alone, by the wall clock:

    validate.py     --root docs, as text, as a person runs it
    todo.py         --root docs, the page
    work.py list    which fetches, from the bare remote beside it: no network
    work.py join    --who Owner, every thread ready landed in one join, up to its rehearsal:
                    the join opened and its threads merged, from 4.22.0 their effects written by
                    `join --effects`, then the rehearsal's `check`, run in the join's worktree --
                    the acts of decision a rehearsal applies are a step of the skill, not of a
                    command, and these threads bring none

Each step is printed as it ends. `--limit` stops a step that runs longer, with every process it
started, and says so: for the join, with the threads it had merged by then and those it had said
something of -- it reads every thread, the validator on its branch among it, before it merges the
first, and prints what it found on one once that one is read: every thread of this project has a
line, its KI closed by its row. Then what does not
depend on the machine: the documents the validator scanned, the lines of the longest open
register, the threads the to-do lists open and the join merged, and the calls to `gh`, through a
stand-in that answers none: `join` asks the forge only of a thread with a change, and these
threads have none. A join pushes its branch and its locks to the remote, so a project is measured
once: build it again for another run. Nothing is optimised here, and nothing is a threshold: the
numbers are for whoever decides. `--outputs` keeps what each step printed, a file a step, to set
two runs side by side.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "audit" / "scripts"
WHO = "Owner"
JOIN, REHEARSAL = "work.py join (open, merge)", "work.py check (the rehearsal)"
EFFECTS = "work.py join --effects"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dest", type=Path, help="what large_project.py built")
    ap.add_argument("--limit", type=float, metavar="SECONDS",
                    help="stop a step that runs longer than this, and say so")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--outputs", type=Path, metavar="FOLDER",
                    help="write what each step printed into FOLDER, one file a step")
    a = ap.parse_args()
    dest = a.dest.resolve()
    docs = dest / "docs"
    if not (docs / ".git").exists():
        sys.exit(f"{docs}: no clone here; build it with large_project.py first")
    stand_in = dest / "gh-stand-in"
    stand_in.mkdir(exist_ok=True)
    calls = stand_in / "calls.log"
    calls.unlink(missing_ok=True)
    gh = stand_in / "gh"
    gh.write_text(f"#!{sys.executable}\nimport sys\nwith open({str(calls)!r}, 'a') as f:\n"
                  "    f.write(' '.join(sys.argv[1:]) + '\\n')\n"
                  "sys.exit('no forge here')\n")
    gh.chmod(0o755)
    env = {**os.environ, "FRAMEWORK_DATA_AI_GH": str(gh), "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "measure",
           "GIT_AUTHOR_EMAIL": "measure@example.com", "GIT_COMMITTER_NAME": "measure",
           "GIT_COMMITTER_EMAIL": "measure@example.com",
           # Each line as it is written, so that a step stopped by the limit says how far it got.
           "PYTHONUNBUFFERED": "1"}
    work = [sys.executable, str(SCRIPTS / "work.py"), "--retries", "1", "--pause", "0"]
    steps: list[dict] = []

    def cpu() -> float:
        used = resource.getrusage(resource.RUSAGE_CHILDREN)
        return used.ru_utime + used.ru_stime

    def timed(name: str, argv: list[str]) -> str:
        """One step, alone, in a session of its own, so that a limit stops all it started. Its
        wall clock, and the processor time of all it started -- git, a validator --, which a
        machine busy with something else changes less: two runs set side by side read both."""
        start, used = time.perf_counter(), cpu()
        p = subprocess.Popen(argv, env=env, cwd=dest, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, start_new_session=True)
        try:
            out, _ = p.communicate(timeout=a.limit)
            row = {"command": name, "seconds": round(time.perf_counter() - start, 2),
                   "exit": p.returncode, "cpu_seconds": round(cpu() - used, 2)}
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            out, _ = p.communicate()
            row = {"command": name, "seconds": round(time.perf_counter() - start, 2),
                   "exit": None, "stopped": f"over the limit of {a.limit:g} seconds"}
        steps.append(row)
        if a.outputs is not None:
            a.outputs.mkdir(parents=True, exist_ok=True)
            (a.outputs / f"{len(steps)}-{re.sub(r'[^a-z]+', '-', name.lower()).strip('-')}.txt"
             ).write_text(out or "", encoding="utf-8")
        if not a.json:
            print(f"{name:<32} {row['seconds']:>9} s   "
                  + (f"exit {row['exit']}, {row['cpu_seconds']} s of processor"
                     if "stopped" not in row else row["stopped"]), flush=True)
        return out or ""

    said = timed("validate.py", [sys.executable, str(SCRIPTS / "validate.py"), "--root",
                                 str(docs)])
    scanned = re.search(r"^Artifacts scanned: (\d+)", said, re.M)
    page = timed("todo.py", [sys.executable, str(SCRIPTS / "todo.py"), "--root", str(docs)])
    opened = page.partition("\n## Threads open\n")[2].partition("\n## ")[0]
    timed("work.py list", [*work, "--root", str(docs), "list"])
    said = timed(JOIN, [*work, "--root", str(docs), "join", "--who", WHO])
    # The threads merged, read from the join's branch in this clone, where its merges are until
    # `--finish`: what a join stopped by the limit had merged too, whatever it printed.
    git = lambda *args: subprocess.run(["git", "-C", str(docs), *args], env=env,
                                       capture_output=True, text=True).stdout
    merged = max([int(git("rev-list", "--merges", "--count", f"origin/main..{ref}").strip() or 0)
                  for ref in git("for-each-ref", "--format=%(refname)",
                                 "refs/heads/work/ricongiungimento-*").split()] or [0])
    where = re.search(r"^Join: \S+, in (.+?)\. What is left", said, re.M)
    if where:
        timed(EFFECTS, [*work, "--root", str(docs), "join", "--who", WHO, "--effects"])
        timed(REHEARSAL, [*work, "--root", where.group(1), "check"])
    else:
        for name in (EFFECTS, REHEARSAL):
            steps.append({"command": name, "seconds": None, "exit": None,
                          "stopped": "not run: the join gave no worktree"})
            if not a.json:
                print(f"{name:<32} {'-':>9}     not run: the join gave no worktree")
    registers = [*(docs / "products").glob("*/OPEN.md"), docs / "OPEN.md"]
    facts = {"documents": int(scanned.group(1)) if scanned else None,
             "longest_register_lines": max(len(p.read_text(encoding="utf-8").splitlines())
                                           for p in registers if p.is_file()),
             "threads_open": len(re.findall(r"^- \S+: ", opened, re.M)),
             "threads_merged": merged,
             # The commits of the effects `join --effects` wrote, one a thread.
             "effects_commits": max([len([x for x in git("log", "--format=%s",
                                                          f"origin/main..{ref}").splitlines()
                                          if x.startswith("join: the effects of ")])
                                     for ref in git("for-each-ref", "--format=%(refname)",
                                                    "refs/heads/work/ricongiungimento-*").split()]
                                    or [0]),
             "gh_calls": len(calls.read_text().splitlines()) if calls.is_file() else 0}
    if any("stopped" in s for s in steps if s["command"] == JOIN):
        # How far a join stopped by the limit got: the threads it had printed what it found on,
        # each once read, its validator run -- every one, here, where each has a line to say.
        facts["threads_said_before_the_stop"] = len(re.findall(r", before it is merged:$", said,
                                                               re.M))
    join = [s for s in steps if s["command"] in (JOIN, EFFECTS, REHEARSAL)]
    out = {"steps": steps,
           "join_up_to_rehearsal_seconds": round(sum(s["seconds"] or 0 for s in join), 2),
           "facts": facts}
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{'work.py join, up to its rehearsal':<32} {out['join_up_to_rehearsal_seconds']:>9} s"
              + (" -- stopped" if any("stopped" in s for s in join) else ""))
        for k, x in facts.items():
            print(f"{k}: {x}")
    return 0 if all(s["exit"] == 0 for s in steps) else 1


if __name__ == "__main__":
    sys.exit(main())
