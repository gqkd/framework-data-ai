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
  protocol.ext.allow=never` -- from the plugin's 4.24.0 with the `-c filter.<driver>.…` that turn
  that repository's content filters off, the prefix copied from a line `code` printed for that
  worktree, never typed again -- `status --short --ignore-submodules=all`, which enters no
  repository the code session nested in it, and the same `diff --no-ext-diff --no-textconv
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
protocol.ext.allow=never`, and a diff `--no-ext-diff --no-textconv`, as the stops print them --
from the plugin's 4.24.0 with the `-c filter.<driver>.…` they print too, which turn the
repository's content filters off --: a hook, an fsmonitor or a filter the code session wrote in
its repository, or a remote's command, would otherwise run with the person's whole access. The
project's hooks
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
  tell it the same way. A sandbox weaker in the organisation's settings -- before the plugin's
  4.22.2, their own or the project's as the base has it too -- is the first call's notice alone,
  said as a fact. A first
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
