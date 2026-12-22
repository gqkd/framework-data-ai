---
name: contribute
description: >
  Work on the documentation of a project in the additive mode, the one whose
  `.framework/work.yaml` declares `mode: additive`: say what there is to do, take a thread the
  to-do computes, write on its branch what may be written there and the rest as pending effects,
  bring in what a code session delivered, have it reviewed and pushed, and leave it ready; and, for
  whoever holds `join`, run the join that lands the ready threads on the main line.
  Triggers on "quali filoni ci sono", "cosa c'è da fare nei filoni", "prendo un filone", "apro
  il filone", "chiudo il filone", "lascio il filone", "facciamo il ricongiungimento", "porta i
  filoni su main", "which threads can I take", "take a thread", "close my thread", "run the
  join". Not for what a cycle builds, which is `cycle` ("cosa facciamo in questo ciclo"), nor for
  which decision to take, which is `resolve` ("cosa devo decidere").
---

# contribute

Read `references/preamble.md`, which sits at `${CLAUDE_PLUGIN_ROOT}` --
outside Claude Code, at `../..` from this skill's folder --, first, then
`references/additive.md`: what is written where during a thread, the format of the effects, and
who may do what. This skill is the procedure around them, and restates neither.

```bash
F="${CLAUDE_PLUGIN_ROOT:?unset: point it at your framework-data-ai checkout}/skills/audit/scripts"
```

This file is the core of the skill: the steps in their order, each with the rule that costs most
when it is skipped and the file that says the rest. A step's file is in the `references/` folder
beside this file, the skill's own; every other file of a `references/` folder that is named,
the preamble among them, is at `${CLAUDE_PLUGIN_ROOT}`. A title in italics that a step's file
cites -- *The join*, *When it goes wrong* -- is found from here: each step below names what its
file holds.

- If the file of a step cannot be read, stop and say so: do not go on from memory.
- After a compaction, read again the file of the step you are in before continuing.
- `--help` of a command says what it does: do not read a script's source to learn it.

## Only in the additive mode

The mode is the main line's: `python3 "$F/todo.py" --root <documentation>` says so in its first
line when `.framework/work.yaml` there does not declare it. Outside the mode there are no threads
and no joins: say which skill the request belongs to and stop. `--who` is always the person's
name as they give it, one of `people` in `.framework/work.yaml`, never read from `git config`.

## The first time on a machine

Run `python3 "$F/work.py" --root <documentation> doctor --who "<name>"` and show what it says.
A `todo` line is something the framework needs and the person installs or fixes -- the one on an
exchange not declared is the project's, fixed at a join, and only whoever holds `join` gets it --;
a `note` is a recommendation. It reads files, not the session: say so when it reports a plugin or
a setting the person believes is otherwise.

## What there is to do

The threads are computed, never drawn: do not propose to move an element from one thread
to another, or to take part of one, but for the one exception the file gives. Recommend one
thread, and say why. Where the person named the product, the to-do runs with `--product
<folder>`: theirs alone, the others counted in one line. From the plugin's 4.24.0 `todo.py
--to-read` comes first, and on `to read` the line it printed, `consult.py poll`, alone, then the
to-do; never `trust` before `show`.

When the person asks where things stand -- "quanto manca?", "a che punto siamo?" -- and before
you answer after a wait, run `python3 "$F/work.py" --root <documentation> status` and say its
lines: read only, nothing fetched, one line for each review of this session running or finished
-- the witness's log --, each code session launched, and the join on this checkout with its
step.

Read `references/to-do.md`, beside this file, before the first command of this step.

## The tracker, where the project declares one

From 4.18.0 pinned on the main line, or no version that reads, where its
`.framework/work.yaml` declares `tracker`, the framework's commands tell the board what they did,
and what no command knows you run, each alone, after the step it follows -- at the start, after
`list`, first: do not call the tracker's tools for these yourself, even where this harness has
its server. The key goes only to the address this clone confirmed, and the tracker never stops
the work.

Read `references/tracker-steps.md`, beside this file, at the start, after `list`, before the
first command of this step.

## Taking a thread

`open` claims every element of the thread, creates its branch and a worktree beside the
repository, and pushes both: the work happens in that worktree, and the rest of this skill runs
there. From 4.13.0 pinned, or no version that reads, every code session starts from a
documentation session, and nobody opens Claude in the code repository; the brief never goes into
the exchange by your hand; each stop of the code session is said to the person in plain words,
and no approval is ever yours.

Read `references/taking-a-thread.md`, beside this file, before the first write of this step. It
holds the parking branch, *A thread with a change, and its code* with the launch and its stops,
*A decision the launch waits for* and *The code behind its base*.

## Working on the thread

Write by `references/additive.md`: new files, new entries, parking lines and changes of state
on the branch, but for those the file names, and everything else a living document should say as
an effect in `_filoni/<slug>/effetti.md`, from 4.22.0 pinned, or no version that reads, with its
text, word for word, which the join writes byte for byte. `<thread worktree>` is the root: run on
the main checkout, the checks compare the main line with itself and find nothing.

Read `references/working-and-pushing.md`, beside this file, before the first write of this step.
It holds *What a code session delivered* too.

## Before each push

The fetch first, then `check`, then the review the preamble asks for, on the diff of the branch
against `origin/main`, effects included, then the push: never `git merge` and never a rebase.

Read `references/working-and-pushing.md`, beside this file, before the first write of this step.

## When the thread is done

A thread is ready when every element it claimed is done on its branch and the branch carries a
pushed commit of its own past the main line. That is the end of the thread's part: the join lands
it, and nobody merges a thread by hand.

Read `references/thread-done.md`, beside this file, before the first write of this step.

## The join

For whoever holds `join`: `join` refuses anybody else. You run it, commands included: the person
answers only what is theirs and gives the yes that lands it. With the sandbox, the commands that
reach the remote or write beside the repository are the person's: give each as a line ready to
paste and wait for them to say it ran. Its text is in seven files, in the order of the join; each
is read before the first write of its part.

- **Opening it**: who holds `join` and on which areas, whose each command is, *Joins side by
  side*, and `--join <n>` where more than one join is open. One join at a time, on a branch of
  its own -- from 4.16.0 pinned on the main line, or no version that reads, one at a time on each
  area. Read `references/join-opening.md`, beside this file, before the first write of this step.
- **Steps 1 to 3**, *The threads landed*, *The texts* and *The rehearsal*. Read what `join`
  showed to the person before anything else: it is to be judged, not filtered. The texts are
  written in the join's worktree, and no act of decision -- from 4.22.0 pinned on the join's
  branch, or no version that reads, the effects first, by `join --effects`, and never by you --;
  the rehearsal applies the acts without committing them. Read `references/join-merging.md`,
  beside this file, before the first write of this step.
- **Step 4**, *The review*, before anybody decides, with *What a whole pass reads*. A substance
  objection is settled by whoever runs the join: the text corrected, or the act it concerns left
  for a later join. Read `references/join-review.md`, beside this file, before the first write of
  this step, and the next file with it: the join's texts and the commit the reviser is given as
  read are there.
- **Step 4 by commits, and step 5**, *The acts of decision*: `join --corrections`, *an act
  left*, *a thread left*, *the passes are spent*, the questions the review puts to the person.
  From 4.16.0 pinned on the join's branch, or no version that reads, before each relaunch of the
  reviser, and before step 5, `git add` the files you created, then `join --corrections`; once
  the passes are spent you correct nothing, and the substance is only taken off. The acts are
  states and names only. Read `references/join-corrections.md`, beside this file, before the
  first write of this step.
- **Step 6**, *The check, and the landing*, and *When it goes wrong* at `--finish` and at
  `--merge`, *a join grown past its areas* among it. The person's yes in the chat is the gesture
  that lands the join, with their name, and you never give it in their place; where `--finish`
  refuses, or `--merge` does, nothing more runs. Read `references/join-landing.md`, beside this
  file, before the first write of this step.
- ***When it goes wrong*, the rest**: *a join that will not land*, *a join abandoned, to take up
  again*, *a thread to take off the join open*. From 4.16.0 pinned on the join's branch, or no
  version that reads, before `join --abandon` and before `join --drop`, `git add` the files you
  created and `join --corrections`; a commit that does not apply stops `join --from` and
  `join --drop` with nothing opened: ask the person which way out. Read
  `references/join-abandoning.md`, beside this file, before the first write of this step.
- **What wants `administer`**, *Delegation* and *The roles*. Whoever holds `administer` changes
  the roles by asking you, and no command is there to learn: propose the line of `work.yaml` that
  says it, and on the yes write it on the branch of a join they run. Read
  `references/join-roles.md`, beside this file, before the first write of this step.

## The hotfix

From 4.12.0 pinned, or no version that reads, for whoever holds `join`: they say "facciamo
una hotfix", and you carry the lightning join. `hotfix: true` is the join's, written on a join's
branch: written or taken off on a thread or a parking line it is a `BR006`. An objection on a
hotfix already in production is a new `CHG` deriving from it, never a withdrawal.

Read `references/hotfix.md`, beside this file, before the first write of this step.

## With the sandbox

`references/workstation.md` gives the recommended configuration of the Bash sandbox and says which
commands of this skill do not succeed under it. Those stay the person's to run: say the command,
and do not retry it outside the sandbox. From 4.13.0 pinned, or no version that reads, a third
entry of `excludedCommands`, `python3 *exchange.py* code *`, lets every call of `code` out -- the
first, which creates the worktree beside the code repository, `--join-base` with it, `--launch`,
`--resume` and `--status` --, each run alone with the absolute path written out, as `reserve`
and `renumber` are; where it is missing, give the line to paste, which from the plugin's 4.23.0
begins `FRAMEWORK_DATA_AI_HARNESS=claude-code python3 ...`: a terminal carries no harness's sign,
and with none `code` launches nothing. The commands around it stay
the documentation session's, in view, and under the sandbox the person's, given as lines to
paste, since they write in the code's worktree or reach the network: the push of the branch and
of the code session's commits, the merge request, the preparation of the worktree, the join of
the two sides of a branch and each `git rebase --continue`, its abort, the regeneration of the
files the brief says are generated, the return to the remote, the commit that concludes a merge
of the base and its push.

In Codex, from the plugin's 4.23.0, what the sandbox keeps in -- a commit, a fetch, a push,
`work.py open` and `join`, `exchange.py code`, `consult.py`, each run of `digest.py` that
commits, pushes or sends, `critic.py` -- goes out on a request to leave it that the person
approves in the window, never by Codex's automatic reviewer nor «don't ask again»; `work.py
check` runs in the sandbox, and goes out only where it says it did not compare with the main
line or could not write the views, in a worktree outside the folder the session started from; in
pi, which
has no sandbox, the framework's extension asks the person before a push (`references/preamble.md`,
*Outside Claude Code*).

## What you must not do

**Do not write the main line**, nor merge a thread or a join into it by hand: a join landed by a
fast-forward, or by a merge whose message does not name its branch, is read as text that came
outside a join, and one with commits after its signature has those read the same way. **Do not
rewrite a living document on a thread**: write the effect. **Do not take a decision unless the
person holds `decide`**, nor approve a change on a thread's branch. **Never force a push** -- the
one exception, from 4.13.0, is the push with lease of a code branch re-applied on its base, which
`code --join-base` prints and the person approves (*The code behind its base*) --, and never
delete a claim, a reservation or a saved tip by hand: no hook stops any, and the project's
`ci/refs.yml`, copied from 4.12.0, opens an issue for a reservation deleted or moved, a
delegation moved and a work branch pushed with force -- a copy from 4.16.0 also for a saved tip
`salvataggio/` deleted or moved. **Do not run `attest.py` to attest**, as the preamble says, even
where the rereading is optional: `--propose`, which keeps your sentence for the person's
`attest.py --all <code>`, `--list`, which prints the lot and its code, `--clear`, which forgets
those kept for an earlier message, and `--commit`
alone write no stamp, and you run them, `--commit` once the person has attested.

## Handing back

Say which thread, which branch and worktree, what was written on it and what as effects -- those
drawn from a delivery without asking, from 4.12.0 pinned, or no version that reads, target by
target, for whoever followed the code to correct by a commit on the branch, pushed, before the
join --, what the checks of the branch
said, and what the review left standing. From 4.13.0 pinned, or no version that reads, for a
change also its code: the code's worktree and branch, where its launch stands -- running,
stopped on what, delivered, closed --, the merge request with its link and the line written in
the verification, what waits for the person -- a stop to answer, a command to paste -- and
whether the thread is ready; for a hotfix, its parking branch and whether its code is merged.
For a join: the threads landed and kept, the effects
applied, what the person decided at the join, and what the main line holds now -- from 4.13.0
also the merge requests merged on the forge, and those that wait, each with its way out; a join
abandoned, from 4.16.0 pinned on its branch, or no version that reads, its saved tip and the line
`join --from <n>` that resumes it.
Then the two closing blocks the preamble describes, last. The next steps are derived: the to-do's
threads to take, the thread that waits for this one, the join when the to-do suggests one -- from
4.16.0 pinned on the main line, or no version that reads, on which areas, and the joins open
beside it.
