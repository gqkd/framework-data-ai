## Step 4 · The change contract

One `CHG` per authorized change, and each one names the `ICG` it came from in its `icg`
field. That link is the whole reason the routing is a field: it is what lets a check ask
whether a change declaring an AI impact cites an `EVR`, instead of a person remembering to.

Three sections are mandatory and the middle one is the reason this document exists:

**What changes.** The mandate, concretely.

**What must NOT change.** The most valuable thing in the framework, and the one a person
writes worst. You can read `ARC`, the `DC` and `EVP` and find the contracts this change
risks breaking that nobody has named: consumers of a dataset whose schema is about to move,
a threshold that will drift, a boundary another product depends on. Fill it from those
documents, then ask the user what else.

**How we know it worked.** The acceptance criterion, in terms that can be checked. Not "it
works" but what is observed, measured or asserted.

A `CHG` starts at `status: draft` and becomes `approved` when the user approves it. Only an
approved one authorizes anything. In the additive mode a change stays in draft on the thread:
whoever runs a join approves it there (`references/additive.md`), and its brief
comes in the round after -- a hotfix's excepted, below. It carries `affects` in its front
matter, the documents it is expected to touch -- at the finest section, as
`references/additive.md` says, and from 4.12.0 pinned, or
no version that reads, written always and never left empty --, which the join reads as its
forecast;
from 4.11.0 pinned the change is a thread by itself, and the code prefixes of its
block in the contribution policy say which other mandates wait for it; below 4.11.0 its
`affects` and its whole block put it in a thread. One that touches much is worth proposing to
split.

**A hotfix.** From 4.12.0 pinned, or no version that reads, a fix that cannot wait is a cycle of
its own, which shortens the papers and not the environments: its code follows the project's road to
production, pre-production included, and the processes of that road are the project's, written by
its documentation session -- an emergency protocol among them --, never this framework's. Its `ICG`
gives the true classification; its `CHG` is short, the three sections, `hotfix: true` and its
`affects` -- and no `depends_on`, which from 4.15.0 pinned, or no version that reads, the to-do
never reads for a hotfix: it does its code alone, and the known issues it repairs stay its own.
Routed `none` or `product`, it goes as below; routed `architecture` or `both`, it wants a minimal
`DEC` in its `derives_from`, written with it -- in the additive mode in the same join
--, and `CHG005` says one missing. In
the additive mode whoever holds `join` says "facciamo una hotfix" and `contribute` carries the
lightning join (*The hotfix*): a join with no thread, the `SIG` where it is not there yet, the
`ICG` and the `CHG` deriving from the signal, the change's block with its
code prefixes in the contribution policy where the project has one, one pass of review before the
approval -- from the plugin of 4.17.0 with one more on the corrections to what it found, on them
alone, so that approval and brief take one lightning join and never a second --, and the brief written right after it in the same join, with the rules of Step 6 and one
pass too -- the exception to the round after, since a hotfix cannot wait a round and has no thread
--; the next join with the whole review reads the `CHG` again, and its delivery when it comes,
and the brief keeps its one pass, its work done once the code is written and its rules the
`CHG`'s -- but for the one more on its *Commands*, where the person changes them at the launch
proposed (Step 6, *The commands*), and, from 4.14.0 pinned, or no version that reads, the one on
what the person's answers to its review rewrote (Step 6, *The answers to its review*). Outside
the mode it is approved as any change, and its brief written at once. `hotfix: true` is written by
whoever approves it -- in the additive mode whoever runs the join, on its branch, written or taken
off on a thread or a parking line being a `BR006` --. An objection
on a hotfix already in production, `approved` or `implemented`, is settled by a new `CHG` that
derives from it, never by a withdrawal, which would say it is never to be carried out;
`rolled-back` only where its code is taken out. One whose code will not reach production is
withdrawn, at a join in the additive mode, `withdrawn_by` the `DEC` that says so. When
nobody who can approve it can be reached, the code goes with `no-chg: hotfix <reference>` in its
merge request, and afterwards -- in the additive mode, below 4.13.0 pinned at the first join; from
4.13.0 pinned, or no version that reads, at the one that brings in its parking branch, not the
first after the merge where the branch is late (below) -- whoever approves changes, in the
additive mode whoever runs that join, writes the `SIG`, the `ICG` and a `CHG` with `hotfix: true`
that says it was authorized after.

**A hotfix's code session**, from 4.13.0 pinned, or no version that reads, is launched as any (Step
6, *The launch*), and nothing of it is carried by hand. In the additive mode a hotfix has no
thread, and its launch starts from its parking branch, opened first, from the main line, by the
session that launches it: `open --branch hotfix-<home>-<change>` for an approved one, the name the
to-do prints beside it, and `hotfix-` with the reference as a slug for one with `no-chg`. It
becomes `parcheggio-hotfix-...`, pushed empty, and is the hotfix's claim: a second `open` of that
name is refused, and then somebody else has the hotfix -- launch nothing, and say so. The code's
branch takes its name, and `code` runs with `--root` on its worktree. The hotfix of a lightning
join is launched there once `join --merge` has landed it (`contribute`, *The hotfix*); an approved
hotfix anybody who holds `implement` can launch the same way, and on a machine with no brief
of it -- none kept, no copy of a launch before, nor, below 4.14.0 pinned, one in its exchange --,
the brief is written again in that session, naming the `CHG` in that worktree, by Step 6 and with
one pass of review, as the lightning join's, and kept for its first call. When the code session
delivers, open its merge request on the person's yes, as for any launch, and bring the whole
delivery onto the branch, in `_filoni/<slug>/consegne/<CHG>/`: `documentazione.md`, from which you
write the effects -- from 4.22.0 pinned, or no version that reads, each with the text that holds
once the code is merged and `Quando: dopo il merge di <CHG>` (`references/additive.md`, *The
effects*) --, `verifica.md`, `evidenze/` -- which enters the history of the documentation
with it: read its text files first, and a file that carries the value of a credential is said to
the person, who deletes or cleans it in the exchange before it comes onto the branch, deleting
`evidenze/` too where it is left empty, which git would not keep and `integrate` would find
missing; an image is not read -- and `mr-link.txt`, with the line
`Merge request: <link> @ <commit>`, the commit the head of the code's branch is at then. Commit,
close the launch with `integrate` on the branch, and push; a change asked after, on the merge
request, is a new launch on the same branch (Step 6, *The launch*), whose delivery comes onto it
the same way. The branch lands at the first join -- from 4.16.0 pinned, the first on its areas --
after its code is merged, by the project's own way to production, never by a join, whoever runs
it -- `join` asks the forge, on GitHub, or, on a
forge it does not call, whoever runs it, and a branch whose code is not merged waits --, where
whoever runs the join brings the verification and the link from that folder into the change's
§Verification, with the texts of the join, which its review reads, and does the checks. Outside
the additive mode there are no branches: an approved hotfix's delivery is integrated as any
change's, and one with `no-chg` once its change is written.

With `no-chg`, at the same versions, the documentation session writes a brief with no change:
its *Mandate* the reference and what breaks, its *Guardrails* all but the change's line, its
*Done when* what breaks no longer breaking and, for the review of the code's diff, no `CHG` to
give, there being none; *Commands*, *Context* and the *Delivery* as in any brief. Its own review
is a hotfix's brief's, one pass, with no `CHG` given either: the change is written later, and
read whole then. `code` launches it with
`--no-chg "hotfix <reference>"` in place of the approved change, and the merge request you open
says `no-chg: hotfix <reference>`. The number of its change is reserved when the brief is written,
before the launch: the brief names it, its folder in the exchange carries it, and the change
written later takes it. In the additive mode it is reserved from the parking branch, by
`work.py reserve`, which refuses outside a work branch, and at the join that brings that branch
in, once its code is merged -- not the first join after the merge, where the branch is late: the
change waits for it --, whoever runs it writes the `SIG`, the `ICG` and the change with that
number -- `BR003` takes a number reserved for a branch the join merges --, before the effects
the branch brings, and approves it and writes it `implemented` at step 5. Outside the mode it is
the first number free when the brief is written: two elements can take the same one, and the
validator sees the duplicate as it sees any.

**When it reaches `implemented`** -- which it does when the work is merged, without waiting for any
cleaning --, and the project declares an exchange, its resources belong to whoever created them:
where the project pins 4.12.0 or later, or no version that reads, do not read its `risorse.md`,
propose nothing and ask nothing. Below, read it and propose removing what is still there, one row at
a time with the command the row gives, asking whether the row is this machine's; run a command only
on the person's approval, and delete the row when you have; a row of a delivery carried by hand from
another machine goes to the note above the table, with its command for whoever is on that machine,
and is not run here (`references/contributions.md`, *What a mandate creates outside the
repositories*). Then, below 4.13.0 pinned, once the delivery is integrated -- `verifica.md`
written into the change's §Verification, which `integrate` refuses to call placed while that
section is empty -- and committed, move the folder from `in-arrivo/` to `integrati/` with its
`INTEGRATO`: `exchange.py --root <documentation> integrate <CHG>` does both. From 4.13.0 pinned,
or no version that reads, that is done when the delivery comes -- before the merge, but for a
`no-chg` outside the additive mode, whose delivery waits for its change (*A hotfix*) --, and is
what closes the launch (Step 6, *The launch*): nothing in the exchange waits for `implemented`,
and a change asked after is a new launch, whose delivery `integrate` joins to the folder in
`integrati/`. `exchange.py` lists what is left;
`EXC002`, and `EXC004` where it reports, are what the validator says when it is left undone,
warnings that `require_all` does not turn into errors.

**The increment it realises.** When the roadmap declares `increments:`, ask which increment
the change belongs to, proposing the one whose decisions or issues it derives from, and
write it in the change's own `derives_from` beside the rest: a `CHG` cannot be edited after
approval, so this is the one moment its place in the plan can be written where it belongs.
A change that belongs to no increment is legal, and the digest places it after every stage;
say so when the person chooses it. On a thread, where the project pins 4.12.0 or later, or no
version that reads, do not ask: write the increment its decisions or issues derive from -- none
where there is not one only -- and note it in `_filoni/<slug>/scelte.md`, which the join shows
to whoever runs it. From 4.15.0 pinned, or no version that reads, the increment groups the change
and does not order it: the change waits for nothing its increment requires, and what it has to wait
for goes in its own `derives_from` or `depends_on`, below.

**What it waits for**, from 4.15.0 pinned, or no version that reads. `derives_from` says where the
change comes from, and a decision or a change named there is waited for; a `KI` named there is what
the change repairs. Ask what has to be closed before its code can start that it does not derive
from -- a `KI` it does not repair above all, a decision, another change, an `INC` of its product to
be delivered -- and write it in `depends_on`, a list, never an `INC` it derives from, one a
withdrawn change handed on to it or one that lists it in `changes`, which the to-do does not read
there: a `KI` there is a wait, not a repair. Only `OD`, `KI`, `DEC`, `CHG` and `INC`, an `INC` of
the change's own product. On a thread too it is asked, never taken by default: what has to come
first is substance. Once the change is approved, `depends_on` is written or corrected in place
while it is `approved`, as its `affects` is -- in the additive mode at a join, proposed from a
thread on a parking line -- and is fixed once it is past `approved`; written while its thread is
open already, the to-do does not read it while that thread is open, since an open thread is fixed
until its join: say so to whoever writes it.
