## Adopting a new version of the framework

Read `references/adoption.md` for upgrade, explicit memory use and optional mapping
enrichment. Keep them separate. A migration request alone does not authorize `--adopt`,
plugin installation, code-provider execution or historical metadata enrichment.

`FW001` says the rules moved. It cannot say which of the findings in front of you moved with
them, and those need opposite responses: one is a migration, the other is a repair.

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/migrate.py" --root <project>
```

It reads the project's `framework_version` and available `framework_commit`, reconstructs
the previous complete framework (or uses explicit `--from-framework`), runs each validator
in its own process over the same repository -- the new one by the rules of the version of
arrival, `--rules-version`, so that what the move asks of the documents shows before the
number is written --, and splits the findings. In the additive mode both read a detached
worktree of the commit checked out, with no branch name and no `--base`, as the main line
will read the join: what no commit holds is not read, the report names it (`not_read` in the
JSON), and `--adopt` refuses until it is committed or set aside:

- **new** — reported only by the new validator. This is the migration work.
- **already there** — reported by both. Documents to repair, and nothing to do with the
  version.
- **gone** — reported only by the old one. Cleared by the move.

From 4.19.0 pinned, `AG001` -- the project's `AGENTS.md` over its ceiling -- is printed apart
too, under *over the ceiling*, with the measure of the file as `--adopt` leaves it, section by
section: a size the project brings down in time, not migration work, and `--adopt` does not wait
for it. What to bring down, and where it goes, is in `references/adoption.md`: say it to the
person with the sections that weigh most, and propose nothing in a section the project owns
without their word.

`FW001` to `FW005` are printed apart from those three, under *the version line itself*.
`FW001` is new on every migration by construction — it is the finding that says the two
numbers disagree —, `FW004` and `FW005`, a version that is not three numbers and a pin that is
not a commit, reach the comparison only with `--from`, and what clears each of them is
`--adopt` — or, for an `FW003` on a commit the checkout does not have, a fetch —, not an edit
to any document. Reporting them as migration work sends somebody looking for a repair that
does not exist.

It also prints the migration note for every version crossed, read out of
`schemas/artifact-types.yaml` where it is written beside the number it explains, and the
checks the catalog has gained since the declared version, read out of the two catalogs: a
new check that reports nothing on this project is still listed, so that its silence reads as
having looked.

`--adopt` writes the new number into the project's `framework.yaml`, and refuses while
anything is still under **new**: that number is a claim that the migration is done. A finding
that is never going to leave, because it is a defect of the validator or a state this project
has examined and decided to keep, belongs in `.framework/expected-findings.yaml` -- or, from
4.16.0 pinned, or no version that reads, in `products/<p>/expected-findings.yaml` when it is
on what is `p`'s alone -- with its reason: it then prints under **examined and left
standing** and stops counting as outstanding. That is the honest path through the guard, and
it exists so that writing the version by hand is not. The migration itself is not automated and should not be — a `MAJOR` is, by this framework's
definition, a document that used to validate and no longer does, and every rule on this page
about what you may repair and what you must propose applies to each one of them.

The one document `--adopt` writes besides `framework.yaml` is `AGENTS.md`, and only its
**framework's sections**: those with `<!-- framework-section: <id> -->` on the line above
their heading in `templates/AGENTS.md`. They carry rules a session running no skill has to
see, and before they travelled with the version they reached a project only if somebody
copied them by hand. The report lists them, with the text to be written, whether or not the
version moves, and exits 1 while one is to write:

- **add** — missing; written before the next section of the template the project has.
- **update** — the words of the template of this version or of any earlier one in the
  framework's git history, however the lines break, with only the placeholders filled:
  nobody edited it. The framework's path written in it is kept, and noted when it leads to no
  framework on this machine; the exchange is taken from `.framework/sessions.yaml`, so a copy
  naming another place is an update too.
- **left** — edited in the project, the marker above two sections, or an unmarked section
  that reads like a copy under another heading. The edit is the project's, and editing is
  also how a project declines a section: keep the marker and the heading, and write why.
  `--replace-section <id>` with `--adopt` puts the template's text in its place, keeping the
  framework's path it can still read. Show the person both texts and let them choose: a copy
  made by hand under the 4.6.0 note is usually this case, and usually wants the replacement.
- **skipped** — `requires=exchange` and no exchange the validator accepts, or
  `requires=additive` and no `mode: additive` in `.framework/work.yaml`: `--adopt` writes it on
  the day the file says so. In the additive mode an adoption is written on the branch of a join,
  `--adopt` run in its worktree (`references/additive.md`).

When there is a section to write, `--adopt` refuses while `AGENTS.md` has uncommitted changes,
and writes `AGENTS.md` only once the number is written, putting the number back if it
cannot. Show the list when you propose `--adopt`;
afterwards propose the commit of `AGENTS.md` with `framework.yaml`, print the text the
`review_scope` sentence covers and offer the sentence for the person who attests it, as the
preamble says. You do not run `attest.py` to attest. No check of the
validator reports a missing or edited section: the list is where it shows.

**From 4.20.0, where `AG001` stays after `--adopt`, the report on `AGENTS.md` comes next, and the
move is this skill's to propose.** What is over is the project's own sections, where three things
mix: paragraphs that say a procedure of the framework again, notes of history, and the project's
rules. Once the adoption is committed:

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/migrate.py" --root <project> --agents-report
```

It writes nothing. Each paragraph outside the framework's sections -- a list item or a table one
paragraph -- comes with its section, lines, characters and class, with the evidence (`--json` has
all of it); at the end, each class's size and what the file would measure without the first two,
against the ceiling:

- **framework** -- at least two identifiers of the framework (its scripts, their subcommands and
  options, its references, its finding codes, its skills, its files under `.framework/`), or one
  and a version condition, "from 4.16.0" or "dalla 4.16.0"; the evidence names each with the file
  of the framework that documents it. Read by identifiers, never by likeness of text, so in any
  language; a paragraph that is the text of `templates/AGENTS.md` is never this class;
- **history** -- a note in italics between parentheses with a version, a date or a join's number,
  alone or inside a rule, listed with it;
- **project** -- the rest.

Propose by class, with the paragraphs that weigh most, and move nothing before the person's yes:

- the **framework** paragraphs read against the file the evidence names, and taken away where it
  says the same -- where the project wants a pointer, one line naming that file --; a paragraph
  that says more than the file, or otherwise, is the project's. A rule a session with no skill must
  always see stays in `AGENTS.md` as one line even where the framework says it too: the six rules,
  credentials and secrets, no force push, a join landed only on the person's yes. The class is
  evidence, not a verdict: one command named is not a copy, two or a version condition may be;
- the **history** notes out: git keeps them. One the project wants kept goes in a file of
  `regole/` named in `AGENTS.md` in a line that says no session needs it;
- a paragraph the report says is an earlier text of `templates/AGENTS.md` brought to the current
  one;
- each **project** rule either one line in `AGENTS.md`, where a session running no skill must see
  it always -- no force push, the secrets, merging only on a person's yes --, or moved to
  `regole/<theme>.md`, with one line in `AGENTS.md`: "Read `regole/<file>.md` before <when>".

`regole/`, at the root, holds plain Markdown: no front matter, owners or attestation. From 4.20.0
pinned, or no version that reads, it is out of the scan of typed documents, and `AG002` warns on a
path of the repository the project's sections of `AGENTS.md` name that is not there and on a file
of `regole/` the file names nowhere; `migrate.py` files it under NEW, a repair of the project's
text. Then run the report and the validator again, and propose the commit: `AGENTS.md` is a living
document, attested by a person as the preamble says. In the additive mode `AGENTS.md` outside the
framework's sections and `regole/` are the root's, the area `radice` (`references/additive.md`,
*Who may do what*: "`radice`, every other file of the root"; `contribute`, *Joins side by side*):
both are written on the branch of a join that holds it -- with no thread ready, `work.py join
--no-threads --widen radice` --, in one commit. Not from a thread: there the change of
`AGENTS.md`, a living document, is a pending effect (`references/additive.md`, the table of what
a thread writes), and each new file of `regole/` would be named nowhere, an `AG002`, until the join.

**Adopting 4.13.0 or a later version, two lines come first, and they are this skill's to
write.** From 4.13.0 a change is implemented by a code session that a documentation session
launches on its brief in the exchange, and in the additive mode a join merges the code of a
thread before its documentation lands -- on a forge it does not call, whoever runs the join
merges it there, at its first step --: the exchange declared is a requirement to implement
(`references/contributions.md`, *The exchange between sessions*), and the way a join merges is
the project's to say. `migrate.py --adopt` writes neither -- in this version it writes, as
before, `framework.yaml` and the framework's sections of `AGENTS.md` --, so where the project
moves to 4.13.0 or later, before `--adopt`, write the lines that are missing:

- `exchange: ../_scambio` in `.framework/sessions.yaml`, the place every machine has beside the
  repositories (`references/workstation.md`), unless the project keeps another;
- in the additive mode, `merge_method:` in `.framework/work.yaml` -- `merge`, `squash` or
  `rebase`, the way the project's code repositories merge a merge request. Outside the mode it
  is not written: nothing reads it there, and the validator reports it (`WK002`).

In the additive mode the values are theirs who hold `administer`, who alone adopt, on the branch
of a join they run, which wants `join` too (`references/additive.md`, *Who may do what*): ask
them for the way of merging, and for the place where it is not `_scambio`, rather than reading
either off a forge or a repository. A `merge_method` they leave out is not a finding: a join then
merges the code the one way its repository admits, or asks whoever runs it once. There both lines
go in the worktree of the join that brings the project to 4.13.0, on their yes, committed on
that branch before `--adopt`, which in that mode adopts only what a commit holds. Outside the
mode the `exchange:` line is proposed on the person's yes, before `--adopt` too. Written first,
the exchange makes the section of `AGENTS.md` on it one that `--adopt` writes rather than skips.
In the additive mode tell them, too, that from that version whoever writes the code holds
its thread, so a person who writes only code enters `people` before implementing (`contribute`,
*A thread with a change, and its code*).

**Adopting 4.15.0 or a later version from an earlier one, in the additive mode, what the
mandates wait for comes first, and it is this skill's to write.** From 4.15.0 pinned the
`requires` of an increment only says what composes it: no approved change waits for it, and
what a change waited for through it alone it keeps only in its own `depends_on`
(`references/additive.md`). The report says which, under *mandates that stop waiting*: for
each approved change, what it no longer waits for and the `depends_on` line that keeps it. A
known issue the change derives from is said apart, because left out of the line it becomes
what the change repairs; so is one it derives from that it comes to repair at once if no line
is written, because the waits it loses held it from it. A hotfix has no line, because the to-do
reads no `depends_on` of a hotfix: from 4.12.0 it waits for nothing, and it is said only with
the known issues it comes to repair. `--adopt` does not wait for the lines, and refuses when
the list cannot be computed. Show the list to whoever adopts, on the branch of the join they
run; a hotfix is shown and not asked, since nothing written changes it. For each other change
ask:

- whether it keeps those waits: a known issue it comes to repair at once with no line written
  stays a node of its own while they are kept, and is its repair once they close;
- for a known issue in the line that it derives from, whether it waits for it or repairs it.

Write the lines they say in the worktree of the join, commit them on that branch before
`--adopt`, and run the report again: a change is no longer listed once its line keeps every wait
it lost. One stays listed for a known issue left out to be repaired, and a hotfix for what it
comes to repair. The join lands the lines with the number. If it lands without the number,
because `--adopt` refused and the person lands what is ready, the lines stay, and they are inert:

- below 4.15.0 nothing reads the field but the check of its shape;
- the next adoption finds them written.

The readers are the strict profiles, where a project runs them: at the old pin they compare an
approved change whole. A code request opened on a commit before the join fails after it and is
rebased: with an `AUT001`, whose message does not say why, where the join changed
`framework.yaml` or `AGENTS.md`, rule 5's points included, or where the request changes
documents, as after any join; otherwise, where it cites the change, with an `AUT002`, which says
the mandate changed. A release verification
whose manifest lists the change, started on a commit before the join, fails (`RLS003`) and is
run again on the commit after it, as it would across a join that moved the number. The join
itself goes through neither: in the additive mode it lands by a local merge, with no request
(`ci/branches.yml`). A project that took its joins through a strict request would see `AUT003`
on those lines at the old pin, as on any move in place the old runtime does not exempt. A project that declares no version that reads has these rules
already: `todo.py --lost-waits HEAD --since <the version it followed>` says what it lost.

**From 4.16.0 pinned, the shared files may be split by product, and the helper is this skill's
to run.** Nothing has to move to adopt 4.16.0, and the split comes after the adoption, never in
the same command: `--split` beside `--adopt` is refused, as is a project whose `framework.yaml`
does not hold 4.16.0. Once it does:

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/migrate.py" --root <project> --split
```

It writes nothing, and says what would move -- the blocks of the contribution policy of one
product's changes, the annotations on what is one product's alone, the rows of `STACK` and
`COMMITMENTS` that name one product -- and what stays, each with why
(`references/adoption.md`, *Splitting the shared files by product*). Show it whole, the
capabilities whose rows in the tables of `STACK` move by hand included. On the yes of whoever
holds `administer` -- in the additive mode on the branch of a join they run, in its worktree,
the one place it is written -- run it again with `--split --apply`, which writes all of it or
nothing. Then move by hand the table rows it listed, commit, and run the validator: each file
created carries an `LC001`, and each root file changed an `LC006`, until a person rereads and
attests it, as the preamble says -- you do not run `attest.py` to attest. A key the product's
file has already stays where it is, and one of the policy is a `CHG006` to settle by hand. It
moves no parking line and writes no decision: whose a line is, and what an accepted decision
says, are not its to change.

If the tool reports that no commit ever declared the version the project pins, the checkout
is shallow or the project pins a version that never shipped. Say which, do not guess a
starting point: a comparison against the wrong baseline reports the whole repository as
migration work.
