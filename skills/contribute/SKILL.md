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

Read `references/preamble.md`, which sits at `${CLAUDE_PLUGIN_ROOT}`, first, then
`references/additive.md`: what is written where during a thread, the format of the effects, and
who may do what. This skill is the procedure around them, and restates neither.

```bash
F="${CLAUDE_PLUGIN_ROOT:?unset: point it at your framework-data-ai checkout}/skills/audit/scripts"
```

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

```bash
python3 "$F/work.py" --root <documentation> list      # fetches: the to-do reads what the clone has
python3 "$F/todo.py" --root <documentation> --who "<name>"
```

Show, in this order: the threads to take, those with a decision marked as such, each with its
notes -- a mandate that shares a code prefix with another, so that opening one makes the other
wait, or one with no code prefixes -- and the known issues a mandate repairs; the threads open,
in whose hands and whether ready -- from 4.13.0 pinned, or no version that reads, a hotfix's
parking branch ready is not landed by that: a join brings it in only once its code is merged,
which the to-do does not ask the forge, so a join it suggests for that branch alone may bring
nothing in; from 4.14.0 pinned, or no version that reads, a mandate's with the thread that holds a
decision its code rests on, which it lands with --; what waits after a thread or after the join;
the changes to approve at a join; the entries with no anchors, out of the threads until somebody
anchors them at a join -- from 4.11.0 pinned every entry with no `affects`, an exception the join
clears --; the effects waiting, per document; what a join brought and nobody has read; the
branches without claims, abandoned; from 4.12.0 the hotfixes approved, which are no thread to take
-- from 4.13.0 each with the name of its parking branch and whether it is open: whoever launches
its code opens it, and it is the claim (*The hotfix*).
From 4.16.0 pinned on the main line, or no version that reads, the to-do also shows the joins
open side by side (*The join*, *Joins side by side*), under *Joins open*: each with its branch,
who opened it, since when, its areas -- `every area` for the single lock -- and the threads it
merged; one whose branch the remote no longer has with the line that lets its locks go; and,
beside a thread or a parking branch ready, where it stands: `in ricongiungimento-<n>`, where that
join merged it, or `after ricongiungimento-<n>`, with who opened it, where a join open holds an
area it forecasts -- it waits for that join to land, or enters it before that join's review has
spent a pass, `join --join <n> --who "<name>" <thread>` by whoever runs that join, which the
to-do gives only in the clone that has that join's branch, since another clone does not see what
the join merged before `--finish` pushes it --; with neither, `join` would open a new join for it.
The join's state is by area, a line for each under `Join:`, and what waits after a join names
the joins, or the areas, that release it; a hotfix approved has beside it the areas of its
`CHG`. `list` says the same joins, the branch of each with its `locks:`. Recommend a join by
area, to whoever holds `join` on it: say which areas, and which threads it lands.
Recommend one thread, and say why: the oldest decision first when the person holds `decide`,
otherwise the thread whose work unblocks the most -- the to-do, with `--who`, says beside each
thread to take whether it is theirs. Taking a thread wants an action of the main line's roles
(`references/additive.md`, *Who may do what*), which `open --thread` asks and the to-do names: a
thread with a decision `decide`, with the roles that hold it beside; a mandate's -- from 4.11.0
pinned, `mandate:` in the to-do -- `implement`; any other `write`. From 4.16.0 pinned, or no
version that reads, the action is held for the repository or by product, by a role of
`product_roles`, on the products of the thread's elements, which the to-do gives beside it as
its areas: whoever holds it on alpha alone takes a thread whose elements are all alpha's
(`references/additive.md`, *Roles by product*); a parking branch wants `write` for the
repository. Whoever does not hold
`decide` prepares a decision without taking it: a `DEC` in `proposed`, with the measures and the
alternatives in its body, on a parking branch; at the join whoever runs it accepts it, and the
entry closes, or leaves it proposed.

The threads are computed, never drawn: do not propose to move an element from one thread to
another, or to take part of one -- the one exception, from 4.14.0 pinned, or no version that
reads, an open decision a launch waits for, decided alone in its thread, the others of the thread
tied to it only by an anchor left (*A decision the launch waits for*). What holds a thread
together is the anchors its elements forecast in `affects`; if that is wrong, the repair is the
anchor -- the finest section the work touches, a section inside another named `<id>-<rest>`
(`references/additive.md`) --, on an entry written as an effect, on an approved `CHG` by
whoever runs a join, proposed on a parking line. From 4.11.0 pinned an approved `CHG` is a thread
alone, and what makes it wait for another is the code prefixes of its block in the contribution
policy, which whoever runs a join narrows there.

## The tracker, where the project declares one

From 4.18.0 pinned on the main line, or no version that reads, where its `.framework/work.yaml`
declares `tracker`, the board it names is told what the framework's commands did
(`references/tracker.md`): `open --thread` and the steps of a join tell it themselves. What no
command knows, you run, each alone, after the step it follows:

```bash
python3 "$F/work.py" --root <documentation> tracker trust                    # once seen
python3 "$F/work.py" --root <documentation> tracker pending --who "<name>"   # at the start
python3 "$F/work.py" --root <documentation> tracker reserved --thread <thread> --ok --board <id>
python3 "$F/work.py" --root <documentation> tracker reserved --thread <thread> --error "<why>" --board <id>
python3 "$F/work.py" --root <documentation> tracker ready --thread <thread>   # pushed and ready
python3 "$F/work.py" --root <documentation> tracker join-review [--join <n>] --who "<name>"
python3 "$F/../../digest/scripts/digest.py" --root <documentation> --product <p> --plan-send
```

- **The address, confirmed on this machine.** The key goes only to the address this clone
  confirmed. Where a line says the main line declares the tracker at an address not yet confirmed
  here, or another than the one confirmed, show the person that address and ask whether it is
  their team's board; on their yes, `tracker trust`, then go on; on anything else, nothing is
  sent, and say so. A join that changes the address asks again: the copy of `ci/branches.yml`
  only reports such a change after it lands.
- **At the start**, after `list`: `tracker pending` gives, as JSON, the reservations the board
  asked for the person you work for -- a lead assigned them a thread, or they took it there --,
  each a `boardId`, a `thread` and `who`, checked by the command before you write them into a
  line; where the tracker names the person otherwise, its line says so and where to make the two
  agree -- tell the person. Take each, `open --thread <thread> --who "<name>"`, then `tracker reserved --ok` with the board the
  reservation came from; where `open` refuses, `tracker reserved --error` with the reason in plain
  words. The assignment on the board is the request: say in the answer which you took. Those
  asked for somebody else are not in the list, and wait for that person's session.
- **The plan**, `digest.py --plan-send` for each product the to-do has threads of: at the start,
  and after a join landed. A person who leads no board sends nothing, said in one line.
- **A thread pushed and ready** (*When the thread is done*): `tracker ready`.
- **A join**: `tracker join-review` before the reviser is launched on it (*The join*).

Every line beginning `tracker:` is the tracker's, on stderr: one that says something was not sent,
or could not be asked, is said to the person in a line of the answer, and the work goes on -- the
tracker never stops it, and the next plan puts its board back in step. Do not call the tracker's
tools for these yourself, even where this harness has its server: the commands do. A thread of
the root or the platform taken in another clone, or before the tracker was declared, names no
board: `tracker ready` and `tracker reserved` then want `--product <folder>` for each product it
touches, which the to-do's areas say.

## Taking a thread

```bash
python3 "$F/work.py" --root <documentation> open --thread <thread> --who "<name>"
```

It claims every element of the thread, creates its branch and a worktree beside the repository,
and pushes both: the work happens in that worktree, and the rest of this skill runs there. A
thread abandoned -- its branch there, its claims gone -- is taken again on its branch, with the
work half done that `open` lists. For what belongs to no thread -- new information, a new
entry, a line in `LOG`, parking lines -- `open --who "<name>" --branch <slug>` with no element
opens a parking branch, written and checked as a thread is. It is one short piece of work:
`open` pushes it empty, and from its first commit pushed it is ready and the next join -- from
4.16.0 pinned on the main line, or no version that reads, the next on its areas (*When the thread
is done*) -- lands it whole -- but, from 4.13.0, a hotfix's, `hotfix-...`, which is ready with
the line of its merge request and lands once its code is merged (*The hotfix*). So commit, and
bring the main line in with `sync --no-push`, until it is complete, and push then: the person
saying it complete is the yes, and no push of it is asked again line by line. Given up,
delete it on the remote (`git push origin --delete <branch>`) and here. It forecasts nothing, so
the join shows every effect it wrote as outside the forecast.

**A thread with a change, and its code.** Below 4.13.0 pinned, the usual way is that whoever
takes a thread with a `CHG` also runs its code session, on the same machine: the exchange is
that machine's, so the delivery reaches the thread without being carried by hand. It is a
recommendation, not a role: when somebody else writes the code -- a person who writes only
code, the second developer of a thread with two changes --, the brief is carried to that
person's machine, with the absolute paths of this one, which whoever carries it says; the
delivery is carried back to the thread's machine, and its resources go as
`references/contributions.md` says in *A delivery from another machine*. Whoever writes only
code does not enter `people` for it.

From 4.13.0 pinned, or no version that reads, every code session starts from a documentation
session, and nobody opens Claude in the code repository: whoever holds the thread launches it from
the thread's worktree and answers it there, so nothing is carried by hand, neither the brief out
nor the delivery back. So whoever writes the code holds the thread -- `code` refuses a `--root`
whose thread does not hold the change --, and is among `people` with `implement`, a `developer`
at least, a person who writes only code included. The launch wants the declared exchange and the
`claude` CLI on the `PATH`: without the CLI -- the desktop app or an extension alone -- say that
the launch wants it and how to install it, as `doctor` says, and never propose opening the
session by hand; without an exchange, say that the launch wants one, and that its `exchange:`
line is brought to a join. The brief never goes into the exchange by your hand: write it in a
file of your session, the scratchpad, and have it reviewed there (`cycle`, Step 6); at the end
of the review keep it, `code <CHG> --brief <file>` alone, which puts it in the person's state
folder, where it waits while the launch waits -- a decision, the person -- and where the copy of
the launch then stays. From 4.14.0 pinned, or no version that reads, `code` refuses a first call
with no brief given, kept or copied; below, it takes one found in `in-arrivo/<CHG>/` too, as
4.13.0 did. The substance the review hands back goes to the person, and their answers rewrite
the brief as `cycle` says (Step 6, *The answers to its review*), its new parts read again in one
pass: a detail or a command into the brief, a decision into a `DEC` on this thread's branch by
somebody who holds `decide`, a change of the `CHG` a new change that replaces it, at a join; a
question an open entry already
asks is decided in that entry's thread, at once (*A decision the launch waits for*, below). Once
the brief is reviewed, propose the launch: the code repository, among the folders beside the
documentation that are git repositories -- asked at the first launch of each `CHG`, read back from
the launch file after --; the worktree the code session works in, `<repository>-<chg>` beside it,
on a branch with the thread's name, and the branch it starts from, the remote's default or one the
person names (`--base`); the brief's *Commands*, shown for the person to confirm and not changed by
you -- to change one is to change the brief, reviewed again in one pass on the commands changed and
what they grant alone, which fixes nothing, and shown again, a second change with a pass of its
own; after the launch, a new launch (`cycle`, Step 6). Then ask "lancio?": the yes of whoever holds
the thread is the gesture, and each step after it is a command of yours, in view, `code` run as
`python3 <F>/exchange.py --root <thread worktree> code <CHG> ...`, with `<F>` the absolute path
`$F` holds written out and the call alone, as the sandbox's settings let it out:

1. `open` pushed the thread's branch in the documentation (*Taking a thread*), and nobody else
   touches it.
2. The first call, `code <CHG> --repo <code repository>`, with `--base <branch>` where the person
   named one, creates the worktree and the same branch in the code repository, links the files the
   brief names, writes the brief kept into `in-arrivo/<CHG>/` and keeps its copy -- a brief not
   kept yet goes with `--brief <file>` --, and writes the launch file, then stops: push the branch
   as it prints, and run the preparation the brief names. What it says of the branch against its
   remote goes to the person -- commits that are not the code session's, which the launch tells it;
   two sides diverged, with the two commands, join them or keep the remote, of which you run the
   one the person chooses (`references/contributions.md`) --, and so does how far it is behind its
   base, which `--join-base` joins on a yes (*The code behind its base*, below).
3. The launch, `code <CHG> --launch`, run in the background: the code session works on that
   branch, on the person's subscription alone, and comes back at each stop, below, until its
   delivery.
4. On the person's yes -- the code session neither pushes nor opens it --, push its commits,
   showing first what the push carries, and open the merge request of the code with the text
   of `mr.md`, on GitHub with `gh pr create` -- on another forge, which nothing here calls, the
   person opens it with that text and gives you its link --; its link goes in `mr-link.txt`, in
   the delivery folder. A push refused because the remote moved while the code session worked does
   not close
   the launch: say so, and the delivery is made again by a new launch -- the first call again,
   which asks whether to join the two or keep the remote --, whose code session verifies again.
5. The delivery brought in as *What a code session delivered* says, its verification written
   into the change's `## Verification` with the line `Merge request: <link> @ <commit>`: the
   link of `mr-link.txt`, and the commit at the head of the code's branch then, forty
   characters.
6. `integrate`, which closes the launch: after the merge request and its line, never before,
   since a link written after would be a second delivery.
7. The thread is ready once that line is on its branch, pushed (*When the thread is done*): it
   does not wait for the merge, which the join makes (*The join*, steps 1 and 6).

Each stop is said to the person in plain words, and no approval is ever yours:
- `negata`: "the code session asks to run `<command>`, because <the reason it wrote>:
  approve?". On the yes, `code <CHG> --resume --allow <file>`, the rule written whole -- from the
  plugin's 4.17.0 for the rest of the launch, before for that run alone --, several together where
  the person approves them together; for a commit -- below the plugin's 4.17.0, which grants it,
  and the commit of a step of a rebase or a merge of the base --, show first what would enter,
  `git -C <worktree> -c core.hooksPath=/dev/null -c core.fsmonitor=false -c
  protocol.ext.allow=never status --short` and the same `diff --no-ext-diff --no-textconv
  --cached --stat`, your own reading, never passed to the code session. A step of a
  rebase, and the commit that concludes a merge of the base, you run on the yes, as the stop
  prints them, and the resume then carries no rule. A push or a merge request is never the code
  session's and is no question; a block of the framework's guard, or of a hook of the person's,
  has no rule that grants it; a read that writes a file -- `git log --output`, the validator's
  `--emit-index` -- is never granted, and no rule is proposed for it.
- `domanda`: where the documentation has the answer, give it, with the file and the section it
  comes from, and tell the person what was asked and what you answered; where it is not
  written, or is a decision, the question is the person's, and a new decision goes its way in
  the documentation. The answer goes with `--resume --reply <file>`.
- `account`: a limit of the subscription, or a credential, which the stop names: say it, and
  stop. It is the one limit on what the code session spends.
- `fine`: what it answered. A step that wanted the network and that the code session's sandbox
  stopped is a command failed: give the person the command, and do not retry it outside the
  sandbox. A hook that stopped the prompt, or a subagent still running at the stop, which the stop
  says from the plugin's 4.16.1, is no delivery: say it, and resume on the person's yes.
- `consegna`: steps 4 to 6.

Every git command you run in the code's worktree, or give the person to paste -- the status and
the diff before a commit, the push, the steps of a rebase, the commit that concludes a merge of
the base --, carries `-c core.hooksPath=/dev/null -c core.fsmonitor=false -c
protocol.ext.allow=never`, and a diff `--no-ext-diff --no-textconv`, as the stops print them: a
hook or an fsmonitor the code session wrote in its repository, or a remote's command, would
otherwise run with the person's whole access. The project's hooks
run on the code session's own commits, inside its sandbox.

What `code` says besides, which you tell the person as facts, without a question:
- **the brief put back.** At a stop, at `--launch`, at `--resume`, at `--status` or at the
  first call, `code` may say that the brief in the delivery folder was not the one the launch
  was given, that it put it back from the copy and kept the text found, with its lines as they
  were and as they were found. Somebody changed the instructions of a launch, and nothing says
  who: say it so, and go on. What the launch grants, and the lines a stop prints to run, come
  from the copy. A resume that put it back resumed nothing: make the same resume again, with
  what it carried. A change you mean to make is a new launch's, below.
- **an alarm.** `ALARM`: the launch file, the worktree's git files, the delivery folder or what
  Claude Code loads from the worktree -- its settings, anything under a `.claude` folder, a
  `CLAUDE.md`, a `.mcp.json`, a file those name -- were found changed during the launch. The launch
  stops there: say it, and propose a new launch, the first call, which starts again from the copy
  -- for the worktree's git files, after removing the worktree as `code` prints it, on the
  person's yes. The worktree's configuration is said as an incident, not a routine question:
  `code` names the files and the keys that changed -- or a link in place of one --, says when a
  settings file weakened the sandbox, and says a code session may have written them, without
  saying who did; a preparation or a change of the person's there between two runs is not told
  apart. Before the first call, show the person the files named, for them to remove or put back:
  the new launch takes the worktree as it finds it, but for its two settings files, which it puts
  back to the base's version, or sets aside, by itself, and goes on: tell the person so, as a
  fact. A change the project's `.claude/` needs is made on the base, never in the worktree. A
  settings file that sets `FRAMEWORK_DATA_AI_*` in its `env` is refused always: say which, and
  that it is removed there. A first call may say it put one back with no alarm before
  -- a worktree added on a branch that carries the change, a launch prepared before 4.16.0 --:
  tell it the same way. A sandbox weaker in their own settings, the organisation's
  or the project's as the base has it is the first call's notice alone, said as a fact. A first
  call that says it could not put a settings file back: tell the person what stands in its way,
  which is theirs to clear; the launch stops on it until a first call can.
- **processes still running.** A resume refused because processes of the last run still run:
  make it again; refused again, propose a new launch, whose first call goes on and names those it
  could not stop.
- **which brief.** The first call, after the yes to "lancio?", says which brief it took -- given
  with `--brief`; kept, with the day; below 4.14.0 pinned, the one found in the delivery folder;
  or the copy of the launch before --: relay it to the person as a fact, with the day of a kept
  one.

`code <CHG> --status` says whether it runs and where it stopped. **A new launch** -- after a
resume refused, an alarm, a push refused, or to bring the code up to its base -- starts from the
copy: the first call without `--brief` writes the brief from it, by itself. A change you mean to
make to the brief -- the review of the merge request asked it, after the launch closed too --
goes the way of every brief: written in a file of your session, reviewed (a command changed has
its pass, and is shown again at "lancio?"), kept or given with `--brief` to the first call, and
the delivery of the new launch `integrate` joins to the first. A launch made with a plugin before
4.14.0 has no copy: below 4.14.0 pinned, the brief goes back in `in-arrivo/<CHG>/` first, as it
was launched; from 4.14.0 pinned, or no version that reads, where the first call takes no brief
from the exchange, it is written in a file of your session and reviewed whole -- the one in the
exchange was within the code session's reach -- and given with `--brief`.

**A decision the launch waits for**, where the project pins 4.14.0 or later, or no version that
reads (`references/additive.md`). Before putting to the person what the review of a mandate's
brief hands back, read the open registers -- `OPEN.md` of the product and of the platform --: a
question an open entry already asks is put as that entry -- its question, its alternatives, its
`default_in_force`, its cost to reverse and, where a hotfix left a line on it (on the main line,
or still an effect on its parking branch, which the to-do lists among the effects waiting), what
that hotfix's code does for the incident --, so that whoever answers knows which entry they
decide. Nothing goes on on its `default_in_force`.
- **The person holds `decide`, and the entry's thread is free or theirs.** Free, open it, `open
  --thread <its thread> --who "<name>"`, without asking: it is the way to write the decision just
  taken, not one question more -- under the sandbox a line to paste, the work on the entry going
  on in a session started in that thread's worktree --; theirs already, `open` would refuse, and
  the work goes on in its worktree. There write the `DEC` `accepted`, the person in `approvers`,
  close the entry and write the cascade as effects, as in any thread with a decision (`resolve`);
  then its one pass of review, and the push. The entries decided with it (`decide_with`) are
  decided with it: put their questions at once too, decisions and not confirmations, and where
  the person cannot answer, the launch waits, as below. The other entries of that thread, tied
  to it only by an anchor, are left: release each, `work.py release <ID> --who "<name>"`, without
  asking, and the thread is ready with the one decision taken, its code coming in with it; those
  left are a thread to take again once that join lands. It is the one exception to a thread taken
  whole, for an entry a launch waits for.
- **The entry's thread is somebody else's.** Say who holds it: the decision is theirs, on their
  branch, and the launch waits until the `DEC` `accepted` is on that branch, pushed. It may decide
  otherwise than the person here would have answered: the brief follows the `DEC`.
- **The person does not hold `decide`** -- a `developer`, say --: say who can, the roles that
  hold `decide` and their people, and that the launch waits for the decision in the entry's
  thread.
- **The entry has no `affects`**: it is out of the threads until a join anchors it, and the
  launch waits for that join, then goes as above.
- **The entry's thread is not one to take now** -- it waits on its `depends_on`, or after
  another thread, as the to-do says --: `open` refuses it, and the launch waits until the to-do
  lists it to take, then goes as above.
- **A hotfix's brief**: a hotfix does code alone, and closes no open decision nor takes one. A
  question its review asks that an open entry asks is chosen for the incident alone: in the
  lightning join by whoever runs it, before the launch; for a hotfix with `no-chg`, or an approved
  one launched later, by whoever launches it, who launches it without a join. The brief says the
  choice, taken for the incident, and names the entry -- its `CHG`, where there is one when the
  brief is written, approved before it, is not edited --; the entry stays open, decided in its own
  thread as any other, and nothing ties the hotfix's code to that thread: a decision that goes
  elsewhere later is a mandate that changes the code. A choice of product the change does not
  take, an answer of the third kind of `cycle` (Step 6, *The answers to its review*), is chosen
  the same way. Each choice is written down with the hotfix's delivery, as what its code does,
  which its `documentazione.md` says (`cycle`, Step 6, the brief's *Guardrails*): when the
  delivery comes onto the parking branch, before `integrate` closes the launch, the effects drawn
  from it say, on the entry, a line in its prose in §1 of its register -- not a field: the entry's
  map takes no other key -- saying what the hotfix's code does for the incident, and for a choice
  of the third kind a new open entry is written beside them, its `default_in_force` the choice
  made, its number reserved from that branch (`BR003`), so that the brief names no number for it.
  They land with the branch, only once the code is merged, and the whole review of the join that
  brings it in reads them beside the delivery. There an entry a `DEC` decided meanwhile takes no
  line, and a new entry whose question a `DEC` decided meanwhile is closed with that `DEC`; where
  the code does otherwise than the `DEC`, whoever runs the join writes a `KI` that says so, and
  the mandate that repairs it changes the code. Where the brief
  of the lightning join is not at hand -- the hotfix launched later, on another machine --,
  whoever launches chooses again, and the brief says so: what lands is what the code delivered
  does. A hotfix withdrawn takes them with its branch, deleted without landing. No `DEC`, so the
  launch does not wait for one.

Where the launch waits, the brief waits as it stands, kept, `code <CHG> --brief <file>` alone,
and not launched, on the mandate's thread -- no first call while it waits, since the answers'
pass has not read it: at the next session take its text back from that copy, whose path the
call printed, into a file of your session, add what was waited for, and keep it again at the end
of that pass. A decision of the third kind waits on the thread's branch as a `DEC` `proposed`,
pushed; on the yes of somebody who holds `decide`, which the person brings you, write it
`accepted` there, their name in `approvers`, and push. Nothing outside the documentation
repository keeps count: at the next session, after the fetch, look whether the entry is closed by
a `DEC` `accepted`, on its thread's branch or on the main line, ask the person whether the yes a
`DEC` `proposed` waits for has come, and go on from there. Taken at once or after the wait, the
decision is cited the same way: the brief cites the `DEC` on the line of its *Guardrails* for the
decisions the code session follows and does not take (`cycle`, Step 6), with the branch that holds
it until a join brings it to the main line -- at its path in that thread's worktree where it is on
this machine, and otherwise with what it decides written out in the brief, since the code session
reads no branch --, and its new parts are reviewed with the other answers, in their one pass,
which comes once the brief holds every answer, the decisions waited for included. On the mandate's
branch write `_filoni/<slug>/decisioni.md`, one line per `DEC` another thread holds -- not one of
this thread's own, which comes in with it and needs no tie --, `- DEC-110: atlas-od-004`, the
thread that holds it after the colon, commit it and push: the to-do says the two threads go
together, and the join brings the mandate's in only with that thread, or after it landed (*The
join*, step 1).

**The code behind its base.** When the join says a merge request waits behind its base, which
wants it up to date, or in conflict with it (*The join*, step 1), whoever holds the thread
brings it up to date, on the person's yes. The first call with `--join-base`, which takes the
brief from its copy by itself, joins the base into the code's branch by a merge: a conflict goes
to the code session first, the commit that concludes the merge is yours, and its push is made at
once -- refused, the remote is kept and the base joined again. Where the code is merged by a
rebase, `merge_method: rebase` or `--join-base rebase`, the branch's commits are re-applied on the
base instead, step by step as in a rebase, and its push is forced with lease, on the person's yes.
Then a new launch verifies it again, and its delivery is integrated, its line naming the new
commit.

## Working on the thread

Write by `references/additive.md`: new files, new entries, parking lines and changes of state on
the branch -- not a `CHG` withdrawn or the forecast of an approved one, nor, from 4.15.0 pinned,
or no version that reads, what an approved one waits for, its `depends_on`, nor, from 4.11.0, a
mandate no thread holds written `implemented`, which is a join's, nor, from 4.13.0 pinned, or no
version that reads, the thread's own mandate written `implemented` or a `KI` it repairs closed,
which the join writes once it merges the code, but for a change with no code to merge, written
`implemented` on the branch as before (*When the thread is done*) --, and everything else a living
document should
say as an effect in `_filoni/<slug>/effetti.md`. Where the project pins 4.12.0 or later, or no
version that reads, what is placement, form or the classification of an `ICG` takes its default,
noted in `_filoni/<slug>/scelte.md` (`references/additive.md`, *The choices of form*), and only
substance is asked. The skills that
write -- `requirement`, `resolve`, `cycle`, `release` -- run on the branch as usual and say their
own exceptions; this skill does not repeat them. Each new identifier is reserved by the skill
that writes it, before writing it, from this branch -- `work.py --root <thread worktree> reserve`,
as the preamble says: not a step anybody has to remember. From here on `<thread worktree>` is
the root: run on the main checkout, the checks below compare the main line with itself and find
nothing.

**What a code session delivered.** When `in-arrivo/<CHG>/documentazione.md` is in the declared
exchange, copy it to `_filoni/<slug>/consegne/<CHG>/documentazione.md` and commit it, then draw the
effects from it with the rules of `requirement`: each line proposed with its target, confirmed once
by the person -- where the project pins 4.12.0 or later, or no version that reads, written
without asking, and said in your last answer, target by target, after the push: whoever followed
the code corrects one by a commit on the branch, pushed by the steps of *Before each push*,
before the join, whose review reads the effects beside the delivery in any case; a line of
substance stays a question.
A `contribution-policy.json` delivered goes to the same folder. A `verifica.md` delivered is
written into the change's §Verification, with what it cites in `evidenze/` and the link of
`mr-link.txt`: the thread writes it, and `integrate` refuses while that section is empty. Once
what the delivery brought is committed, close it with
`python3 "$F/exchange.py" --root <thread worktree> integrate <CHG>`: it moves the folder to
`integrati/` and writes its `INTEGRATO`, with `documentazione.md` at its place on the branch;
an `mr.md` is placed by hand, as `references/contributions.md` describes. From 4.13.0 pinned,
or no version that reads, the delivery comes from the launch (*A thread with a change, and its
code*), in a fixed order: the merge request first, opened by you on the person's yes, its link
in `mr-link.txt`; then the verification, with the line `Merge request: <link> @ <commit>` in the
change's §Verification -- the last such line counts, where there are several --; then
`integrate`, which closes the launch, and the push.

## Before each push

```bash
python3 "$F/work.py" --root <thread worktree> list     # fetches; `sync --no-push` if main moved
python3 "$F/work.py" --root <thread worktree> check    # offline: the views, the validator
```

The fetch first -- `list`, or `sync --no-push` when the main line has moved, since `sync`
without it publishes the branch --: a main line seen hours ago lets through what the real one
would not. Then `check`, which fetches nothing: it regenerates the views, runs the validator
with `--base` on the branch, details only what the main line does not have -- but for a copy of
credentials beside the repositories, an `EXC005` it details each time, since it reads the main
line from a temporary folder --, says when the last fetch was, and gives the branch's row of
`list` as the remote had it at the last fetch or push. Its exit 1 is an error of the validator,
or a view it did not write, having no generator's line: that one a person maintains, and is
put to them, as `audit` says of `--emit-index`. Commit the views it regenerated with the work
before the review and the push: `sync`
refuses a tree with changes. `check` alone, which runs under the sandbox too, is for the round
repeated between two pushes. On a thread nothing else runs the checks of the branches: there is
no pull request. `BR005` is a
living document changed in a way that is not additive -- move the change into an effect --;
`BR001` and `BR003` are numbers -- renumbered by you, without asking, since a number is form:
`python3 <F>/work.py --root <thread worktree> renumber <ID> --who "<name>"`, with `<F>` the
absolute path `$F` holds written out and the call alone, as the sandbox's settings let it out
(`references/workstation.md`), said in your last answer; `sync` refusing a number both sides
created is the same --, and `BR002` a decision on
an entry the main line has closed, as `audit` says; `BR006` a mandate withdrawn or its forecast
moved off a join, or from 4.15.0 pinned, or no version that reads, what it waits for -- take it
out and propose it, a withdrawal as a `DEC` `proposed`, a forecast or a `depends_on` on a parking
line --, or, from 4.12.0 pinned, one brought back out of `withdrawn`, which stays
withdrawn: a new `CHG` carries what it would have done, or `hotfix: true` written or taken off,
put back as the main line has it -- a hotfix is the join's (*The hotfix*) --; `EFF001` is
an effects file that does not read, `EFF002` a choices file, `EFF003` a decisions file -- or a
decision named twice, or a line that names this thread --, `AFF001` an anchor that does not
exist. Where the project asks
for `require_all`, from 4.12.0 pinned, or no version that reads, the only `AN003` on a thread is on
`EXC005` or `EXC006`, which can say an exposure on this machine the join never sees: the annotation
is the join's to write, so the way out is the repair of what each finding names, on this machine --
a copy of credentials deleted on the yes of the person whose machine it is, as `audit` says, a
value out of the list, the exchange moved out of a git repository with its folders. The `exchange:`
line of `.framework/sessions.yaml` is every machine's: a change to it is brought to the join, not
made on the thread.
Then the review the preamble asks for, on the diff of the branch against `origin/main`, effects
included, with `_filoni/<slug>/revisione.md` as its log: one pass, where the project pins 4.12.0 or
later, or no version that reads, and the substance it leaves is yours and the person's to fix, or to
bring to the join. From the plugin of 4.17.0 the pass reads the branch as committed, and you give
the reviser its head, `git rev-parse HEAD`, as the commit read, which opens its block of the log,
`read: <commit> whole`: the join, from 4.17.0 pinned, or no version that reads, reads this branch
only after that commit, the fixes of the pass and your corrections among it (*The join*, step 4).
Then the push, and `work.py --root <thread worktree> sync` whenever the main line has moved --
on a parking branch not yet complete, `sync --no-push`:
never `git merge` and never a rebase, which `audit` explains.

## When the thread is done

Where the project declares a tracker, once the thread is pushed and ready: `tracker ready`
(*The tracker, where the project declares one*). A thread is ready when every element it claimed is done on its branch -- an entry closed, a
change `implemented` or, from 4.13.0 pinned, or no version that reads, with the line of its
merge request in its §Verification, an increment broken down -- and the branch carries a pushed
commit of its own past the main line; in a thread with a decision and a change, which the to-do
computes only below 4.11.0, when its entries are closed, and the change goes back to the main
line for the next round. The to-do then lists it as ready. A mandate's thread is the mandate
alone, from 4.11.0 pinned, and once it is ready and pushed the next join opened on the threads
ready lands it, whatever else is open; one already open, or one that names its threads without
it, does not. From 4.16.0 pinned on the main line, or no version that reads, a join open on its
areas takes it too, before that join's review has spent a pass, by whoever runs that join:
`join --who "<name>" <thread>` where that join holds every area of the thread, or
`join --join <n> --who "<name>" <thread>` where it holds part of them, which takes the locks of
the rest first. Otherwise the thread waits for that join, which the to-do says,
`after ricongiungimento-<n>`: the next join opened on the threads ready leaves it out, and once
that join has landed the next on its areas lands it. Its areas are those its diff, its effects
and its merge request write, with those of its change and of each `KI` that change alone
repairs, which the join writes at step 5 -- a `KI` of the root's `OPEN.md` is the root's, which wants `join` for the
repository --; a parking branch's, those its diff and its effects write. Below 4.13.0 pinned it
is ready once its code is merged: write it `implemented`
on the branch, close each `KI` the to-do says it repairs -- `status: decided`, `closed_by` the
change --, and push, at once. Those `KI` are not claimed, so `list` says your branch changes
them without a claim. Close one only when the to-do lists your mandate alone
for it -- of several listed together, none closes it while another is still listed -- and not
one it says a thread still claims: that thread releases it first. From 4.13.0 pinned, or no
version that reads, the thread writes neither, but for a change with no code to merge (below):
it is ready once its verification carries the
line, pushed at once, without waiting for the merge, wherever the code's forge is -- the join
merges the code, or, on a forge it does not call, whoever runs the join merges it there when it
asks, at its step 1 --, and the join writes the change `implemented` with the `KI` it repairs
closed. A change written `implemented`
on the branch -- a thread taken before the adoption, a change with no code to merge, or a habit
-- makes the thread ready as before, with each `KI` it repairs closed on the branch as above,
since the join closes only those of a change it brings in with the line, and the join asks
whoever runs it whether its code is merged before letting it in. A thread of yours that claims
a `KI` the to-do lists as repaired by a mandate releases it, `work.py release <KI> --who
"<name>"`: the mandate closes it -- from 4.13.0, the join that brings its code in, or the
thread of a change written `implemented` on its branch. One left
open when its mandates land is a node of the to-do
again. When two threads holding mandates on the same code are opened in
the same minute, the `open` whose push landed second says so, unless its fetch or its
computing of the to-do after the push fails, and the other may be told by nothing: agree with
that person who goes first, and `release` if it is not you. That is the end of the
thread's part: the join lands it, and nobody merges a thread by hand -- nor, from 4.13.0,
its code: the join merges its merge request, or, on a forge `join` does not call, whoever
runs the join does, at its step 1.
To give a thread up before then, `work.py release <IDs> --who "<name>"`: its branch stays, and
whoever takes it again finds the work done so far.

## The join

Where the project declares a tracker, `join`, `--merge` and `--abandon` tell it themselves; you
run `tracker join-review` before the reviser is launched on the join, and `digest.py --plan-send`
once it landed (*The tracker, where the project declares one*). For whoever holds `join` -- for the repository or, from 4.16.0 pinned, or no version that reads,
by product on every area the join writes (`references/additive.md`, *Roles by product*) --; `join`
refuses anybody else, saying the roles that hold it and, from that pin, the areas, each with the
first paths that give it. Where it refuses on the areas, say which and with which paths, and
propose to leave out the threads that write them, naming the others, or to ask whoever holds
`join` there to run the join; a join open whose real diff writes outside the person's areas is
signed, taken a thread off or abandoned only by whoever holds `join` there. One join at a time, on
a branch of its own -- from 4.16.0 pinned on the main line, or no version that reads, one at a
time on each area: joins whose areas do not meet, those of different products, are open
together, each in its own worktree and its own session (*Joins side by side*, below) --. You run
it, commands included: the person says "let's run the join" and answers only what is theirs --
the approvals, a conflict, the choices of form, the list to anchor, which mandates no thread
holds have their code merged, the stages of a roadmap, and from 4.13.0 whether code on a forge
`join` does not call is merged and how to merge where the project does not say -- and gives the
yes that lands it. Without the sandbox you run every command below, `--merge`
-- from the plugin of 4.17.0 `--finish` with it -- only after that yes. With it, the commands that reach the remote or write beside the repository --
`join` and its `--finish`, `--merge`, `--close` and `--abandon`, `sync` and, from 4.16.0 pinned,
or no version that reads, `join --from <n>`, the resumption of a join abandoned,
`join --from <n> --without <thread>` with it, and on the join's branch `join --drop <thread>`,
which takes a thread off the join open (*When it goes wrong*, below), and `sync --who "<name>"`,
and from 4.16.0 pinned on the main line, or no version that reads, `join --widen <area>`, which
takes the lock of an area on the remote (*Joins side by side*, below) --
are the person's: give each as a line ready to paste and wait for them to say it ran
(`references/workstation.md`) -- `--finish` and `--merge`, from the plugin of 4.17.0, in one line
on one yes (step 6) --; `--join <n>`, which says which join a step is for, goes with
each step where more than one join is open and does not change whose step it is; `reserve` and
`renumber` stay yours, run without asking the person, each alone with the absolute path, where the settings let them out of
the sandbox, and a line to paste where it stops one anyway; from 4.16.0 pinned on the join's
branch, or no version that reads, `join --corrections` and `join --drop-act` alone are yours too,
run inside the sandbox in the join's worktree, since neither fetches nor pushes -- `--drop-act`
beside `--drop` or `--from` is of those commands, the person's --: `--finish` pushes what they
commit -- and so is `meetings` with no `--out`, which writes its cards in the join's worktree --;
once the join is open, have the work go on in a session started in its worktree, as for a thread,
since the views and an adoption are written there. Where the project pins a version before
4.12.0, the acts of step 5 are written at step 2 with the texts, step 3 is skipped, and the review
reads them committed.

**Joins side by side.** From 4.16.0 pinned on the main line when a join opens, or no version that
reads -- read then, and kept for the whole life of that join --, a join holds only the areas it
writes, and the joins of different products are open together: with a join of `alpha` open, one
of `beta` opens beside it, and each lands on its own. The areas are a product, by its folder under
`products/` (`prodotto:<folder>`), the platform (`piattaforma`), the files of the root (`radice`)
and each code repository whose merge request the join merges (`codice:<repository-id>`). `join`
takes them when it opens the join, all or none, as locks: tags on the remote at the commit of the
join's reservation `id/ricongiungimento-<n>`, `claim/ricongiungimento/prodotto/<folder>`,
`claim/ricongiungimento/piattaforma`, `claim/ricongiungimento/radice` and
`claim/ricongiungimento/codice/<id>`, each `:` of the id written `/`. It takes those its threads
will write, forecast from their diffs, their effects and their merge requests -- but a hotfix's,
whose code comes in merged already -- and from what it writes for them at step 5: the change of a
mandate's thread or of a hotfix's parking branch written `implemented`, and each `KI` that change
alone repairs closed, in the register that declares it; and those each `--widen <area>` adds. A
join that writes several products holds each of them, and keeps out only
the joins on those. A join that writes the configuration -- `framework.yaml`, `.framework/`,
`.github/` and the framework's sections of the root's `AGENTS.md` among it --, a code repository
nobody declares or an area whose lock would be no name git takes, and a join with no thread that
declares nothing, holds every area, `tutto`: the single lock, `claim/ricongiungimento`, the one
every join takes below that pin, which keeps out every other join and which a join takes only
when it opens, with no other open. A join on an area another holds is not opened, nothing
created, and `join` names the join that holds it: its branch, who opened it, since when, and
the area. Say it to the person with that join, which lands or is abandoned first, or propose to
leave out the threads that write that area. A thread added to a join open takes the locks of its
areas before it is merged: one whose area another join holds is not merged, and `join` gives the
line without it; on a join by area, one that would write every area is not merged either, and
waits for a new join once this one has landed. Two joins opened at the same moment on different
areas are both opened, the second with the next number, which it says. What a join really writes
is held to its locks at `--finish` and at `--merge`: a correction or a cascade that reaches an
area it did not take -- the root's `STACK.md` in a join of `alpha` alone -- could meet another
join writing the same files, so the join does not land until it takes that area,
`join --widen <area>`, or the change is taken off (*a join grown past its areas*, below).

From 4.16.0 pinned on the main line, or no version that reads, with more than one join open,
every step names its join: `--join <n>`, the `<n>` of
`work/ricongiungimento-<n>`, or the step run in that join's worktree, `--root` on it -- there
`check`, `meetings`, `join --corrections` and `join --drop-act` need nothing more --; with one
open, the step finds it alone. With more than one open and neither, the step refuses, listing
each join with its branch, who opened it, since when and its areas: give the person the line
again with `--join <n>` of theirs. From that pin every line `join` prints for a join carries
`--join <n>`: give it as it is. `join --from <n>` takes no `--join <n>`, since it opens a new
join. `join` naming threads, with no `--join <n>`, goes on with the one join open that holds every
area of those threads, and otherwise opens a new one; `--no-threads` alone declares no area and
so would hold every area: beside a join by area it opens nothing, and to work on one open it
wants `--join <n>`. `join` with no names, where the one join open holds every area of the threads
ready, refuses as before -- a thread ready since is not added by itself -- and gives the line
to run with their names, with that join's `--join <n>`; where none does, it opens a new join with those
whose areas no join holds, and
names each thread it leaves with the join that holds its areas: it waits for that join, or enters
it, `join --join <n> --who "<name>" <thread>`, where the person runs that join too. Below that
pin, one join at a time, as before: `--join <n>` and `--widen <area>` are refused, saying to pin
4.16.0, and the single lock is the join open whatever branch its `branch:` names.

1. **The threads landed.** `python3 "$F/work.py" --root <documentation> join --who "<name>"`,
   with the names of the threads to land, or none for all those ready -- from 4.16.0 pinned on
   the main line, or no version that reads, those whose areas no other join holds, and
   `--join <n>` to bring threads into a join open (*Joins side by side*, above) --. It shows,
   thread by
   thread, what the roles keep to `decide` and `join` -- a classification accepted, the evaluation
   plan frozen, a change `verified`, a known issue closed without a change, the contribution
   policy -- the effects written outside the forecast, what it brought with no anchor, the
   choices of form it took by default, from its `scelte.md`, and what the checks of the
   branches find on each, with the to-do's whole list to anchor first -- from 4.16.0 pinned on
   the main line, or no version that reads, in a join by area the entries inside its areas, the
   rest named in one line, left for a join that holds theirs -- and the hotfixes the whole
   review reads outside the diff -- approved by a join with one pass since the last one signed
   `Revisione: completa`; from 4.16.0 pinned on the main line, or no version that reads, those of
   its areas, the areas of the file of each `CHG`, until a join signed so lands whose `area:`
   lines name them -- neither `area: tutto`, which a join of views alone writes, nor a landing
   with no `area:` line covers one there --, each `- <CHG>, approved by <join>, <areas>`, and
   `join --widen <area>` lists
   those of the area it adds --, then merges the threads one by one, in the same run. From
   4.14.0 pinned, or no version that reads, it shows first and apart the decisions a thread
   brings to `accepted` whose `approvers` names nobody who holds `join`: taken by a role that holds
   `decide` alone, they come in without a yes -- where the person does not agree, or the review
   finds substance on one, that thread stays out until it is talked over, taken off by
   `join --drop <thread>` from 4.16.0 pinned on the join's branch, or no version that reads,
   and below by `join --abandon` and a join without it --; and a mandate's thread whose
   `decisioni.md` names a decision another thread holds comes in only with that thread, or
   after it landed -- only after, where its code lands before the review, below --: named
   alone, `join` refuses it and says why. Where the main line pins 4.13.0 or later, or no version
   that reads, before it merges it asks the forge, with
   `gh` on GitHub, about the code of each thread with a change and of each hotfix's parking
   branch: a merge request of the branch with the thread's name, at the delivery's commit, that
   the forge lets merge now -- from the plugin of 4.16.0 not from a fork, and from a repository
   the change's block in the contribution policy names -- at the root or, from 4.16.0 pinned on
   the main line, or no version that reads, in `products/<p>/contribution-policy.json` of the
   change's product --; where the policy says nothing of the
   change, from 4.16.0 pinned, or no version that reads, it waits, below it says so; one merged
   already, a hotfix's always, from a fork, from another repository or from one the policy says
   nothing of, is said and counted, and of another branch waits --, and the way to merge it --
   `merge_method` in `.framework/work.yaml`
   where its repository admits it, else the one way it admits, else the one whoever runs the join
   says once, `--merge-method <way>` --; and it says what `--merge` will merge. One merged at that
   commit already counts as merged; one merged at another head comes in, with the commits after
   the delivery said and their diff written in `--out`, a folder in your scratchpad, for the
   review (step 4); a hotfix's comes in only once merged, by the project's own way to
   production, on every forge. On a forge `join` does not call, whoever runs the join merges a
   thread's code there, having read it -- nobody else merges it --, and says whether a thread's
   or a hotfix's code is merged, and at the delivery's commit; there a thread's code lands
   before the review of step 4, where on GitHub it lands after: `--merged <thread>` at that
   commit, `--merged-elsewhere <thread>` at another head -- whose commits nobody read,
   which whoever runs the join looks at on the forge, correcting on its branch what the
   documentation does not cover --, and with no answer it waits. `--merged` answers too for a
   change written `implemented` on its thread's branch with no line, which `join` names. On
   GitHub a join merges one merge request per code repository, and the second waits for the next
   join; one the forge holds merged already takes no turn, nor does an answer of whoever runs the
   join on a forge it does not call. What
   waits -- no `gh`, or no access, which it says with the remedy; a head moved; a draft, a
   conflict, checks or approvals the forge wants; closed; behind its base; a hotfix's not merged;
   the second of a repository -- is said with its way out, and nothing is opened or merged: run
   `join` again with the line it prints, which names the threads without what waits and repeats
   the answers -- from 4.16.0 pinned on the main line, or no version that reads, with the join's
   `--join <n>` once it is open --. Closed without a merge, a thread waits for a new delivery,
   or whoever holds it releases it and its mandate is withdrawn at a join; a hotfix whose code
   will not reach production, whoever runs a join withdraws there, and its parking branch is
   deleted; nothing is released or deleted by itself. Behind its base, or in conflict with it,
   whoever holds the thread brings the code up to date (*The code behind its base*, above):
   tell that person. Read what it showed to the person before anything else: it is to be judged,
   not filtered. A thread
   that should not land is dropped by `join --abandon` and a new `join` naming the threads to
   keep -- from 4.16.0 pinned on the join's branch, or no version that reads, by
   `join --drop <thread>`, which keeps the rest of the join (*When it goes wrong*, below) --.
   From 4.16.0 pinned on the join's branch, or no version that reads, `join` merges each thread
   at the head it read when it opened the join, which it writes in the join's reservation,
   `id/ricongiungimento-<n>`, a `head: <branch> <sha>` line for each thread it names then: at a
   later run, a thread whose branch moved since -- a commit pushed, or the branch rewritten -- is
   not merged: `join` says the head fixed and the head of now, and that the thread waits for the
   next join, gives the line without it and merges nothing in that run. A thread with no
   `head:` line -- named after the opening, or of a join opened below the pin or resumed, which
   writes none -- is merged at the head read at that run. Before it merges, from the same pin,
   `join` says when a thread to merge names an element only another open thread creates, one
   this join does not bring -- a number reserved for that thread's branch, in a line the thread
   adds, that the main line does not declare --, and goes on: the mention is corrected in the
   texts of step 2 or by the review, and the decision a mandate's code rests on, above, stays the
   one tie that stops it. And once the review has spent a pass -- a `read:` line in
   `_filoni/ricongiungimento-<n>/revisione.md`, committed or not (step 4) --, `join` merges no
   more threads: each named and not merged yet is refused before any merge, and waits for the
   next join. To bring it into this one, with a review starting again from a whole pass, the
   refusal gives three lines, the person's: `join --abandon`, `join --from <n>`, and on the join
   resumed, before its first pass, `join --who "<name>"` with its threads and the late one,
   merged at the head read then; before them, `join --corrections`, as before every abandon
   (*When it goes wrong*). Ask the person which: the late thread waiting, or the join resumed
   with it. A thread that creates a number the join already created, or one with no reservation of
   its own -- written with none, or reserved for another branch --, stops `join` before it is
   merged: run `join` again, naming the threads still to merge without it, and say that it waits
   for a later join. The skill of whoever holds it renumbers it at their next session, where
   `BR003` shows it once the reservations are fetched -- reserved for another branch, or for none
   --; nobody else writes on that branch. If the thread holds the reservation instead, the copy to
   renumber is the one the join wrote itself, which `--finish` shows as `BR003` -- from 4.16.0
   pinned on the join's branch, or no version that reads, `join --corrections` first: `renumber`
   refuses a worktree with files nobody tracks, and the join's texts are so until that command
   commits them (step 4) --. A number a merged
   thread created is never renumbered at the join: one found wrong after the merge -- `BR001` or
   `BR003` at `--finish`, `sync` refusing it -- is for whoever runs the join, who takes that
   thread off, `join --drop <thread>`, from 4.16.0 pinned on the join's branch, or no version
   that reads, and below abandons it (`join --abandon`) and opens it again without that thread.
   A conflict it leaves is two texts of
   which one holds: show both, and ask whoever runs the join which. `--no-threads` opens a join
   with no thread, for what is written only on a join's branch: `.framework/work.yaml`, an
   adoption, the contribution policy, annotations, and what only whoever runs a join writes -- a
   release, a change `verified`, the freeze of the evaluation plan, an approval, a mandate
   withdrawn or the forecast of an approved one -- from 4.15.0 pinned, or no version that reads,
   what it waits for, `depends_on`, too --, and from 4.11.0 a mandate no thread held written
   `implemented` once its code is merged (step 5); from 4.12.0 a hotfix (*The hotfix*, below); and
   from 4.13.0, on a join with threads, the mandate of each thread it brings in with its code,
   written `implemented` at step 5. From 4.16.0 pinned on the main line, or no version that
   reads, a join with no thread declares the areas it will write,
   `join --no-threads --widen <area> --who "<name>"`, the option once for each:
   `--widen prodotto:<folder>` for an approval, an `implemented` or a release that write in that
   product alone, so that no other product waits for it, and whoever holds `join` on that
   product opens it. With no declaration it holds every area, the single lock, and wants `join`
   for the repository: so for the roles,
   `.framework/work.yaml` and an adoption, which declare nothing. `--widen <area>` reads
   `prodotto:<folder>` -- a name a manifest declares read as its folder; a folder the main line
   does not have taken all the same, and said: a product born on the branch --, `piattaforma`,
   `radice`, `codice:<repository-id>` and `tutto`, and refuses anything else, listing them. A
   declaration short of what the join writes stops it at `--finish` (*a join grown past its
   areas*, below).
2. **The texts**, in the join's worktree, and no act of decision. Anchor every entry the to-do
   lists with no anchors -- its `affects`, the finest section it touches: from 4.11.0 pinned
   that list is an exception, long the first time, short after: what a join anchors leaves it,
   and what reaches the main line with no `affects`, or stops waiting, enters it for the next;
   from 4.16.0 pinned on the main line, or no version that reads, a join by area anchors only
   those `join` listed inside its areas, the rest left for a join that holds theirs --, and
   every change a thread brought with no `affects`, which `join` showed. Put back as the
   main line has it a `hotfix: true` a thread wrote or took off, which `join` showed as a
   `BR006`: a thread's change is a draft a join approves as a mandate, and a hotfix is the
   join's to call (*The hotfix*). Rewrite the
   living documents from the effects of the threads merged, each target once -- an effect on a
   risk, `RSK.md#<RSK>`, with the row of its `§events` written from its `Perché:`, from 4.17.0
   pinned, or no version that reads (`references/preamble.md`, *A risk no longer true is
   corrected, not asked*) --, and nothing an
   effect does not say but the cascade of a decision whoever runs the join means to accept -- the
   entry moved, the documents it obliges -- and, from 4.14.0 pinned, or no version that reads,
   on a question a `DEC` decided since a hotfix's brief, the line its parking branch brings left
   out, the new entry closed with that `DEC` and a `KI` where the code does otherwise, as *A
   decision the launch waits for* says -- in that `DEC`'s cascade, where this join accepts it, so
   that taking the acceptance back takes them too --; those a thread or a parking branch drew from
   a delivery without asking, and the new entries a parking branch wrote beside them, from 4.12.0
   pinned, or no version that reads, are read beside its
   `_filoni/<slug>/consegne/<CHG>/documentazione.md`. Where two threads meet, the cards say it:
   `python3 "$F/work.py" --root <join worktree> meetings`, once
   the threads are merged and again once the cascades are committed, writes one for each place
   two threads, or a thread and a cascade, meet -- one target, or one section inside another;
   an entry whose state two threads changed; two elements two threads created from the same
   one --, each text with its thread, who holds it, the commit, the day, `Da:` and `Perché:`:
   from 4.16.0 pinned on the join's branch, or no version that reads, with no `--out`, in
   `_filoni/ricongiungimento-<n>/incontri/` of the join's worktree, a text of the join that
   `join --corrections` commits (step 4); below, `--out <your scratchpad>/incontri` is needed,
   and with no `--out` it refuses, naming it. At every pin an `--out` inside the repository is
   refused.
   Two texts that say the same become one, and you say so; two that differ are put to the
   person, each with where it comes from, asking which holds; the cards go to the review
   (step 4). Confirm or change, with
   the person, the choices of form the threads took by default, which `join` showed -- a change
   is written here, as an edit of what the thread wrote --; carry a delivered contribution
   policy into `.framework/` -- from 4.16.0 pinned on the join's branch, or no version that
   reads, its block for a change of `products/<p>/changes/` into
   `products/<p>/contribution-policy.json`, unless that key is at the root already, where it is
   updated, so that no key is written twice, and only what it adds to the keys of the
   repositories, an address or a test, into `.framework/contribution-policy.json` --; sort the
   parking lot -- from 4.16.0 pinned on the join's branch, or no version that reads, an old line
   of the root's about one product alone that the join touches moves to the end of the `# §3` of
   `products/<p>/OPEN.md`, since the join writes the root already; the lines it does not touch
   stay where they are --; write the text of a release, and the `EVR`
   the freeze of the evaluation plan writes. Ask the person
   which approved mandates no thread holds have their code merged -- one that waited for
   another on the same code, one nobody opened --: the delivery of each is a text, written
   here -- `documentazione.md`, and a `contribution-policy.json` delivered, carried to
   `_filoni/ricongiungimento-<n>/consegne/<CHG>/`, what it says written in the living
   documents, a `verifica.md` written into the change's §Verification, the policy carried
   as above; its folder in the exchange is closed once the join has landed
   (step 6) --; below 4.13.0 pinned, a delivery that is on the machine of whoever wrote the code
   comes as `references/contributions.md` says (*A delivery from another machine*), and one that
   has not arrived holds nothing back: the mandate lands, and its delivery comes at a later join.
   From 4.13.0 pinned, or no version that reads, nothing is carried by hand: a delivery is carried
   here only from this machine's exchange, and one that is not there holds nothing back, the
   mandate landing without it. Where the project pins 4.12.0 or later, or no version that reads,
   and a thread or a parking branch brings a new increment or an effect on an `RMP.md` -- the
   targets of its `effetti.md` say it --, read back to the person the stages of that roadmap in
   the compact view of `cycle` (Step 5b) -- the stages in their sequence, the increments of each,
   the new ones with no stage -- ask whether the sequence still holds and where each new increment
   goes, and write the `delivery_stages` here. A roadmap with no `delivery_stages` yet has nothing
   to read back: ask whether to set its stages up; on a yes, do it here as `cycle` says for the
   first time (Step 5b) -- proposed from its body, the lines quoted, what the digest will show the
   day after, written on the person's confirmation --; on a no, ask again only when a later join
   brings another change to that roadmap. A join whose threads and parking branches leave the
   roadmaps as they were asks nothing. The cascade of each act of step 5 that obliges texts -- a
   decision to accept, a mandate whose delivery is carried -- is committed on its own, before the
   rest, its title `join: the cascade of <ID>`, so that leaving that act is the revert of that
   commit -- from 4.16.0 pinned, or no version that reads, of that commit and of the corrections
   `join --corrections` commits apart for that act, by `join --drop-act <ID>` --, which gives
   back the text the review read (step 4). Then
   `python3 "$F/work.py" --root <join worktree> check`, which regenerates the views -- its exit
   1 read as in *Before each push* --, and commit the rest with them: the rehearsal starts from
   tracked files with no change, and the reading of what a join brought counts only what lies
   between the merge base and HEAD.
3. **The rehearsal.** Note the untracked files the worktree already has (`git status
   --porcelain --untracked-files=all`). Apply, without committing them, the acts of decision the
   person said they mean to take (step 5); run `check`, and keep what it says in a file in your
   scratchpad, outside the worktree. Then take away the acts and what `check` wrote, the files
   `git status` shows now and did not before: those tracked or in the index with `git restore
   --source=HEAD --staged --worktree -- <files>`, which takes away a file HEAD does not have
   too, the untracked ones deleted. From 4.16.0 pinned on the join's branch, or no version that
   reads, once that is done, copy the outcome to `_filoni/ricongiungimento-<n>/prova.md`, a text
   of the join that `join --corrections` commits (step 4): written there before, the cleanup
   would delete it with the other files nobody tracks. What speaks only from a state --
   `CHG002` and `CHG003`, from `approved` up -- speaks before the review.
4. **The review** the preamble asks for, before anybody decides -- from 4.12.0 pinned, or no
   version that reads, whole, on the diff of the join's branch against `origin/main`:
   everything the threads bring and what the join writes, the living documents rewritten
   included, and a join that brings only states reviewed too; from 4.16.0 pinned on the join's
   branch, or no version that reads, the join's texts left out of it, below --, with the outcome
   of the rehearsal, the folder of the meeting cards, the hotfixes `join` listed to review in full,
   which are not in the diff -- the path of each `CHG`, read whole --, the log of each thread and
   parking branch merged, `_filoni/<slug>/revisione.md` in the join's worktree, whose substance
   left open is reviewed again against that diff, and
   each delivery a thread or a parking branch drew effects from without asking,
   `_filoni/<slug>/consegne/<CHG>/documentazione.md`, beside which those effects, the new
   entries a parking branch wrote with them and what the join rewrote from them are read; and,
   from 4.13.0 pinned, or no version that reads, each diff `join` wrote in `--out` at step 1, the
   commits a merge request brought after its delivery, read with the documentation of its thread
   or parking branch: where that does not cover them, the objection is of substance -- on an
   approved hotfix, whose change is not corrected, what its code does beyond it is a new `CHG`
   deriving from it. A merge request merged at another head on a forge `join` does not call has no
   diff: whoever runs the join has looked at its commits there, at step 1. A substance objection
   is settled by whoever runs the join: the
   text corrected, or the act it concerns left for a later join -- the element in draft or
   proposed, or, for an act of step 5 on an element past them, as it stands --, with what step 2
   wrote for it taken back. Below 4.16.0 pinned, that is `git revert --no-edit` of its cascade's
   commit, which gives back
   text the review has read and is not reviewed again -- write in the log the commit it
   reverted. A revert that conflicts is resolved, and the lines it resolves are a correction;
   with no pass left it is not resolved but dropped, `git revert --abort`: the act is taken as
   the review read it, or, where the review holds an objection on it, the join is abandoned
   (`join --abandon`) and opened again. The corrections go to the reviser again, relaunched
   with them, as `agents/reviser.md` says. The reviser's log goes to
   `_filoni/ricongiungimento-<n>/revisione.md`; below 4.16.0 pinned, commit the corrections, the
   reviser's and those of whoever runs the join, with the log -- from 4.16.0 pinned, with
   `join --corrections`, below --, since the reviser runs no git -- in a join with no thread the
   log, from 4.16.0 with the other texts of the join, is all `_filoni/` holds, and `--finish`
   removes only what is tracked.

   **What a whole pass reads**, where the project pins 4.17.0 or later, or no version that reads --
   below, the diff of the whole join, as before --: not again what a pass of a thread read. In place
   of the diff of the whole join, the whole pass -- the first, each after a removal, that of a join
   resumed or built again -- reads files you write in your scratchpad, which you give the reviser
   saying so:
   - **what the join writes**: `git log -p --remerge-diff --first-parent --reverse
     origin/main..HEAD -- .`, with the exclusions of the join's texts where they are on its
     branch (below): its own commits -- the cascades, the texts rewritten from the effects, the
     corrections, the views -- and, of each merge, only what differs from the merge git would have
     made: a conflict resolved, a side kept -- but a merge whose second parent is neither on the
     main line nor the head a `joined:` line names, read whole against its first parent, as below;
   - **each thread and parking branch merged**, after its last pass: with `<head>` the second
     parent of the merge whose `joined:` line names it, and `<read>` the commit of the last
     `read:` line of its log as `<head>` holds it, `git log -p --remerge-diff --first-parent
     --reverse <read>..<head> -- . ':(exclude)_filoni/<slug>/revisione.md'` -- the fixes of its
     pass, the corrections of whoever held it and its `sync` after it, of which only what differs
     from git's merge. A merge on that line whose second parent is not on the main line --
     `git merge-base --is-ancestor <merge>^2 origin/main` fails: another branch merged into the
     thread -- is read whole against its first parent, `git diff <merge>^1 <merge> -- .`, its
     content being in no pass. The log's `read:` line is trusted only where whoever holds the
     thread -- the `who:` line of the claims `list` names under its branch -- holds `join` on
     every area it writes, for the repository or by product (`references/additive.md`, *Who may
     do what*, *Roles by product*): the trust whoever runs the join has. The branch is read whole,
     `git diff origin/main...<head> -- .`, and you tell the reviser which, where its holder does
     not -- a contributor's --, where its log has no `read:` line -- reviewed by a plugin before
     4.17.0, or not at all -- or where `git merge-base --is-ancestor <read> <head>` fails.

   What changes, and what does not: what lands is still read before anybody decides, by a pass
   whoever holds `join` there trusts -- the join's own, or that of a thread whose holder holds
   `join` on its areas --; what a thread's pass read against the main line of then is not read
   again against the main line of now, of which the join reads only what its merges resolved, and
   where two threads meet the meeting cards say it.

   A git before 2.36, where `git log -p --remerge-diff` does not run, reads the diff of the whole
   join, as before.
   The passes after the whole one read the diff from the commit the log last read, as below.

   From 4.16.0 pinned, or no version that reads -- the pin of the join's branch, which `join`
   reads for what is left, so that the join that adopts 4.16.0 works this way already --, the
   review goes by commits, and what is taken off goes by a command, as `agents/reviser.md` says:
   - **the join's texts are on its branch**, under `_filoni/ricongiungimento-<n>/`: the log,
     `revisione.md`; the outcome of the rehearsal, `_filoni/ricongiungimento-<n>/prova.md`
     (step 3); the questions with the person's answers, `domande.md` (below); and the meeting
     cards, `_filoni/ricongiungimento-<n>/incontri/` (step 2). They go to the reviser as inputs,
     by their paths in the join's worktree -- but `domande.md`, from 4.17.0 pinned, or no version that reads, which
     it does not read (below) --, and stay out of every diff it reads, which leaves
     them out with
     `':(exclude)_filoni/ricongiungimento-<n>/revisione.md'`,
     `':(exclude)_filoni/ricongiungimento-<n>/prova.md'`,
     `':(exclude)_filoni/ricongiungimento-<n>/domande.md'` and
     `':(exclude)_filoni/ricongiungimento-<n>/incontri'` after `-- .`; its `consegne/` stays in
     the diff, the text of a cascade. The diffs of the code `join` writes stay outside the
     repository, in `--out`.
   - **before each relaunch of the reviser, and before step 5**, `git add` the files you
     created -- the join's texts need not be --, then
     `python3 "$F/work.py" --root <join worktree> join --corrections --who "<name>"`:
     it regenerates the views and commits what the worktree changed, the reviser's fixes and
     your corrections, each hunk to whoever wrote the lines it replaces, read by blame, the line
     above it and the line below counting too -- `join: the corrections of <ID>` for an act,
     `join: the corrections of thread <branch>` for a thread,
     `join: the corrections shared by <A>, <B>` for a hunk of more than one,
     `join: the corrections of the rest` for what is nobody's, and `join: the review's log` last,
     with the join's texts, tracked or not, to which it adds a `corrections:` line for each
     commit --; any other file nobody added it names and leaves. Then relaunch the reviser on
     your corrections with the diff from the commit the log's last `read:` line names to HEAD,
     the join's texts left out, `git diff <commit> HEAD -- .` with the four exclusions above. At
     every launch, the first included, give it HEAD as the commit read: each block of its log
     begins `read: <commit> <whole|changed|fixes>`. The log of a join `join --from <n>` resumed,
     or built again without a thread by `join --drop`, begins instead with its `resumes:`
     line and has no `read:` line yet: its first pass is whole (*When it goes wrong*, below).
   - **an act left** is
     `python3 "$F/work.py" --root <join worktree> join --drop-act <ID> --who "<name>"`: one
     commit, `join: the removal of <ID>`, that reverts its cascade and the corrections
     `join --corrections` gave it, a `reverts:` line for each, and writes
     `- <ID>: taken off ricongiungimento-<n> after its review, to take up again.` at the end of
     the `# §3` section of a register: of `products/<p>/OPEN.md` where the commits it takes off,
     each read against its parent, write `p` alone -- a cascade on a decision of `p` alone and
     on `products/p/RSK.md`, say, the views it regenerated, the root's `§5` among them, counting
     for nothing --; of the root's `OPEN.md` otherwise -- two products, a file of the root's,
     the platform. Acts taken off together have a line each, in one register, since the commit
     is one. Where that product's register has no `# §3` the line goes in the root's, and the
     command says that the join now writes the root too; with that heading in neither, no line.
     Its message names the register it wrote. An act that shares a commit
     with another is taken off only with it: the command stops, names both and gives the line
     that names them all, which you run on the person's yes. A commit an act shares with a
     thread goes with the act, and the command names the thread. It refuses changes not
     committed -- `join --corrections` first -- and a revert that would write over a file nobody
     tracks, naming it; and it never resolves a conflict: it goes back to where it started,
     names the files and the commits that wrote them after the act's cascade, and the act stays
     -- ask the person whether to take off the act that conflicts too, or to abandon the join.
     With a pass left this is the way to leave an act, so that the meeting cards stop counting
     it; where it stops on a conflict there, the way above stays: the revert by hand of the
     act's commits, from the latest, the lines it resolves a correction -- a removal no command
     reads: the meeting cards made again still count the act, the parking line is yours to
     write, in the form and the register above, and the act is not named to `join --drop-act`
     afterwards, which reads a removal only from its own commit and does not know the act is
     gone.
   - **after every removal**, a whole pass: the rehearsal again (step 3), the meeting cards again
     (`meetings`, as at step 2), and the reviser relaunched with the removal, the diff of the whole
     join -- from 4.17.0 pinned, or no version that reads, the files of a whole pass, above -- and
     every input of the first pass, those made again included; at most three passes on the
     corrections follow it, on the reviser's fixes alone where the passes were spent before it.
   - **a thread left** is `join --drop <thread>` (*When it goes wrong*, below), the person's
     under the sandbox, after `join --corrections`: it builds the join again without that
     thread, abandons the one open and opens the one built, whose review begins again -- the
     rehearsal, the meeting cards, a whole pass and the passes on the text changed after it, as
     for a join `join --from` resumed, the passes of the join abandoned counting for nothing.
     Where a commit does not apply it stops with nothing changed, names the commits of the
     join's line that wrote the files in conflict, and gives the line that takes off too the
     acts or threads among their owners, `join --drop <A> --drop <B> --who "<name>"` for a
     thread, `join --drop <A> --drop-act <ID> --who "<name>"` for an act: ask the person.
   - **the passes are spent** when none is left to read a correction made now: the three after
     the last whole pass, the one more on your corrections and, from the plugin of 4.17.0, the
     last: what the one more found of substance you may correct once, and that one correction has
     a pass on it alone, once in the join, not given again after a removal; spent before a removal, they stay
     spent after it, the passes after its whole pass being on the reviser's fixes alone. From
     then on you correct nothing, and the substance, the whole pass's after a removal included,
     is only taken off: an act by `join --drop-act`, with any act it
     shares a commit with; a thread by `join --drop <thread>`, above; the whole join,
     abandoned and opened again, where the substance lies in what is no act's nor thread's: the
     rest committed with the views, the corrections of the rest, the acts of step 5. A `KI`
     written for an edge case, from 4.17.0 pinned, or no version that reads, is no correction:
     written once the passes are spent too, it is exempt from rereading, as the parking line,
     and `join --corrections` gives it, as any line, to the act or the thread whose lines its
     hunks replace or stand beside, to several, or to the rest -- written, where the register
     allows, beside the lines of the act or the thread it concerns, so that taking that off
     takes it off too.

   A question the review puts to the person, from 4.17.0 pinned, or no version that reads, is not
   reviewed: show it at once, the facts it cites checked by you in their files, and keep it with the
   person's answer -- the advice, the costs and the sentences you propose -- in a file: from 4.16.0
   pinned on the join's branch, or no version that reads, `_filoni/ricongiungimento-<n>/domande.md`,
   a text of the join, each round of questions added at its end under a heading that names the pass
   that put it; below, one in your scratchpad for each round. The reviser does not read it: what an
   answer changes in a text is a correction, which the next pass reads, and the acts of step 5 and
   `--finish` wait for that pass. Below 4.17.0 pinned, as before, the file goes to the reviser with
   your corrections, which it reads with the person's answers, and after that pass nothing more is
   written on what it read. A sentence proposed for a text is neutral -- "the join accepts it or
   leaves it" --, so that no text outside the cascade gives the act as done.
5. **The acts of decision**, committed with the views `check` regenerates -- from 4.16.0 pinned
   on the join's branch, or no version that reads, in one commit titled
   `join: the acts of decision`, which no resumption takes again, `join --from`, `join --drop`
   and `join --from <n> --without` alike: the join resumed takes its acts at its own step 5,
   after its review --: the changes in draft
   the person chooses approved, with their name in `approvers` -- those of the threads and those
   the to-do lists to approve --; the decisions proposed accepted, which `join` showed and the
   to-do lists, or left; a classification accepted; a change `verified`, or
   withdrawn, naming in `withdrawn_by` the accepted `DEC` or the `CHG` that replaces or absorbs
   it; the freeze of the evaluation plan; and from 4.11.0
   the mandates no thread held, whose code is merged, written `implemented`, with each `KI` the
   to-do lists that mandate alone for closed; from 4.12.0 a hotfix whose code is merged written
   `implemented` the same way, with the known issues it repairs; and from 4.13.0 pinned, or no
   version that reads, the change of each thread and of each hotfix's parking branch brought in
   with its code -- a `merge-request:` line in its merge, which `join` showed -- written
   `implemented`, with each `KI` the to-do lists it alone for closed: `--finish` and `--merge`
   refuse while one is not, and to leave its thread out is `join --drop <thread>` from 4.16.0
   pinned on the join's branch, or no version that reads, and below `join --abandon` and a join
   without it. States and names only: the
   texts they oblige were written at step 2 and the review read them, so this commit is not
   reviewed again. An act the
   person no longer takes here has its cascade taken back as at step 4, by the revert of its
   commit, before this one -- from 4.16.0 pinned, or no version that reads, by
   `join --drop-act`, a removal with the passes spent, and its whole pass (step 4) --.
6. **The check, and the landing.** `check` once more; where a document of the join owes a
   reading -- `rereading: required`, or a merge `join` or `sync` says produced a version neither
   side had --, one attestation for them all, before the signature, since an attestation after it
   is a commit `--merge` refuses: the «Da attestare» block of each, its sentence kept with
   `attest.py --propose`, and, with the lot and its code that it prints, the person's one
   command, `attest.py --all <code>`, which commits them on their own; a conflict all inside an attestation block `join` and `sync` settle by themselves,
   from the plugin's 4.17.0 with the main line's, and the document joins the others in this one
   attestation, while a hunk that mixes it with text stays the person's; then `join --finish --who "<name>"
   --review full`, which removes `_filoni/`, signs the branch and writes beside the signature
   `Revisione: completa` -- the review it had, which tells the next join which hotfixes are still
   to read whole, from 4.16.0 pinned on the main line, or no version that reads, on the areas
   the `area:` lines of its landing name; `--review one-pass` in a lightning join, and with no
   `--review` the mark of the last signature -- one pass where the join approved a hotfix after
   it --, or one pass where there is none. From 4.16.0 pinned on the main line when the join
   opened, or no version that reads, `--finish` signs nothing, and `--merge` lands nothing, while
   the join writes an area whose lock it does not hold: `check` says so before (*a join grown
   past its areas*, below). From that pin `--finish` also lets go, in the same push that signs,
   the locks of the areas its true diff does not write -- a `--widen` of more than it wrote, a
   thread left out once its areas were taken -- so that another join may take them, and `check`
   and `list` name them before; a join that writes no area keeps its locks.
   From the plugin of 4.17.0 one yes lands the join, `--finish` and `--merge` together: before
   `--finish`, read the `BR` findings of `check` back to the
   person, in plain words -- the same `--finish` prints, on the same tree; `check --json` gives
   them all, under `new` --, with what `--merge` will merge, and ask "procedo?" once. The person's yes in the chat is the gesture that
   lands the join, with their name, and you never give it in their place: then `--finish` and,
   at once, `join --merge
   --who "<name>"`, which merges it into the main line, by a merge of its own, and releases what it
   landed, and, from the plugin's 4.17.0, as `--close` and `--abandon` do, removes here the
   worktrees and the local branches of the join and of the threads it landed: never with
   `--force`, never a branch whose commits the main line or a saved tip does not hold, never a
   worktree that holds a change, a file no commit has, or, of the files git ignores, what nothing
   makes again -- a repository nested in it such as `_meta/digest/`, a `.env` or `.env.*` file,
   what is under a `.claude` folder --, and never one a session may work in -- this one, started
   in the join's worktree, or a process whose folder is there, read where `/proc` tells; under WSL
   a process of Windows is not seen there, and a worktree that goes loses nothing that is not
   made again --; the ignored files that are made again, a cache, `__pycache__`, `node_modules`,
   a build's, go with the worktree, and it names them in one line; what stays it says with the
   line that removes it, which you give the person for when that is done with; with the sandbox,
   one line for the person to paste, the two joined by `&&`, each with the absolute path written
   out:
   `python3 '<F>/work.py' --root '<join worktree>' join --finish --who "<name>" --review full &&
   python3 '<F>/work.py' --root '<join worktree>' join --merge --who "<name>"`. Where `--finish`
   refuses, or `--merge` does, nothing more runs: read back what it said, and after the way out
   ask "procedo?" again. From 4.13.0 pinned, or no version that reads, `--merge`, after its own refusals,
   first merges on the forge the code of each thread step 1 let in -- `gh pr merge` at the
   delivery's commit, `--match-head-commit`, the way step 1 found; one merged there at that
   commit already is not merged again --, then lands the documentation: one yes for both, so
   that no `implemented` reaches the main line before its code. Read back, with the `BR`
   findings, what it will merge. A commit after the signature -- a `sync` because the main line
   moved, a correction -- is signed again by `--finish`, and `--merge` refuses a branch whose
   last commit is unsigned -- and, from 4.13.0, one signed by a plugin older than 4.13.0, whose
   signature lacks the lines its merges carry: `--finish` again. From 4.16.0 pinned on the main
   line, or no version that reads, it refuses too a signature by somebody who does not hold `join`
   on what it lands, saying the way out: `join --finish --who "<name>"` of whoever runs it signs
   it again, then `--merge`.
   Once it has landed, close the delivery of each mandate carried at step 2 and written
   `implemented` at step 5: `python3 "$F/exchange.py" --root <main checkout> integrate <CHG>
   --commit <the commit of its cascade at step 2>`, which the main line now holds and which
   still holds the
   `_filoni/` that `--finish` removed. One whose act was not taken keeps its folder in
   `in-arrivo/`. A join abandoned has moved nothing out of `in-arrivo/`.

When it goes wrong:
- **the main line moved before `--merge`**, which refuses -- from 4.16.0 pinned on the main line,
  or no version that reads, the usual case of the second of two joins open side by side, once the
  other has landed --: `sync` in the join's worktree -- from
  4.16.0 pinned on the join's branch, or no version that reads, `sync --who "<name>"`, which
  wants `join`, `--no-push` too, since only whoever runs the join works its branch --, `check`,
  the `BR` read back and "procedo?" again, even where
  what the join lands has not changed: the yes the person gave was for the content of the
  signature they saw -- the `BR` that `check` gave on the tree `--finish` signs --, and with the
  main line moved that tree is another, so a new yes. After the yes, `--finish` with the same `--review` and `--merge`
  again, in one line as above;
- **the main line moved while `--merge` pushed**: first `git -C <main checkout> reset --keep
  HEAD~1`, as `--merge` says -- with the sandbox it writes outside the session's worktree, and is
  the person's --, then as above;
- **the remote refused the push** -- a hook, a protection rule --: the person looks, then
  `--merge` again, which pushes the same merge and releases;
- **the push of the main line did not go**, and the person pushed it: `join --close` releases
  what the join landed;
- **the forge refused a merge request at `--merge`**, from 4.13.0, or left it for later -- a
  merge queue --: the documentation did not land, and what was merged stays merged, which
  `--merge` says. Once the forge allows it, or says it merged at the delivery's commit, `--merge`
  again, which counts it merged; or `join --abandon`, and at the next join what was merged
  counts as merged, and one left behind its base, or in conflict with it, waits there for its
  code brought up to date (*The code behind its base*). One merged on the forge at another head
  since step 1, or closed: `join --drop <thread>`, from 4.16.0 pinned on the join's branch, or no
  version that reads (*a thread to take off the join open*, below), and below `join --abandon`;
  the next join reads its commits, or the thread waits for its new delivery;
- **a merge request behind its base at `--merge`** -- something merged into that base since step
  1, a hotfix's code, say, and the base wants its merge requests up to date --: from 4.16.0
  pinned on the main line, or no version that reads, `--merge` reads each merge request again
  before it merges any, and one behind its base, or in conflict with it, stops it, saying the
  link `is behind its base`, or `is in conflict with its base`, and
  `Nothing was merged on the forge, and the documentation did not land.` The way out is a new
  delivery: whoever holds the thread brings the code up to date (*The code behind its base*),
  then the join is abandoned, `join --abandon --join <n> --who "<name>"` (*a join that will not
  land*, below), and resumed, `join --from <n> --who "<name>"`, which merges the thread at the
  head of its new delivery, with a review of its own -- the lines it gives, the person's. A
  state the forge has not worked out yet it leaves to the forge, as before; and what it reads is
  the forge before the first merge: a merge request that a merge of the same `--merge` puts
  behind, on the same base, the forge refuses at its merge, as above, what was merged staying
  merged and said. Below that pin the
  forge refuses it at its merge, as above, after the merge requests merged before it;
- **a merge request `join` does not merge**, from the plugin of 4.16.0, found at `--merge`
  before any merge -- of another branch, from a fork, from a repository the change's block does
  not name or, from 4.16.0 pinned, or no version that reads, one the policy says nothing of, a
  join taken before the plugin or a policy or a pin changed since --: `join --drop <thread>`,
  from 4.16.0 pinned on the join's branch, or no version that reads, and below `join --abandon`;
  at the next join the thread waits at step 1, which says why. Of one found merged on the forge at
  the delivery's commit since step 1 `join` merges nothing: from a fork or such a repository it
  is said, and counted merged; of another branch it stops `--merge` as any;
- **the main checkout has changes**, or files nobody tracks that the join would bring:
  `--merge` refuses before any merge, on the forge or here; the person commits them on a branch
  of their own, or moves them, then `--merge` again;
- **a block of the contribution policy out of its place**, from 4.16.0 pinned on the join's
  branch, or no version that reads: `--finish` and `--merge` refuse, naming the file and the
  key, a block in `products/<p>/contribution-policy.json` whose key is not
  `products/<p>/changes/<file>` of that product, a key written both there and at the root, a key other than `schema` and `mandates`
  in a product's file, or a product's file that does not read -- read on the whole tree at the
  tip, so that one already on the main line stops the first join that finds it (`CHG006`).
  Write each block once, at the root or in the file of its change's product, a product's file
  holding `schema` and `mandates` alone, as a correction of step 4, then `--finish` again;
- **a join grown past its areas**, from 4.16.0 pinned on the main line when it opened, or no
  version that reads: the areas a join holds are those forecast when it opened, and what it
  really writes -- its diff against the main line, with the corrections, the cascades and the
  threads added -- may reach further, a correction to `STACK.md`, of the root, in a join of
  `alpha` alone. Another join may hold that area and be writing the same files, so a join does
  not land outside its locks: `check` on its branch says each area outside, `--finish` signs
  nothing and `--merge` merges nothing -- reading the locks again first, so that a lock deleted
  by hand since `--finish` stops it too --, naming each area, its first paths and the join that
  holds it, if one does. Read it to the person with the two ways out:
  `join --join <n> --widen <area> --who "<name>"`, the person's, which wants `join` on that area
  and takes its lock where it is free -- held by another join, once that one has landed or been
  abandoned --, a product born on the branch too, saying the main line does not have it yet; or
  the change taken off, `join --drop-act <ID>` for an act's cascade, a correction committed for
  the rest; then `--finish` again. `tutto` has no widening: a join by area never comes to hold
  every area, since the single lock is taken only by a join that opens. Where the diff writes the
  configuration, or an area whose lock would be no name git takes, the ways out are the change
  taken off, or the join abandoned, `join --abandon`, and resumed, `join --from <n>`, which
  takes the single lock once no other join is open, with a review of its own as every join
  resumed. `join --widen <area>` on a join that holds every area says so and takes nothing, and
  on one landed already it is refused: `join --close` releases its locks. Below that pin every
  join holds every area, and nothing is outside;
- **a signature of a plugin before 4.16.0 that names a thread, or a merge request, no merge of
  the join brought** -- a line written in a thread, copied into it --: `--merge` refuses, and
  `join --finish` signs it again with what the join merged; landed, `--close` leaves that
  thread, its branch and claims, and names the lines it left;
- **a join that will not land**: `join --abandon --who "<name>"` drops it. From 4.16.0 pinned on
  the join's branch, or no version that reads, it keeps it: first, as at step 4, `git add` the
  files you created and `join --corrections`, which commits them with the join's texts -- where
  it refuses, a merge in progress or the branch here behind or apart from the remote's, go on --,
  then give the person the line of `--abandon`. It saves the tip -- the local branch where it holds the remote
  one; the remote one where the local is missing or behind; with the two apart, the local one,
  naming the commits of the remote it lacks, which live in other clones alone; with neither,
  nothing, as below -- in an annotated
  tag, `salvataggio/ricongiungimento-<n>`, whose message has a `tip:` and a `lock:` line -- one
  for each of its locks, from 4.16.0 pinned on the main line when it opened, or no version that
  reads --, pushed with the branch and the locks deleted, so that the commits made in this clone
  alone and the join's texts reach the remote; what the worktree has not committed, and a merge,
  a revert or a cherry-pick in progress, it names and does not carry. It ends with the tag, the
  tip, the line that resumes it and how to remove the worktree -- from the plugin's 4.17.0, after
  the tag, it removes the worktree and the local branch itself, as `--close` does (step 6). Below 4.16.0 pinned it deletes
  the branch and the lock and keeps nothing. From 4.16.0 pinned on the main line, or no version
  that reads, `--abandon` and `--close` read the locks again after their push, and take off a
  lock another clone took for the join meanwhile with `join --widen <area>`; where that second
  push does not go, or a join's locks stay on the remote with its branch gone -- `list` says the
  join `has no branch on` the remote, and gives the line --, `join --abandon --join <n> --who
  "<name>"`, the person's, takes off its locks alone where its tip is kept already or this clone
  has no branch of it, and otherwise keeps this clone's branch in `salvataggio/ricongiungimento-<n>` first, as
  every abandon, which `join --from <n>` resumes. At every pin, `work.py release <lock> --who
  "<name>"` -- `ricongiungimento`, `ricongiungimento/prodotto/<folder>` and the like, `--theirs`
  for somebody else's -- takes off a join's lock whose branch is not on the remote, the line
  `list` gives, with the names, below that pin and for the locks of a branch that is no join's,
  and refuses one whose branch is there;
- **a join abandoned, to take up again**, where the person wants it: from 4.16.0 pinned, or no
  version that reads -- read on the saved tip --,
  `python3 "$F/work.py" --root <documentation> join --from <n> --who "<name>"`, the person's under
  the sandbox, which opens a new join, with a new number `<m>`, from the commit the abandoned one
  started from. Before it creates anything it asks the forge again about each merge request, a
  wait or a question stopping it as at step 1, answered with the same `--merged`,
  `--merged-elsewhere` and `--merge-method`. Then it takes again, commit by commit, the merges of
  the threads at the commits of then -- a thread whose branch went on since is said, and merged
  at that commit, but for one whose merge request waits at the head of a new delivery, below
  --, the cascades, the corrections, the removals and the texts, and skips the
  signatures and the commit titled `join: the acts of decision`, whose acts the resumed join
  takes at its step 5; then its commit `join: resumes ricongiungimento-<n>`, with the line
  `resumes: ricongiungimento-<n> <tip>`, moves the texts to `_filoni/ricongiungimento-<m>/`,
  where the log begins again with a `resumes:` line alone -- the abandoned one's stays in
  `salvataggio/ricongiungimento-<n>` --; and last it merges the main line where it moved, as
  `sync` does. It takes only the tip its tag
  names, started from the main line, with only the merges a join makes: a join open -- from
  4.16.0 pinned on the main line, or no version that reads, one that resumes `<n>` already, which
  it names --, the tag moved, a merge by hand, a `sync` that merged the copy of the branch another
  clone pushed, the tip landed already, a thread landed since or its branch gone or rewritten,
  each refuses it with nothing created. From that pin the join resumed holds the locks of the one
  saved, in their form: the single lock where that held it; by area, the areas of the branch
  built again -- the locks saved where that writes nothing --, or the single lock where they
  give `tutto`. A lock another join holds stops it, naming that join, with nothing left:
  `join --from <n>` again once that join has landed or been abandoned -- for the single lock,
  once no other join is open --. A number another join took at the same moment stops it the
  same way: `join --from <n>` again, at once. A commit that does not
  apply clean -- a conflict the rules of `sync` leave to a person -- stops it, and nothing is
  opened: it names the commit, the files and the commits of the saved line that wrote them, and
  where those hold an act's cascade or correction it gives
  `join --from <n> --drop-act <ID> --who "<name>"`, which resumes it without that act -- its
  commits skipped, a commit `join: the removal of <ID>` after that of `resumes`, with a `skips:`
  line for each and the parking line, which names `<n>`, in the register `join --drop-act`
  writes it in, read from the commits skipped; an act that shares a commit with another goes
  only with it,
  as with `join --drop-act` --, and where they hold a thread's merge or a correction of its
  text, `join --from <n> --without <thread> --who "<name>"`, which resumes it without that
  thread, as `join --drop` builds a join without one (below), the two in one line where both
  go; else a new join; ask the person which. A thread whose merge request now waits at another
  head, that of a new delivery -- its delivery, read at the head of its branch now, names that
  head of the code --, is merged at the head of its branch now, not at the commit of then: its
  `joined:` line says the new head, which the new review reads whole, and the commits after it
  are made again, a conflict stopping it as above, with the line of
  `join --from <n> --without <thread>`. It is merged there only once what `join` reads before
  a merge passes at that head -- that it is ready; the code of what it delivered, a merge
  request no `merge-request:` line of then names waiting, and a change written closed with no
  line coming in as `--merged` says; the decisions its code rests on, and those a thread that
  stays rests on and it holds; its numbers each reserved for it and none this join's line
  created before its merge; what it brings and what it names of a thread not brought shown
  first --; one that does not stops the resume with nothing opened -- what it built, where a
  number stops it at its merge, removed --, with the same line; a thread that stays resting on
  a decision it does not hold accepted there stops it the same way, with the line without that
  one.
  The numbers do not change between attempts: on the resumed join's branch a number reserved for
  the join it resumes counts as its own, for `BR003` and `renumber`, once the saved tips are
  fetched, which `list` does. Resumed, it has a review of its own: `meetings` and the rehearsal
  again (steps 2 and 3), then the review from a whole pass (step 4), the passes of the abandoned
  join counting for nothing, then as every join; have the work go on in a session started in
  its new worktree. Below 4.16.0 pinned `join --from` refuses, saying to pin it;
- **a thread to take off the join open**, from 4.16.0 pinned on the join's branch, or no version
  that reads -- one that should not land, one whose number is found wrong after its merge, one
  whose change is not `implemented` or whose code rests on a decision the join leaves, one whose
  merge request `--merge` stopped on before any merge, the substance of a review with the passes
  spent --: first, as before an abandon, `git add` the files you created and
  `join --corrections`, then give the person the line
  `python3 "$F/work.py" --root <documentation> join --drop <thread> --who "<name>"`, the option
  repeated for each thread to take off, with `--merged`, `--merged-elsewhere` and
  `--merge-method` as for `join --from`. It refuses, touching nothing -- but the join's branch
  and copy here, made from the remote's where this clone has none --, with no join open or one
  landed, a thread the join has not merged -- one not merged is left out by not naming it --,
  threads named beside it or `--no-threads`, `join --from` beside it, changes not committed, a
  merge, a revert or a cherry-pick in progress, the branch here behind or apart from the
  remote's, and on its tip what `join --from` refuses, for the threads that stay alone. It
  builds the join again before it abandons anything, as `join --from` does: a new branch
  `work/ricongiungimento-<m>` from the commit the join started from, in a worktree beside the
  one open, the merges of the threads that stay made again at the commits of their `joined:`
  lines -- but for one whose merge request now waits at the head of a new delivery, merged at
  the head of its branch now, as `join --from` merges it --, their merge requests asked of the
  forge again, and the rest taken again commit by commit. It leaves out the thread's merge, the
  cascade of each of its acts -- the numbers reserved for its branch or claimed by it --, the
  corrections of its text or of its acts, a
  removal whose `reverts:` lines name only commits left out, and the commit
  `join: the acts of decision`; a correction shared with another owner is left whole, its lines
  back to the text before it, and that owner named. It resolves no conflict: the views in
  conflict are made again, and a commit that does not apply stops it, the join open as it was,
  naming the commit, its title and the commits of the join's line that wrote the files in
  conflict, with the line that takes off too the acts or threads among their owners,
  `join --drop <A> --drop <B> --who "<name>"` for a thread,
  `join --drop <A> --drop-act <ID> --who "<name>"` for an act, which skips that act's commits as
  `join --from <n> --drop-act` does, with its parking line in the register they say. A thread
  that stays whose code rests on a decision a thread taken off holds stops it the same way,
  with the line that takes off both; one that names an element of a thread taken off is said,
  and it goes on. Only once everything applied does it abandon the join, saved in
  `salvataggio/ricongiungimento-<n>` as `--abandon` saves it, and open the one built, with the
  same reservations, and from 4.16.0 pinned on the main line, or no version that reads, its locks
  taken as `join --from` takes them; where another join was opened in between -- from that pin,
  one that took a lock it needs --, it says the join is abandoned and saved and that
  `join --from <n> --without <thread> --who "<name>"` resumes it once it can. It says the
  threads taken off, which keep their branches and claims and wait for a later join -- one whose
  code the forge holds merged stays merged there, and the next join counts it merged --, the
  commits left with their titles, the acts of decision among them, to take again after the new
  review, the shared ones with their other owners, and the ties. The join built has a review of
  its own, as one `join --from` resumed, and `--close` leaves the threads taken off, which its
  merges do not name; have the work go on in a session started in its new worktree.
  `join --from <n> --without <thread> --who "<name>"` does the same for a join already
  abandoned, with `--drop-act` in the same line where an act goes too. Below 4.16.0 pinned -- on
  the join's branch, on the saved tip for `join --from <n> --without` -- both refuse, saying to
  pin it.

`--merge` is the one time anything writes the main line -- and, from 4.13.0, merges the code of
the threads on the forge --, and the person's yes is its gesture. A
join takes longer the more threads it lands: for each it reads the branch and runs the
validator. Changing `.framework/work.yaml` and its roles, giving or taking back a delegation,
adopting a framework version, annotating an expected finding, changing what is under
`.github/`, the workflows among it, and, from 4.18.0, `.framework/consult.yaml`, the commands
`consult` runs on everyone's machine, want `administer`; all but a delegation and `.github/` are
written on the branch of a join, which wants `join` as well, and what is under `.github/` is held
to no branch. The main-line job reports a join that changes any of them but a delegation, signed
by whoever does not hold `administer` -- what is under `.github/` in a copy of `ci/branches.yml`
from 4.16.0 or later, `.framework/consult.yaml` in one from 4.18.0.

**Delegation.** Whoever holds `administer` and will be away gives a delegation, to somebody who
does not hold `join` for the repository: `work.py delegate --to "<name>" --who "<name>"`, which
gives `write`, `implement`, `decide` and `join`, for the repository, until it is taken back with
`work.py revoke --to "<name>" --who "<who holds administer, or the delegate>"`.

**The roles.** Who may do what is the main line's `.framework/work.yaml`
(`references/additive.md`, *Who may do what*): from 4.14.0 pinned, or no version that reads, its
`roles`; without them, `admins` and `deputies` read as the roles the framework brings. Whoever
holds `administer` changes them by asking you -- "sara può decidere le OD", "aggiungi un ruolo di
analista", "marco non fa più ricongiungimenti" --, and no command is there to learn: propose the
line of `work.yaml` that says it -- the role given or taken, its actions, a new role with its
name, its people and its actions, the roles written out in place of `admins` and `deputies` the
first time, with every person keeping what they hold --, and on the yes write it on the branch
of a join they run, the one open or one opened with no thread for it (`join --no-threads`),
committed and landed as the join is -- from 4.16.0 pinned on the main line, or no version that
reads, the one open only where it holds every area: `work.yaml` is the configuration, which a
join by area does not land, and a join with no thread for it declares no area --. Below 4.14.0
pinned `roles` is not read: say so, and that it is written on the join that brings the version,
or after. Asked by somebody who does not hold
`administer`, say who does; by somebody who holds it without `join`, that the join that carries
the line is run by somebody who holds both. Every command reads the roles of the main line, so
they hold once that join lands.

From 4.16.0 pinned, or no version that reads, a role is given on one product alone too, with
`product_roles` (`references/additive.md`, *Roles by product*): "sara fa i ricongiungimenti di
alpha" proposes `product_roles: {alpha: {product-owner: [sara]}}`, under the folder of
`products/` that holds alpha -- not the name its manifest declares, where the two differ --, a
role by its name, of `roles` or built-in, never `administer`. It is written as every line of
`work.yaml`, by whoever holds `administer` on the branch of a join they run, and only once the
copies of the CI are those of 4.16.0: first `ci/branches.yml`, and `ci/refs.yml` with it, are
copied again under `.github/workflows/` by whoever holds `administer`, since a copy before
4.16.0 reads every landing of a join by a role by product as text that reached the main line
outside a join, and opens an issue for it. Before proposing the line read what `doctor` said
of the copies: where it says one differs from the pin's, propose copying it again first. Below
4.16.0 pinned `product_roles` is a `WK001` and gives nothing: say so, and that it is written on
the join that brings the version, or after.

## The hotfix

From 4.12.0 pinned, or no version that reads, for whoever holds `join`: they say "facciamo una
hotfix", and you carry the lightning join, with the commands as for any join
(`cycle`, *A hotfix*, says what a hotfix is and what its code goes through):

1. `join --who "<name>" --no-threads` -- from 4.16.0 pinned on the main line, or no version
   that reads, with `--widen prodotto:<p>` where the change's block of the contribution policy
   goes in `products/<p>/contribution-policy.json`, and one `--widen <area>` more for each
   repository the block names, `prodotto:<q>` for `repository:product:<q>:…` and `piattaforma`
   for `repository:platform:…`, so that the lightning join keeps no other product waiting and
   whoever holds `join` on those areas opens it; where the block goes in the root's
   `.framework/contribution-policy.json`, no `--widen <area>`, and it holds every area
   (*Joins side by side*, above) --; the hotfixes it lists to review in full -- from 4.16.0
   pinned on the main line, or no version that reads, those of its areas -- are not this
   join's, whose one pass reads the hotfix alone: they wait for the next join with the whole
   review, from that pin the next on their areas;
2. in its worktree, the `SIG` in the `LOG` where the signal is not there yet, the `ICG` with its
   true classification and a short `CHG` deriving from the signal, with its three
   sections, `hotfix: true` and its `affects`, each number reserved as you reserve any; where the
   project has a contribution policy, the change's block with its code prefixes, the anchors on
   which the to-do makes other mandates wait; routed `architecture` or `both`, a minimal `DEC` in
   its `derives_from` (`CHG005`);
3. the review, one pass, before anybody decides -- from the plugin of 4.17.0, where whoever runs
   the join corrects the substance it found, one more pass on those corrections alone, the last,
   which fixes nothing: what it finds is read back to them, who approve on it or leave the hotfix
   in draft, and the next join with the whole review reads its `CHG` again, and its delivery
   when it comes (below) --; then the approval, asked and written with the
   views `check` regenerates; then the brief, in the same join, with the rules of `cycle` (Step 6)
   and one pass of review too -- the one exception to the brief of the round after, since a hotfix
   has no thread and cannot wait for one; from 4.13.0 a hotfix's brief rewritten on another
   machine that launches it has one pass as well (below); from 4.14.0 pinned, or no version that
   reads, a choice for the incident its review asks made here and said in the brief, and, where
   the person answered its review, the pass on the answers, before step 4 (*A decision the
   launch waits for*); approval and brief in this one join -- a brief changed after its last pass
   is written again, from 4.13.0 pinned, or no version that reads, in the session of the
   hotfix's parking branch, with one pass, as one written
   on another machine (below), never in a second lightning join; below 4.13.0 pinned, as
   before --;
4. `check`, the `BR` read back and "procedo?", and after the yes `join --finish --who "<name>"
   --review one-pass` and `join --merge`, one after the other, as at step 6 of the join;
5. from 4.13.0 pinned, or no version that reads, once `--merge` has landed the lightning join,
   so that none stays open while the code is written, the launch on the hotfix's brief, proposed as
   for a thread (*A thread with a change, and its code*), to whoever ran the join, who carried
   it, where they hold `implement`, which `join` does not bring -- not the only way: an approved
   hotfix anybody who holds `implement` may launch, below. First its parking branch, from the
   main line `--merge` has just moved: `work.py --root <documentation> open
   --who "<name>" --branch hotfix-<home>-<change>`, with the name the to-do gives beside the
   hotfix, which opens `parcheggio-hotfix-...` and is the claim; where it is there already,
   somebody else took the hotfix, `open` refuses, and you do not launch, and say so. From 4.14.0
   pinned, or no version that reads, a choice for the incident the brief says is written down
   there with the delivery (*A decision the launch waits for*). Under the
   sandbox the session of the lightning join writes in the join's worktree and not in the
   branch's: from `open` on, everything goes on in a session started in the branch's worktree,
   as for a thread, and say so; without it the same session may go on. The launch has `--root`
   on that worktree, and its stops, resumes and delivery go as for a thread, the merge request
   citing the `CHG`. The join's worktree, which `--merge` says to remove, is removed once the
   session started in it is closed, since the guard reads its folder from there: from the
   plugin's 4.17.0 `--merge` keeps it, while that session runs, and says the line.

The next join with the whole review reads its `CHG` again, and its delivery when it comes -- from
4.16.0 pinned on the main line, or no version that reads, the next join with the whole review on
its areas, the areas of the file of its `CHG`, `prodotto:<p>` for one in `products/<p>/changes/`,
read whole by whoever runs that join, even where they ran the lightning join too, as when one
person runs every join --; the brief keeps its one pass, but for the one more on its *Commands*
where the person changes them at the launch proposed and, from 4.14.0 pinned, or no version that
reads, the one on what the person's answers to its review rewrote (`cycle`, Step 6). `join`
lists the `CHG`, from the `Revisione:` line `--finish` writes, until a join signed
`Revisione: completa` lands -- from that
pin, one whose `area:` lines name the hotfix's areas: a join with the whole review on other areas
leaves it listed, and so do `area: tutto` and a landing with no `area:` line --. After the
lightning join a hotfix is no thread to take: the to-do lists it apart, `open` refuses it -- from 4.13.0 naming its parking branch, the claim of whoever launches
its code --, a mandate on the same code prefixes waits for it, and whoever runs the first join
after its code is merged -- from 4.16.0 pinned on the main line, or no version that reads, the
first on its areas -- writes it `implemented` there, at step 5, with the known issues it
repairs; the to-do says the days since each was approved. An objection on a hotfix already in
production is a new `CHG` deriving from it,
never a withdrawal; one whose code will not reach production whoever runs a join withdraws there,
`withdrawn_by` the `DEC` that says so, and the mandates it held stop waiting, the known issues it
repairs threads to take again; its parking branch, which lands only once the code is merged,
never lands, nor the choices for the incident written there: it is deleted
(`git push <remote> --delete <branch>`), and until then the to-do lists it open, its effects
waiting. `hotfix: true` is the join's, written on a join's branch, here or at the first join after
an emergency merge: written or taken off on a thread or a parking line it is a `BR006`, and a
change written there stays a draft a join approves as a mandate.

From 4.13.0 pinned, or no version that reads, the delivery of a hotfix goes on its parking
branch, whoever launched it, in `_filoni/<slug>/consegne/<CHG>/`: `documentazione.md`, the
effects drawn from it as on a thread, `verifica.md`, `mr-link.txt` with the line
`Merge request: <link> @ <commit>`, the merge request opened before on the person's yes, and
`evidenze/`. Before bringing it onto the branch, read the text files `evidenze/` holds -- logs
and outputs enter the history of the documentation, which `--finish` does not take away --: a
file that carries the value of a credential is said to the person, who deletes it or cleans it
in the exchange -- `evidenze/` with it, where it is left empty: git keeps no empty folder,
and `integrate` would find it delivered and not on the branch --, and only then is the delivery
brought onto the branch. An image is not read:
what a screenshot shows enters as it is. Then commit, close the launch with `integrate <CHG>` on
the branch, and push. The branch lands at the first join after its code
is merged -- from 4.16.0 pinned on the main line, or no version that reads, the first on its
areas: those of its `CHG` and of the known issues it repairs, which that join writes, so that a
`KI` of the root's `OPEN.md` makes it a join of the root's too --, whoever runs it -- merged at
another head, its commits read as a thread's --, and until then it waits; there whoever runs it
carries the verification and the link from the delivery folder into the change's §Verification
at step 2, a text the review reads, and writes the change
`implemented` at step 5, with the known issues it repairs. A parking branch named `hotfix-...` is
read as a hotfix's, landing only
with that line: open no other one so, and work on one opened so before the adoption goes on a
parking branch named otherwise.

An approved hotfix, from 4.13.0 pinned, or no version that reads, anybody who holds `implement`
may launch: `open --thread` refuses it and names its parking branch, which you open as above, the
claim, launching from its worktree. Where this machine has no brief of it -- none kept, no copy of
a launch before, nor, below 4.14.0 pinned, one in its exchange --, write it again in that session,
with the rules of `cycle` (Step 6) and one pass of review, as in the lightning join, naming the
`CHG` in that worktree, and keep it for its first call (`code <CHG> --brief <file>`), never writing
it into the exchange by hand. Launched so on another machine, a brief of the lightning join that a
first call wrote into the exchange of whoever ran the lightning join stays there with nothing
delivered, which `EXC002` reports once the hotfix is `implemented`. They close it with
`exchange.py --root <main checkout> integrate <CHG>`, a folder with nothing delivered moving with
`parts: {}`: when `EXC002` reports it so, or before, while the hotfix is `approved`, once the
to-do shows its parking branch taken and this machine has no worktree of that branch beside the
documentation -- somebody else opened it, elsewhere.

With a join already open -- from 4.16.0 pinned on the main line, or no version that reads, only
a join open on the hotfix's areas: where the change's block goes in its product's
`products/<p>/contribution-policy.json`, a join that holds that product, or every area, while
beside a join open on other areas the lightning join, `--widen prodotto:<p>` (step 1), opens on
its own and goes as above; where the block goes in the root's
`.framework/contribution-policy.json`, any join open, since the lightning join then holds every
area, which it takes only with no other join open --: where its whole review is done -- step 4,
the corrections read again included --, the hotfix is written on it, reviewed in one pass on the
hotfix alone, and the join closed at once, `--review one-pass`. Where it is not, the hotfix goes
the way of the next
paragraph; where that way is closed -- a contribution policy for the code with no
`exception_reviewers`, where `no-chg` never passes (`AUT006`) --, say how far the review is, and
whoever runs the join chooses: finish it, where it is near the end, and the hotfix enters there;
or `join --abandon` and the lightning join, the threads staying ready for the join after, what was
rewritten written again.

When nobody who holds `join` can be reached, or the join open -- from 4.16.0 pinned on the main
line, or no version that reads, the join open on its areas -- is not reviewed whole, the code goes
with `no-chg: hotfix <reference>` in its merge request; below 4.13.0 pinned, at the first join
whoever runs it writes, at step 2, the `SIG`, the `ICG` and a `CHG` with `hotfix: true` that says
it was authorized after, approved and written `implemented` at step 5. From 4.13.0 pinned, or no
version that reads, it is launched too, by whoever implements it, from the documentation: first
its parking branch, `open --who "<name>" --branch hotfix-<reference>`, the reference in lower case
and dashes, pushed empty, its claim; from that branch the number of its `CHG` reserved, as any
number is, which its brief -- one with no `CHG`: the reference, what breaks, the guardrails, the
delivery (`cycle`, *A hotfix*), reviewed in one pass -- names, and its folder in the exchange
carries; then the first
call from that worktree, `code <CHG> --repo <code repository> --no-chg "hotfix <reference>"`,
and the rest as above, the merge request saying `no-chg: hotfix <reference>`. The delivery goes
on that branch as above, and the `CHG` is written by the join that brings the branch in, once its
code is merged -- not the first join after the merge: a branch late, the `CHG` waits for it --:
at step 2 the `SIG`, the `ICG` and the `CHG` with the number reserved, `hotfix: true` and that it
was authorized after, before the effects the branch brings, approved and written `implemented`
at step 5. Until then `EXC001` says the folder of a `CHG` the documentation does not declare yet,
a warning.

## With the sandbox

`references/workstation.md` gives the recommended configuration of the Bash sandbox and says which
commands of this skill do not succeed under it. Those stay the person's to run: say the command,
and do not retry it outside the sandbox. From 4.13.0 pinned, or no version that reads, a third
entry of `excludedCommands`, `python3 *exchange.py* code *`, lets every call of `code` out -- the
first, which creates the worktree beside the code repository, `--join-base` with it, `--launch`,
`--resume` and `--status` --, each run alone with the absolute path written out, as `reserve`
and `renumber` are; where it is missing, give the line to paste. The commands around it stay
the documentation session's, in view, and under the sandbox the person's, given as lines to
paste, since they write in the code's worktree or reach the network: the push of the branch and
of the code session's commits, the merge request, the preparation of the worktree, the join of
the two sides of a branch and each `git rebase --continue`, its abort, the regeneration of the
files the brief says are generated, the return to the remote, the commit that concludes a merge
of the base and its push.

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
