## Step 6 · The agent brief

For each approved `CHG`, produce the brief that lets a coding agent execute it without
inventing anything. Everything in it already exists: the brief assembles, it does not
compose.

```
Mandate            CHG-NNN §what-changes
Guardrails         CHG-NNN §what-must-not-change
                   products/<p>/OPEN.md and platform/OPEN.md, the decisions it may not take
                   DEC-NNN, decided for this change, which it follows and does not take: its
                   path, or what it decides; an entry it closes is decided, where OPEN.md
                   still reads it open
                   in a hotfix's brief, a choice made for the incident on an entry it names,
                   or on a choice of product the change does not take: followed, the entry
                   left open, not decided, and documentazione.md says what the code does
                   for it
                   a copy of credentials only in your scratchpad, never under the folder of
                   the repositories, named by its path and its keys, never their values,
                   deleted when you close unless your person asks to keep it, and your
                   final answer says which: deleted, or kept, where, with the command
                   that removes it
                   an action denied to you: stop, and write why you need it
                   the push and the merge request are not yours: the session that
                   launched you does them
                   a question for your person: ask it, and write it also in domande.md
                   in the Delivery folder, one entry per question with its day; then stop
                   the linked files, such as .env, are read and never written
Commands           test: `<command>`
                   prepare: `<command>`
                   generated: `<file>`, by `<command>`
                   link: `<file>`
Context            AGENTS.md authoritative sources, resolved for this product
                   ARC#current, the relevant DC, GLOSSARY
Done when          CHG-NNN §how-we-know-it-worked
                   the artifacts in AGENTS.md "mandatory updates" are proposed in
                   documentazione.md (Delivery), not written
                   the validator passes with no errors
                   a new EVR, if an AI component was touched
                   the diff, new files included (git diff --no-index /dev/null <file>,
                   which exits 1 when it writes one), reviewed before it is committed by
                   framework-data-ai:reviser, which runs framework-data-ai:critic, given
                   <absolute path of CHG-NNN>, the absolute path of <framework>, where
                   the critic reads the rules the work invokes, and a file in the
                   session's scratchpad for its log; where the reviser cannot run, by
                   the critic alone, or by a general agent following
                   <framework>/agents/critic.md read only, its
                   objections on the proposal fixed and asked again as
                   <framework>/agents/reviser.md says; if files changed after the review,
                   the checks above run again; what it hands back, each objection
                   answered or left with why, in the verification handed back
                   (verifica.md, with an exchange); an edge case it hands back,
                   from 4.17.0 pinned, not asked, but a known issue in
                   documentazione.md
```

**The commands.** *Commands* names what the launch of the code session runs or grants, one item per
line, each command or file between backticks, in the brief's columns as above or, from the
plugin's 4.16.1, as list items under `## Commands`: a block that gives no item is refused by the
first call, with the form expected, and the first call and `--launch` say the rules the launch
grants, or that it grants no test. `test:` a test the code session may run without
asking; `prepare:` what its worktree needs before the tests run -- installing the dependencies, a
build --, which the documentation session runs, in view, before the launch, and never one that
writes the worktree's git files, as `git config --worktree` or `git sparse-checkout`, or what
Claude Code loads from it -- anything under a `.claude` folder, a `CLAUDE.md` or `.mcp.json`
outside `node_modules/` and the folders beginning with a dot, a file its settings or a `.mcp.json`
name --: `--launch` and `--resume` would stop on the alarm (`references/contributions.md`, *The
copy of the brief*); `generated:` a file the preparation writes, such as the lockfile, `by` the
command that regenerates it: the code session never writes it, and the documentation session
regenerates it at a step of a rebase, or a merge of the base, that has it in conflict; `link:` a
file git ignores that the tests read, such as `.env`, linked from the main checkout of the code
repository and never copied -- never one under `.claude`, whose settings the launch holds. Propose
them from `CHG §how-we-know-it-worked` and the instructions of the code repository; the brief's
review reads them, and the person confirms them after it, shown with the launch proposed: changing
one is changing the brief, reviewed again -- the reviser relaunched with what the brief's review
was given, its log file included, and each line changed, as it was and as it is, with its line --
in one pass on the commands changed and what they grant alone, whatever passes the brief had, a
hotfix's included. That pass fixes nothing and hands back what it finds: show the commands again
before "lancio?", and a second change has a pass of its own. The launch grants the tests the brief
names, as written: show them, do not change them, and change one only by changing the brief, with
that pass. After the launch a change of the brief is a new launch's. The brief sits in the delivery
folder, which the code session writes: `code` keeps a copy of the brief it was given, in the
person's state folder, and grants the tests, and prints the lines a stop gives you to run --
`generated:` at a step in conflict, `prepare:` --, from the copy alone. A brief found different
from it -- at a stop, at `--launch`, at `--resume`, at `--status` -- is put back, the text found
kept beside the copy and its lines said as they were and as they are, without saying who wrote
them; a resume that puts it back resumes nothing, and the same resume made again goes on. A new
first call writes the brief of its launch -- given, kept, or the copy -- and keeps and says the
same way one found that is neither; below 4.14.0 pinned, with none given nor kept, it takes the one
found, as 4.13.0 did. Tell the person as a fact. Show each line a stop prints before it runs, and
run it only on the person's yes.

**The answers to its review**, where the project pins 4.14.0 or later, or no version that reads.
What the review of a brief hands back of substance goes to the person, and their answers rewrite
the brief before the launch is proposed. Sort them, and tell the reviser the kind of each, which
its review reads as well:
1. a detail the `CHG` leaves open -- "the counts are compared with the week before" --: into the
   brief;
2. a command -- "the test is `python3 -m unittest -q`" --: into the brief, as *The commands*
   says, and the person confirms it at "lancio?";
3. a decision the `CHG` does not take and no open entry asks -- "a customer with no data in the
   last 7 days gets no score, not zero", a choice of product --: a `DEC` deriving from the `CHG`,
   which the brief cites, written `accepted` on the person's word as `resolve` writes one -- in
   the additive mode on the thread's branch, where the person, who holds it, holds `decide`: where
   they do not, it is written `proposed` and pushed, and `accepted` there only on the yes of
   somebody who does, which the person brings, named in `approvers` (`BR004`), the launch waiting
   for that yes. An answer that changes what
   the `CHG` says -- what changes, what must not change -- is no answer but the `CHG` to change:
   an approved one is not edited, so a new `CHG` replaces it, by Step 4, and the first is
   withdrawn naming it in `withdrawn_by` -- in the additive mode both at a join, by whoever runs
   it, the withdrawal once the mandate's thread is released or joined (`references/additive.md`,
   *Who may do what*) --, and the launch is the new change's, on a brief of its own;
4. the question of an open entry -- "where does the SQL run", which an open `OD` asks --: that
   entry's, put to the person as the entry, its question, its alternatives, its
   `default_in_force`, its cost to reverse and, where a hotfix left a line on it (on the main
   line, or in the additive mode still an effect on its parking branch, which the to-do lists
   among the effects waiting), what that hotfix's code does for the incident, and decided before
   the launch -- outside the additive mode by `resolve`, on the person's answer; in it at once,
   in the entry's own thread, by whoever holds `decide`, as `contribute` says (*A decision the
   launch waits for*) --; nothing
   goes on on its `default_in_force`. The brief cites the `DEC` on the line of its *Guardrails*
   for the decisions the code session follows and does not take, as for type 3, with the branch
   that holds it until a join brings it to
   the main line -- at its path in that thread's worktree where it is on this machine, and
   otherwise with what it decides written out, since the code session reads no branch.

A hotfix does code alone, and closes no open decision nor takes one: in its brief a question of
the third or the fourth kind is chosen for the incident alone, by whoever approves it -- in the
additive mode whoever runs its lightning join --, or by whoever launches it, for one with
`no-chg` or one launched later, and the brief says so; the entry stays open, with a line in its
prose saying what the hotfix's code does for the incident -- not a field: the entry's map takes
no other key --, and a choice of the third kind becomes a new open entry, its `default_in_force`
the choice made, so that it is decided as any other. Both are written with the hotfix's
delivery, as what its code does, which its `documentazione.md` says: in the additive mode on its
parking branch, landing only once its code is merged (`contribute`, *A decision the launch
waits for*); outside it when the delivery is integrated. Where they land, as where they are
integrated, an entry a `DEC` decided meanwhile takes no line, a new entry whose question a `DEC`
decided meanwhile is closed with that `DEC`, and code that does otherwise than the `DEC` is a
`KI`, whose repair changes the code. A hotfix withdrawn before its delivery lands leaves none of
them -- outside the additive mode, where it was integrated already, whoever withdraws it takes
off the line, and the new entry where it is still open --, and where the
brief of the lightning join is not at hand, whoever launches the hotfix later chooses again, and
the brief says so.

Then, once the brief holds every answer -- where the launch waits for a decision, the pass waits
with it --, the reviser reads the new parts of the brief alone, relaunched with them, each with
its kind, and with where each `DEC` the brief cites can be read -- the worktree of the branch that
holds it, or a copy of it from that branch in your scratchpad --: one of its three passes
where one is left, one more where they are spent, and none after it; a hotfix's brief, which has
one, has one more, on the answers alone. What it finds of substance goes back to the person, shown
with the launch proposed, who decides whether to launch on it. A brief changed after that pass
-- an answer to what it handed back, a decision taken otherwise --, but for a command changed at
the launch proposed, below, is a brief written again, reviewed whole, with the passes of a brief
-- but one changed after its launch, from 4.17.0 pinned, or no version that reads, which has the parts changed reviewed
alone (*The launch*, step 5).
A command among the answers is read in
that pass, which fixes nothing in it and hands back what it finds, as the pass of *The commands*
does; a command the person changes after it, at the launch proposed, has the pass of
*The commands*.

**Where the brief goes.** When `.framework/sessions.yaml` declares `exchange:` and the project pins
a version below 4.13.0, write the brief to `<exchange>/in-arrivo/CHG-NNN/brief.md`, creating the
folder, and tell the person its absolute path: the code session reads it from there, and delivers
into the same folder, so the brief and the verification of one mandate end up side by side. Where
the project pins 4.13.0 or later, or no version that reads, the brief reaches the exchange only
from `code`, never by your hand: write it in a file of your session, the scratchpad, have it
reviewed there, and at the end of the review keep it, `exchange.py --root <documentation> code
<CHG> --brief <file>` alone -- it waits in the person's state folder, out of the code session's
reach, while the launch waits --; the first call writes it into `in-arrivo/CHG-NNN/`, and keeps the
copy of the launch in the same state folder, from the same text (*The launch*, below). From the
plugin's 4.20.0, until then keep each draft out of the scratchpad, which a restart empties --
the brief before its review ends, after each pass, and the person's answers to it --, beside it:
`exchange.py --root <documentation> draft <CHG> --save <file>`; after a restart, `draft <CHG>
--list`, and `draft <CHG> --restore <file>` writes one back to a file of your scratchpad, in the temporary
folder. The
command writes the state folder, never you, and never the exchange. From 4.14.0
pinned `code` refuses a first call with no brief given, kept or copied; below, it takes one found
in `in-arrivo/CHG-NNN/` too, as 4.13.0 did. Nothing is carried by hand: once the brief of an
approved change is written and reviewed, propose its launch, on the machine where the code is
written, whose documentation session gives the code session its answers and receives its questions,
its actions denied and its delivery until it closes; whoever writes the code on another machine
says "implementa il CHG-021" to the documentation session there. A brief written in this exchange
for a change then launched from another machine stays here with nothing delivered, which `EXC002`
reports once the change is `implemented`: close it with `exchange.py --root <documentation>
integrate <CHG>`, a folder with nothing delivered moving with `parts: {}`
(`references/contributions.md`, *From in-arrivo to integrati*), as `contribute` says of a hotfix's
(*The hotfix*). The exchange declared is then a requirement for implementing, with the `claude`
CLI: without the key, say that the launch wants it and how it is declared
(`references/contributions.md`, *The place*) -- in the additive mode the `exchange:` line comes
with the join that brings the project to 4.13.0; outside it, propose it, and write it on the
person's yes. Below 4.13.0 pinned, when the code is written on another machine, the brief is
carried there, with the absolute paths of this one, and the delivery is carried back into this
folder (`references/contributions.md`, *A delivery from another machine*); without the key, hand it
over as before. With it, the brief carries one more block, written with the absolute path of the
folder, because the code session works in another directory -- from 4.13.0 pinned, or no version
that reads, its own worktree of the code repository --:

```
Delivery           <absolute path>/in-arrivo/CHG-NNN/, under the fixed names: verifica.md,
                   mr.md -- the text of the merge request, which the session that launched
                   you opens and whose link it writes in mr-link.txt --, evidenze/,
                   contribution-policy.json
                   evidenze/scelte-di-codice.md: each choice you take that the
                   documentation would have to say -- what this brief and the change leave
                   open and the code cannot --, with why and what it costs if it is wrong;
                   none, no file
                   documentazione.md: what the documentation should say after this change,
                   which the thread, or the parking branch of a hotfix, turns into effects,
                   or, outside the additive mode, the session that launched you writes into
                   the documents
                   risorse.md: one row per resource, the moment it exists -- type, path or
                   name, the command that removes it, a copy of credentials with the names
                   of its keys; you delete that copy when you close, removing the rest is
                   for your person, when they want, and your final answer says what is
                   left, with those commands
                   sessioni/<date>-<session>.md when you close with something uncommitted,
                   or a review that was due and did not run: committed, not committed,
                   outside the repositories; none when everything is committed and every
                   review that was due ran
```

`references/contributions.md`, *The exchange between sessions*, is where each of those is
described, and the place to read before writing the block for the first time. Where the project
pins a version below 4.12.0, the brief is as it was in three places: no line on copies of
credentials among the guardrails; `risorse.md` ends at "the command that removes it; a copy of
credentials only in your scratchpad, with the names of its keys and never their values", with
nothing on who removes the resources, which the documentation session proposes (Step 4); and
the declaration is written at every close, "sessioni/<date>-<session>.md when you close:
committed, not committed, outside the repositories". Where it pins a version below 4.13.0, the
brief is as it was in four more: none of the last four items of the guardrails, from "an action
denied to you" to "the linked files"; no *Commands*;
the mandatory updates of *Done when* "are updated -- in the additive mode proposed in
documentazione.md (Delivery), not written"; and the *Delivery* names "verifica.md, mr.md,
mr-link.txt, evidenze/, contribution-policy.json", with "documentazione.md, in the additive mode:
what the documentation should say after this change, which the thread turns into effects".

Write `<framework>` and the path of the `CHG` as absolute paths when you produce the brief:
the code session works from another repository -- and, below 4.13.0 pinned, may not have the
plugin enabled; from 4.13.0, or no version that reads, the launch gives it the plugin `code` runs
from, with its guard (`--plugin-dir`). The path of the `CHG` is where the code session reads it
approved, and where it stays for the whole work: the documentation's checkout outside the
additive mode; the thread's worktree on a thread; for the hotfix of a lightning join, the main
checkout of the machine of that join, where `join --merge` brings it -- the brief is written in
the join, before the hotfix's parking branch exists, and `code` runs with `--root` on that
branch's worktree, opened after `--merge` from the main line, where the change is the same; its
one pass of review runs before `--merge`, so tell the reviser that this path holds the approved
change only once the join has landed, and is not a reference to correct --;
for a hotfix whose brief is written outside the lightning join, the worktree of its parking
branch, since on another machine only `--merge` moves the main checkout, and the change there may
be missing or older.
