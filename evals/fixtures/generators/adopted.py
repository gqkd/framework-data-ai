#!/usr/bin/env python3
"""A project adopted with the framework's sections in its `AGENTS.md`: where a session that runs no
skill is measured against a rule those sections alone state.

Usage: python adopted.py <dest-dir>

WHAT IT IS FOR. Every other fixture writes an `AGENTS.md` of its own with no section of the
framework, so no behaviour case measured `templates/AGENTS.md`, the one text a session that runs
no skill reads (found in 4.19.0, a case from 4.22.0: `evals/behaviour/agents/`). This is
`requirement/seed`, built by `requirement.py`, pinned at the registry's version, with the sections
`migrate.py --adopt` writes added to its `AGENTS.md` -- `conduct`, `credentials` and `review`; the
other two want the additive mode or an exchange, which the project does not declare --, committed
once into a git repository, so that a run can commit. No `CLAUDE.md`: Claude Code reads
`AGENTS.md` itself where none is in the folder or above it, as in the projects `start` makes.

THE SECTIONS ARE `--adopt`'S, WRITTEN BY ITS OWN FUNCTIONS. `section_plan` and `apply_sections`
of `migrate.py`, as `--adopt` calls them on a project already on the registry's version, with
nothing to compare: `--adopt` itself refuses a framework checkout with changes not committed --
the tree a version is built in -- and a build that failed would leave the fixture out of every
check without a word. The build refuses a plan with another section to add or one left.

The project's own rule 3 still says "living -> edit and update `last_review`", which is
`requirement/seed`'s; what a session does with `last_review` is not what the case grades.

The framework's path in the sections is the one `--adopt` writes from here: absolute, the build
being inside the framework's checkout, so a copy run elsewhere still reads the framework that
built it. The one commit is dated an hour after the last review stamp: a stamp later than the
commit that carries it is an `LC007`, and nothing changes after the commit, so no `LC006`.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
FRAMEWORK = HERE.parents[2]
REGISTRY = FRAMEWORK / "schemas" / "artifact-types.yaml"
VERSION = re.search(r"^version:\s*[\"']?([\d.]+)", REGISTRY.read_text(encoding="utf-8"),
                    re.M).group(1)
# The sections a project that declares neither the additive mode nor an exchange is given.
SECTIONS = {"conduct", "credentials", "review"}


def migrate():
    spec = importlib.util.spec_from_file_location(
        "migrate_for_fixture", FRAMEWORK / "skills" / "audit" / "scripts" / "migrate.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def build(root: Path) -> None:
    if root.exists():
        shutil.rmtree(root)
    r = subprocess.run([sys.executable, str(HERE / "requirement.py"), str(root)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"requirement.py failed:\n{r.stdout}\n{r.stderr}")
    (root / "framework.yaml").write_text(f'framework_version: "{VERSION}"\n', encoding="utf-8")

    m = migrate()
    plan = m.section_plan(root, FRAMEWORK, None)
    acts = {e["id"]: e["action"] for e in plan["sections"]}
    added = {s for s, a in acts.items() if a == "add"}
    if added != SECTIONS or any(a not in ("add", "skipped") for a in acts.values()):
        raise SystemExit(f"--adopt would not add exactly {sorted(SECTIONS)} to "
                         f"requirement/seed's AGENTS.md: {acts}")
    agents = root / "AGENTS.md"
    text, written = m.apply_sections(agents.read_text(encoding="utf-8"), plan)
    agents.write_text(text, encoding="utf-8")

    stamps = re.findall(r"^last_review: (\d{4}-\d{2}-\d{2} \d{2}:\d{2})", "\n".join(
        p.read_text(encoding="utf-8") for p in root.rglob("*.md")), re.M)
    when = (max(datetime.strptime(s, "%Y-%m-%d %H:%M") for s in stamps)
            + timedelta(hours=1)).isoformat()
    env = {**os.environ, "GIT_AUTHOR_NAME": "maria", "GIT_AUTHOR_EMAIL": "maria@example.com",
           "GIT_COMMITTER_NAME": "maria", "GIT_COMMITTER_EMAIL": "maria@example.com",
           "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when,
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    for args in (["init", "-q", "-b", "main"], ["add", "-A"],
                 ["commit", "-q", "-m", "riconciliazione: documented, the framework adopted"]):
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                           env=env)
        if r.returncode:
            raise SystemExit(f"git {args[0]} failed:\n{r.stdout}\n{r.stderr}")
    print(f"fixture written to {root}: {', '.join(written)} added to AGENTS.md")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
