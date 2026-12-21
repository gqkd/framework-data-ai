---
name: audit
description: >
  Audit a Data & AI framework repository: run and interpret the validator, fix what is
  safe, and, when requested, read linked documents for semantic coherence that scripts
  cannot decide. Use for consistency, contradictions, stale documentation, failing CI,
  pre-merge artifact checks, regenerating decisions/INDEX.md or TRACEABILITY.md, checking
  a PR against its authorizing CHG, and evaluating or adopting a new framework version.
  Triggers include "è tutto a posto", "controlla i documenti", "controlla la coerenza",
  "i documenti si contraddicono", "il check in CI è rosso", "questa PR si può mergiare",
  "aggiorniamo il framework", "che cosa cambia con la nuova versione", "check the docs",
  "are the docs consistent", "audit the documentation", "can this PR be merged",
  "migrate to the new framework version".
---

# audit

Read `references/preamble.md`, which sits at `${CLAUDE_PLUGIN_ROOT}` --
outside Claude Code, at `../..` from this skill's folder --, first.

The validator is a script, and it runs the same way here and in CI: one implementation,
two entry points. What this skill adds is not more checking, it is the judgment about what
to do with the findings, and above all about what **not** to do with them.

That distinction is the whole point. Almost every finding has a cheap way to make it
disappear that leaves the repository worse than it was.

This file is the core of the skill: the steps in their order, each with the rule that costs
most when it is skipped and the file that says the rest. A step's file is in the `references/`
folder beside this file, the skill's own; every other file of a `references/` folder that is
named, the preamble among them, is at `${CLAUDE_PLUGIN_ROOT}`. A title in italics that a
step's file cites -- *Fix directly, or propose*, *The change set and its contract* -- is found
from here: each step below names what its file holds, and "above" and "below" in a step's file
follow the order of the steps here.

- If the file of a step cannot be read, stop and say so: do not go on from memory.
- After a compaction, read again the file of the step you are in before continuing.
- `--help` of a command says what it does: do not read a script's source to learn it.

## Running it

`python3`, not `python`, and the validator at
`"${CLAUDE_PLUGIN_ROOT:?unset: point it at your framework-data-ai checkout}/skills/audit/scripts/validate.py"`,
with `--root <project>`, the project being checked, not the framework, and `--json` when you
are going to process the output. If `--root` is not obvious, ask: a clean report on the wrong
repository is worse than an error.

Read `references/running-it.md`, beside this file, before the first command of this step. It
holds the command and its flags: `--emit-index`, `--list-checks`, `--delivery <folder>`,
`--all`, and the three that supply the context of a change set.

## The rule that outranks everything else here

> **You do not update `last_review`. You propose it.**

It is the fastest way to turn the validator green and the only one that makes the whole
framework useless. `last_review` is not a field about the file, it is a claim that a person
looked at the document and found it still true. Writing today's date into it without that
having happened converts every downstream reader, human and agent, into someone acting on a
document nobody has checked, while the staleness warning that would have told them is gone.

The rule used to be "never without having read the document", which authorised a run that
had read. It stopped being enough. In one repository a run attested six living documents at
the same minute, and one of them opened with a notice -- left standing by that same run --
saying the rest of it was still written against something superseded and had to be reread in
full. Reading is not the part that can be checked; who is making the claim is.

So: list the documents you read, print for each the text it covers and offer the sentence that
would go in `review_scope` -- what the reading covered and what it did not --, as the preamble says,
and let the person attest. The person does it with
`scripts/attest.py`, once per document, after the content is committed: it writes `last_review` as
the instant it runs at, with its offset, writes the sentence beside it, prints the commit whose text
is being attested, and commits nothing; after the last one, `attest.py --commit` commits the
attestations on their own, with a message made of each path and its sentence -- that, which writes
no stamp, you run once the person has attested, in place of writing the commit by hand. From the
plugin's 4.17.0 the person attests every document in one command, `attest.py --all <code>`, run
from the documentation's root, with the sentences you keep for it with `attest.py --propose`, which
writes no stamp either and prints the lot and its code, which you give in the same message. **The
attestation you do not run.** The instant it writes is "already in the repository" only in the sense
that a clock is; the fact it records is that a named person finished reading, and that is the fact
no run can supply. This is the one place where the rule of *Fix directly, or propose* below does not
decide, and it is said here so that it is not derived. If `LC002` fires, the work is still to read
the document. If you are not going to read it, leave the warning standing: it is doing its job.
`LC007` reports a `last_review` later than the commit that carries it, which is a value that was
chosen rather than read, and it is an error; `LC008` reports a `review_scope` that is empty, shared
across a batch, or copied forward from the previous attestation, which is the shape this failure
takes when it happens anyway. `LC005` used to report several documents on one minute and is retired:
documents attested in one commit share a minute honestly now.

## Fix directly, or propose

Apply a repair when the repository already contains the correct value; propose it, as a diff,
and wait, when supplying the value means knowing something the repository does not say.
`--emit-index` overwrites `decisions/INDEX.md` and `TRACEABILITY.md` wholesale: run
`--emit-index --check` first and show what would change.

Read `references/fix-or-propose.md`, beside this file, before the first write of this step. It
holds the three repairs that pass the test and what is proposed for `FM001`, `FM002`, `FM004`,
`REF001`, `REF002`, `REG002`, `REG022` and anything at all on an `immutable`; `todo.py --reread`
lists the known issues to read again (`references/running-it.md`).

## What you must never do

- **Fill in a field with a plausible value.** `verified_code`, `evp_hash`,
  `evp_version` are facts about the world: a commit that exists, a file that was hashed. If
  you cannot establish the real value, the finding stays open and you say so. An invented
  hash passes the validator and turns an evidence document into a decoration.
- **Lower a severity to clear a finding.** `framework.yaml` records a decision that a check
  does not apply to this project, which is a legitimate thing to conclude: `XP003: off` in
  a repository with one product is correct. Switching off a check that *does* apply, in
  order to go green, is not a configuration change, it is a deletion of the finding. If you
  are tempted, propose it out loud with the reason and let a person decide.
- **Widen `scan` to clear a finding.** It is lowering a severity, one level further out:
  the document stops being reported because it stopped being looked at, and unlike a
  severity there is no record in the report that anything was excluded. Adding `notebooks/`
  is configuration. Adding `products/` is the deletion of every finding inside it.
- **Clear a `LOC001` by widening `scan`.** It is the entry above, arrived from a direction
  that looks reasonable: the file is in a working directory, so excluding the directory seems
  like configuration. It is not, and the finding is rarely about the place. A document sitting
  outside its type's home while declaring that type is making a claim about itself, and the
  question is which half is wrong. If it is the artifact, move it. If it is derived from the
  artifact, the front matter is the wrong half: a draft that declares `artifact_type` and
  `lifecycle: living` is counted, joined and listed in the product's derived view, above the
  document it was derived from when its date is fresher. Removing `artifact_type` costs
  nothing and is usually the honest repair. Excluding the directory hides a file that is
  claiming to be something it is not, and the claim survives.
- **Add a section marker without the section.** `SEC001` on a `CHG` usually means the
  document is genuinely missing "what must NOT change", which is the most expensive gap in
  the framework: an agent optimises what it was asked for and breaks what nobody named. The
  repair is to write the section, and only a person knows what belongs in it.

## Findings the project has examined and left standing

`.framework/expected-findings.yaml`, at the project's root, is the way that leaves the decision
where the next person will find it: a warning named there is still reported, with its reason.
You may propose an annotation; you do not write one on your own. `clears_when` is an event and
not a date.

Read `references/expected-findings.md`, beside this file, before the first write of this step.
It holds the file of a product, `AN001` to `AN003`, and *A decision that leaves something
unregistered says why itself*.

## A field no value of which is true

If there is an event after which the field would have a true value, it is `unanswerable`; if
there is none, it is a value that names the state. As for an annotation, you may propose, you
do not write one on your own.

Read `references/unanswerable.md`, beside this file, before the first write of this step.

## The second pass: do the documents still agree with each other

Run it when asked, not on every invocation, and when it has not run, say so: a clean validator
report is not "the documents agree". It proposes, it never applies; every pair examined is
reported, the ones that were fine included, and a pair you could not check is named.

Read `references/second-pass.md`, beside this file, before the first command of this step. It
holds *Do not invent the checklist*, *The way this pass fails, which is not by missing a pair*
and *The three rules of this pass*.

## The change set and its contract

`PR001` to `PR004` are legacy checks that do not establish a trusted documentary base: state
that limit, and for the opt-in `strict-contribution` profile read
`references/contributions.md`, where missing access or receipts blocks and no legacy pass is
substituted. What none of them can check is whether the change set stayed inside what the
contract said must not change: asked whether a pull request is ready to merge, run them, then
read that field against the diff -- the plugin's `framework-data-ai:critic` does that reading,
the critic itself and not the reviser -- and say which of the two you did.

Read `references/change-set.md`, beside this file, before the first command of this step.

## Documentation written on branches

Nothing is written on the main checkout of a project that declares `.framework/work.yaml`, the
parking-lot line included. Never write a new identifier before `reserve` has returned it;
`--who` is the person's name as they give it, never read from `git config`; bring a branch up
to date with `sync` only, never with a plain `git merge` or the "Update branch" button of a
pull request. In the additive mode the `contribute` skill carries the procedure.

Read `references/branches.md`, beside this file, before the first write of this step. It holds
the commands of `work.py` and what `BR001`, `BR002`, `BR003` and `BR006` ask of you.

## The exchange between sessions

When `.framework/sessions.yaml` declares `exchange:`, `exchange.py --root <project>` lists what
waits, and the validator reports the same place as `EXC001`-`EXC007`: none of it is a fix you
apply in silence. For `EXC005`, credentials where they should not be, never open the file to
find out, never print a value, and propose the deletion, running it only on that person's yes.
`references/contributions.md`, *The exchange between sessions*, describes each part of the
place.

Read `references/exchange.md`, beside this file, before the first write of this step.

## Adopting a new version of the framework

Read `references/adoption.md` for upgrade, explicit memory use and optional mapping enrichment.
A migration request alone does not authorize `--adopt`, plugin installation, code-provider
execution or historical metadata enrichment. `migrate.py --root <project>` splits the findings
into new, already there and gone; `--adopt` refuses while anything is still under **new**, an
annotation with its reason is the honest path through that guard, and writing the version by
hand is not. You do not run `attest.py` to attest.

Read `references/adopting-a-version.md`, beside this file, before the first write of this step.
It holds the framework's sections of `AGENTS.md` that `--adopt` writes, the two lines that come
first adopting 4.13.0 or a later version, what the mandates wait for adopting 4.15.0 or a later
version from an earlier one, in the additive mode, from 4.16.0 pinned, the split of the shared
files by product, and, from 4.20.0, `--agents-report` where `AG001` stays after `--adopt`.

## Reading the report

Order the findings by what they cost, not by the order they were printed. A useful
sequence:

1. `error` level: they block the merge.
2. Anything on a **living** document, because it is being read as current truth right now.
3. Anything that breaks a **chain**: `REF*`, `ID001`. A traceability graph with holes reads
   as an absent one.
4. The rest.

When you report back, say which findings you fixed, which you are proposing, and which you
are deliberately leaving. **A finding left standing on purpose, with the reason, is a good
outcome.** A report that says everything is green after ten minutes of work usually means
something was silenced.

And say whether the second pass ran. A clean validator means the structure holds: the links
resolve, the fields are legal, nothing is stale by date. It does not mean the documents agree
with each other, and handing back "nothing to report" without that sentence lets it be read
as though it did.

**Then the two closing blocks the preamble describes, and they go last:** what changed in
plain words, one line per file, and what to do next with what each option buys and costs. The
rows come from the findings you did not fix, one per finding worth acting on, with the cost of
leaving it standing stated rather than implied — and if the second pass has not run, that is a
row of its own.

## Turning a check on

The framework's rule is to add a check when the failure it prevents has already happened
once, and not before. When that happens, the change is one line in the project's
`framework.yaml`:

```yaml
checks:
  LC002: error
```

`skills/audit/checks.yaml` is the catalog: every check carries the failure it
prevents, which is what you read to decide. A check sitting at `off` there is one the
validator cannot run yet, and it carries `blocked_by` saying what has to exist first — so
read that before proposing to switch one on. None is `off` today.
