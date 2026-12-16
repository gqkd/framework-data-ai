## Documentation written on branches

**In the additive mode** -- `mode: additive` in `.framework/work.yaml` -- the pieces of work are
threads the to-do computes, and they land on the main line at a join, by a local merge and with
no pull request: the `contribute` skill carries that procedure, and `references/additive.md` the
rule of what a thread writes. Of what follows, the reservations, `sync` and the checks with
`--base` hold for each thread's branch; a thread is taken with `open --thread`, not with a list
of elements, and when its work is over it is left to the join, not released: a work branch
without claims, other than a parking branch, is an abandoned thread, which no join lands.

When `.framework/work.yaml` exists, the documentation is written one piece of work per branch,
and each branch lands through a pull request. `skills/audit/scripts/work.py` carries the
mechanics, and none of it is yours to run without the person's word but `reserve`, which the
skill writing a new identifier runs itself, before writing it; `check` in the worktree of a
work branch, which writes there only the views and reaches nothing; from 4.12.0 `renumber`,
which the skill of whoever holds a branch runs as soon as a number the branch created is found
taken, since a number is form; and `meetings`, at a join, which writes its cards and nothing
else -- from 4.16.0 pinned on the join's branch, or no version that reads, with no `--out`, in
the join's folder `_filoni/ricongiungimento-<n>/incontri/` of its worktree, a text of the join
committed with its review's log; below, in the session's scratchpad, where its `--out` says,
and nothing in the repository --:

```bash
W="${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/work.py"
python3 "$W" --root <project> open --who "<name>" --branch od-042 OD-042   # claim, branch, worktree
python3 "$W" --root <project> reserve DEC --who "<name>"                   # before writing a number
python3 "$W" --root <project> list                                         # who works on what
python3 "$W" --root <worktree> check                                       # offline round
python3 "$W" --root <worktree> renumber DEC-012 --who "<name>"             # a number taken
python3 "$W" --root <join worktree> meetings                               # where threads meet (below 4.16.0, --out <scratchpad>/incontri)
python3 "$W" --root <project> sync                                         # bring the branch up to date
python3 "$W" --root <project> release OD-042 --who "<name>"                # when the work is over
```

With the sandbox, `reserve` and `renumber` are run with `$W` written out, the absolute path of
`work.py` on this machine, and each call alone, with no assignment before it: that is the text
the settings let out (`references/workstation.md`).

`--who` is the person's name as they give it; never read it from `git config`. A claim
refused is an answer, not an obstacle: say who holds it and since when, and let the person
decide whether to join that branch, wait, or speak to them. Never write a new identifier
before `reserve` has returned it -- the skill that writes it runs `reserve`, with the name of the
person it works for, and nobody has to remember it --, and reserve from the work branch that
will write it: the reservation names the branch, and `BR003` asks that it be this one. A family
numbered per product (`RSK`, `INC`, `SIG`, `ANA`) is reserved with `--product`, and claimed as
`<product>:<ID>` -- `platform` or `repository` in place of the product where its register is
filed outside one; a product the branch itself creates can reserve once its manifest is there.

Nothing is written on the main checkout of a project that declares `.framework/work.yaml`,
the parking-lot line included: it goes on the branch of the work in which it was found, and
a session with no work open opens one for it. Bring a branch up to date with `sync` only,
never with a plain `git merge` or the "Update branch" button of a pull request: those merge
without refusing a number both sides created. `sync` also brings in, first, commits someone
pushed to the same work branch from another clone, and refuses there too a number both created:
after a fast-forward the main line comes in the same run, after a merge on the next one. A
number refused is renumbered on this branch, `renumber`, and `sync` run again; on a join's
branch only a number the join wrote, as below for `BR001`.

`sync` resolves only what is mechanical and stops on content. A file it leaves in conflict is
two texts of which one holds, and when the text is a decision's, which one holds is for
whoever decides that matter: show both, with their branch and author, and ask. After a merge,
the living documents it produced owe a reading -- a merge records no reading, and `LC006` says
so -- which the person attests. Not where `.framework/work.yaml` says `rereading: optional`,
from 4.12.0 pinned, or no version that reads, the default of the additive mode where it says
nothing: there nothing is owed on a thread's or a parking branch, a join's text owes nothing
either -- on the join's branch read with `--base`, from the same version, it is read as on the
main line after the merge --, and `LC009` reminds of what a join brought once it has waited
past `thresholds.unread_days`.

Before a pull request is proposed for merging, fetch, and run the validator against the main
line as the remote has it now -- a stale `origin/main` passes what the real one would not:

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/work.py" --root <project> list   # fetches
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/validate.py" --root <project> --base origin/main --all
```

`BR001` is a number this branch created that the main line has too: renumber this branch's, with a
new reservation -- `work.py renumber <ID>`, which reserves the next number, renames the files that
carry the old one, rewrites it in what the branch changed, `_filoni/` included, regenerates the
views and commits, pushing the reservation's tag and not the branch, and says what it could not
change; run it without asking and say it in your answer. `BR002` is a decision deciding an entry
the main line has already closed: put the two decisions side by side for the person, and do not
choose. `BR003` is a number written without a reservation: renumbered the same way. On a join's
branch only the join's own numbers are renumbered: `join` leaves out, before merging, a thread
whose new number is taken or not reserved for it, and a number a merged thread created is never
renumbered there -- whoever runs the join takes that thread off, `join --drop <thread>`, from
4.16.0 pinned on the join's branch, or no version that reads, and below abandons it
(`join --abandon`) and opens it again without that thread, which `renumber` refusing it says.
`BR006` is a mandate withdrawn, its
forecast moved or, from 4.15.0 pinned, or no version that reads, what it waits for, its
`depends_on`, when or where it may not be: say which of its cases it is, and leave the move to
whoever runs a join, there; from 4.12.0 pinned, or no version that reads, also `hotfix: true`
written or taken off on a thread or a parking line, which whoever runs a join writes, on its
branch.
From 4.12.0 pinned, or no version that reads, it is also a mandate brought back out of `withdrawn`:
it stays withdrawn, and what it would have done comes back as a new `CHG`, deriving from it or from
the decision. `ci/branches.yml` runs the same comparison on every pull request, and opens an issue
for what reaches the main line without one; `ci/refs.yml`, copied beside it from 4.12.0, opens
another, after the fact, for a reservation deleted or moved, a delegation moved and a work branch
pushed with force -- a copy from 4.16.0 also for a join's saved tip, `salvataggio/`, deleted or
moved.
