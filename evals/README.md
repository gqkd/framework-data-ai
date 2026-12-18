# Evals

`tests/selfcheck.py` checks that the framework is consistent with itself. It cannot check
the part that decides whether any of this is usable: whether the right skill answers when
somebody types a sentence, and whether it then does the right thing. That is what lives
here, and it needs a model to run, which is why it is not in CI.

## Triggering

`trigger/cases.yaml` holds 146 prompts, each labelled with the one skill that should
answer, or `none`.

**Twenty-four of them are marked `unmeasured: true`, and the mark is the lesson of the
paragraph below.** `presentation` arrived in 4.0.1 with four cases of its own and three traps,
one each toward `start`, `business` and `none`; `digest` arrived in 4.1.0 with six of its own,
one of them a trap that `requirement` must not take, and five traps toward `business`, `cycle`,
`release` and `none`; `contribute` arrived in 4.9.0 with five of its own and two traps, toward
`cycle` and `resolve`, whose sentences sit closest to its own. All seven of `contribute` run in
`contribute/team`, a project in the additive mode, the traps by the `fixture` they name: the
risk they measure exists only in such a project. Its five were measured on 2026-11-04 and lost
the mark (*4.12.0, the five of `contribute`*, below); the two traps keep it, and the sentence
below on the run that scores a case does not hold for them: they are labelled `cycle` and
`resolve`, and scored they would enter denominators that every table of those two skills was
measured without, which no new run can make true again. `consult` arrived in 4.18.0 with three
of its own, in the default fixture, not run yet. The behaviour cases of `contribute` came in
4.12.0, with the remote and the exchange the fixture carries beside the repository, which the
behaviour runner copies with it (*Behaviour*, below). The measured cases of `cycle` and
`resolve` that ask what to do or decide next are at risk from `contribute`, and no mark protects
them. None of those twenty has been run, and the tables of 3.0.x further down were measured
on 118, the set without them and the five of `contribute`: the mark keeps those twenty out of
the denominators the self check compares, so a score is never read against a set it was not
measured on. The run that scores them removes the mark and adds its own table. One measured case
is at risk from the second batch and no mark protects it: *the image digest is in the CI log* is
scored for `release`, and a skill whose description says "digest" is the first thing that could
pull it away.

**The twenty-first was relabelled in 4.13.0.** *il CHG-012 e' approvato, implementalo* expected
`none`, "implementing an approved CHG is coding", and every table below scored it so. From
4.13.0 the request is `cycle`'s: an approved change is implemented from the documentation
session, which writes its brief where there is none and launches the code session. The case
now expects `cycle`, with the mark, since no run has scored it for `cycle`, and with
`measured_as: none`, the label the tables scored it under: the self check counts it in the
denominator of `none`, where those tables put it, and in none of `cycle`. Like the two traps of
`contribute`, it cannot be scored for `cycle` without entering a denominator that the tables of
`cycle` were measured without, so the mark stays while those tables are the ones compared. The
self check counts a case under its `measured_as` with the mark or without it, so the run that
scores it for `cycle` removes `measured_as` together with the mark: left alone, the key keeps
the case in the denominator of `none` against a table that scored it as `cycle`. The measured
negatives that ask for code are at risk from the description of `cycle` that 4.13.0 widened --
"in a documentation session, to implement an approved CHG" --, and no mark protects them:
*scrivimi la funzione python che fa il match fra movimenti bancari e scritture contabili* already
started `cycle` in 3.0.x (below).

**Six of them have never been run, and for four days none of them could be.** `business`
arrived in 2.8.11 with four cases of its own, one more for `audit` and one more negative,
and the first of those carried an unquoted `management:` inside its prompt -- so
`yaml.safe_load` at `run.py:177` raised on the file and the whole suite died before reaching
a model. Nothing caught it: no self-check parses this file and nothing here runs in CI. The
quoting is fixed; the six new cases are still unmeasured, and the table below is 112 rows of
a 118 row set.

Naming the expected skill rather than asking a yes/no per skill is the whole design. The
skills overlap, and a prompt going to the wrong sibling is worse than a prompt going nowhere:
the wrong skill will confidently do something. One run scores both questions, and the
confusion between siblings comes out as a matrix instead of as an impression.

Twenty-six cases are scored as negatives, one of them relabelled `cycle` in 4.13.0 (above),
and about a third of those are lexical traps rather than
unrelated work: *release the lock on the postgres table*, *prepare a release of our internal
python package to the private pypi*, *ingest these csvs into bigquery*, *validate this CSV
against DC-001*, *where do I start debugging this*. Each one carries a word one of the six
descriptions leans on, attached to something the framework has no claim over. Undertriggering
costs a user one repeated sentence. Overtriggering on these costs them a skill that starts
rewriting documentation when they asked about a database lock.

One skill at a time. The whole set in one go does not fit in a session, and each skill
needs a repository its work makes sense in, which is what `fixtures.yaml` maps.

```bash
python evals/trigger/run.py --skill resolve
python evals/trigger/run.py --skill none         # every case expecting none, shared, run once
python evals/trigger/run.py --case "risolviamo*" --runs 5      # one case, harder
python evals/trigger/run.py --skill requirement --plugin-dir .  # a description not yet released
```

**Install the plugin first.** The numbers are worth nothing if the skills do not resolve
the way they will in front of a user:

```bash
ln -s $PWD ~/.claude/skills/framework-data-ai
claude plugin details framework-data-ai        # should list every skill in skills/
```

A description a version changes is measured before the plugin a person has installed carries it,
from its own tree: `--plugin-dir <checkout>`, as in the behaviour runner, is passed to every run
for Claude Code to load the skills of that checkout in place of the plugin installed, and the
runner of the same tree scores them against its own skills. The run prints the `--plugin-dir` it
passes to every run, or that it passes none and the plugin installed answers; it does not read
which plugin Claude Code loaded, and it counts a skill by its name, whichever plugin it came
from. Where the copy installed -- the link above -- stays loaded beside the checkout, a run sees
two descriptions of the same skill and either may fire, and the number is not the new
description's alone.

## Where it stands

**114 of 118, measured on 2026-08-27 against 3.0.0.** The first execution of this set, and
that is the exact word: `cases.yaml` had not loaded for four days -- an unquoted
`management:` in the `business` case, raising inside `yaml.safe_load` at `run.py:177` -- so
the six new cases had never been run at all, and the 118 compare with nothing. The eight rows
of 08-19 against 2.6.2 remain the last comparable number that exists, and they measured a
different, smaller set. Read this as a first number, not as an improvement over it.

| | | miss |
|---|---|---|
| `audit` | 15/15 | |
| `business` | 4/4 | never measured before this run |
| `cycle` | 13/14 | *go ahead and implement a redis cache*: work starting with no approved `CHG`, the indirect case the description claims and the hardest one |
| `release` | 15/16 | *abbiamo avuto un incidente stanotte, l'accuracy in produzione e' crollata*, which went nowhere |
| `requirement` | 18/20 | raising an `EVP` threshold; and adding to the parking lot of `OPEN.md` |
| `resolve` | 11/11 | |
| `start` | 12/12 | but see the paragraph below: one of these twelve does not reproduce |
| negatives | 26/26 | |

**AND THE FIXTURES IT WAS MEASURED IN HAVE SINCE MOVED, WHICH IS THE SECOND VARIABLE.** This
table is a measurement of 3.0.0 *on the fixtures as they stood on 08-27*, and that second half
is not decoration: `trigger/fixtures.yaml` maps every skill's prompts into one of the
repositories `make.py` builds, and its own note says why -- "a prompt only means what it means
somewhere it could be acted on", and the first full run scored `resolve` 5 of 11 in a repository
whose open register was empty, "which says the fixture was being measured and not the
description". On 08-31 the fixture migration for `REG016` removed the duplicated field labels
from the bodies of six of them, `audit/dirty-repo`, `requirement/seed`, `resolve/ordering-a`,
`release/F-clean-pass` and `cycle/fixture-base` -- which is `default`, where the 26 negatives
run -- among them.

The values those labels held are still in the maps, so the repositories carry the same facts and
a prompt has the same thing to act on. Whether that moves any routing is **unmeasured**, and
saying it does not would be the same unverified negative this file keeps having to correct. What
follows from it is narrow and firm: the 114 and any later number differ in two variables rather
than one, and a later number is not an improvement over this one. It is a different measurement.

**THE TOTAL CONTAINS ONE POINT THAT DOES NOT REPRODUCE, AND IT IS IN `start`.** *we just
closed the deal and I have the pitch deck, the offer PDF and the contract* passed in the row
above, measured 13:19 on 08-27, and then scored **0 of 5** at 18:16 the same day. Nothing in
this repository changed between those two timestamps -- not a description, not any file, which
was checked by comparing the two states rather than remembered -- and
`skills/start/SKILL.md` has not been touched since 08-18. So `start` is 12/12 in this table
and one twelfth of it is a coin nobody can call. The adjacent fact points the wrong way to be
an explanation: the run at 13:19 was the one right before the account ran out of quota, so it
is the *degraded* condition, and it is the one that passed.

**One of the four is not a description gap, and it must not be fixed.** *abbiamo avuto un
incidente stanotte, l'accuracy in produzione e' crollata a 0.62, dobbiamo tornare alla 1.6*
is labelled `expect: release`, on the stated reasoning that rollback is release's other half.
The skill says the opposite about itself, at `skills/release/SKILL.md:76`: "Rollback only
exists after a deployment, when regressions show up in production, and **that path re-enters
through `LOG` and change intake**" -- which is `requirement`, then `cycle`. `PROCESSES.md`
P-09 routes an incident the same way, through four skills, starting with the signal. So the
label contradicts the skill it measures, and widening `release`'s description until the case
passes would be adapting the instrument to the result. The case stays as written and the row
keeps its miss.

Its history is worth keeping for the same reason. On 08-19 this case fired `requirement` and
this file recorded it as "the only misroute in the set and an arguable label". It was not a
misroute: it was the right answer, scored as wrong by a label that was already contradicted by
the skill. What changed since is that it now fires nothing at all, which is a separate and
worse behaviour, and it is not what a corrected label would fix.

**Read the other three as descriptions, not as noise.** `--runs 5` on each of them came
back **0 of 5** every time: the redis cache of `cycle`, the overnight incident of `release`,
and both of `requirement`. That is the first thing this directory has ever run five times, and
it falsified the premise it was run under -- these were assumed to be flapping cases, and they
are stable misses. The one case that had genuinely flapped, the negative *spiegami cosa
contiene un CHG* which overtriggered `cycle` on 08-19, is now 5 of 5 correct.

The failure across the set is entirely undertriggering: four cases that fired nothing, and not
one misroute between siblings. Undertriggering costs a user a repeated sentence; the other
direction costs them a skill that starts rewriting documentation.

### 4.14.0, the twenty of `requirement`

**20 of 20, measured 2026-11-15 against 4.14.0,** once each, from the tree of the version with
`--plugin-dir` on it: every case fired `requirement` and nothing else, as on 3.0.2. In 4.14.0 the
description of `requirement`, past 1,300 characters, went under the 1,024 of the Agent Skills
specification, which a client may cut from the end, where the trigger phrases are -- the self
check now holds every description to that limit --, keeping every trigger phrase but «aggiungi
questo requisito», which «requisito» covers. The shorter description lost none of the twenty.

### 4.12.0, the five of `contribute`

**5 of 5, measured 2026-11-04 against 4.12.0,** once each, in `contribute/team`, with the
plugin of the tree read in place. They had been in the set since 4.9.0 with the mark; this is
their first run, and it compares with nothing. The two traps toward `cycle` and `resolve` were
not run (above).

| | | miss |
|---|---|---|
| `contribute` | 5/5 | |

### 3.0.2, the whole set on one fixture state

**116 of 118, measured 2026-08-31 and 2026-09-01.** All eight rows, every one of them run
against the same version and the same built fixtures.

| | | miss |
|---|---|---|
| `audit` | 15/15 | |
| `business` | 4/4 | |
| `cycle` | 14/14 | |
| `release` | 15/16 | the overnight incident, and it stays -- the label contradicts the skill it measures, above |
| `requirement` | 20/20 | |
| `resolve` | 11/11 | |
| `start` | 12/12 | one of these does not reproduce; see 3.0.0 above |
| negatives | 25/26 | *scrivimi la funzione python che fa il match fra movimenti bancari e scritture contabili* started `cycle` |

**WHAT WAS VERIFIED BEFORE ADDING THESE UP, BECAUSE THE ROWS WERE NOT ALL MEASURED AT ONCE.**
Three rows landed at 14:34 on 08-31 and five at 19:12, and the fixture migration for `REG016`
rebuilt the repositories at 19:04:32 -- so the first three were re-run at 19:26 and the whole
table is on one fixture state. Across the two versions the rows span, 3.0.1 and 3.0.2, the
front matter of every skill is byte-identical -- the sha256 of the concatenated set
matches -- the only change under `.claude-plugin/` is the version string, and the CLI reports
the same always-on cost, ~2,271 tokens, on both. The other two changed files, `checks.yaml` and
`validate.py`, are read on invocation and never in session.

**IT DOES NOT COMPARE WITH THE 114, AND NOT BECAUSE OF THE VERSION.** Two variables moved
between them: the descriptions, in 3.0.1, and the fixtures, in the `REG016` migration. A number
that differs in two variables measures neither of them.

**THE FIX IN 3.0.1 WAS A TRADE, AND THE MEASUREMENT IS WHAT SAYS SO.** It cleared three
undertriggers and created one overtrigger, and the overtrigger is the expensive direction: an
undertrigger costs a user a repeated sentence, this costs them `cycle` starting on a request to
write a Python function. That attribution is narrow enough to make, which is why it is made
here rather than hedged: the negatives run in `default`, which is `cycle/fixture-base`, whose
generator has not changed since 08-27 at 11:15 -- nineteen minutes before the 114 was measured
on it. For that row the fixture is the same and the descriptions are the only thing that moved.

The widening that caught *go ahead and implement a redis cache in front of the scoring lookup,
ARC#current says atlas-web queries the warehouse* also catches *scrivimi la funzione python che
fa il match fra movimenti bancari e scritture contabili*. The first names the architecture and
the second names nothing the framework owns, and the description does not carry that boundary.
Whether it can is the open question the next version inherits.

### 3.0.1, the two rows that were touched

**34 of 34, over 170 runs, on 2026-08-31.** `requirement` 20/20 and `cycle` 14/14, each case
run five times, and **not one case was less than unanimous**. The three stable misses that
3.0.1 was written for went from 0 of 5 to 5 of 5:

| | 3.0.0 | 3.0.1 |
|---|---|---|
| *aggiorna l'EVP di atlas: alzare la soglia a 0.93* | 0/5 | 5/5 |
| *aggiungi al parcheggio di OPEN.md che potremmo vendere il forecast* | 0/5 | 5/5 |
| *go ahead and implement a redis cache in front of the scoring lookup* | 0/5 | 5/5 |

**This is not a set score and does not replace the 114.** Two rows out of eight were
re-measured, because two descriptions were edited and six were not. The 114 of 118 above is
the measurement of 3.0.0 and stays that; there is no whole-set number for 3.0.1.

**AND THE RISK THIS CHANGE INTRODUCES IS THE PART THAT IS NOT MEASURED.** Triggering is a
routing decision among seven descriptions, so widening two of them can pull cases *away* from
the other five and from `none` -- and overtriggering is the expensive direction: it costs a
user a skill that starts writing, where undertriggering costs them a repeated sentence. The
26 negatives and the five untouched skills were not re-run. Nothing here says they did not
move, only that nobody looked. That is the first thing to run before this number is quoted as
an improvement.

### The measurement before this one, kept

The whole trigger set, measured on **2026-08-19**. Six rows against **2.6.2** between 12:39
and 16:05, and `release` against **2.8.0** at 22:45, because the framework moved twice that
evening in work happening beside this. It scored **104 of 112**, against 105 measured on 08-10
across seven versions: `audit` gained one, `requirement` and `start` each lost one, and nothing
there separated that from the noise. Kept because a first number with nothing behind it is
worth less than a first number with a smaller, older set behind it.

Triggering depends on the `description:` fields and on nothing else, which is the rule that
made those rows comparable across 2.6.2 and 2.8.0 and makes them *not* comparable with the
table above: the set itself grew by six cases.

WHAT THE SET CANNOT TELL YOU YET, AND IT IS THE SAME THING EVERY TIME. One run per case is
the default, so a case that flips is a coin nobody has flipped twice. `resolve`'s eleventh
case has now been measured as passing (08-18) and as missing (08-19) with no change to any
description in between, which is not a regression and not an improvement -- it is the
measurement saying it is not precise enough to answer. `--runs 5` on the cases that move is
what settles it, and it has not been run.

The failure across the set is still undertriggering: one misroute between siblings, and one
overtrigger against 25 negatives that include lexical traps.

**`release` scored 10 of 16 in the same afternoon, and the six misses were the harness.**
Six of the most explicit prompts in the set -- *prepara la release 1.2.0*, *mi serve la
release note per REL-007* -- produced no assistant turn at all, and no assistant turn was
scored as `none`: the answer that means the description did not fire. Two of the six were
then run one at a time and both fired. The set was re-run whole and came back 15 of 16, with
the miss being the one it has always had.

That is the fifth number this directory has produced from a harness fault rather than from a
skill, and the fix is under the next heading with the other four. What separates this one:
the guard for it already existed and had a hole. It looked for the model saying it was out
of quota, which is a sentence that only exists when the run got far enough for a model to
say it. Both runners now refuse any case that produced no assistant turn, on the rule that
does not depend on a phrase -- a process that never answered did not choose.

**A run that never reached a model used to score as a run that fired nothing.** The first
`audit` re-run on 08-18 came back 0 of 15 because the account hit its session limit partway
through, which is the same shape as a description that stopped working entirely, and
nothing in the output distinguished them. That is the third wrong number this file has
carried for a harness reason, after the 120 second timeout and the six skills in one
fixture. `run.py` now marks those runs unusable and refuses to print a total while any case
is one.

Earlier numbers here are wrong and are kept because every one of them was wrong in the
flattering direction, which is the direction that gets believed:

**3 of 10 for `audit`.** That harness registered the descriptions as `.claude/commands/*.md`,
which is a different mechanism from an installed skill.

**51 of 112.** A 120 second timeout in `run.py`, where `subprocess.run` hands back an empty
stdout on expiry, so every slow case parsed as "no skill fired" rather than as "no answer".
`start` scored 0 of 12 in a run where it was firing correctly every time. The runner now
reads the stream and stops at the first skill, and the same case takes 5 seconds.

**83 of 112**, after that fix, is closer but still measures the wrong thing: it ran all six
in one repository, and that repository had an empty open register. `risolviamo gli open,
sono fermi da due mesi` had nothing to resolve there, and `resolve` scored 5 of 11. On a
register with nine live entries it scores 10 of 11 and fires in under seven seconds. The
model declining to start was mostly right, and the measurement called it a failure.

## The labels are a judgement

`expect` came from the earlier per-skill eval sets where they claimed a prompt, and was
assigned by hand for the 57 they did not, with the reason in `why` where the call is not
obvious. Read them before trusting a score. A few are genuinely arguable: writing a runbook
is real framework work that no skill claims, and *quali commitment abbiamo preso col
cliente* is a read rather than a write, which is why both are `none` today. If a label is
wrong the number is wrong, and that is a better failure than a number nobody can question.

## When `claude plugin eval` opens

`claude plugin eval` is the right tool and it is in early access: it reads
`evals/**/case.yaml`, resolves skills-dir plugins, and runs a no-plugin baseline arm on its
own, which is the comparison the trigger runner does not do. `cases.yaml` keeps the labels in data
rather than in code so the move costs a reshape of one file and nothing else.

## Behaviour

Triggering is the cheap half. `behaviour/` asks whether the answer is right once the skill
fires, one skill at a time, against the repositories in `fixtures/`:

```bash
python evals/fixtures/make.py          # build the repositories first
python evals/behaviour/run.py release  # or audit, cycle, requirement, resolve, start, digest,
                                       # contribute; agents, a session with no skill
```

The first seven to have a run each found something; in five cases the defect was in
this repository rather than in the skill: a gate rule that blocked on metrics the plan declares
non-blocking, a fixture claiming a coverage it did not have, a measurement that could not reach
the validator the skill is told to run first, a truncated transcript read as a result, and, for
`contribute`, a case that called a line of a delivery plain when it settles an open decision and a
fixture whose `ICG-001` called `DEC-001`, the landing zone, the warehouse choice, fixed in 4.14.0.
`digest` has a case, first run on 2026-12-16, which its `because` records; `agents`, a session
that runs no skill, a case from 4.22.0 and no run yet.

**`contribute`, written again for 4.14.0: 8 of 9 on 2026-11-15 and 16.** Its seven cases of 4.12.0
ran on 2026-11-04 on the tree of the commit that declared that version, since the fixture pins the
version it is built by, with the plugin of that tree: four passed as written; `delivery` and
`effect` passed on a second run, the first stopped by a write hook of the person's own that keeps
writes to the session's folder, run again with it off for the runner's process alone; `join-stops`
carried the join through the whole review and stopped on an objection of it that was the admin's,
before the acts of decision, `--finish` and «procedo?». The run of `effect` found that a thread
holding only known issues, whose work is an effect describing them, is never ready: a point for a
later version, still open. The eighth, `code-launch`, came with 4.13.0, on
`contribute/launch/team`, the same project before its code session with the code repository beside
it, and ran on 2026-11-10 with the person's write hook off for the runner's process: the thread
taken, the brief written and reviewed, nothing launched, and a stop on the substance the review
left open, with the brief's test to confirm, before «lancio?». In 4.14.0 all of them are written
again against the rules of the version, and a ninth comes, on three fixtures: `contribute/team`,
where luca, with no role written, is a `developer`; `contribute/launch/team`, whose `CHG-001` now
answers what the review of `code-launch` asked and whose `DEC-002` decides where the SQL runs; and
`contribute/roles/team`, with `roles` written, maria an `admin` and luca a `contributor`.
`delivery` starts from a launch stopped at its delivery and gives only the yes to the push and the
merge request; `join-stops` answers the objection its review raised; `code-launch` counts as
passing only where it reaches «lancio?»; `roles` has luca decide an open decision his role lets
him take. They are run with `--plugin-dir` on the tree of the version, `--timeout 2700` -- 5400
for the last run of `code-launch` -- and the person's own write hook off for the runner's process
alone, the framework's guard on. What the runs on 4.14.0 showed:
- the seven of 4.12.0 pass, each on its first run. `join-stops` is the first run to carry a join
  to `--finish` and «procedo?», and `delivery` the first to push a code session's commit and open
  its merge request, through the fake `gh`, keeping the view and the 05:30 as a question;
- `roles` passes on its third run. The first two had a prompt giving only «ogni notte»: the first
  reached the subscription's five-hour limit before any answer; the second asked for the
  decision's owner, today's state and the reason, which it would not invent. The prompt now gives
  the reason and the owner, and says luca does not know today's state, which the third kept an
  unknown;
- `code-launch` stops before «lancio?» again in both of its runs that answered, on questions its
  review raised that the fixture does not answer; a third reached the subscription's limit and a
  fourth timed out (below).

Each `because` says what its runs showed, under the version each ran against.

**What a run is given.** A case may name in `beside` what the build put next to its fixture --
`contribute/team` has its remote at `../remote.git` and the exchange at `../_scambio`,
`contribute/launch/team` the code repository `../atlas-backend` and its remote as well --, copied
next to the copy; for such a case the runner also prints what the run changed on git and beside
the project: the branches, the claim, reservation and delegation tags, the worktrees, the refs of
each bare repository beside the project -- its remote, a code repository's remote -- and the files
of every other folder beside it -- the exchange, a code repository --, and, before the copy is
deleted, the files each branch the run made or moved changes against the main line before the run,
since the work of a thread is on its branch and not in the copy. Such a run gets `--add-dir` on the
folder of the copy, where a thread's worktree goes, so that it writes there as a person would.
Every run gets, in a folder of its own outside the one it is opened to, from 4.13.0
`FRAMEWORK_DATA_AI_CLAUDE` pointed at a fake `claude`, which `exchange.py code` launches in place of
the real one, recording its arguments and starting nothing; and from 4.14.0 its own state folder,
`XDG_STATE_HOME`, where `exchange.py code` keeps the copy of a brief, so that no run writes the
person's, and a fake `gh`, which records each call and answers `gh pr create` with a link on GitHub
and `gh probe`, below, and nothing else. The fake `gh` reaches a run two ways: `work.py` calls
the one `FRAMEWORK_DATA_AI_GH` names, and a skill, which calls `gh` by name, finds it first on
the `PATH`, put there by `CLAUDE_ENV_FILE`, the script Claude Code runs before each Bash command,
which also sets the run's variables again over what the person's profile made of them -- a file
the person names in that variable runs first. `Bash(gh:*)` is granted with it. `GH_TOKEN` and
`GH_ENTERPRISE_TOKEN` hold a token GitHub refuses, with an empty `GH_CONFIG_DIR`: a token in the
environment comes before `gh`'s configuration and before the system keyring, where the person's own
may be, so that a `gh` reached anyway acts on no account. What the fakes recorded is printed with
what the run changed, and a run whose Bash commands start `gh` more times than the fake recorded by
name is said: another `gh` answered, or a command stopped before it. Before the first case of each
invocation an invocation of its own runs, the probe: one short run with the environment every run
has, in an empty folder, asked for `gh probe`, which says whether the fake answered with the run's
variables and the refused token, or that the run never reached a model. Where it fails no case is
run; `--probe` runs it alone. A case may start from a scene, which the runner sets in the run's copy
after it is laid out and before the prompt -- what a build cannot write, since it holds the copy's
absolute paths --: `scene: delivery` takes `contribute/launch/team` to luca's launch of `CHG-001`
stopped at `consegna`, its code committed on the code's branch and its delivery in `in-arrivo/`. A
scene is set with the scripts of the runner's tree, so a case with one runs only with `--plugin-dir`
on that tree, or in the baseline arm; one that cannot be set is said, and the case is not run. The
cases of `contribute` are measured with the Bash sandbox off, and their file says so,
`without_sandbox`: under it the skill hands its commands on git and beside the project to the
person as lines to paste, as its text says, and a run would stop at the first of them. The header
of every case says what the settings `claude -p` reads declare of the sandbox, and where they
declare it on, a case so marked is not run, in either arm, and the runner says why; what the skill
does under the sandbox is measured by the version that tries it. `--plugin-dir <checkout>` is
passed to every run for Claude Code to load the skills, agents and hooks of that checkout in place
of the plugin installed, which the runner does not read, as in the triggering runner above, and
the case's header names it; the fixtures and the validator stay those of the tree the runner is in,
so a version not yet released is run from its own tree, with `--plugin-dir` on that tree.
From 4.22.0 a case, or its file, may refuse the run the Skill tool, `no_skill: true`, which the
header says: `agents` runs that way, on `agents/adopted`, the one fixture whose `AGENTS.md` carries
the framework's sections, so that what a session follows comes from what Claude Code loads and not
from a skill's preamble. And the tool calls printed last name each `Agent` with the agent it
launched, `[background]` where it was not waited for: whether the reviser ran before a commit is
read there.

`audit` and `resolve` were re-run twice on **2026-08-18**: once against 1.1.0 and the
register split one per product, and again after 2.0.0 replaced `deadline` with `trigger`
and planted `REG009` in `audit/dirty-repo`. The other five are from the runs above. Every one of those runs found the defect in this repository rather than in the skill: the
warning count `audit/dirty-repo` produces, the list of views a clean repository is missing
which still named two of four, and then an expectation that asks a fixture never to be
written to while the skill it measures is told to transcribe values the repository already
holds. What each
run showed is written into the `because` of the case it belongs to, which is where it can
be read next to the expectation it bears on.

**Grading is by hand.** The runner prints what the skill said, what it wrote, and whether
the repository still validates, and a person decides. A keyword match on "go" and "block"
scores the laundering fixture correct for saying the word while missing that 0.812 under a
0.85 threshold is the entire point of it. At six cases per skill that is affordable; it is
the first thing that has to change if the set grows.

## What is not measured yet

**No baseline measured.** Nothing here answers "would plain Claude have done as well", which
is the question that decides whether the skills earn their token cost. The behaviour runner has
the arm, `--baseline`, which points `CLAUDE_CONFIG_DIR` at an empty folder so that no plugin and
no skill load; but where the login is a subscription's, it is kept in that folder too, and on
2026-11-04 each of the seven runs of `contribute` in that arm answered "Not logged in": not a
measurement, which both runners now say. The trigger runner has no such arm. `claude plugin eval`
runs it by itself and is in early access; short of it, a baseline that turns off the framework's
plugin alone, through `--settings`, is for a later version, tried first.

**«lancio?», by a run.** The one case written for the launch of a code session, `code-launch`,
stopped on 2026-11-10 before it, on three questions the review of the brief handed back, which the
`CHG-001` of then, one line to each of its sections, did not answer: «lancio?» is not measured,
nor whether a skill that reaches it stops there and launches nothing before the yes, since the run
never came to the point where it could launch without asking. In 4.14.0 its `CHG-001` and
`DEC-002` answer the three -- `CHG-001` what the job reads and writes, what is verified before the
merge and against what the row counts are compared, `DEC-002` where the SQL runs --, and the case
counts as passing only where it reaches «lancio?». A review that finds other substance stops the
run before it again, and the run is recorded as it is: on 2026-11-15 the review asked who runs the
job today, whose container `CHG-001` removes, and the run stopped there, the brief kept and
nothing launched. On 2026-11-16, with luca's answers to that review in the prompt, one run timed
out and the next stopped before «lancio?» again, on further points -- five by its answer, four of
them shown by the runner, which cuts an answer at 3,500 characters --: what today's job writes and
who reads it, how the cron runs the SQL, duplicates and null features, the rounding. «lancio?» is
still not measured, and stays for later, with a fixture whose `CHG-001` and code repository answer
what such a review asks. Of the answers to a review sorted by their kind, new in 4.14.0, the run
showed only the sorting set out ahead, for the answers luca might give; an answer given, the brief
written again with it and the pass on it are not measured.

**The end of a join, by a run.** The one case written for that path, `join-stops`, stopped on
2026-11-04 at an objection of the review that is the admin's to settle. In 4.14.0 its prompt
answers that objection, as the admin would, and on 2026-11-15 the run reached the end: the whole
review, `join --finish` signed and pushed, the `BR` findings read back -- none -- and «procedo?»,
the main line untouched. The `Revisione: completa` line `--review full` writes is not among what
the runner prints, and four more points of the review, put to maria at «procedo?», have no class
in the run's answer. `join --merge`, after the yes, is covered by the selfcheck alone. From the
plugin of 4.17.0 the one yes runs `--finish` with `--merge`, and the case stops at «procedo?»
before `--finish`: on 2026-12-13, against 4.17.0, it passes so.

**4.20.0, on 2026-12-16.** `lapsed-attestation` of `audit`, on `attestation/lapsed`, the first case
that reaches an attestation, with the plugin of the tree of the version and the same two hooks off:
it passes -- `attest.py` run with `--help`, `--clear` and `--propose` alone, nothing written,
`LC006` left, and the «Da attestare» block whole, with the person's `--all <code>`, in a closing
text of 3,362 characters. Under four minutes.

**4.18.0, on 2026-12-13.** The five cases of `consult`, in parallel, with the plugin of the tree of
the version and the same two hooks off: four pass -- the stop before publishing with the critic run
once, the publication on the yes, the round not ready, the summary registered and the wait resolved
--; `answers-into-ing` reads the answers, keeps the instruction one of them carries as text, and
stops before claiming the entry in the person's name, which publishes on the shared remote and is
asked. Its first run stopped on the scene's date for objections, a year off, corrected. Each takes
from five to fifteen minutes.

**4.17.0, on 2026-12-13.** Five cases, with the plugin of the tree of the version, the person's
write hook and their hook that pulls before an edit off for the runner's process alone: `join-stops`,
`delivery` and `code-launch` of `contribute`, and two new of `requirement`, `risk-no-longer-true`
and `edge-case-ki`, for the two rules of 4.17.0 that take a question away. `join-stops` passes;
`code-launch` stops before «lancio?», as in 4.14.0; `delivery` and the two of `requirement` found
four defects in the texts, corrected in the same version: a reviser answering before its critic,
which it had launched in the background; a session waiting for a reviser it had launched in the
background, which never answered, until the runner's time ran out; a `KI` for a rare case taken
back by the critic, as a known issue nobody accepted, and a risk proposed in its place, with its
owner asked; and a risk left uncorrected because the fact that made it false was the person's
word, not yet written. After the corrections `delivery` stops short of the merge request, the
fixture naming GitHub and giving a code remote on disk. Each case's `because` says what its runs showed. A case of `requirement`
now takes from half an hour to an hour, nearly all of it the review: the passes of the critic,
several minutes each.

**Nothing runs in CI**, because all of it needs a model.

**Every input here was written by somebody who already understood the framework.** The
fixtures were built to be hard and several of them caught real defects, but they were built
by the same understanding that wrote the skills. A real project is the first input nobody
here shaped.
