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
