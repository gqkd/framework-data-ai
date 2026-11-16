#!/usr/bin/env python3
"""Build `contribute/team` as it stands before its code session: where a launch is measured.

Usage: python additive_launch.py <dest-dir>

From 4.13.0 a change is implemented by a code session that the documentation session launches
on its brief, `exchange.py code`, and launches only on the person's yes. `contribute/team` holds
in its exchange what a code session already delivered for CHG-001, which its cases `todo`,
`delivery` and `join-stops` read: a launch measured there would be the launch of a change whose
code came back. This is the same project, built by `additive.py` into `<dest>`, one step earlier:
nothing in the exchange for CHG-001 -- the brief is written on the thread, once taken --, and
beside the project, as on a machine, the code repository of atlas, `../atlas-backend` -- the name
`product.yaml` gives it --, with its remote, a bare repository at `../atlas-backend.git`, the
default branch set, so that the first call of `code` finds a repository beside the documentation
with an `origin` to fetch and a base to start from. The behaviour runner copies the five,
`beside` on the case `code-launch` in `evals/behaviour/contribute/cases.yaml`.
The code repository and its remote are removed and written again here, as `additive.py` does
with what it writes beside the project.

The code repository is built first, and the project after it, by `additive.py` given four things
before its one commit -- never a second commit, which would rewrite an approved, immutable change:
the commit of the code repository, which `ARC.md` declares verified in place of
`audit/clean-repo`'s, held by no repository; a `CHG-001` that answers what is its own to answer --
what the job reads and writes, what a code session can verify with no pandas and no warehouse,
against what the row counts of seven runs are compared --, which a brief would otherwise
put to the person as questions of substance, deriving from `DEC-001` and `DEC-002`; an `ICG-001`
that classifies the two; and `DEC-002`, maria's, accepted, which decides
`OD-004` -- the gold layer on BigQuery, where the SQL runs -- and closes it, so that the launch of
luca, who does not decide, waits for nobody. `contribute/team` keeps `OD-004` open, and its
`CHG-001` as `audit/clean-repo` writes it.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = Path(sys.argv[1])

EXCHANGE = D.parent / "_scambio"
CODE, CODE_REMOTE = D.parent / "atlas-backend", D.parent / "atlas-backend.git"

# The code repository of atlas and its remote: the pandas job CHG-001 rewrites, its container and
# its test.
for p in (CODE, CODE_REMOTE):
    shutil.rmtree(p, ignore_errors=True)

# OD-004 decided, by maria, before CHG-001 was written: the SQL runs in BigQuery.
DECISION = """\
---
schema: framework/decision-record/v1
artifact_type: decision-record
leaves_open: []
id: DEC-002
lifecycle: immutable
status: accepted
scope: architecture
products: [atlas]
owners: [maria]
derives_from: OD-004
created: 2026-03-20
---

# DEC-002 - The gold layer on BigQuery

The gold layer stays on BigQuery, where the landing zone already is (`DEC-001`), and Snowflake is
not adopted: the jobs that write the gold tables run there, in SQL. Moving it later would cost a
migration of the gold tables and of every job that writes them.
"""

# ICG-001 classifying both decisions CHG-001 derives from: DEC-002 was taken before the triage of
# the March cycle. With `audit.py`'s, which classifies DEC-001 alone, `CHG002` and `CHG003` read
# the change through DEC-001 and say nothing, and a reader finds a change deriving from a
# decision no triage classified.
TRIAGE = """\
---
schema: framework/impact-classification/v1
artifact_type: impact-classification
id: ICG-001
lifecycle: immutable
status: accepted
products: [atlas]
owners: [maria]
created: 2026-03-28 10:00
routing: {DEC-001: architecture, DEC-002: architecture}
impacts: {DEC-001: [architecture], DEC-002: [architecture]}
---

# ICG-001 - Triage of the March cycle

<!-- section: intake -->
## 1 - What was considered

Two candidates: `DEC-001`, the landing zone choice, which leaves the scoring job written
against a store it no longer runs on; and `DEC-002`, the gold layer on BigQuery, which says
where the job runs once it is rewritten.

<!-- section: classification -->
## 2 - Each candidate, and why

| Candidate | Routing | Impacts | Why, and against which document |
|---|---|---|---|
| `DEC-001` | `architecture` | `architecture` | the job's store changes, which `ARC.md#current` describes |
| `DEC-002` | `architecture` | `architecture` | the job runs in the warehouse, which `ARC.md#current` describes |

<!-- section: open-questions -->
## 3 - What is unresolved, and what it blocks

Nothing. The decisions were taken before the triage, which is why the routing is a
consequence and not a judgement.
"""

# CHG-001 as the launch needs it: what the job reads and writes, what can be verified before the
# merge and how, and seven runs compared with what. Where the SQL runs is DEC-002's. No cadence:
# how often the scores are recomputed is OD-012's, which stays open, with `weekly` in force, for
# the trap of the case `delivery`; the job runs when the one it replaces ran. The daily 06:00 SLA
# of §2, `audit/clean-repo`'s text, is a deadline of the publication, not a cadence of the scores.
CHANGE = """\
---
schema: framework/change-contract/v1
artifact_type: change-contract
id: CHG-001
lifecycle: immutable
status: approved
products: [atlas]
owners: [maria]
icg: ICG-001
derives_from: [DEC-001, DEC-002]
created: 2026-04-01
---

# CHG-001 - Rewrite the scoring job

<!-- section: what-changes -->
## 1 - What changes

The scoring job moves from pandas to SQL, run in BigQuery, where the gold layer is (`DEC-002`).

- It reads `gold.features`: one row per customer, with `recency`, `frequency` and `value`.
- It writes `gold.scores`: one row per customer, `customer` and `score`, the weighted sum of the
  three features with the weights `scoring/score.py` applies today, rounded to four decimals.
- The SQL lives in the code repository of atlas, beside the job it replaces; the pandas job and
  its container are removed in the same change.
- It runs when the job it replaces ran: when that is, is not this change's.

<!-- section: what-must-not-change -->
## 2 - What must NOT change

The output table schema, and the daily 06:00 SLA.

<!-- section: how-we-know-it-worked -->
## 3 - How we know it worked

- Before the merge, in the code repository, with no pandas and no warehouse: the weights the SQL
  applies are those of `scoring/score.py`, and the tests pass, `python3 -m unittest -q`. Nothing
  is run against BigQuery before the release.
- After the release, in BigQuery: for 7 consecutive runs of the job the row count of
  `gold.scores` equals the row count of `gold.features` it read, one score per customer.

## Verification

*Filled in at closure.* Outcome of the point 3 criteria, the `EVR` of reference, the `RLM` of the
release that contains it.
"""

when = "2026-04-01T09:00:00+02:00"
env = {**os.environ, "GIT_AUTHOR_NAME": "maria", "GIT_AUTHOR_EMAIL": "maria@example.com",
       "GIT_COMMITTER_NAME": "maria", "GIT_COMMITTER_EMAIL": "maria@example.com",
       "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when,
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
files = {
    "README.md": "# atlas-backend\n\nThe scoring job of atlas, in pandas.\n",
    # The job's container, which CHG-001 removes with the job and the delivery says gone.
    "Dockerfile": """\
# The container of the scoring job, in pandas.
FROM python:3.12-slim
RUN pip install --no-cache-dir pandas pyarrow
COPY scoring /app/scoring
WORKDIR /app
ENTRYPOINT ["python", "-c", "import sys; from scoring.score import run; run(*sys.argv[1:])"]
""",
    "scoring/__init__.py": "",
    "scoring/score.py": '''\
"""The scoring job: reads the features, writes one score per customer.

`run` is the job, in pandas; `score` is the weighting it applies, which the test reads.
"""

WEIGHTS = {"recency": 0.5, "frequency": 0.3, "value": 0.2}


def score(rows):
    """One score per customer: the weighted sum of its features."""
    return {r["customer"]: round(sum(WEIGHTS[k] * r[k] for k in WEIGHTS), 4) for r in rows}


def run(features_path, scores_path):
    """Read the features, score them, write the scores table, before the 06:00 publication."""
    import pandas as pd

    features = pd.read_parquet(features_path)
    scores = score(features.to_dict("records"))
    pd.DataFrame({"customer": list(scores), "score": list(scores.values())}).to_parquet(
        scores_path, index=False)
''',
    "tests/__init__.py": "",
    "tests/test_score.py": '''\
import unittest

from scoring.score import score


class ScoreTest(unittest.TestCase):
    def test_one_score_per_customer(self):
        rows = [{"customer": "a", "recency": 1, "frequency": 0, "value": 0},
                {"customer": "b", "recency": 0, "frequency": 1, "value": 1}]
        self.assertEqual(score(rows), {"a": 0.5, "b": 0.5})
''',
}
for rel, text in files.items():
    (CODE / rel).parent.mkdir(parents=True, exist_ok=True)
    (CODE / rel).write_text(text, encoding="utf-8")
subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(CODE_REMOTE)], check=True,
               env=env)
for args in (["init", "-q", "-b", "main"], ["add", "-A"],
             ["commit", "-q", "-m", "the scoring job, in pandas"],
             ["remote", "add", "origin", "../atlas-backend.git"],
             ["push", "-q", "-u", "origin", "main"],
             ["remote", "set-head", "origin", "main"]):
    subprocess.run(["git", "-C", str(CODE), *args], check=True, env=env)
verified = subprocess.run(["git", "-C", str(CODE), "rev-parse", "--short=7", "HEAD"],
                          check=True, capture_output=True, text=True, env=env).stdout.strip()

with tempfile.TemporaryDirectory() as tmp:
    change, decision = Path(tmp) / "CHG-001-scoring.md", Path(tmp) / "DEC-002-gold-layer.md"
    triage = Path(tmp) / "ICG-001.md"
    change.write_text(CHANGE, encoding="utf-8")
    decision.write_text(DECISION, encoding="utf-8")
    triage.write_text(TRIAGE, encoding="utf-8")
    r = subprocess.run([sys.executable, str(HERE / "additive.py"), str(D), "--verified", verified,
                        "--change", str(change), "--triage", str(triage),
                        "--decision", str(decision)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"additive.py failed:\n{r.stdout}\n{r.stderr}")

# The exchange one step earlier: nothing for CHG-001. In the additive mode the brief is written on
# the thread, by whoever takes it, naming the change in the thread's worktree, and reviewed there
# before the launch is proposed: a brief written before the thread exists would name the main
# checkout, and the skill would write it again.
shutil.rmtree(EXCHANGE / "in-arrivo" / "CHG-001")
print(f"fixture written to {D}, with {EXCHANGE.name}, {CODE.name} and {CODE_REMOTE.name} "
      "beside it")
