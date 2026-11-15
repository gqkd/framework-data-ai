#!/usr/bin/env python3
"""Build `contribute/team` with the roles written: where a decision taken by a contributor is
measured.

Usage: python additive_roles.py <dest-dir>

From 4.14.0 `.framework/work.yaml` may write `roles`, each a name, the people who hold it and the
actions it can take, read where the main line pins 4.14.0 or later. Without `roles` the keys of
before are read as three built-in roles -- `admins` as `admin`, every other person as `developer`,
who does not decide --, so in `contribute/team` luca takes no thread with a decision. This is the
same project, built by `additive.py` into `<dest>`, and one commit more on its main line, maria's,
pushed to the remote beside it: `roles` in place of `admins`, maria an `admin` and luca a
`contributor`, who writes, implements and decides and does not run a join. The commit pins the
version the roles are read from where the registry is still below it, as the join that adopts
that version and writes the roles would; at that version or later it pins what `audit.py` pins,
and writes the roles alone, which is how a project writes them: after the adoption, in a join of
its own. What sits beside the project is `additive.py`'s, the remote and the exchange, and the
parking branch stays where `additive.py` pushed it, one commit behind the main line.
"""
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = Path(sys.argv[1])
VALIDATE = HERE.parents[2] / "skills" / "audit" / "scripts" / "validate.py"

r = subprocess.run([sys.executable, str(HERE / "additive.py"), str(D)], capture_output=True,
                   text=True)
if r.returncode:
    sys.exit(f"additive.py failed:\n{r.stdout}\n{r.stderr}")

# The version the roles are read from, read from the validator rather than restated.
since = re.search(r'^ROLES_SINCE = "([0-9.]+)"$', VALIDATE.read_text(encoding="utf-8"), re.M)
if since is None:
    sys.exit(f"{VALIDATE}: no ROLES_SINCE to pin the roles at; validate.py moved")
pin = D / "framework.yaml"
pinned = re.search(r"^framework_version: ([0-9.]+)$", pin.read_text(encoding="utf-8"), re.M)
if pinned is None:
    sys.exit(f"{pin}: no framework_version; audit.py moved")
number = lambda s: tuple(int(n) for n in s.split("."))
if number(pinned.group(1)) < number(since.group(1)):
    pin.write_text(pin.read_text(encoding="utf-8").replace(
        pinned.group(0), f"framework_version: {since.group(1)}", 1), encoding="utf-8")

work = D / ".framework" / "work.yaml"
before = "mode: additive\npeople: [maria, luca]\nadmins: [maria]\nrereading: optional\n"
if work.read_text(encoding="utf-8") != before:
    sys.exit(f"{work}: not the roles additive.py writes; additive.py moved")
work.write_text(
    "mode: additive\npeople: [maria, luca]\nroles:\n"
    "  admin: {people: [maria], can: [write, implement, decide, join, administer]}\n"
    "  contributor: {people: [luca], can: [write, implement, decide]}\n"
    "rereading: optional\n", encoding="utf-8")

# An hour after the parking branch's commit, which is an hour after the main line's: read from
# git, which `additive.py` dated from the stamps.
git = lambda *a, env=None: subprocess.run(["git", "-C", str(D), *a], check=True,
                                          capture_output=True, text=True, env=env).stdout
last = datetime.fromisoformat(git("log", "-1", "--format=%aI", "work/parcheggio-retry-policy")
                              .strip())
when = (last + timedelta(hours=1)).isoformat()
env = {**os.environ, "GIT_AUTHOR_NAME": "maria", "GIT_AUTHOR_EMAIL": "maria@example.com",
       "GIT_COMMITTER_NAME": "maria", "GIT_COMMITTER_EMAIL": "maria@example.com",
       "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when,
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
git("commit", "-q", "-am", "the roles: maria an admin, luca a contributor", env=env)
git("push", "-q", "origin", "main", env=env)
print(f"fixture written to {D}, with remote.git and _scambio beside it")
