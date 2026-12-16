## The join: step 4, the review by commits and what is taken off, and step 5, the acts of decision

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
