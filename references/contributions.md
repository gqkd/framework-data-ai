# Contributions: approved base, bounded scope and execution evidence

Use this for external contributions and multi-repository PR assessment, and for the
exchange where sessions hand each other material (the last section). It extends, not
replaces, the operational reading procedure. No branch-local CHG, PR body or uploaded
JSON authenticates its own authority.

## Two explicit profiles

- **legacy** remains the default of `validate.py`: existing checks, severities and
  `no-chg` handling are unchanged. Its output explicitly says authority is not verified.
- **strict-contribution** is opt-in through CLI, never selected by a proposed
  `framework.yaml`. It reads Git objects at full commit IDs, not working-tree files.
  It verifies a separate CI-controlled input; missing history, access, policy or evidence
  fails closed. It does not execute code, install providers, fetch or merge anything.

```bash
python3 -I -B /path/to/framework/skills/audit/scripts/validate.py \
  --profile strict-contribution --trust-input /trusted/run/input.json \
  --pr-text-file /untrusted/pr-body.txt --json
```

Strict mode always emits JSON. Exit 0 is a passed **bounded mechanical gate**, 1 a failed
gate and 2 an invalid invocation/input -- from the plugin's 4.20.0 an invocation that is wrong
too, which up to 4.19.x was exit 1 with no JSON. It rejects index writes and a caller's
changed-file list: paths are recomputed from Git objects, retaining deletions, mode changes and both
sides of a rename. Links/submodules needing observation fail instead of being followed.
It reads a document's metadata as the validator splits it: between `---` lines, or the whole
of a YAML file whose first line that is neither blank nor a comment is `schema:`. From 4.20.0
a file with a line `schema:` further down, which this profile alone read as a bare YAML
artifact, is refused as an input that does not read, as a block never closed is.
It is not a complete documentary audit: keep the ordinary validator and semantic review.

## The trust boundary belongs to the CI controller

`schemas/memory/contribution-input.v1.json` is the input contract. The controller, not
the contribution, constructs these fields:

| Input | What the controller must establish |
|---|---|
| `framework_commit` | Full pinned commit of a clean, trusted framework runtime; dependencies installed in an isolated environment |
| `author` | Contribution author's authenticated hosting identity; a no-chg reviewer must be a different person |
| `documents.repository/root` | Stable remote identity and the matching authorized local Git object store |
| `documents.approved_tip` | Actual tip of an allowed protected/reviewed branch, read from the hosting service |
| `documents.commit` | Requested mandate commit, available and ancestral to that approved tip |
| `documents.proposed` | Exact documentary revision under review, or the same mandate commit when documents are unchanged |
| `repositories` | Logical repository IDs, independently authenticated remote identities, local stores and exact base/head commits |
| `receipts` | Paths, canonical digests, producer and run IDs after authenticating the producer, run and downloaded artifact |
| `exception_review` | Only after independent review of the exact no-chg request; never copied from a PR |

A file being outside a checkout, a SHA matching a JSON file, or a field saying
`trusted: true` is not authentication. These inputs are a **trusted caller API**, not a
new signing service. The verifier checks consistency against the supplied trust anchors;
it cannot independently establish a hosting identity from a local filesystem path.
An untrusted workflow can forge a whole input: its output must never be a required
authoritative check. Use an approved workflow/pin and protected review rules.

There is no automatic fallback to the documentary repository's latest main. Missing
cross-repository access is an unavailable gate, not a successful partial approval. Never
give fork code documentary credentials, shared privileged caches or a wider documentary
scope than its mandate names.
Classifications/exclusions restrict selected documentary evidence; they are not an ACL.

## The approved policy

Copy/adapt `ci/contribution-policy.example.json` to
`.framework/contribution-policy.json` in the documentary repository, then review and
commit it **before** the implementation it governs. The strict profile reads the policy
from the mandate commit and checks that it still agrees with the approved tip. A policy
introduced or broadened only by a PR cannot authorize that PR.

From 4.16.0 pinned -- or no version that reads, for the to-do, `work.py` and the validator;
the strict profile runs only with the runtime of the version pinned -- the policy may be split
by product. `.framework/contribution-policy.json` keeps the keys of the repositories --
`schema`, `document_repository`, `classifications`, `exclude`, `repositories`, `tests`,
`exception_reviewers`, `exception_tests` -- and, no longer required, `mandates`;
`products/<p>/contribution-policy.json` holds `schema` and `mandates` alone, the blocks of the
changes of `products/<p>/changes/`. Each block is written once, at the root or in its product's
file, and every reader reads the two as one -- the strict profile only the files of the products
of the changes a request cites, each validated whole (below); `work.py join`, for the repository
of a change named by its bare identifier, a product's file only where the main line holds that
change in that product's `changes/` alone. None reads a block in a product's
file whose key is not `products/<p>/changes/<file>` of that product, or a key written both at the
root and in its product's file; a key other than `schema` and `mandates` in a product's file is
not read, the to-do and `work.py` reading its blocks all the same and the strict profile not
reading the file; a product's file that does not read is read by none: `CHG006` says them, and
in the additive mode `work.py join --finish` and `--merge` refuse them.
Nothing has to move: a project splits when it wants, and a block at the root stays there. Below
4.16.0 pinned only `.framework/contribution-policy.json` is read.

The addresses of the policy, `document_repository` and each of `repositories`, are compared
with what the controller observed as one repository however written: with or without `.git` at
the end, in any of the forms `git@host:org/repo`, `ssh://` and `https://`, the host in any
capitals, and on `github.com`, `gitlab.com` and `bitbucket.org`, which tell none apart,
without regard to the capitals of the rest (4.20.0; to the letter up to 4.19.x, where a `.git`
refused every contribution with `AUT001`). On any other host the path is compared with its
capitals: there two addresses a capital apart may be two repositories. The address a product's
manifest declares for a code repository is still compared with the observed one as before,
capitals of the path included.

The policy binds existing CHG paths to machine-readable path prefixes, required repository
sets, specifically affected artifacts and mandatory test IDs. These are operational
selectors that the prose cannot supply deterministically, not copies of What changes,
Preservation or Acceptance. CHG/ICG/DEC remain authoritative for meaning and classification.
The policy cannot create a mandate, approve a draft or remove its three required sections.
Missing bindings require curation; the engine does not invent them from filenames or graphs.

Each binding contains:

- `repositories`: every code repository to include in the assessed/tested set, including
  declared unchanged consumers when the mandate needs them.
- `paths`: exact relative file/directory prefixes per repository ID; `documents` denotes
  the documentary repository. No globs, absolute paths, parent traversal or empty root.
  Files other than Markdown/YAML or the policy JSON -- from 4.16.0 pinned a product's
  `products/<p>/contribution-policy.json` too -- need a matching explicit code-repository
  observation of the same base/head; co-located code is not silently treated as documentation.
  This conservative file filter is not semantic classification of YAML or embedded code.
- `obligations`: impact plus exact authoritative artifact path. Data impact needs the
  affected DC and an increasing semantic version; an unrelated DC cannot substitute.
  Architecture/risk need their specifically bound ARC/RSK. Consumer notification and
  semantic correctness still need evidence and review.
- `tests`: mandatory test IDs. Command arrays and allowed producer IDs have one home in
  the policy's test catalog. Their commands are **compared**, not executed by the verifier.

Classifications come from the accepted ICG in the trusted base, joined through qualified
candidate identity. Architecture requires a cited accepted DEC there. No AI EVR is demanded
prematurely at the PR that builds the feature: evaluation/release obligations retain their
existing lifecycle. Nothing in this phase certifies deployed versions.

The complete immutable body and normative metadata are compared, including prose outside
section markers. The status and the closure metadata of a `CHG` -- `verified_by`,
`withdrawn_by` -- and its forecast, `affects`, can change without rewriting the mandate: the
forecast authorizes nothing, paths and obligations being the policy's, so since 4.10.0 an
approved mandate no longer freezes it. From 4.15.0 pinned the same holds for `depends_on`, what
the mandate waits for, which orders the work and authorizes nothing: the strict profile runs only
with the runtime of the version pinned. Status regression, rollback, withdrawal or revoked
current approval cannot authorize work.
The policy and rules must remain consistent with the approved tip; linked mandates and
classifications are rechecked there. A superseding document is not an edit of history.
From 4.16.0 pinned the policy compared is the root and the file of the product of each change
the request cites, each with the approved tip, one present on one side only counting as
changed; the file of a product no cited change belongs to is not read, so a policy changed for
one product does not invalidate a request of another. A key of a cited change written at the
root and in its product's file is `AUT004`, as is a cited change with no block; the file of a
cited change's product that does not read, or holds a key other than `schema` and `mandates`, is
`AUT001`; a root with no `mandates` passes a `no-chg` request. A block of a cited change written
in its product's file that names a repository of another product -- `repository:product:<q>:…`,
`<q>` read as the folder whose manifest declares it, or as a folder where none does -- is
written in the output's `limitations` and does not stop the gate: a mandate of one product on
the code of another is legitimate.

## Receipts and fast-cycle versus mandatory tests

`schemas/memory/execution-receipt.v1.json` carries producer/run/test, command array,
documentary repository+commit, canonical policy hash -- from 4.16.0 pinned, where the file of
the product of a cited change is read, the digest of the canonical JSON of
`{"policy": <the root's>, "products": {"<p>": <that file>, …}}`, each file as the trusted base
holds it; with none, the root's as before --, **the whole exact code set**, result and exit
code. The controller authenticates its
source and supplies a separate witness digest; `sha256(canonical_JSON)` is integrity, never
the signature of a test execution.

Run test code only in a separate unprivileged, disposable job, against the exact declared
checkouts. Verify checkout cleanliness/contents and environment before execution; bind
the producer identity to a trusted orchestration definition, not a PR-defined test wrapper.
Collect the result after execution, including nonzero exit codes. Authenticate artifact
origin and run/head identity before forwarding a witness. Do not execute commands taken
from a downloaded receipt or retrieved document.

A receipt for an earlier commit, a missing consumer, another command, policy or documentary
base cannot attest the new set. Missing, failed, duplicate and unverified receipts block.
`selected_tests` lists optional fast-cycle choices; it cannot subtract from the union of
mandatory tests for all cited mandates. A graph can add suggestions, not cancel acceptance.
No wall-clock age is used as a substitute for version identity or producer authentication.

`no-chg: <reason>` remains possible. In strict mode, the controller supplies an approved
reviewer and `request_hash = sha256(canonical_JSON({document, proposed, code_set, reason}))`
after reviewing exactly that request. Reviewers come from the approved policy.
The reviewer must differ from the authenticated contribution author, case-insensitively.
Changed reason/head/base invalidates the review. Exception tests remain mandatory; a code
exception cannot pass with an empty test binding. Ordinary human merge review is still due.

A hotfix nobody who approves changes could authorize in time goes with
`no-chg: hotfix <reference>`, from 4.12.0 pinned or no version that reads; afterwards whoever
approves changes -- in the additive mode whoever runs the join that brings it in -- writes the
`SIG`, the `ICG` and a `CHG` with `hotfix: true` that says it was authorized after (`cycle`, *A
hotfix*; `contribute`, *The hotfix*). Where the policy of the code has no `exception_reviewers`,
`no-chg` never passes (`AUT006`): the hotfix is approved before its code goes, as any change -- in
the additive mode through a lightning join, the join open abandoned first, or on that join once
its whole review is done, closed at once; from 4.16.0 pinned, or no version that reads, only
where the join open is on the hotfix's areas: beside a join open on other areas, the lightning
join of a product opens on its own. Either way its code follows the project's road to
production, pre-production included.

## GitHub adoption and limits of the supplied assets

`ci/pull-request.yml` remains a low-permission **legacy** asset, now passing base/head
through quoted environment variables as well as PR text. No `pull_request_target` or
privileged execution of proposed code is added.

`ci/contribution.yml` is an optional, manually dispatched **documentary-PR** example,
running from the repository's default branch. Its controller checks the PR's base identity,
default/protected branch and exact commits via GitHub, fetches objects without checking out
the PR, and invokes the clean pinned runtime. It never fabricates receipts: mandates
requiring code repositories/tests remain blocked until a trusted integration supplies them.
It is not an automatic required PR check and does not configure protections.

For multi-repository code CI, reuse the same verifier/input contract with the organization's
authenticated object/receipt collector. This host-specific collector is an adoption
integration, not a generic untrusted-artifact download step. Protect its inputs and source,
require it on the exact head/merge candidate being merged and rerun after any set changes.
The framework cannot configure those remotes or authenticate private CI runs by assumption.

Adopt `ci/CODEOWNERS.example` only after replacing the team. Require code-owner review for
workflow, framework pin, policy and mandate changes; require review of the latest push,
restrict bypass rights and keep test jobs without secrets/write permissions. CODEOWNERS
alone does not enforce review.

GitHub's [secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use)
supports environment-variable handling, least privilege, immutable action pins and
separation from untrusted execution. Its [CODEOWNERS documentation](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
explains how required approval depends on repository protection configuration.
The supplied workflow is locally tested with synthetic API/Git inputs; a live remote run
and protections must be verified when a project adopts it.

## The exchange between sessions

A project where one documentation session and several code sessions work in parallel hands
material between them: a brief going out, a verification, the text and the link of a merge
request, evidence and a contribution policy coming back. Every rule above says where that
material ends up. None said where it waits, or when it goes, and after six weeks of parallel
sessions the folder holding the repositories was full of worktrees already merged, deliveries
already integrated and copies of credentials nobody removed. This section is the rule for
when. Every project has the place: `_scambio` beside the repositories, which the guard lets
every session write in and the template's section of `AGENTS.md` on where a session writes
names -- the one on review, up to 4.18.2. Declaring
it is what turns on the rest -- the rule below with its fixed names, `risorse.md` and the
closing declaration, the brief `cycle` writes there and the delivery `contribute` takes from
there, the section of `AGENTS.md` that says the rule, `exchange.py` and the checks of the
validator: a project that declares no exchange has the place and none of its discipline, but
for the rule on copies of credentials where it pins 4.12.0 or later, or no version that reads
(*Copies of credentials*, below). Below 4.13.0 pinned declaring it is optional. Where the
project pins 4.13.0 or later, or no version that reads, it is a requirement to implement, with
the command line of Claude Code, `claude`, on the machine of whoever implements: every code
session is launched by a documentation session on its brief in the exchange, and delivers
there (*The code session, launched*, below), so with no exchange declared `exchange.py code`
refuses and no code session starts. In the additive mode the `exchange:` line enters with the
join that brings the project to 4.13.0; outside it the documentation session proposes it, on
the person's yes; `work.py doctor` checks both requirements and says how to meet them.

### The place

A project declares it in `.framework/sessions.yaml`, relative to the root of the
documentation repository, outside it:

```yaml
exchange: ../_scambio
```

Not in `framework.yaml`, for the reason the annotations are not there either: a key that file
does not know stops every validator released before it, the one `migrate.py` rebuilds and
the one a CI job pins alike. A hidden path is invisible to all of them, so the file can be
written the day the project adopts this version, or any day after. The day it is written,
`migrate.py --root <documentation> --adopt` puts the section on the exchange into
`AGENTS.md`: nothing runs it by itself, and until it runs the report lists the section.
`migrate.py` lists a value written for `EXCHANGE_PATH` in that section that differs from the
declared place, and `--adopt` corrects it; no check of the validator reads it.
Adopting 4.13.0 or a later version where the line is missing, the `audit` skill writes it
before `--adopt`, on the yes of whoever adopts -- in the additive mode whoever holds
`administer`, on the branch of the join that brings the version, which they run, holding `join`
too --, so that `--adopt` writes that section the same day
(`skills/audit/SKILL.md`, *Adopting a new version of the framework*).

The value is committed and read on every machine with a clone, so an absolute path, one
starting with `~`, or one that falls inside the documentation repository stops the validator
with the repair. Code sessions must be able to write there. In the working folder the plugin's
write guard lets a session write, outside its repository and that repository's worktrees, only
`_scambio` beside it, of Claude Code's folders the session's scratchpad, the memory of its project
and the plans, and the folders of the plugin
option `allowed_dirs` -- outside Claude Code, from the plugin's 4.23.0, the session's own folder
and those of `FRAMEWORK_DATA_AI_ALLOWED_DIRS` --; the documentation repository also the place it declares, once
committed, when that is a folder beside it that is not a repository
(`references/workstation.md`). A project that declares another place names it `_scambio`, or
has every person add it to `allowed_dirs`, for the code sessions they open: the one
`exchange.py code` launches writes its own folder in the exchange wherever it is, which the
launch gives its guard, and from the plugin's 4.16.0 is given no `allowed_dirs` on the exchange.
The guard only stops: Claude Code still asks before
a write outside the session's folder, and how a project lets its sessions write in the
exchange without asking (a permission, an added directory) is the project's. The framework
never relies on material copied by hand out of a session's scratchpad. On a machine where the
place does not exist, a CI runner being the ordinary case, nothing about it is checked but its
name (`EXC008`), and the report says so in a line; an annotation in
`.framework/expected-findings.yaml` about the exchange, `EXC008` aside, is not reported as
obsolete there, since nothing looked.

### One folder per element, with fixed names

```
_scambio/
  in-arrivo/CHG-021/      until the documentation session has integrated it
    brief.md              written by `cycle` (step 6): the mandate, for the code session
    verifica.md           the verification, for the change's §Verification
    mr.md  mr-link.txt    the text and the link of the merge request
    evidenze/             evidence: logs, outputs, screenshots
      scelte-di-codice.md the choices the code session took in the documentation's name, if any
    contribution-policy.json
    documentazione.md     what the documentation should say, which the code session proposes
    domande.md            the code session's questions to its person, one entry each, dated
    .revisione.diff       the diff for the code session's reviser, by `review_diff.py`, no delivery
    .messaggio-commit     the message of the code session's next commit, no delivery
    sessione-codice.json  the launch file `exchange.py code` writes: the launch, its runs
    risorse.md            what the work created outside the repositories
    sessioni/2026-10-14-ab12cd34.md   a closing declaration per session that writes one
  integrati/CHG-021/      the same folder, moved, with INTEGRATO
  sessioni/               declarations of sessions that worked on no single element
```

The folder is named by the element's identifier: a change, or the entry a report is about
when it is not a mandate's (measurements on an open decision go in `in-arrivo/OD-128/`). The
names inside are fixed, so that nothing has to carry the identifier in its own name, and a
file named with the prefix, the shape this replaces, is a finding. Inside `evidenze/` the
names are free. Material that fits none of the fixed names goes in `evidenze/`.

`documentazione.md` is how a code session, which writes no documentation, says what the
documentation should say after its change. In the additive mode a thread draws its effects from
it (`references/additive.md`, *What a code session delivers*): everything goes through the
threads, the documentation the code changes included. Where the project pins 4.13.0 or later,
or no version that reads, it is delivered outside the mode too, where the documentation session
writes it into the documents when it brings the delivery in, with the rules of the
`requirement` skill; below 4.13.0 pinned it is a delivery of the additive mode alone.
`domande.md` and `sessione-codice.json` are fixed names at every version pinned, as every name
here: one exchange serves a machine whose worktrees may pin different versions. A name beginning
with a dot no reader of the exchange looks at, since 4.6.0: so `.revisione.diff`, from the
plugin's 4.17.0, is no finding at any version.

### The delivery, file by file

From the plugin's 4.17.0 the first prompt of a launched code session points here for the form of
what it writes, so that it learns none of them from a warning. Each is plain text, in the
language of the project's documents.

`verifica.md`, the verification, which the documentation session writes into the change's
`## Verification` when it brings the delivery in:

```markdown
# Verification of CHG-021

Branch `chg-021` at `<commit>`, on the base `<base>`.

## What was verified
- <a criterion of CHG-021 §how-we-know-it-worked>: `<the command run>` -> <its outcome>
- the tests the brief names: `<command>` -> <passed, how many>
- the delivery: `python3 <framework>/skills/audit/scripts/validate.py --root <documentation>
  --delivery <this folder> --all` -> <no finding, or which>

## Review
- the diff, by the reviser, <day>: <how many objections>; each answered, or left with why

## Not verified
- <what could not be verified, and why>, or `niente`
```

`mr.md`, the text of the merge request, which the session that launched it opens: its first line
the title, the rest the body.

```markdown
CHG-021: <what changes, in a line>

<What changes and why, in a few lines, for whoever reviews the merge request.>

Mandate: CHG-021 §what-changes. Verification: verifica.md, <its outcome in a line>.
no-chg: hotfix <reference>          (a hotfix whose change is not written yet, alone)
```

`domande.md`, one entry per question, its day first, with what the brief and the change say of
it and the options:

```markdown
## 2026-11-09
<the question; what the brief and the change say of it; the options, the one proposed first>
```

`evidenze/scelte-di-codice.md`, from the plugin's 4.22.0, the choices the code session took in
the documentation's name: what the brief and the change left open and the code could not, one
entry each, with why and what it costs if it is wrong. With no such choice, no file; nothing
checks it. Not `scelte.md`: every file of `_filoni/` with that name is read as a thread's table of
the choices of form, and a hotfix's delivery comes onto its branch under `_filoni/`. The
documentation session reads it when it brings the delivery in and puts each choice to the person
before it writes anything the delivery brings -- a thread's effects, or the documents outside the
additive mode --: one the person keeps is written with the rest, one they do not is a change
asked after, a new launch on the same branch.

```markdown
## <the choice, in a line>
- Why: <what the brief and the change left open, and why this>
- If it is wrong: <what it costs to undo -- the code, the data, a contract -- and who would notice>
```

`risorse.md`, one row per resource the moment it exists, is the table of *What a mandate creates
outside the repositories*; `sessioni/<date>-<session>.md`, the closing declaration where
something is left uncommitted or a review that was due did not run, has the three sections of
*The closing declaration* (both below). `.revisione.diff` is no delivery: the diff the code
session gives its reviser, which runs no command -- the files it changed added by name, new ones
too, then `python3 <framework>/skills/audit/scripts/review_diff.py` from the worktree, which the
launch grants whole and which takes no argument: it writes what `git diff --no-ext-diff
--no-textconv --cached` says there in `.revisione.diff` of the folder, both read from the
environment the launch gives the run, and refuses outside such a run. Not a redirection of the
shell, whose target Claude Code checks apart from the rule that grants the command.
`.messaggio-commit` is no delivery either: the message of the code session's commit, written with
Write before `git commit -F <this folder>/.messaggio-commit`, the one commit the launch grants. The validator with `--delivery <this folder>` prints the findings on the folder
alone -- its names, `risorse.md`, the declarations -- and on the exchange as a whole, not the
documentation's, which are not the code session's.

### From in-arrivo to integrati

When the documentation session has integrated a delivery, and committed it, it moves the
folder to `integrati/` and writes `INTEGRATO` there -- since 4.12.0 `exchange.py integrate <ID>`
does both, with the default place of each part, and leaves to a person what it cannot know:
`mr.md`, what a verification cites for an entry, a policy carried outside the additive mode. A
verification it says placed in the change's §Verification is one that section holds at the
commit: while it is empty, or holds only the template's sentence, `integrate` refuses:

```yaml
commit: 4f1c2a9e7b30          # the commit of the documentation that integrated it
date: 2026-10-14
parts:                        # every delivered name in the folder, and where it went
  verifica.md: CHG-021 §Verification
  evidenze/: CHG-021 §Verification, cited
  mr-link.txt: CHG-021 §Verification
  contribution-policy.json: products/<p>/contribution-policy.json   # below 4.16.0: .framework/
```

`brief.md`, `risorse.md`, `domande.md`, `sessione-codice.json` and `sessioni/` are not parts:
they were written about the work, not delivered as its result, and a folder with nothing
delivered moves with `parts: {}`; the launch file moves with the folder, and says the launch
closed. The commit is the one on the branch the documentation is read from -- in the additive
mode, the thread's branch, or the join's for a mandate no thread held, which the clone's work
branches hold until the join and the main line after it: after a squash or a rebase, write the
new one. A second delivery for an element already integrated, or a new brief for it, waits in
`in-arrivo/` like the first, so the same identifier can be in both stages; integrated, its
files join the folder in `integrati/` and `INTEGRATO` becomes a list with one block per
integration. A file it replaces was integrated by the earlier block's commit, which still
holds what mattered of it. Below 4.13.0 pinned `integrate` refuses an element already in
`integrati/`, and the folders are joined by hand. Where the project pins 4.13.0 or later, or no
version that reads, `integrate` joins them itself -- one block more in `INTEGRATO`, a part
delivered again taking the place of the one with its name, `evidenze/` adding up, a file whose
name is taken getting the number of its block --, and a block `parts: {}` beside the others is
a launch closed with nothing delivered; outside the additive mode it says `documentazione.md`
`written into the documents by <commit>`. It refuses an element whose last run of a code
session is running or was never read: from the plugin's 4.16.0 it reads that run from the
state beside the copy of the brief (*The copy of the brief*, below), where only `code` writes
that the run ended, once its process has gone, never from a `fine` of the launch file, which
anyone can write; for a launch with no state, from the run's process alone: one gone is
integrated, its stop read or not. An alarm the state keeps refuses it too, until the person has
looked at what the alarm names and a new launch's first call has read and stopped its last run:
the delivery is then integrated as it stands. And it follows no link in the exchange, which the code session can write: a link in
`in-arrivo/<ID>/` or `integrati/<ID>/`, at any depth, or in place of one of them, stops it
before anything is moved, said where -- through it, the questions would be appended, the
evidence moved or `INTEGRATO` written in a file outside the exchange.

On the parking branch of a hotfix, in the additive mode and from 4.13.0 pinned or no version
that reads, the whole delivery goes on the branch, in its delivery folder
`_filoni/<slug>/consegne/<CHG>/`: `documentazione.md`, from which the branch's effects are
written, `verifica.md`, `mr-link.txt` with the line of the merge request (*The code session,
launched*, below) and `evidenze/`. It is committed, then `integrate` runs on that branch --
while the change has no verification yet, or is not written, a `no-chg`, it says the
verification, `mr-link.txt` and `evidenze/` placed in that folder --, then the branch is
pushed. At the join that lands the branch, once its code is merged, whoever runs it carries
them into the change's §Verification with the texts of the join, which its review reads
(`contribute`, *The hotfix*). The cost is that `evidenze/` enters the history of the
documentation, which `--finish` does not remove: before it comes onto the branch, the
documentation session reads its text files, and a file that carries the value of a credential
is said to the person, who deletes or cleans it in the exchange first -- `evidenze/` with it
where it is left empty: git keeps no empty folder, and `integrate` would find it delivered and
not on the branch. Nothing checks it, and nothing reads an image. Outside the additive mode the
delivery of a `no-chg` waits for its change to be written, then is integrated as always.

A delivery is a proposal, never an input of the strict profile: a `contribution-policy.json`
in the exchange governs nothing until the documentation session has reviewed it and
committed it, before the implementation it governs. From 4.16.0 pinned, or no version that
reads, its block for a change of `products/<p>/changes/` goes to
`products/<p>/contribution-policy.json`, unless that key is at the root already, where it is
updated, so that no key is written twice; what it adds to the keys of the repositories -- an
address in `repositories`, a test -- goes to `.framework/contribution-policy.json`, since a
block's `tests` are keys of the root's. Below, all of it goes to
`.framework/contribution-policy.json`. In the additive mode whoever runs a join carries it, by
the same rule (`references/additive.md`).

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/exchange.py" --root <documentation>
```

lists, in the order they are worth reading: the elements the documents already call done
whose folder is still in `in-arrivo/`; the deliveries waiting for integration, the oldest
first, with the days since the oldest delivered file; the elements with a brief and nothing
delivered yet; below 4.12.0 pinned, the resources of elements done still there, with their
commands; the declarations in `sessioni/`; and the findings below. It reads modification
times off the disk, so a copy that does not preserve them resets the count. It moves and
writes nothing;
`integrate <ID>` moves one folder and writes its `INTEGRATO`.

### The code session, launched

Where the project pins 4.13.0 or later, or no version that reads, every code session starts
from a documentation session, which launches it on the brief of an approved change, answers
what is its to answer and brings the delivery in: nobody opens Claude in the code repository,
and nothing is carried by hand -- no brief to another machine, no delivery back. Whoever
implements launches from their own documentation session, on their machine, and in the additive
mode holds the thread of the change; there a hotfix launches from the worktree of its parking
branch, `work.py open --branch hotfix-<home>-<change>` -- the name the to-do prints beside it;
for a `no-chg`, `hotfix-` and its reference as a slug, the change's number reserved there when
its brief is written --, which is its claim. Below 4.13.0 pinned the code session is opened by
hand, as before, and `code` refuses. Each call is one command, with the absolute path written
out, as the sandbox lets it out (`references/workstation.md`):

```bash
python3 <framework>/skills/audit/scripts/exchange.py --root <root> code CHG-021 --brief <file>
python3 <framework>/skills/audit/scripts/exchange.py --root <root> code CHG-021 --repo ../app \
    [--brief <file>] [--base <branch>] [--no-chg "hotfix <reference>"] \
    [--join-base [auto|merge|rebase]]
python3 <framework>/skills/audit/scripts/exchange.py --root <root> code CHG-021 --launch
python3 <framework>/skills/audit/scripts/exchange.py --root <root> code CHG-021 --resume \
    [--allow <file>]... [--reply <file>] [--claude <executable> --claude-config <folder>]
python3 <framework>/skills/audit/scripts/exchange.py --root <root> code CHG-021 --status
```

`<root>` is the thread's worktree in the additive mode, the parking branch's for a hotfix, the
documentation repository outside the mode. What the launch grants and prepares comes from the
brief's `Commands` block, which `cycle` writes and its review reads: `test:` the tests the code
session may run, `prepare:` the preparation of the worktree, `generated: <file>, by <command>`
the files only the documentation session regenerates, `link:` the files git ignores that are
linked from the main checkout. The plugin reads it in the brief's columns and, from 4.16.1, under
a markdown title, `## Commands`, or a label alone, with list items, the kinds bold or between
backticks too; before, a block in the second form gave no item and nothing said so. A block that
is there and gives nothing -- its kinds misspelt -- is refused by the first call and by `--launch`
with the form expected; a line of the block that is none of the four is said. A launch made with
the reading before 4.16.1 keeps it until a new launch: its resumes grant what it granted, and
a resume says so where the brief reads otherwise today; `--resume` refuses only *Commands* that neither reading gives as launched.

**The brief reaches the exchange only from the documentation session.** It is written and
reviewed in a file of the documentation session's, its scratchpad, never in the exchange, which
the code session writes; at the end of its review `code <CHG> --brief <file>`, alone, keeps it in
the person's state folder (below), where it waits while the launch waits -- for a decision, for
the person -- and the scratchpad may be gone. Where it waits for a decision, from 4.14.0 pinned,
or no version that reads, it is kept as it stands, the pass on the person's answers still to come,
and no first call takes it before that pass (`cycle`, Step 6, *The answers to its review*).
`--brief` refuses a file in the exchange, in a repository beside the documentation other than the
documentation, or in one of the person's `allowed_dirs` the launch grants the code session --
from the plugin's 4.16.0, no longer in one the launch leaves out, which the code session does not
write. The first call takes the brief given with
`--brief`, else the one kept, else the copy of the launch before; from 4.14.0 pinned, or no
version that reads, it refuses with none of them, and below it, with none given nor kept, it takes
the brief found in `in-arrivo/<CHG>/` before the copy, as 4.13.0 did. It writes that text into
`in-arrivo/<CHG>/` and keeps it as the copy of the launch, the two from the same text; it prints
the preparation and the generated files to run, and, from the plugin's 4.16.1, as a fact apart and
never among them, the rules the launch will grant, the brief's tests among them, or that it grants
none; the documentation session shows the person the tests at "launch?".

**The first call**, `--repo`, prepares the worktree, and launches nothing nor runs the preparation
the brief names. It reads the mandate -- the version pinned, the brief, the change `approved` at
`--root` (with `--no-chg`, a hotfix whose change is not written yet) and, in the additive mode, the
thread of `--root` holding it --, fetches the code repository, and creates beside it the code
session's worktree, `<repository>-<chg>`, on the branch of the work: in the additive mode the
thread's, with the name it has in the documentation, or the parking branch of a hotfix; `<chg>`
outside the mode. A new branch starts from `--base`, or from the remote's default branch; one an
earlier launch made, from the start that launch recorded. The call links from the main checkout the
files git ignores that the brief names, read and never written, writes the worktree, its branch and
the links in `risorse.md`, writes the launch file, and stops. What comes next it prints, for the
documentation session to run as its own commands, in view, on the person's yes: the push of the
branch, the preparation the brief names, and `--launch`; under the sandbox the push and the
preparation are the person's to run. The code repository is one beside the documentation, in the
folder that holds the exchange; the write guard holds the launched code session wherever it is,
from what the launch gives it -- its worktree, its folder in the exchange, the person's
`allowed_dirs` it grants -- (`references/workstation.md`, from the plugin's 4.16.0). A change
changes one repository, and a change in another is a change of its own.

**`--launch`** runs `claude -p` in the worktree, under `dontAsk`, with the plugin the command
runs from, the delivery folder, and what the code session may do without asking: read, write --
the guard is the limit --, the reviser, the git commands that read, `git add`, the validator and
the tests the brief names. From the plugin's 4.17.0 also the commit, `git commit -F
<folder>/.messaggio-commit`, whole, with its message in that file of the delivery folder, written
with Write -- a command over several lines matches no rule of Claude Code's, which reads a new line
as the end of a command, and the worktree stays clean --; `ls`, `grep` and `cat`, no option of
which writes; `review_diff.py`, whole, which writes the diff for the reviser; and the validator
of another copy of the framework the copy of the brief names by its absolute path, where that copy
is at the version the documentation pins -- its registry says it -- and lies nowhere the code
session writes, or may: the worktree, the whole exchange, the code repository and the folders of
its worktrees under `.git/worktrees/`, a folder the launch grants, a temporary folder of the
system (`/tmp`, `$TMPDIR`) --, its `--emit-index` denied as the plugin's is. The guard stops, in
the launched code session, every git command but `git status`, `diff`, `log`, `show`, `add` and
`commit` -- an alias among them --, an option of git's before its command (`-c`, `--config-env`,
`-C`, `--git-dir`, `--work-tree`), a `GIT_...=` on the line, `--continue` of a merge or a rebase
with none in progress, and a commit that rewrites one, passes by the hooks or has git read a file
outside the worktree and the folder -- `--amend`, `--no-verify`, `-n`, another `-F`, `-t` or
`--pathspec-from-file` elsewhere, a word the shell builds as it runs --; and every command whose
output the shell sends to a file, `>`, `>>`, `&>`, `>&<file>`, at its head too, but to `/dev/null`
or a descriptor, `2>&1`: a `test:` of the brief so written is stopped at every run. The first prompt lists what is
granted, and tells the code session to run git from its worktree, never with `git -C`, which no
rule grants. While a merge or a rebase is in progress in the worktree the guard stops the commit,
which concludes it or a step of it, and stays the documentation session's (below). Anything else
is denied, and is a stop: before 4.17.0 a commit came back as a question to the person -- where
the person's own settings did not allow it (`references/workstation.md`) --, and pushing and
opening the merge request are never the code session's. From the plugin's 4.17.0 the first prompt
says too how the code session works inside `claude -p`: it asks its person only what neither the
brief nor the change says; it runs a long test, and the reviser, in the foreground and waits for
them in the same turn, never in the background at the end of a turn, which `claude -p` ends with
everything still running; it writes the diff for its reviser in `.revisione.diff` with
`review_diff.py`, never with a redirection, checks its
delivery with the validator's `--delivery`, and finds the form of each file in *The delivery,
file by file*.

**`--resume`** resumes the same session with the rules the person approved now, written whole in a
file, one per line (`--allow`, and only a rule the last stop proposed), with the answer to its
question (`--reply`, a file), or both together; or with neither, after the documentation session
ran `git rebase --continue` or the commit that concludes a merge of the base, or after a stop with
nothing to approve or answer. From the plugin's 4.17.0 a rule approved is granted for the rest of
the launch, kept whole in `stato.json` and given again at every run after, until a new launch;
before, for that run only, and `--allow` and `--reply` went apart. A rule over several lines, which
a stop of before proposed, `--allow` refuses, with the form in one line. After a stop `account`,
`--claude` and `--claude-config` take another Claude Code -- another account --, its executable
and the folder of its settings, given it as its `CLAUDE_CONFIG_DIR`, for the rest of the launch:
only where neither lies where the code session writes, or may -- as for a validator the brief
names, above --, and the launch's checks pass on those settings too: none takes the code session
off the subscription, and its `settings.json` differs from the one the launch checked on none of
`sandbox`, `permissions`, `hooks`, `disableAllHooks`, `env`, `apiKeyHelper`, `enabledPlugins`,
whole -- the refusal names the key. Claude Code keeps a session under the folder of its
settings: the resume copies its transcript there, from the folder of the run before, never
through a link on either side; where that
Claude Code still does not find the session, its run ends on `fine`, with what the command line
said, and a new launch, the first call, starts from the copy. A brief changed since the stop is put back from the
copy, said with its lines, and the resume resumes nothing: the brief sits in the delivery folder,
which the code session writes, and a change of it after the launch is a new launch's; the same
resume made again goes on (below). **`--status`** says whether it runs and where it stopped. A
resume or a new launch is made from any documentation session of the machine.

**The copy of the brief, out of the code session's reach.** The brief a launch was given is kept
in the person's state folder, `$XDG_STATE_HOME/framework-data-ai/brief/<key>/` -- under
`~/.local/state` where the variable is not set --, `<key>` the first sixteen characters of the
sha-256 of the delivery folder's absolute path, one per delivery folder and per machine:
`brief.md`, the copy; `rivisto.md`, a brief reviewed and not launched yet, which the first call
taking it deletes, and any first call given another with `--brief`; from the plugin's 4.17.0
`lanciato.md`, the brief the last `--launch` ran on; `cartella.txt`, the
delivery folder it is for; `stato.json`, the state the launch is decided from; `trovati/`, each
text of the brief found different from the copy, as it was found, and each settings file of the
worktree, or `.claude`, a first call put back or set aside (*Claude Code's settings*, below); from
the plugin's 4.20.0 `bozze/`, the drafts the documentation session keeps out of its scratchpad,
which a restart empties -- the brief before the end of its review, the person's answers to it --:
`exchange.py --root <documentation> draft <CHG> --save <file>` copies a file of the session there,
under its name, held as `--brief` is held; `--list` says them; `--restore <file>` writes one back,
after a restart, to a file of the session that is not there, inside the temporary folder where
the scratchpad is, never in the exchange, in the state folder or in a repository. The command writes them, not the model, and never in the exchange: the
rule that `--brief` refuses a file there stays. `bozze/` goes, as `rivisto.md`, with the next call
of `code` once the change is closed on the main line, or, once a launch was made, once its
delivery folder is in neither `in-arrivo/` nor `integrati/`. From
it:

- what the launch grants, and the lines a stop prints to run -- `generated:`, `prepare:` --, come
  from the copy, never from the brief in the delivery folder;
- at every stop, at `--launch`, at `--resume` and at `--status` while the code session does not
  run, a brief found different from the copy -- or a link, or nothing, in its place -- is put
  back from it, never through a link, its text kept in `trovati/`, and its lines said as they
  were and as they are, without saying who wrote them: the documentation session tells the
  person as a fact. A resume that puts it back resumes nothing, and the next goes on. A new
  first call writes the brief of its launch -- given, kept, or the copy -- in its place, and a
  brief found there, or a link, that is neither that one nor the copy is kept in `trovati/` and
  said the same way; one below 4.14.0 pinned with no brief given nor kept takes the brief found
  as the launch's, as 4.13.0 did. The first call always says which brief it took: given, kept
  -- with the day it was kept --, found in the delivery folder below 4.14.0, or the copy;
- `stato.json` holds the code repository and the branch, the session to resume, the print of the
  copy's *Commands*, the runs and
  whether each ended, the rules the last stop proposed -- the only ones `--allow` takes --, from
  the plugin's 4.17.0 the rules approved during the launch, whole, and another Claude Code a
  resume took after a stop `account`,
  each run's process group, and what the worktree's settings files said of the sandbox at the
  first call; from the plugin's 4.16.0 also the inventory of what Claude Code loads from the
  worktree (*Claude Code's settings*, below), the keys of the code repository's
  `.git/config.worktree`, and those of the forced push -- its lease, the base and how it was
  joined, the start, the commits the code session did not make --, which the first call made
  again, or the first after a close, reads from it: one the launch file says otherwise -- or the
  closed launch's in `integrati/` -- is said with its two values, and no forced push is proposed
  in that call. `code` decides from it, and the launch file stays the
  history: a `fine` the code session writes in it does not skip a stop;
- **the alarm.** At each stop, `--launch` and `--resume`, the launch file is compared with
  `stato.json` -- at a stop read by the run, read again from the disk first; its code repository
  and branch at `--status` and at the first call too, which go on with the state's --, and the
  worktree's git files -- its `.git`, the folder it names in the repository's `worktrees/` with
  its `commondir`, `gitdir` and `config.worktree` -- with what the first call left, before the
  preparation the brief names runs: a preparation that writes them -- `git config --worktree`,
  `git sparse-checkout` -- stops `--launch` on the alarm too, and the brief does not name one;
  a delivery folder made a link is never written through. A `config.worktree` of blanks alone
  counts as none, as git reads it. Where they differ, the launch stops:
  `ALARM`, said and kept in `stato.json`, `--resume` refuses, `--status` says it, and a new
  launch, the first call, starts again from the copy without taking the launch file's history.
  Where the worktree's git files changed, git is not run there, and the first call says how to
  make the worktree again;
- **the processes.** Every process of a run carries a mark in its environment, and its process
  group is kept in `stato.json`. When the run ends, `code` stops its group and every process of
  the person's carrying the mark -- where `/proc` tells, Linux and WSL, those that left the
  group too --, `SIGTERM` then `SIGKILL`. A resume, and a first call, stop again those of the
  last run that still carry the mark, where `/proc` tells -- elsewhere, as on macOS, they stop
  nothing then, the group's number being possibly another's by then --; a resume that cannot
  stop them refuses: made again, and refused again, a new launch, whose first call goes on and
  names them, each with its number and command, as a fact -- its brief and copy are written
  from the brief of the launch, never from one found, and every stop puts the brief back;
- **git without hooks.** `code` runs git, outside the sandbox, with `-c core.hooksPath=/dev/null
  -c core.fsmonitor=false -c protocol.ext.allow=never` -- the last from the plugin's 4.16.0 --,
  from the plugin's 4.24.0 every content filter of the configuration turned off but git-lfs's own
  (`-c filter.<driver>.clean=` and the rest), a driver with a name the command line cannot hold
  refused, git-lfs looked up along a `PATH` without its empty and relative entries and those
  inside the worktree or the code repository, `status` and a diff of the worktree with
  `--ignore-submodules=all` -- the step of a rebase concluded with `-c commit.status=false`, a
  merge with `-c submodule.<name>.ignore=all` for each name of `.gitmodules` --, so that no
  repository the code session nested there runs its filters, and a diff with
  `--no-ext-diff --no-textconv`, and prints the same options in the
  commands it gives for the code session's worktree and the code repository: the status and the
  diff before a commit, the push, the steps of a rebase, the commit that concludes a merge of the
  base, the rows of `risorse.md` -- the `PATH` of a line printed is the shell's. The project's
  hooks run on the code session's own commits,
  inside its sandbox. The write guard stops Write and Edit in a repository's git folder, for
  every session;
- **the code repository's own `.git`.** From the plugin's 4.16.0 `code` runs no git in the code
  repository, nor in the code session's worktree, before it reads from the files, without git,
  that the repository's `.git` is its own folder -- not a file or a link sending git to another
  repository's configuration and hooks, no `commondir` in it -- and that its `config.worktree`,
  which git reads for the main checkout and the sandbox lets the code session write, gives the
  keys the first call found, one of blanks alone counting as none; then git must name that
  `.git` as the repository's. The repository is the one `stato.json` names, never the launch
  file's, and at the first call the one given too: made again, both. Not so, git is not run
  there: an alarm, kept in `stato.json`, which a stop says, `--status` says without running git
  there, and `--launch` and `--resume` refuse on; at the first call of a launch not made yet, a
  refusal. The person looks at the file it names and takes it away, and the first call makes a
  new launch, taking the `config.worktree` as it is. A code repository whose `.git` is a file --
  a worktree, the checkout of a bare repository, a submodule -- is refused at the first call;
- **reads that write.** The write guard stops, in the launched code session alone -- the one that
  carries the mark --, a Bash command that writes a file through an option of a read: git's
  `--output` and `--output-directory`, `-o` for `format-patch` and `archive`, the validator's
  `--emit-index` under any prefix argparse takes for it. The launch also passes rules that deny
  `git log`, `diff` and `show` with `--output` and the validator with `--emit-index` -- from the
  plugin's 4.17.0 as an option, a word of its own, the guard stopping the validator with a word
  the shell builds, `"$(printf -)-e"`, or a backtick on the line, so that a `--root` like `<repo>--e1` is not
  denied with it --, a second layer, which alone was not tried. A stop says such a command apart, and proposes no rule;
- **Claude Code's settings.** The write guard stops the launched code session's Write and Edit on
  the files Claude Code reads at its next run -- `.claude/settings*.json`, `CLAUDE.md`,
  `CLAUDE.local.md`, `.mcp.json`, and from the plugin's 4.16.0 `AGENTS.md`, which Claude Code reads
  too, and anything in a folder named `.claude`, at any depth --; its shell, which the sandbox lets write in the worktree, it
  does not stop. So `code` keeps in `stato.json`, from the plugin's 4.16.0, the inventory of the
  files Claude Code loads from the worktree at a resume by their names: the worktree's `.claude/settings.json` and
  `.claude/settings.local.json` whole; every file under a folder `.claude`, at any depth -- but in
  the folder `.cc-writes` right under one, where Claude Code writes its probe of the file system
  and reads no configuration from, unless those settings name it --, and every `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md` and `.mcp.json` -- the folders `.git`,
  `node_modules` and those beginning with a dot but `.claude` left out, the others visited --, each
  by its print, a link as a link with its
  target; and every file of the worktree a string of those two settings files or of a `.mcp.json`
  names, or a word of it as the shell splits it, against the worktree or with
  `$CLAUDE_PROJECT_DIR` -- the scripts of `hooks`, `statusLine`, `mcpServers`, `apiKeyHelper`, and
  of whatever key Claude Code adds. The visit follows no link and skips `.git`, `node_modules` and
  every folder whose name begins with a dot but `.claude`, `.venv` among them. Each command of the
  launch that reads or writes the worktree -- `--launch`, `--resume`, a first call made again --
  compares the worktree with the inventory before it writes there, and takes it again once it has
  written -- the first call alone writes there: the worktree, its join of the base, the settings
  held, the links --: what counts is what changed between two commands of the launch, never what
  one of them wrote. A file written, removed
  or changed since is an alarm, which names the files and, for the two settings files, the keys
  that changed, those of `sandbox` and of `permissions` one by one, never a value; a settings
  file that weakens the sandbox against what it said at the first call -- a key declared as
  recommended declared otherwise, or no more, or one left out now set otherwise -- or a link in
  its place, or in place of `.claude`, never read through, is said so besides. What the
  documentation session writes between two runs is not told from the code session's: a
  preparation, a regeneration or a `git rebase --continue` that writes in what the inventory holds,
  as a change of the person's there, costs a new launch, and a change of the code repository's `.claude/` that a
  change asks for is made on the base of the branch, never in the worktree. The way out of the
  alarm is to look at each file it names and remove it, or put it back, before the first call: the
  new launch takes the worktree as it finds it, but for its two settings files, and names what it
  takes that changed since the last command of the launch, after an alarm of any kind. A launch prepared
  before 4.16.0, with no inventory, compares only what the two settings files say of the
  sandbox, as before, and says so. A settings file of the worktree that sets the framework's
  variables in its `env`, `FRAMEWORK_DATA_AI_*`, is refused always, at the first call too, naming
  them and never their values. At every first call, against the version of the base the branch
  stands on, its merge base with the base: a settings file whose text is not the base's -- before
  4.16.0, one that weakened the sandbox against it --, or a link, is put back whole to it by
  `code`, which runs outside the sandbox, in the worktree and not committed, or set aside where the
  base has none -- a link alone, its target as it was --, what was found kept in `trovati/` beside
  the copy and said, naming the file and the keys; the call goes on, with nothing for the person
  to do. A branch that commits a change of one of them finds it put back so at every first call,
  the worktree left with the base's version uncommitted: a later `--join-base rebase` fails on
  it, and a `git commit -a` of the code session would commit the return to the base -- such a
  change is made on the base. A `.claude` that is a link, or no
  folder, is set aside first, and what the branch has under it checked out again. One that cannot
  be put back is said, and `--launch` and `--resume` stop on it, an alarm, until a first call can:
  what stands in its way is the person's to clear. While a merge or a rebase is in progress in the
  worktree nothing is held, until it concludes. A file as the base has it is the project's, joined
  with `--join-base` or brought by a fast-forward of the branch to a remote that joined it, and the
  organisation's settings are theirs: weaker there, only the first call's notice says it, again at
  `--launch` and `--resume` -- from the plugin's 4.17.0 only where the keys it names changed
  since, once per launch --, as a fact, never an alarm nor a refusal. From the plugin's 4.22.2 the
  launch passes the sandbox's three keys itself, after the worktree's settings, and the code
  session reads none of the person's: weaker in the project's or the person's, they are not said,
  since the code session has the three whole (`references/workstation.md`). A brief's
  `link:` under `.claude` is never made;
- **a launch with no copy**, made with a plugin before 4.14.0, or whose state folder was removed,
  has no state: from the plugin's 4.16.0 `--launch` and `--resume` refuse it before any git and
  want the first call again, which checks the repository given and keeps both, and `--status`
  says what its launch file says and runs no git in the code repository it names, which the
  code session can write -- before, it was resumed on the print of its *Commands* in the launch
  file, as 4.13.0 did;
- **when it goes.** The copy stays while the delivery folder is in `in-arrivo/` or in
  `integrati/` -- a new launch after the close, to bring the code up to its base, starts from it
  -- and while its change is open: a folder missing alone is not enough, since a code session can
  move another element's folder where its sandbox writes the exchange -- the person's
  recommended one did until the plugin's 4.22.2; from it the launch's does where the worktree's
  settings or the organisation's let it. The next call of `code` removes
  it, with `trovati/`, once the change is closed on the documentation's main line, read from
  `--root` -- `implemented`, `verified`, `rolled-back` or `withdrawn`, on `origin/main`, or
  `main`, in the additive mode, on the checkout outside it --, its folder is in neither place,
  the last run ended and no alarm stands; `stato.json` stays, with the day, and a resume or a
  launch on it is refused, not read as 4.13.0 would. A brief kept and never launched goes when
  its change is closed, or, once a launch was made, when its folder is in neither place.
  `integrate` does not touch them.

How far it is out of the code session's reach is the subject of `references/workstation.md`,
*The Bash sandbox, recommended*: with the sandbox on, `allowUnsandboxedCommands: false` and
`failIfUnavailable: true`, and as long as the sandbox's `allowWrite` does not cover the state
folder -- nor, before the plugin's 4.16.0, which leaves them out at the launch, the person's
`allowed_dirs`. The first call says it, as a fact, where the settings the
code session reads do not declare the three, and `--launch` and `--resume` say it again while
they do not -- from the plugin's 4.17.0 once per launch, again only where the keys missing
changed. Without them, a `test:` the launch grants runs
the code the code session writes with the person's whole access, the copy included.

**The stops.** Each run ends on one, said in a few lines and written in the launch file, exit 0:

- `negata`: each action denied, with the rule that would grant it. A command holding `*`, which
  Claude Code reads in a rule as a wildcard -- `Bash(rm -rf build/*)` grants other commands too
  --, or `?` or `[`, held alike as the shell's pattern characters, has none from the plugin's
  4.16.0, and `--resume` takes none: the stop says to have it written again without them, each
  file named in full, with `--reply`. A write the
  framework's guard stopped, or a hook of the person's, is said apart and has no rule: the code
  session proposes what the documentation should say in `documentazione.md`, and writes nothing
  outside its places. From the plugin's 4.17.0 a command over several lines has none either --
  Claude Code reads each line as a command --: the stop says to have it written on one line, a
  commit with its message in `.messaggio-commit` and `git commit -F`; nor does a command with its
  output redirected to a file, which the guard stops: the stop says to run it without; nor a git
  command the launch does not grant, in a form the guard stops or denied by Claude Code: no rule
  is proposed for git beyond those the launch grants, and the stop says to do without it, and to
  commit with `git commit -F <folder>/.messaggio-commit`, a fix in a commit of its own; nor a
  command the guard read as the commit of a step where git is not its first word, `grep "git
  commit" f`, which the stop says to write without that text. A push or a merge request is said apart too, and is no question, being
  never the code session's; and so is `git rebase --continue`, or the commit that concludes a
  merge of the base, which the documentation session runs on the person's yes and never grants;
- `account`: a limit or a credential of the account, the five hours or the week of the
  subscription among them;
- `domanda`: the last entry of `domande.md`, said with any stop of its run;
- `consegna`: the fixed names delivered, when nothing was denied and nothing asked, and never
  with a rebase or a merge of the base in progress. From the plugin's 4.16.1 a name counts from
  the start of the first run after the last stop on `consegna`, as the state beside the copy keeps
  the stops -- from the launch's start where none was --, no longer from the launch's start at
  every stop: a resume that writes nothing after a delivery is no delivery, and the delivery
  written in a run that stopped on a question, or on an action denied, is one at the resume after
  it that writes nothing;
- `fine`: none of these, with the code session's answer, and the error of the run if one ended
  it. A step of network the code session's own sandbox stopped -- a test that wants the network
  -- is a command that failed, and ends here: the documentation session gives the person the
  command, without retrying it outside the sandbox. From the plugin's 4.16.1, said for what it
  is, and never a delivery nor the account: a run whose prompt a hook of the person's stopped
  before the code session read it -- Claude Code's `<event> operation blocked by hook`, a text
  read in its 2.1.346 and not seen in a run --, and a run whose result says, in its
  `subagent_stats`, subagents not finished: those spawned and neither completed, failed nor
  stopped, open when the result was written, and those Claude Code stopped since the stop before
  -- its work is not finished, and the code session is resumed. Whether the counts are the run's
  or the whole session's a resume continues is not known: the stop reads them against those of
  the stop before, which the state keeps, and where one is lower, they are the run's and the stop
  before counts as none. `subagent_stats` was seen in a result of 2.1.346; a result without it
  says nothing of the subagents.

**What the documentation session answers.** It says each stop to the person in plain words, and
approves nothing by itself: every approval is the person's yes, for the command written whole
and, from the plugin's 4.17.0, for the rest of the launch -- before, for the next run alone.

- An action denied is the question: the command, why the code session says it needs it,
  approve? On the yes, the resume with its rule; several rules together where the person
  approves them together, and the answer to a question of the same stop with them. For a commit
  -- below the plugin's 4.17.0, and from it the commit of a step of a rebase or of a merge of the
  base -- the question shows what would enter it, read by the documentation session, with the
  options above: `git -C <worktree> -c core.hooksPath=/dev/null -c core.fsmonitor=false -c
  protocol.ext.allow=never` -- from the plugin's 4.24.0 with the `-c filter.<driver>.…` that turn
  that repository's content filters off, the prefix copied from a line `code` printed for that
  worktree, as the stop of a step or of a merge prints it whole, never typed again -- `status
  --short --ignore-submodules=all`, which enters no repository the code session nested in it
  and added (after the review of the diff of 4.24.0), and the same `diff --no-ext-diff
  --no-textconv --cached --stat`. `git -C` is the documentation session's own reading of the worktree, from
  outside it: never passed to the code session, whose rules match the commands it runs from its
  worktree.
- A question of the code session: where the documentation holds the answer, the documentation
  session gives it itself, with the file and the section it comes from, and tells the person
  what was asked and what it answered; where it does not, or the answer is a decision, the
  question goes to the person, and a new decision takes its own road (`requirement`,
  `resolve`). The answer goes back with `--reply`.
- An error of the account is said, and nothing is resumed until the account allows it: it is
  the one limit on what a code session uses. From the plugin's 4.17.0, on the person's yes, the
  resume may take another Claude Code of theirs -- another account --, with `--claude` and
  `--claude-config` (above).
- The delivery: the documentation session pushes the code session's commits and opens the merge
  request of the code with the text of `mr.md`, on the person's yes -- on GitHub with `gh pr
  create`, and on another forge, which nothing here calls, the person opens it with that text
  and gives the link; that of a `no-chg` says `no-chg: hotfix <reference>` --, and writes its
  link in `mr-link.txt`. Then it brings the delivery in: in the additive mode as the thread does
  (`contribute`, *What a code session delivered*), on the parking branch of a hotfix as above,
  outside the mode into the documents. The change's `## Verification` carries the line of its
  merge request, `Merge request: <link> @ <commit>` -- the link, and the forty characters of the
  code branch's head the delivery was verified at; the last such line where there are several,
  the one a thread's to-do and a join read --, and on a hotfix's parking branch
  `consegne/<CHG>/mr-link.txt` carries it, as its last line. The merge request comes first and
  `integrate` after, which closes the launch: a link written after it would be a second
  delivery.

**A launch closes** when the code session has come back with the delivery and the documentation
session has brought it in, with `integrate`; a `fine` does not close it, and one that never
reaches a delivery is closed by `integrate`, `parts: {}`, when the person says so. A change
asked for after -- the review's remarks on the merge request -- is a new launch on the same
change, worktree and branch: the brief with what to change and why added at its end, which the
review reads, reviewed and given to the first call with `--brief` -- below 4.14.0 pinned it may
go back in `in-arrivo/<CHG>/` instead, as before. Its commits go into the same merge request,
and its delivery joins the first in `integrati/` (above). From 4.17.0 pinned, or no version that
reads, the review of a brief changed after its launch reads the parts changed alone, as the
review of a brief's answers does (`cycle`, Step 6); below it, the brief whole. At every version,
from the plugin's 4.17.0, `--launch` keeps beside the copy the brief it ran on, `lanciato.md`; the
first call of the next launch says the parts of its brief changed since, by their lines and the
block each falls in -- a check on the parts the review read, given it by the documentation session:
one it names that the review did not read is reviewed before `--launch` --, and the first prompt
of that launch names them to the code session first. A launch made with a plugin before 4.17.0
keeps no `lanciato.md`: the next first call says no part, and the documentation session's list
stands.

**The branch already on the remote.** The first call compares the branch with the remote's, as
its fetch left it, outside the additive mode too:

- level with it, or behind -- commits of the code session not pushed yet --: a new launch on the
  same branch, whose push is a fast-forward;
- ahead, the remote holding the branch: the branch is brought to it, and the launch tells the
  code session which commits are not its own;
- no local branch -- a thread taken again on the branch of whoever held it, a worktree and
  branch the person removed --: the branch is created from the remote, and its commits above
  the start said the same way;
- diverged: the first call shows both sides and prints two commands, which the documentation
  session runs, in view, on the person's choice: **join them**, a rebase of the local commits
  on the remote's, whatever the way of merging, with no merge commit and no forced push; or
  **keep the remote**, `git reset --keep` to it, dropping the local commits the person saw.
  `--launch` refuses while they diverge with nothing chosen.

With no conflict the rebase ends by itself, and the code session starts from the rewritten
branch. With conflicts it stops at the first commit that does not apply, and the launch gives
the code session that step first: resolve its conflicts keeping what both sides meant, add the
files by name, try `git rebase --continue`, and stop. The `--continue`, which commits the step,
is denied, and is the question: which step of how many, which local commit it re-applies, and
the files the step left in conflict, with the code session's resolution against the rewritten
branch (`HEAD`, the remote with the steps done) and against the local commit (`REBASE_HEAD`). On
the yes the documentation session runs `git rebase --continue` itself, in view -- under its
sandbox the person runs it --, and resumes the code session with neither `--allow` nor
`--reply`: the resume tells it where the rebase stopped next, or that it is over. The yes is
never a rule of the code session's, so every step in conflict comes back as a question. `git
rebase --abort`, on the person's yes, brings the branch back to its own commits, and the next
first call asks again. While a rebase is in progress no stop is a `consegna`, and the commands
of `risorse.md` do not remove the worktree: conclude it or abort it first. A new launch that
finds it in progress does not apply it again, and gives the code session the stopped step
first.

**The preparation, with a rebase in progress.** The join comes first and the preparation after:
with no conflict on the rewritten branch, as for every launch. With a rebase, or a merge of the
base (below), in progress, and only there, a preparation that fails on the conflict does not
stop the launch. The generated files the brief names beside the preparation -- a lockfile,
with the command that regenerates it -- the code session never writes: at the stop on the
`--continue` of a step that holds one in conflict, or whose commit changes one, the
documentation session shows the command, read from the copy of the brief, and on the person's yes
regenerates it and adds it, in view, before the question on the step; once the rebase is over
it runs the preparation again on the final tree, before the code session goes on.

**The person's `rerere` off.** The joins `--join-base` makes, and the commands printed for
joining, for each `--continue` and for the commit that concludes a merge of the base, carry
`-c rerere.enabled=false`, for that command only: a resolution recorded in another rebase or
merge does not come back by itself, and every conflict reaches the code session with its
markers. The `--continue` and the commit run with `GIT_EDITOR=true`, since with no terminal the
editor git opens fails.

**A push refused at the delivery.** The fetch and the comparison are the first call's alone, and
the remote can move while the code session works -- a reviewer accepts a suggestion on the
merge request, two machines work on one `<chg>` outside the additive mode. Then the push of the
delivery is refused, not being a fast-forward, and is not forced. The launch stays open: the
documentation session says so and stops there, with no merge request opened and no delivery
brought in. The delivery is made again by a new launch: the first call, from the copy of the
brief, which finds the two diverged and asks to join them or keep the remote, and the
verification made again on the updated branch. The earlier delivery
stays in `in-arrivo/<CHG>/` until it is written again, and the stop `consegna` of the new launch
counts only the names written since it began.

**The base, `--join-base`.** The first call also says how far the branch is behind its base:
`--base`, else the start an earlier launch recorded, else the remote's default branch. Where
the forge wants the branch up to date with its base, or its merge request conflicts with it --
`work.py join` says so at its first step --, the documentation session brings it up to date, on
the person's yes: the first call with `--join-base` -- for a launch the integration closed too,
from the copy of the brief --, then a new launch that verifies again, and its delivery
integrated again, the line naming the new commit.

- **A merge**, unless the code is merged by a rebase: the base merged into the branch, the
  person's `rerere` off, its commits said to the code session as not its own. A merge stopped
  on conflicts goes to the code session first, which resolves them and stops on the commit that
  concludes the merge: that commit is the documentation session's, on the person's yes, as the
  step of a rebase, the generated files regenerated on a yes before the question and the preparation
  run after it. It is pushed at once, before the code session goes on; refused, the remote having
  moved meanwhile, the remote is kept, `git reset --keep origin/<branch>`, and the base joined
  again, the code session resolving its conflicts again. So too where the branch holds a join
  of the base not pushed and the remote has moved: the first call does not propose to join
  them, since a rebase would undo the merge, but to keep the remote and join the base again.
- **A rebase**, where the code is merged by one -- `merge_method: rebase` in the additive mode,
  or `--join-base rebase` --: the branch's commits are re-applied on the base, with the steps of
  a rebase as above, and get new ids, which the code session is told. Its push is forced, with
  lease at the remote's commit the rebase rewrote, on the person's yes: the one forced push, on
  the code branch of the change. Refused, or the remote moved before it, the same: the remote
  kept and the branch re-applied again.

`--join-base` alone, or `auto`, takes the way from `merge_method`; `merge` or `rebase` names it,
against the key too. It refuses with a rebase or a merge in progress, or a branch diverged from
its remote, which come first; a merge in progress that no `--join-base` made is the person's to
conclude or abort before anything is prepared. A forge rule that forbids forced pushes on the
code branch refuses every push of the second way; where the repository does not admit a
rebase, `merge_method: rebase` or not, the way is `--join-base merge`.

**The subscription alone.** The code session runs on the person's subscription, never on an API
key or another provider, and nothing limits what it uses but the subscription. The launch takes
out of its environment `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL` and the
`CLAUDE_CODE_USE_BEDROCK`, `_VERTEX` and `_FOUNDRY` that choose a cloud, and reads its first
event: a credential from anywhere else stops it at its start, on `account`. The same variables
in the `env` block of Claude Code's settings, which no environment reaches, and an
`apiKeyHelper` there, make `--launch` and `--resume` refuse, exit 2, each said with its file,
its line and its name, never its value -- and so does a settings file that opens and does not
read --; the first call says so ahead. A `CLAUDE_CODE_USE_*` set to a value that turns it off is
no provider. The settings this reads are the organisation's, the person's and the worktree's
(`references/workstation.md`).

**Apart from the other sessions**, from the plugin's 4.16.1. The code session neither sends nor
takes a message of another session's: the launch denies `SendMessage` and `ListAgents`, by their
bare names, passes `crossSessionInbound: refuse` in the settings it gives, and takes out of its
environment what Claude Code puts there for the documentation session that launches it -- its
`CLAUDE_CODE_SESSION_ID` and `CLAUDE_PID`, the `CLAUDE_CODE_MESSAGING_*` socket and token by
which a session is reached, and every `CLAUDE_CODE_CHILD_*` --: kept, the code session, or a
command it runs, would speak as the session that launched it. The names are Claude Code's, read
in its 2.1.346; a version that renames them is to be read again.

**Apart from the person's own Claude Code**, from the plugin's 4.22.2, at `--launch` and
`--resume` alike: none of the person's settings -- the worktree's and the organisation's alone --,
no MCP server nor claude.ai connector, no auto memory, none of the person's plugins, the sandbox
the launch passes with the hosts the code repository's settings allow, which it passes itself,
and none of the person's,
the tools that reach outside the worktree or outlive the run
and those of the web denied, and no `CLAUDE_*` variable but those the launch needs. Of the
person's settings the launch carries only the rules that deny or ask and the paths their sandbox
denies reading, and their model by `--model`. A first event that says the launch's settings not
taken, or the sandbox off, stops the run at its start; on Linux and WSL2 without `bubblewrap` and
`socat` nothing is started (`references/workstation.md`, *Apart from the person's own Claude
Code*).

**From Codex**, from the plugin's 4.23.0. A documentation session in Codex launches the code session
too, and the code session is Claude Code's, `claude -p`, launched and resumed as above, with the same
isolation, the same sandbox and the same hosts: on Linux and WSL2 `bubblewrap` and `socat` are needed
there too, since the code session opens its own sandbox inside the command that left Codex's. Only
from Codex's TUI: each call of `code` runs out of Codex's sandbox on a request to leave it that the
person approves in the window, their yes to a code session that runs outside the sandbox of the
session that launches it; under `codex exec` no such request is approved, and nothing is launched
while Codex's sandbox is on.
From Codex `code` refuses, at the first call, `--launch` and `--resume`, where Codex's `config.toml`
-- in `CODEX_HOME`, `~/.codex` without it -- sets `approvals_reviewer` to anything but `"user"`: the
yes of its automatic reviewer is not the person's. The refusal names the file and the key; a file
there that does not read as TOML, or a Python without `tomllib` (before 3.11) to read it, refuses
too; a key a
profile of Codex's or `-c` on its command line sets is not read, a known issue. From pi, or from a
harness the framework does not recognise, `code` refuses the same three, and `--status` answers
(`hooks/harness.py`): pi has no sandbox of its own, and the refusal is a rule against a mistake, not
a boundary. In every harness it refuses a copy of the plugin without `.claude-plugin/plugin.json` or
`hooks/hooks.json`, by which the code session loads it with its guard -- from Codex, Codex's copy in
its cache, whole. And from Claude Code and from Codex alike the launch takes out of the code
session's environment the names of the harness it is launched from: every `CODEX_*` -- the thread,
the mark of Codex's sandbox with no network, which stays outside it, `CODEX_HOME` --, pi's
`PI_CODING_AGENT`, `PI_SESSION_*`, `PI_PROVIDER`, `PI_MODEL` and `PI_REASONING_LEVEL`, `AI_AGENT`,
which pi and Claude Code set and which the 4.22.2 let through, and the declaration
`FRAMEWORK_DATA_AI_HARNESS`: a command of the code session's would read as run in that harness,
and the code session is told by Claude Code's own sign.

**Windows.** On Windows outside WSL `code` refuses: it watches the code session's process with
POSIX calls, and there asking whether a process runs ends it. There `integrate` refuses too an
element a code session ran on, since whether the run's process has gone cannot be told there:
it is integrated under WSL, Linux or macOS, where `--status` says how its last run stands.

**The launch file**, `sessione-codice.json`, holds the launch and its runs -- the session, the
repository, the worktree, the branch and its start, the rules granted and approved as history,
the print of the brief's *Commands* at the launch, each run's stop and the code session's answer,
the brief put back -- and no value: one beside a name is withheld. It is the history: what
decides is the state beside the copy of the brief, with which it is compared (above). It is
written whole, into a name of its own and never through a link.
Anybody can write it, the code session too, so each reading takes it whole or not at all: one
not as the command writes it is refused at `--launch`, `--resume` and `--status`, and the first
call writes a new one in its place, without its history, once no code session it names can
still run. The output of a run waits in the person's outputs folder, the person's alone, until
its stop is written. `domande.md` is the code session's, one entry per question with the day,
so that a question is not lost when the documentation session is closed.

### What a mandate creates outside the repositories

`risorse.md`, written by the session that creates a resource, when it creates it:

```
| Tipo | Percorso o nome | Comando che la toglie |
|---|---|---|
| worktree | /home/me/projects/app-chg021 | git -C /home/me/projects/app worktree remove /home/me/projects/app-chg021 |
| ramo locale | chg-021 in /home/me/projects/app | git -C /home/me/projects/app branch -D chg-021 |
| stack isolato | app-chg021 | docker compose -p app-chg021 down |
| copia di credenziali | /tmp/<scratchpad>/.env.misure (DB_URL, DB_PASSWORD) | rm /tmp/<scratchpad>/.env.misure |
```

The types are `worktree`, `ramo locale`, `stack isolato`, `volume`, `immagine`,
`copia di credenziali` and `altro`. Paths are absolute, because the list is read from
whatever directory the next session starts in. The list is what is still there: a resource
removed is a row deleted.

Removing the resources belongs to whoever created them, on their machine: the session that
created them says in its final answer what is left, with the commands of the list, and the
person removes them when they want, deleting each row, or never. A copy of credentials is the
one exception: the session deletes it when it closes (*Copies of credentials*). The
documentation session does not read `risorse.md`, proposes no removal, asks and waits for
nothing: a change reaches `implemented` at the merge, and `EXC004` is retired. An `EXC005` is
apart, at every version pinned: an exposure on the machine of the person in front of it, which
it tells that person and proposes to delete, running the deletion only on their yes
(`skills/audit/SKILL.md`). A worktree or a copy of credentials is there when its path exists;
the other kinds are names in tools the validator does not run, and are there while their row is.

**A delivery from another machine**, below 4.13.0 pinned. Where the project pins 4.13.0 or
later, or no version that reads, nothing is carried by hand, and this paragraph does not hold:
whoever writes the code launches it from their own documentation session, on their machine --
in the additive mode holding the thread --, and that session brings the delivery in (*The code
session, launched*, above). Below it, the code written by somebody other than who has the
thread is delivered on that person's machine and carried back by hand. The brief travelled the
other way first, carried to that machine with the absolute paths of this one -- the exchange,
the `CHG`, the framework --, which whoever carries it says. The `risorse.md` that comes with it
stays as it came: its resources are that person's, nobody here proposes or runs anything from
it but the deletion an `EXC005` asks for (above), and only `EXC005` and `EXC007` read its rows,
as they read every list. Its rows go in a note only where the last paragraph of this part holds.

**Copies of credentials.** A copy of a `.env` or of a key lives only in the scratchpad of the
session that needs it, is in the list with its path and the names of the keys it holds,
never their values, and is deleted by that session when it closes, which its final answer
says; it is kept only when its person asks, and then that answer says where it is, with the
command that removes it, and its row stays in the list. Not a resource left for the person to
remove when they want: a secret, which nobody should have to remember. Never under the folder
that holds the repositories: one `git add -A` in the wrong directory publishes it. The rule
holds with no exchange too: the template of `AGENTS.md` says it in a section of its own, *Copies
of credentials*, which `--adopt` writes in every project, and every brief among its guardrails.
Nothing looks for copies nobody listed: the machine is the person's.

**Below 4.12.0 pinned** all of this is as it was. When the element is done -- a change at
`implemented`, which does not wait for a cleaning -- the documentation session lists its
resources with their commands, as `exchange.py` does, and proposes the removal, runs a command
only on the person's approval and deletes the row when it has; a resource still there
afterwards is an `EXC004`, a warning, never an error, `require_all` included. The rows of a
delivery from another machine, which nobody here can remove and `EXC004` would count as still
there, leave the table: the session that brings it in writes them in a note above it that says
whose machine they are on, with their commands, and gives the commands to that person. No line
of the note starts with `|`, which the validator reads as a row wherever it stands, indented or
not; and the note, like the table, never carries the value of a credential. The rule on copies
of credentials is said only where an exchange is declared, in its section of `AGENTS.md` and in
the *Delivery* of a brief.

### The closing declaration

A session, documentation or code, closes with a short declaration -- or with none, in the case
the end of this part says --, written in `sessioni/<date>-<session>.md` of the element's
folder, or of the exchange when the session worked on no single element. `<session>` is the
session's identifier as its tool names it; the first eight characters are enough. Three
sections, with these headings:

```markdown
## Committato
- `CHG-021` in app: 3 commits on `chg-021`, merged as !42

## Non committato
- `products/p/OPEN.md`: OD-128, the two lines of the default in force

## Fuori dai repository
- see `risorse.md`: the worktree and the isolated stack
```

A section with nothing to say says `niente`. The second is what lets another session, in the
same working tree, commit the work of all of them without guessing whose a line is. A
declaration in the exchange's own `sessioni/` is removed by the session that commits what it
lists as not committed; one in an element's folder travels with the folder. Where the project
pins 4.12.0 or later, or no version that reads, a session that committed everything, with no
review that was due left undone, writes none, since a declaration that says `niente` under
*Non committato* is one nobody would ever remove; a review that was due and did not run is
still said in one.

### What the validator reports on it

Only where the place exists, and reading only names, modification times, `risorse.md`,
`INTEGRATO` and the headings of the declarations: never a verification, an evidence or a
copy of credentials. It does not look for copies nobody listed.

| Check | What it says |
|---|---|
| `EXC001` | a folder names an identifier the documentation does not declare |
| `EXC002` | an element done in the documents still has its folder in `in-arrivo/` |
| `EXC003` | a folder in `integrati/` whose `INTEGRATO` is missing, unreadable, names a commit the documentation's history does not hold, or leaves a delivered name without a destination |
| `EXC004` | below 4.12.0 pinned, a resource still there after its element is done; retired from 4.12.0 pinned, or no version that reads |
| `EXC005` | a copy of credentials under the folder that holds the repositories, or a value in the list |
| `EXC006` | a name the framework does not read: a loose file, a name not fixed, the exchange inside a git repository |
| `EXC007` | a resource row without a known type, an absolute path where one is due, or a command; a copy of credentials without its keys; a declaration misnamed or without one of its sections |

Done, for the exchange, means a change at `implemented`, `verified`, `rolled-back` or
`withdrawn`, or an `OD` or `KI` entry `decided` or `superseded`: the work is merged, or the
question answered. A change `withdrawn` integrates nothing, and its folder goes to `integrati/`
all the same: its `INTEGRATO` names, as `commit`, the commit of the documentation that withdrew
it, and says in `parts` of each delivered name that it was dropped, and why -- `parts: {}` when
nothing was delivered.
It is earlier than what the digest counts as closed, a change at `verified`, and on purpose:
what a mandate created outside the repositories serves the work up to the merge. A change
that two documents declare is done only when both say so. All seven are warnings, and five do
not count for `require_all`: `EXC001`-`EXC004` -- `EXC004` where it is not retired -- and
`EXC007` are the upkeep of a folder that differs from one machine to the next. `EXC005` and
`EXC006` do, because each can say that something is exposed: a credential, an exchange inside
a git repository -- and from 4.12.0 pinned, or no version that reads, they are the only
warnings `require_all` counts on a thread's or a parking branch, since the join, run on
another machine, never sees them; there the way out is the repair. Since 4.12.0 `FW001` and
`FW003` do not count either: they say which validator, and which commit of the framework, a
machine runs -- but for the line of a commit that is wrong, which below 4.12.0 pinned is still
an `FW003`, the document's, and counts as it did.

The rule has to reach sessions that run no skill, which only the project's `AGENTS.md` does.
The template's section *Sessions and the exchange* says it, and `migrate.py --adopt` writes
it there, with the declared place, once `.framework/sessions.yaml` declares one. The
template's section on where a session writes -- the one on review, up to 4.18.2 -- names the
place itself, declared or not, and `--adopt` adds it, and brings the text of 4.19.0 to a copy of
the section on review still in an earlier version's words, where it can read
that version: in the framework's git history, or with `--from-framework`.
