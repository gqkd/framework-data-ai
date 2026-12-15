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

Read `references/preamble.md`, which sits at `${CLAUDE_PLUGIN_ROOT}`, first.

The validator is a script, and it runs the same way here and in CI: one implementation,
two entry points. What this skill adds is not more checking, it is the judgment about what
to do with the findings, and above all about what **not** to do with them.

That distinction is the whole point. Almost every finding has a cheap way to make it
disappear that leaves the repository worse than it was.

## Running it

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?unset: point it at your framework-data-ai checkout}/skills/audit/scripts/validate.py" --root <project> --json
```

`python3`, not `python`: the script's shebang already says `python3`, and on most systems
`python` alone is not on PATH at all. `${CLAUDE_PLUGIN_ROOT}` is set for you when this runs
as an installed plugin and unset when you are working inside a checkout of the framework
itself, which is exactly where the skill gets tested. The `:?` is what makes that second
case say so. Without it the path collapses to `/skills/audit/scripts/validate.py` and the
shell reports `command not found`, which names neither of the two things that went wrong.

`--root` is the project being checked, not the framework. `--json` when you are going to
process the output, plain when a person is going to read it. Three more flags matter:

- `--emit-index` regenerates `decisions/INDEX.md`, `TRACEABILITY.md`, each
  `products/<p>/product.index.yaml`, and the `§5` region inside the root `OPEN.md`
- `--list-checks` prints the catalog with the severity in force
- `--delivery <folder>`, from the plugin's 4.17.0, prints only the findings on one delivery
  folder of the exchange, `in-arrivo/<ID>/`, and on the exchange as a whole: what a launched
  code session runs before it delivers

Three more supply a context the repository does not contain, and without them the checks
that need it stay quiet: `--pr-text` and `--pr-text-file` for what a change set says it is
doing, `--changed-files` for the paths it touches. See *The change set and its contract*.

If `--root` is not obvious, ask. Running it against the wrong directory produces a clean
report, and a clean report on the wrong repository is worse than an error.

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

One test, and it is the same one `references/routing-table.md` §5 applies everywhere else:

> **Apply it when the repository already contains the correct value. Propose it when
> supplying the value means knowing something the repository does not say.**

That is decidable by reading, which a list of examples is not. Three things pass it:

- **A missing `<!-- section: id -->` marker** when the section is plainly there under a
  heading and only the marker is absent.
- **A field contradicted by another field in the same front matter.**
  `artifact_type: architecture-doc` next to `schema: framework/architecture/v1` is a typo
  and the schema line says what it should have been. You are not choosing a value, you are
  copying one.
- **A `status` on an immutable that another document has already settled.** If a `DEC`
  declares `supersedes: DEC-001`, then `DEC-001` is superseded and saying so is
  transcription. `status` is the only field on an immutable this can ever apply to.

Everything else is proposed, and the boundary is worth being exact about because it is
where runs of this skill diverge. Excluding a dbt directory from `scan` is a real repair
and the framework says so, but nothing in the repository states that `models/` is not the
framework's: that fact lives in somebody's head, and a repair that needs a fact from
outside is a proposal however obvious it looks from inside. Same for `FM002` where the
front matter and the document disagree and neither is a copy of the other.

Propose a diff and wait for everything else. In particular:

- **`--emit-index`.** It looks like the safest thing here and it is the most destructive.
  It overwrites `decisions/INDEX.md` and `TRACEABILITY.md` wholesale, it does not merge,
  and it can only write what front matter can express. A project that added a column for
  why each decision still matters, or rows for where a source system enters the chain,
  loses exactly that. Run `--emit-index --check` first and show what would change. The
  validator now refuses to overwrite either file when it does not carry the
  `Generated by` line, so the accident is caught, but the refusal is a backstop and not a
  substitute for looking.

  On a work branch -- a thread, a parking line, a join -- `work.py check`, `join` and `sync`
  regenerate the views themselves, without the preview: there each view is the generator's, a
  file without its `Generated by` line is left as it is -- `check` names it, with exit 1 --, and
  what the regeneration changed is in the branch's diff, which the review reads before anything
  lands.

  The `§5` region of the root `OPEN.md` is the one exception and it is safe by
  construction: it rewrites only what sits between `<!-- generated: open-union -->` and
  `<!-- /generated -->`, the prose around it is untouched, and a register carrying no
  markers is not written to at all. Say so when you show the diff, because the file it
  edits is the one nobody expects a generator to open.

- **`FM001` on a file that is not an artifact at all**, a dbt model, a Helm values file, a
  `CONTRIBUTING.md`. This is a real repair and not a silencing: the validator was reading a
  file the framework has no claim over. It goes in `scan.skip_dirs` or `scan.skip_files` in
  the project's `framework.yaml`. Name the directory or the file, never a parent that also
  holds artefacts.
- **`FM002`** says the front matter contradicts the type. Two repairs exist and they are
  opposites: change the declaration, or change the document to match it. An `immutable`
  declared `living` might be a typo in the front matter, or it might be a document somebody
  has been editing in place for months. Find out which before touching it.
- **`FM004`**, a field still holding the template's placeholder. Almost always a scaffold
  that was never finished, and almost never something you can fill by reading: `owners`
  is the one field in the front matter that commits a person other than you, and the
  preamble is explicit that it is asked and never deduced — not from the git config, not
  from the last document that named somebody. `created` is a fact about when, and
  `derives_from: [PRB-NNN]` is either a document to write or a line to delete. Ask, or
  propose the deletion. Filling these from what is lying around is how the finding
  disappears and the fiction stays.
- **`REF001` / `REF002`**, a reference to something that does not exist. Deleting the
  reference silences the check and destroys the only surviving trace that the thing was
  supposed to exist. Look for what it pointed at, including in git history. If it never
  existed, say so in prose in the document rather than removing the line.
- **`REG002`**, an entry decided but still listed as open. The repair is a move, not a
  delete: the entry leaves `§1` and leaves a cross reference line in `§4` of `OPEN.md`. An
  entry deleted outright takes with it the fact that the question was ever asked.
- **Anything at all on an `immutable`.** The class means what it says. If the content is
  wrong, the repair is a new document with `supersedes`, and the old one moves to
  `status: superseded`. The `status` field is the only one you may touch in place, and on a
  `CHG` the fields that move with it -- `verified_by`, `withdrawn_by`, `affects` and, from 4.15.0
  pinned, or no version that reads, `depends_on` --, the last three as whoever approves changes
  writes them -- at a join, in the additive mode (`BR006`).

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

The two moves above are the cheap ways to make a finding disappear, and they are forbidden
for the same reason: the finding stops being reported and nothing records that anybody
decided anything. There is a third way, and it is the one to use, because it is the only one
that leaves the decision where the next person will find it.

`.framework/expected-findings.yaml`, at the project's root:

```yaml
require_all: false        # optional; `true` makes every unannotated warning an error, but those AN003 names
expected:
  - code: REG015
    path: OPEN.md
    reason: >
      why it stays, in enough words that somebody who was not here can weigh it.
    clears_when: >
      the event after which it can no longer stay. An event, never a date.
```

All four fields are required on every entry. A warning named here is still reported, in its
own group, with the reason and the condition printed under it, and the report says how many
warnings carry an annotation whether or not `require_all` is on. Nothing is hidden and
nothing is silenced: what changes is that the report can now tell a finding somebody ruled
on from a finding nobody has read.

From 4.16.0 pinned, or no version that reads, a product may keep its own beside it:
`products/<p>/expected-findings.yaml`, with `expected:` alone, ruling on what is under
`products/<p>/` and on the decisions whose `products:` names the product whose folder is
`p`, alone, outside `scope: platform`. Not on an initiative, not on `_meta/corpus/<p>/`: those stay at the root.
The root still covers everything, a product's paths included, so the split is optional and a
project that moves nothing validates as before; what moving buys is that a product's file
changes nothing of how the root or another product is judged. A row of a product's file on
anything that is not that product's is not applied, and is an `AN001` on that file saying
where it goes; a row on a decision no longer on the disk is an `AN001` as stale, in whichever
file. A pair written both at the root and, in its place, in a product's file is no finding:
the product's reason is the one printed; out of place, the root's is, and the `AN001` stays. `require_all` is the root's alone: written in a product's file it
stops the validator, as an unknown key does, and so does a product's file that does not
parse. Below 4.16.0 pinned nothing under `products/` is read as annotations.

Three things it will not let you do, and each is an `error`:

| | |
|---|---|
| `AN001` | an annotation matching no finding. The claim is about nothing, and a reason left standing for a finding that is gone reads as current. When the finding is repaired, the annotation goes with it. From 4.16.0 pinned, or no version that reads, also a row of `products/<p>/expected-findings.yaml` on what is not `p`'s, which is not applied. Reported on the file that carries the row |
| `AN002` | an annotation on a finding reported at `error`. An error that can be explained away in one project has stopped being an error. If the check is wrong the repair is in the framework, not in a paragraph here. Reported on the file that carries the row |
| `AN003` | a warning with no annotation, only where `require_all: true` says the list has to be complete. Not on `EXC001`-`EXC004` and `EXC007`, the upkeep of the exchange, a folder that differs on every machine: a list in a shared file cannot rule on them; since 4.12.0 not on `FW001` and `FW003`, which say which validator and which commit of the framework a machine runs, while `FW004` and `FW005`, the version or the pin line that is wrong, are the document's and count -- below 4.12.0 pinned that pin line is still an `FW003`, and counts as it did --; and from 4.12.0 pinned, or no version that reads, on a thread's or a parking branch, whose warnings the join counts, only on `EXC005` and `EXC006`, which can say an exposure on that machine the join never sees, and whose way out is the repair |

**You may propose an annotation. You do not write one on your own.** It is a decision about
what this repository accepts, with the same weight as `XP003: off` in `framework.yaml`, and
the two failure modes are the same: an annotation written to make a report go green is the
deletion of a finding with extra steps. Show the finding, say what you think it is, and let a
person write the reason. What you may do without asking is the opposite direction: when a
finding named in that file is gone, say so, because the entry is now `AN001` waiting to
happen.

`clears_when` is an event and not a date, in the same form as `trigger` on an open entry and
for the same reason: a date written on something undecided is read as a promise by whoever
finds it next.

**A decision that leaves something unregistered says why itself.** From 4.16.0 pinned, or no
version that reads, `REG014` is not annotated on a decision that is new or still `proposed`:
the decision carries `unregistered_reason`, a sentence beside `[unregistered]` in its
`leaves_open`, and `REG014` is not reported on it -- the message on a `proposed` one says so.
Writing the field on a `proposed` one that is annotated, the annotation goes in the same
change, or it is an `AN001`. On a `proposed` decision already on the main line the field is
a change of an immutable other than its `status`: in the additive mode whoever holds `join`
writes it, at a join -- taking the annotation away is still `administer`'s --, and the strict
profile gives it `AUT003` in the diff of a request.
An `accepted` decision is not touched: it keeps its annotation, `REG014` goes on being
reported on it and the annotation goes on covering it. Below 4.16.0 pinned the field is not
read, and the annotation is the way. The sentence is a person's, as an annotation is: propose
it, do not write it on your own.

## A field no value of which is true

The same failure one level down, and the one the registry describes about its own
vocabularies: faced with a field where every value would be false, the careful writer leaves
it empty, and the empty field is indistinguishable from one nobody read. There are two repairs
and they are not interchangeable.

> **The criterion.** If there is an event after which the field would have a true value, it is
> `unanswerable`. If there is none, it is a value that names the state.

**No event, so a value.** `products: [none]` on an open entry whose subject is the repository
itself or the tooling it is checked with. It binds no product and never will, so there is no
condition to write and none is asked for. The entry appears under no product heading and gets
its own section in the generated union. `[all]` there would be untrue in the field almost
everything joins on, and leaving it empty is what `REG011` exists to report.

**An event, so a declaration.** On any record of any map:

```yaml
CMT-007:
  to: the evaluation committee
  status: open
  unanswerable:
    feasibility:
      reason: >
        each capability is buildable alone and the eleven together are not.
      settled_by: >
        the decision on the scope.
```

Both keys required, only fields the map declares, never a required one. `UNA001` reports a
field declared unanswerable and filled in anyway, `UNA002` a field that is not an optional
field of that map, `UNA003` a date where `settled_by` wants an event.

**The test that separates the two:** try to write `settled_by`. If it means inventing an
event, this is not `unanswerable`, and either a value names the state or the vocabulary is
short one and that belongs in the framework rather than in the entry.

The same rule as the annotation file applies here: **you may propose, you do not write one on
your own.** A field declared unanswerable is a claim about what is knowable, and a validator
going quiet is not evidence that it is true. What you may do unasked is the reverse: when a
declared field has become answerable, say so, because it is a `UNA001` waiting to happen.

## The second pass: do the documents still agree with each other

Everything above is the validator and what to do with what it says. The validator checks
that **the link exists**: that `derives_from` points at something, that the `DEC` is there,
that the section is there, that the `status` is in its enumeration. It cannot check that
**the two ends say the same thing**, and that is a different question with a different
failure: a `DEC` that decided Postgres and an `ARC#current` that still describes the queue
it replaced both validate, are both linked correctly, and contradict each other.

This pass is that question. **Run it when asked, not on every invocation.** It costs a read
of the artifact set, and a skill that costs more than it saves gets switched off, which is
the framework's own rule about itself. But when it has not run, **say so** — a clean
validator report read as "the documents agree" is exactly the silence this pass exists to
remove.

### Do not invent the checklist

When performing this requested semantic pass or a change-impact review, read
`references/operational-memory.md` and work in analysis mode: locate the required sources by
reading them, and use before/after code bundles only when they are explicitly supplied.
Do not replace the validator with a summary or start a provider during an ordinary
documentary audit. Report unavailable code and remaining readings; inference is not a
discovered fact.

The pairs are already written down: `references/routing-table.md §2` is the cascade, and
this pass is that table **read backwards**. Where the cascade says *if you write A you must
also update B*, this asks *does B still reflect A*. One source, not two, and the same reason
as everywhere else here: a second list drifts from the first and nobody notices.

Enumerate from what is generated, not from what you remember reading. `decisions/INDEX.md`
carries every `DEC` with its scope, status and products; `products/<p>/product.index.yaml`
carries that product's living artifacts and open entries. Run `--emit-index --check` first:
if the indices are stale, the enumeration you are about to build from them is stale too.

| These have to agree | The question |
|---|---|
| accepted `DEC scope: architecture` → `ARC#current` | does the architecture describe what the decision decided, and did `#target` move with it |
| accepted `DEC scope: product` → `PBR` | does the brief carry the capability, the scope or the outcome the decision changed |
| accepted `DEC scope: platform` → `PLATFORM.md`, and `products:` | does the substrate document reflect it, and does the decision list **every** product |
| `GLOSSARY` term that is also a field of a `DC` → that `DC` | the same definition on both sides, and did the contract's version bump |
| a `GLOSSARY` metric used by more than one product → each product | does each compute it with that formula. If they cannot, they are two metrics and need two names |
| `CMT` out of technical reach → `RSK` **and** `OPEN.md` | `XP007` now asks the mechanical half — is there a live risk naming the promise. What is left here is the half no check reaches: is the entry in `OPEN.md` there, does the risk say something true about the exposure, and has the renegotiation actually been had |
| a numeric promise in `COMMITMENTS` → an `EVP` threshold | the two must not come apart: a promise with no threshold is unmeasured, a threshold with no promise is unowned |
| `ARC#delta` → `#current` and `#target` | is the delta still the difference between them. A stale delta is a silent lie |
| `WF#delta` → `#current` and `#target` | the same |
| a `PBR` capability that depends on another product → an internal `DC` | does the contact point have a contract |
| `OPEN.md` open entries → the accepted `DEC` set | is a question still listed as open that a decision already answers. `REG002` catches this only when the `DEC` names the entry in `derives_from`, which is the minority of the cases: the rest are here |
| each register → the product whose directory it sits in | is every entry actually about that product. `REG008` catches the ones that declare another product; the ones that declare nothing and are still misfiled are here, and they are the common shape — an entry written while working on one product and filed where the session happened to be |

### The way this pass fails, which is not by missing a pair

Two filters make the enumeration affordable, and both are worth having: **does the downstream
document name the decision**, which is cheap and finds absence, and **what has been accepted
since this document last moved**, which bounds the reading. A document that **names a decision
and contradicts it passes both**. The citation resolves, so the first is satisfied by the very
sentence that contradicts it; and if the contradiction is older than the window, the second
never looks at it.

It is not hypothetical. A platform architecture carried a paragraph listing five choices as
deliberately left outside two decisions, and one of the five was decided by one of those two
decisions in its own first section. The document cited, in the same sentence, the decision that
contradicted it. It stood for thirteen days, through a coherence pass run inside that window.

**The countermeasure is cheap and it is where to spend the reading.** For each accepted decision
whose scope maps to a document, read that decision's **section headings** against what the
downstream document says about the same subject. A decision's `§` headings are one line each and
state what was decided, so a contradiction of this kind is visible from the heading alone,
without reading either body. Naming the decision is not evidence of agreeing with it, and that
is the sentence to carry into the pass.

This heading pass is a triage aid, not full decision reading. Once a decision is applicable
to the operational assessment, read its Decision, Consequences and any Review condition in
full; include Alternatives for reconsideration, as the shared operational reference requires.

`evals/behaviour/audit/cases.yaml` carries a repository built for exactly this shape, where the
validator reports nothing at all and one document cites a decision and describes the arrangement
that decision removed. It runs only by hand, because the eval suite needs a model and is not in
CI, and it is the only thing that measures whether this section works.

### The three rules of this pass

**It proposes, it never applies.** A structural finding can sometimes be repaired by
transcription. A disagreement never can: both ends may be right, and which one holds is the
question. `ARC#current` may be stale, or the `DEC` may have been superseded by a
conversation nobody wrote down, and those want opposite repairs. Show both, with their
provenance, and ask — the same move `references/routing-table.md §4` prescribes for a
conflict found while writing.

**Say what agreed.** Every pair examined is reported, including the ones that were fine.
This pass exists because an absence of findings was indistinguishable from an absence of
looking, and reporting only the disagreements rebuilds that hole one level up.

**Say what you could not check.** A pair whose second end does not exist yet — a `CMT` with
no `EVP` to hold its threshold, a delta with no target — is not agreement, it is a pair you
could not read. Name it. A capability whose truth lives in the code and not in a document is
the same case: this pass reads documents, and where the answer is in a repository it says
which repository and stops.

## The change set and its contract

An operational context reports the declared mandate, not trusted approval. For an external
contribution, an approved CHG introduced only in that contribution cannot independently
authorize it. These legacy PR checks do not establish a trusted documentary base; state that
limit and use the project's review process. For the opt-in `strict-contribution` profile,
read `references/contributions.md`: it verifies an independent CI-selected documentary
base, exact path/artifact obligations and authenticated receipt witnesses. Use
`--profile strict-contribution` with `--trust-input` supplied by that trusted controller,
never reconstructed from the PR's own claims. Missing access or receipts blocks this
profile; do not substitute a legacy pass. Structural impact is not a semantic-preservation
proof and a reading report is not execution evidence.

A pull request is the one moment where the documents and the work are in the same place, and
until `PR001` to `PR004` existed nothing looked at them together. The framework has exactly
one authorization — a `CHG` at `status: approved` — and it was defended by people
remembering it.

```bash
git diff --name-only "origin/$BASE...$HEAD" > /tmp/changed.txt
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/validate.py" --root <project> \
    --pr-text-file /tmp/pr.txt --changed-files /tmp/changed.txt
```

| | What it says |
|---|---|
| `PR001` | the change set cites no `CHG`, and carries no `no-chg: <reason>` line |
| `PR002` | it cites one that is not in this repository |
| `PR003` | it cites one that is `draft`, `rolled-back` or `withdrawn` |
| `PR004` | the `ICG` says the change touches architecture, data or risk, and the diff does not touch the artifact that owes an update |

`ci/PULL_REQUEST_TEMPLATE.md` and `ci/pull-request.yml` are the two files a project copies
in. They are not artifacts and carry no front matter, which is why they are not in
`templates/`.

**What none of them can check** is whether the change set stayed inside what the contract
said must not change. That is field 2 of the `CHG`, it is the most expensive gap in the
framework, and it is a reading. If you are asked whether a pull request is ready to merge,
run these, then read that field against the diff and say which of the two you did. The
plugin's `framework-data-ai:critic` does that reading: give it the diff, the `CHG` and the
absolute path of this framework, the parent of `references/`, and it says, item by item,
whether the change touches what must not move. Run the critic itself
here, not the reviser the preamble runs on your own work: the reviser fixes what the critic
finds, and a pull request somebody else wrote is not yours to fix. Say what it found, and
say so if it did not run;
the items it says it could not judge from the diff alone are not read, and are said as such.
An edge case it gives -- a rare case, with its conditions, whose damage can be undone --, from
4.17.0 pinned, or no version that reads, is said as one, not as a reason to stop the merge, and
proposed as the `KI` it would be, for whoever holds the change to write
(`references/preamble.md`, *An edge case is written down, not asked*); below, it is said as
substance.
If it says it left objections out, ask a new critic for a resumption with no corrections: the
diff, the `CHG`, the framework's path, its objections and the points it names. What is still
left out after that was not read, and is said as such.

The repair for `PR004` is not always the missing update. A classification can be wrong, and
then the `ICG` is what moves — but an `ICG` is `immutable`, so that is a new one that
supersedes it, not an edit. Propose, do not apply: which of the two is wrong is exactly the
question.

## Documentation written on branches

**In the additive mode** -- `mode: additive` in `.framework/work.yaml` -- the pieces of work are
threads the to-do computes, and they land on the main line at a join, by a local merge and with
no pull request: the `contribute` skill carries that procedure, and `references/additive.md` the
rule of what a thread writes. Of what follows, the reservations, `sync` and the checks with
`--base` hold for each thread's branch; a thread is taken with `open --thread`, not with a list
of elements, and when its work is over it is left to the join, not released: a work branch
without claims, other than a parking branch, is an abandoned thread, which no join lands.

When `.framework/work.yaml` exists, the documentation is written one piece of work per branch,
and each branch lands through a pull request. `skills/audit/scripts/work.py` carries the
mechanics, and none of it is yours to run without the person's word but `reserve`, which the
skill writing a new identifier runs itself, before writing it; `check` in the worktree of a
work branch, which writes there only the views and reaches nothing; from 4.12.0 `renumber`,
which the skill of whoever holds a branch runs as soon as a number the branch created is found
taken, since a number is form; and `meetings`, at a join, which writes its cards and nothing
else -- from 4.16.0 pinned on the join's branch, or no version that reads, with no `--out`, in
the join's folder `_filoni/ricongiungimento-<n>/incontri/` of its worktree, a text of the join
committed with its review's log; below, in the session's scratchpad, where its `--out` says,
and nothing in the repository --:

```bash
W="${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/work.py"
python3 "$W" --root <project> open --who "<name>" --branch od-042 OD-042   # claim, branch, worktree
python3 "$W" --root <project> reserve DEC --who "<name>"                   # before writing a number
python3 "$W" --root <project> list                                         # who works on what
python3 "$W" --root <worktree> check                                       # offline round
python3 "$W" --root <worktree> renumber DEC-012 --who "<name>"             # a number taken
python3 "$W" --root <join worktree> meetings                               # where threads meet (below 4.16.0, --out <scratchpad>/incontri)
python3 "$W" --root <project> sync                                         # bring the branch up to date
python3 "$W" --root <project> release OD-042 --who "<name>"                # when the work is over
```

With the sandbox, `reserve` and `renumber` are run with `$W` written out, the absolute path of
`work.py` on this machine, and each call alone, with no assignment before it: that is the text
the settings let out (`references/workstation.md`).

`--who` is the person's name as they give it; never read it from `git config`. A claim
refused is an answer, not an obstacle: say who holds it and since when, and let the person
decide whether to join that branch, wait, or speak to them. Never write a new identifier
before `reserve` has returned it -- the skill that writes it runs `reserve`, with the name of the
person it works for, and nobody has to remember it --, and reserve from the work branch that
will write it: the reservation names the branch, and `BR003` asks that it be this one. A family
numbered per product (`RSK`, `INC`, `SIG`, `ANA`) is reserved with `--product`, and claimed as
`<product>:<ID>` -- `platform` or `repository` in place of the product where its register is
filed outside one; a product the branch itself creates can reserve once its manifest is there.

Nothing is written on the main checkout of a project that declares `.framework/work.yaml`,
the parking-lot line included: it goes on the branch of the work in which it was found, and
a session with no work open opens one for it. Bring a branch up to date with `sync` only,
never with a plain `git merge` or the "Update branch" button of a pull request: those merge
without refusing a number both sides created. `sync` also brings in, first, commits someone
pushed to the same work branch from another clone, and refuses there too a number both created:
after a fast-forward the main line comes in the same run, after a merge on the next one. A
number refused is renumbered on this branch, `renumber`, and `sync` run again; on a join's
branch only a number the join wrote, as below for `BR001`.

`sync` resolves only what is mechanical and stops on content. A file it leaves in conflict is
two texts of which one holds, and when the text is a decision's, which one holds is for
whoever decides that matter: show both, with their branch and author, and ask. After a merge,
the living documents it produced owe a reading -- a merge records no reading, and `LC006` says
so -- which the person attests. Not where `.framework/work.yaml` says `rereading: optional`,
from 4.12.0 pinned, or no version that reads, the default of the additive mode where it says
nothing: there nothing is owed on a thread's or a parking branch, a join's text owes nothing
either -- on the join's branch read with `--base`, from the same version, it is read as on the
main line after the merge --, and `LC009` reminds of what a join brought once it has waited
past `thresholds.unread_days`.

Before a pull request is proposed for merging, fetch, and run the validator against the main
line as the remote has it now -- a stale `origin/main` passes what the real one would not:

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/work.py" --root <project> list   # fetches
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/validate.py" --root <project> --base origin/main
```

`BR001` is a number this branch created that the main line has too: renumber this branch's, with a
new reservation -- `work.py renumber <ID>`, which reserves the next number, renames the files that
carry the old one, rewrites it in what the branch changed, `_filoni/` included, regenerates the
views and commits, pushing the reservation's tag and not the branch, and says what it could not
change; run it without asking and say it in your answer. `BR002` is a decision deciding an entry
the main line has already closed: put the two decisions side by side for the person, and do not
choose. `BR003` is a number written without a reservation: renumbered the same way. On a join's
branch only the join's own numbers are renumbered: `join` leaves out, before merging, a thread
whose new number is taken or not reserved for it, and a number a merged thread created is never
renumbered there -- whoever runs the join takes that thread off, `join --drop <thread>`, from
4.16.0 pinned on the join's branch, or no version that reads, and below abandons it
(`join --abandon`) and opens it again without that thread, which `renumber` refusing it says.
`BR006` is a mandate withdrawn, its
forecast moved or, from 4.15.0 pinned, or no version that reads, what it waits for, its
`depends_on`, when or where it may not be: say which of its cases it is, and leave the move to
whoever runs a join, there; from 4.12.0 pinned, or no version that reads, also `hotfix: true`
written or taken off on a thread or a parking line, which whoever runs a join writes, on its
branch.
From 4.12.0 pinned, or no version that reads, it is also a mandate brought back out of `withdrawn`:
it stays withdrawn, and what it would have done comes back as a new `CHG`, deriving from it or from
the decision. `ci/branches.yml` runs the same comparison on every pull request, and opens an issue
for what reaches the main line without one; `ci/refs.yml`, copied beside it from 4.12.0, opens
another, after the fact, for a reservation deleted or moved, a delegation moved and a work branch
pushed with force -- a copy from 4.16.0 also for a join's saved tip, `salvataggio/`, deleted or
moved.

## The exchange between sessions

When `.framework/sessions.yaml` declares `exchange:`, sessions hand each other material in a
place outside the repositories: a folder per element in `in-arrivo/` until the documentation
session has integrated it, in `integrati/` afterwards with an `INTEGRATO` saying which
commit took it in and where each part went, a `risorse.md` per element listing what the work
created outside the repositories, and a closing declaration per session that writes one.
`references/contributions.md`, *The exchange between sessions*, describes each; this is what
to do with it.

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/exchange.py" --root <project>
```

lists what waits, elements done and still in `in-arrivo/` first, then the deliveries by age, the
briefs with nothing delivered yet, below 4.12.0 pinned the resources of elements done with their
commands, and the declarations not attached to an element. The validator reports the same place as
`EXC001`-`EXC007`, all warnings, and only where the place exists: a CI runner has the repository and
not what sits beside it, so a clean CI run says nothing about the exchange.

What each finding asks of you, and none of it is a fix you apply in silence:

- **`EXC002`, done and not moved.** Check that the delivery was integrated: the change's
  §Verification, the entry the measurement was about. If it was, propose the move and the
  `INTEGRATO`, with the commit that integrated it -- `exchange.py --root <project> integrate
  <ID>`, `--commit` when that commit is not `HEAD`, which writes both and leaves an `mr.md` to
  place by hand. In the additive mode a thread still open runs it from its worktree
  (`contribute`); once a join has landed it, the main line no longer holds
  `_filoni/<slug>/consegne/<ID>/`, and `--commit` is the commit that does, which the join
  merged: the thread's, or, for a mandate no thread held, one of the join's branch before
  `--finish` --; if it was not, that is the work, and the state that says done is the thing
  to raise.
- **`EXC004`, a resource still there**, below 4.12.0 pinned: from 4.12.0, or no version that
  reads, it is retired, and the resources belong to whoever created them: nothing to propose.
  Propose the removal with the command in the row, one row at a time, asking whether
  the row is this machine's. Run it only on the person's approval, then delete the row. A row
  of a delivery carried by hand from another machine, which the session that brought it in
  should have moved to the note above the table, goes there now, with its command for whoever
  is on that machine, and is not run here (`references/contributions.md`, *What a mandate
  creates outside the repositories*). A worktree with uncommitted work in it is the person's to
  look at before anything is removed.
- **`EXC005`, credentials where they should not be.** At every version pinned, since it is an
  exposure on the machine of the person in front of you: say where the copy is and which keys it
  holds, from the list. Never open the file to find out, never print a value, and propose the
  deletion, running it only on that person's yes.
- **`EXC001`, `EXC003`, `EXC006`, `EXC007`, the shape.** The repair is a rename, a move into
  the element's folder, a line in `INTEGRATO` or in `risorse.md`. Propose it; the material is
  somebody's delivery, and its name is the only thing joining it to its element.

At the end of a session, the declaration the preamble asks for goes in the element's
`sessioni/`, or in the exchange's when the session worked on no single element.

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
