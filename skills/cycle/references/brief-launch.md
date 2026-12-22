## Step 6 · The agent brief: the launch, its stops and the delivery

**The launch**, where the project pins 4.13.0 or later, or no version that reads. Every code
session starts from a documentation session, which launches it, answers what is its to answer
and never approves by itself: nobody opens Claude in the code repository. Once the brief of an
approved change is written and reviewed, propose the launch, on the machine where the code is
written: the code repository, proposed among the folders beside the documentation that are git
repositories and asked at the first launch of each change -- later calls read it from the launch
file --; the code session's worktree, `<repository>-<id>` beside it, on its branch -- the
thread's in the additive mode, the hotfix's parking branch, `<id>` outside the mode --, from the
remote's default branch, or another start the person names, such as a hotfix's production branch,
the project's process (`--base`); and the brief's *Commands* -- the tests the launch grants, the
preparation, the files generated and those linked --, for the person to confirm, as *The commands*
says. Then ask "lancio?": the person's yes is the gesture. `references/contributions.md`,
*The exchange between sessions*, says the rest; in short, with
`F="${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts"` and `--root` on the documentation's checkout,
or, in the additive mode, the worktree of the thread or of the hotfix's parking branch:

1. `python3 "$F/exchange.py" --root <documentation> code <CHG> --repo <code repository>` creates
   the worktree, its branch and the linked files, writes the brief kept into the delivery folder
   and keeps its copy -- a brief not kept yet goes with `--brief <file>` --, and stops. It says how
   the branch stands against its remote -- brought forward where the remote is ahead, or diverged,
   with both sides and the two commands, join them by a rebase or keep the remote, for the person
   to choose -- and how far it is behind its base, which `--join-base` joins on the person's yes.
2. Run, in view, the commands its last lines list -- the push of the branch, the preparation
   the brief names --, each on the yes where it says so. A preparation that fails is said, and
   stops the launch, unless a rebase or a merge of the base is in progress.
3. `code <CHG> --launch`, in the background. The code session runs on the person's subscription
   only: a setting of Claude Code's that gives it a key or another provider is refused, with its
   file and line, and one its first event shows stops it on `account`. From the plugin's 4.22.2 it
   runs apart from the person's own Claude Code -- none of their plugins, hooks, MCP servers,
   allow rules or memory, no web -- under the sandbox the launch passes, which reaches only the
   hosts the code repository's settings allow: a `test:` that needs another host fails, and the
   host goes in the code repository's `.claude/settings.json` on the base. On Linux and WSL2 it
   refuses without `bubblewrap` and `socat` (`references/workstation.md`). From the plugin's
   4.23.0 it is launched from Claude Code or from Codex's TUI, `bubblewrap` and `socat` needed
   there too, and never from pi, nor under `codex exec` while Codex's sandbox is on: in Codex each
   call of `code` leaves Codex's sandbox on a request the person approves in the window, never by
   its automatic reviewer, which
   makes `code` refuse, nor by «don't ask again». The launch takes the names of the harness that
   launches it out of the code session's environment (`references/contributions.md`, *From
   Codex*).
4. Each run ends on a stop, said in a few lines, which you tell in plain words. `negata`: "the code
   session asks to run `<command>`, because <its why>: approve?" -- for a commit, below the
   plugin's 4.17.0, and from it the commit of a step of a rebase or of a merge of the base, with
   `git -C <worktree> -c core.hooksPath=/dev/null -c core.fsmonitor=false
   -c protocol.ext.allow=never` -- from the plugin's 4.24.0 with the `-c filter.<driver>.…` that
   turn that repository's content filters off: the prefix copied from a line `code` printed for
   that worktree, never typed again -- `status --short --ignore-submodules=all`, which enters no
   repository the code session nested in it, and the same
   `diff --no-ext-diff --no-textconv --cached --stat` beside: that `git -C` is your own reading of
   the worktree from outside it, beside the question, a defence outside the sandbox
   (`references/workstation.md`), and never a form to pass to the code session, whose rules match
   the commands it runs from its worktree --; on the yes, each rule the stop proposes that the
   person approves, whole, in a file of your scratchpad, `--resume --allow <file>`, from the
   plugin's 4.17.0 for the rest of the launch -- before, for that run only --, with `--reply
   <file>` beside where the same stop asked a question too; a read that writes a file -- `git
   log --output`, the validator's `--emit-index` -- is never granted, and has no rule, nor, from
   the plugin's 4.17.0, a command over several lines, which the stop asks written on one line. From
   that version the launch grants the commit with its message in `.messaggio-commit` of the
   delivery folder, `git commit -F <folder>/.messaggio-commit`, `ls`, `grep` and `cat`, and the
   validator of a copy of the framework the brief names at the version pinned, outside where the
   code session writes or may; the first prompt lists them, and no rule is proposed for git beyond
   them. A `git rebase --continue`, or the commit
   that concludes a merge of the base and its push, at once, is yours to run on the yes, in view,
   as the stop says, and then `--resume` with nothing; a push or a merge request is never the code
   session's, and no question; a block of the framework's guard is approved by no rule. `account`:
   a limit or a credential of the account, said; resume when it allows, or, on the person's yes,
   from the plugin's 4.17.0, with another Claude Code of theirs, `--resume --claude <executable>
   --claude-config <the folder of its settings>`, which the launch checks as its own, refusing
   settings that differ from the person's on a key of what the code session may do. `domanda`: where the
   documentation has the answer, give it yourself, with the file and the section it comes from, and
   tell the person what was asked and what you answered; where it is not written, or is a decision,
   ask the person, and a new decision goes its way in the documentation (`requirement`, `resolve`);
   the answer in a file, `--resume --reply <file>`. `fine`: the code session's answer, said; a step
   of network its sandbox stopped is a command you give the person; a hook of the person's that
   stopped the prompt, or a subagent still running at the stop, which the stop says (plugin's
   4.16.1), is no delivery: on the yes, `--resume`. `--status` says whether it runs
   and where it stopped, from any documentation session of the machine. Said besides, as facts: the
   brief put back from its copy, with its lines (*The commands*); an `ALARM` -- the launch file,
   the worktree's git files, the delivery folder or what Claude Code loads from the worktree found
   changed during the launch --, which stops it, and a new launch, the first call, starts again
   from the copy -- what Claude Code loads from the worktree changed between two commands of the
   launch is an incident: `code` names the files and the keys, the person looks at them and
   removes them before the new first call, which puts the two settings files back whole to the
   base's version, or sets one aside where the base has none, by itself and goes on, as it may
   with no alarm before, and takes the rest as it finds it; `FRAMEWORK_DATA_AI_*` in their `env`
   refused always; the sandbox weaker in the organisation's settings -- before the plugin's
   4.22.2, the person's or the project's as the base has it too --, the notice alone --; a resume refused because processes of the last run still run, made again, and
   refused again, a new launch, whose first call names those it could not stop; which brief the
   first call took after the yes -- given, kept with its day, found in the delivery folder below
   4.14.0 pinned, or the copy --, relayed as a fact.
5. `consegna`, the delivery: push the code session's commits and open the merge request with
   the text of `mr.md`, on the person's yes -- `gh pr create` on GitHub; on another forge, which
   nothing here calls, the person opens it with that text and gives you its link --, and write
   the link in `mr-link.txt`. A push refused because the remote moved does not close the
   launch: say it, open nothing and bring nothing in; a new launch makes the delivery again,
   verified on the branch brought up to date. Then bring the delivery in, and first, where it
   holds `evidenze/scelte-di-codice.md`, the choices the code session took in the documentation's
   name, read it and put each to the person before anything the delivery brings is written
   (`references/contributions.md`, *The delivery, file by file*): on a thread as
   `contribute` says (*What a code session delivered*), on a hotfix's parking branch as *A
   hotfix* says; outside the additive mode, what `documentazione.md` proposes written into the
   documents by the rules of `requirement`, and `verifica.md` into the change's §Verification,
   with the line `Merge request: <link> @ <commit>`, the link of `mr-link.txt` and the commit
   the head of the code's branch is at then. Commit, and `integrate <CHG>`, which closes the
   launch. A change asked after -- what the review of the merge request asks, say -- is a new
   launch on the same branch: the brief with what to change and why at its end, reviewed, kept or
   given with `--brief` to the first call; a new launch with no change of the brief -- to bring
   the code up to its base -- starts from the copy by itself. From 4.17.0 pinned, or no version that reads, a brief changed after its launch --
   what to change asked after it, for a new launch on the same branch -- has a review of the parts
   changed alone, as its answers do (Step 6, *The answers to its review*): relaunch the reviser
   with each part you changed, as it was -- in `lanciato.md`, the brief the last launch ran on,
   beside the copy `--status` names, or in that copy for a launch made with a plugin before
   4.17.0 -- and as it is, with its line; one of the brief's passes where one is left, one more
   where they are spent or the log of its passes is gone, a command among them with the pass of
   *The commands*. The first call then says the parts it finds changed against `lanciato.md`, a
   check on what the review read: one it names that the review did not read is reviewed the same
   way before `--launch`; with no `lanciato.md` it says none, and your list stands. The first
   prompt of the new launch names them to the code session first. Below 4.17.0 pinned, the brief
   changed is reviewed whole. A launch made with a plugin before
   4.14.0 has no copy: below 4.14.0 pinned, the brief goes back in `in-arrivo/<CHG>/` first; from
   4.14.0 pinned, or no version that reads, it is written in a file of your session, reviewed
   whole, and given with `--brief`.

With the sandbox, every call of `code` leaves it where the settings let it out, by the third
entry of `sandbox.excludedCommands`, `python3 *exchange.py* code *` (`references/workstation.md`):
run each alone, with the absolute path `$F` holds written out, and nothing around it; where the
entry is missing, give the person the line to paste in a terminal of theirs, which from the
plugin's 4.23.0 begins `FRAMEWORK_DATA_AI_HARNESS=claude-code python3 ...`: a terminal carries no
harness's sign, and with none `code` launches nothing. The push,
the preparation, the rebase and each step of it stay inside, and where the sandbox stops one,
give the person the command and do not retry it outside. Every git command in the code's
worktree, yours or the person's, carries `-c core.hooksPath=/dev/null -c core.fsmonitor=false
-c protocol.ext.allow=never`, and a diff `--no-ext-diff --no-textconv`, as the stops print them,
from the plugin's 4.24.0 with the `-c filter.<driver>.…` that turn the content filters off: a
hook or a filter the code session wrote there would run with the person's whole access. Below
4.13.0 pinned nothing is launched: the brief goes as before, and the person opens the code session. From 4.13.0, where
it does not launch, say why, and do not propose opening it by hand: without `claude` on the
`PATH` -- the desktop app or the extension alone --, the launch wants the CLI, and
`work.py doctor` says what this machine has and how to add it; without an exchange declared, as
above; a code repository outside the folder that holds the documentation and the exchange, which
the launch refuses; Windows outside WSL, which `code` refuses; from the plugin's 4.23.0 a
session of pi, or of a harness the framework does not recognise, and a Codex whose
`approvals_reviewer` is not the person, which it refuses too; under `codex exec`, where Codex
refuses every request to leave its sandbox.

**"Implementa il CHG-021"** -- "voglio implementare il CHG", "vai pure e implementa" -- in a
documentation session, at any version: a change not `approved` goes through its approval first
(Step 4); an approved one goes to its launch -- below 4.13.0 pinned, to its brief, as before, for
the person to hand over; one with no code to change has no code session, and on a thread is
written `implemented` there as before (`contribute`, *When the thread is done*). With its brief
reviewed and kept, or the copy of an earlier launch, propose the launch on it; without, write it
by this step, with its review, keep it, then propose the launch. In a session that is
not a documentation one -- the code session itself, which loads this plugin, or one opened in
the code repository -- launch nothing and write no brief: the code session is already there,
and `code` wants `--root` on the documentation. In the additive mode the thread comes first:
whoever implements a change holds its thread, and this skill does not open it -- `contribute`
does (*Taking a thread*), where nobody holds it. Where the person holds it, start from its
worktree. The brief is written there, with the path of the `CHG` there and its review, and the
launch leaves from that worktree, `--root` on it. Where `open --thread` refuses -- a mandate
that waits, a thread in somebody else's hands, a person who does not hold `implement` --, launch
nothing, and say why. An approved hotfix has no thread: anybody who holds `implement` launches
it from its parking branch (*A hotfix*, Step 4).

Two levels of evaluation exist and merging them is a costly mistake. **Task acceptance** is
`CHG §how-we-know-it-worked` plus the validator plus the project's tests: did this change
get done correctly. **Product evaluation** is `EVR` against `EVP` at the release gate: is
the product good enough to ship. An agent that thinks passing the model eval means the task
is done, or a release gate that fires on every micro-task, is the result of collapsing them.
They meet at exactly one point, already written in `AGENTS.md`: touching an AI component
requires a new `EVR`.
