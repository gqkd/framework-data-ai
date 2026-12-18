# Adopting a framework version without migrating product history

Use this guide when evaluating or adopting an increment. Upgrading the framework and
turning on the opt-in verification profiles are **two independent operations**: installing
the new version grants no permission for the second.

```text
trusted previous framework + proposed framework
                    | compare validators, same project, its files untouched
                    | (the new one by the rules of the version of arrival;
                    |  in the additive mode, on the commit checked out, in a
                    |  detached worktree added to its repository and removed)
                    v
              migration report -- approved adoption --> framework.yaml pin/version

separately, and only when the project decides:
approved CHG + committed contribution policy + witnessed receipts --> strict gate
```

## 1. Compare, then adopt only with approval

Keep the previous trusted checkout or export until the comparison has been reviewed. Run
from any directory, with Python dependencies installed from the proposed complete framework:

```bash
python3 /path/to/new-framework/skills/audit/scripts/migrate.py --root /path/to/documents --json
```

The new validator reads by the rules of the version of arrival, so that what the move asks
of the documents is under NEW before `--adopt` writes the number. In the additive mode both
validators read a detached worktree of the commit checked out -- the join's branch, read as
the main line will read it --, and what no commit holds is not read: the report names it, in
`not_read` with `--json`, and `--adopt` refuses until it is committed or set aside.
From 4.19.0 the project's `AGENTS.md` over the ceiling every session loads, `AG001`, is not under
NEW, nor an `AN003` on it: the report prints it apart, OVER THE CEILING, with the size the file
has once `--adopt` writes the framework's sections and each section with its own, the framework's
apart from the project's (`agents_cap` with `--json`); `--adopt` does not wait for it.
What is over is almost always the project's own: `--adopt` brings the framework's sections nobody
edited to their text of 4.19.0, a line a rule, and writes no other. One the project edited is
left as it is, with its words of then, until `--replace-section <id>` is asked: a section on
review edited from an earlier text may still say where a session writes and how it asks, which
the section added beside it, *Where you write, and how you ask*, says again. A file that began as
a copy of the template of 4.18.2 or earlier also holds, among the sections that are the
project's, the template's words of then, which the template says shorter from 4.19.0: the
comments of the front matter, now one line; rules 1, 2, 4 and 5 of *Non negotiable rules*;
*Context and execution scope*, now *Answering and executing*; *Escalation, stop and ask*, now
*Stop and ask*; *Sensitive data*, whose stop on production data is now in *Stop and ask*; the
note under *Commands*; and the *Anti-patterns*, advice for whoever fills the file in, which a
project's copy leaves out. No command rewrites a section the project owns: those words are
brought to the text of `templates/AGENTS.md`, and from 4.20.0 `migrate.py --root <project>
--agents-report`, after `--adopt`, says which paragraphs to move, which a person moves on its
reading, in place of a reading by hand. It writes nothing, and reads each paragraph of the project's
own sections -- a list item or a table one paragraph -- with its section, lines, characters,
class and evidence: *framework*, a procedure of the framework said again, by at least two of the
framework's identifiers -- its scripts, their subcommands and options, its references, its
finding codes -- or one and a version condition ("from 4.16.0", "dalla 4.16.0"), each named with
the file of the framework that documents it, read by identifiers and never by likeness of text,
so in any language, and never a paragraph that is the template's text, of now or of an earlier
version, which is brought to the current one; *history*, a note in
italics between parentheses with a version, a date or a join's number, inside a rule too;
*project*, the rest. At the end, the size of each class, and what the file would measure without
the first two, against the ceiling. The framework's paragraphs go, with a line naming the file
the evidence gives where the project wants a pointer; the notes of history go, which git keeps.
Each rule of the project either stays as one line, where a session running no skill must always
see it -- no force push, the secrets, merging only on a person's yes --, or moves to
`regole/<theme>.md` with one line in `AGENTS.md`: "Read `regole/<file>.md` before <when>".
`regole/`, at the root, holds plain Markdown with no front matter, owners or attestation: from
4.20.0 pinned, or no version that reads, it is out of the scan of typed documents, and `AG002`
says a path of the repository the project's sections of `AGENTS.md` name that is not there, and a
file of `regole/` the file names nowhere -- one kept only as history is named in a line that says
no session needs it. In the additive mode both are the root's, `radice`, written together on the
branch of a join that holds it: from a thread the change of `AGENTS.md` would be a pending effect,
and the new files of `regole/` named nowhere until the join.

From 4.22.0 three more findings are printed apart, OVER THE CEILING, and `--adopt` does not wait
for them: each a size or an age brought down when a session touches what it names, not a rewrite
of whole files the version asks for -- `REG019`, a line of a parking lot over 600 characters;
`REG020`, one nobody touched for more than 60 days; `TBL001`, a cell of a table over 200
characters. `REG021`, an entry decided whose body is still in §1 or §2, is under NEW: a repair of
a rule older than the check. `REG022`, a known issue still open whose closing has already
happened, and `REG023`, a key of a known issue that does not read, are printed apart too, one per
entry: each is a real entry to close or correct, and where a repair was partial closing it wants
a reading against the code that the adoption does not wait for.

When the project's `framework_commit` is available in the framework clone, it is the
baseline. Otherwise an unpinned version resolves via the registry's Git history; that is
not proof of the exact rules previously executed. `--from-commit` selects an explicit
commit, which must declare the requested version; an unavailable pin does not silently
fall back to another commit. `--from` overrides the starting version, and therefore stops
using the project's old pin. The report identifies `previous_source`.

For packages extracted from Git archives, with no Git history:

```bash
python3 /path/to/new-package/skills/audit/scripts/migrate.py \
  --root /path/to/documents --from-framework /path/to/old-package --json
```

Supply **complete, operator-trusted framework trees**, not just the old validator file and
never a framework supplied by an untrusted product PR. The tool executes both validators in
separate Python processes with their own schemas and packages. Export version matching is
checked; its origin is **not authenticated** (`commit_verified: false`). Independently
verify the archive source and digest before executing it. Neither a passing comparison nor
a same-version no-op establishes independent contribution authority.

Review new findings and historical repairs separately; preserve annotations only while
their findings still exist (`AN001`). `FW001`, `FW002`, `FW003` and, from 4.12.0, `FW004` and
`FW005` identify version and pin work. In the additive mode, moving to 4.15.0 or later from
an earlier version, the report also lists the approved changes that stop waiting for what an
increment's `requires` named, with the `depends_on` line that keeps each wait, the known issues
a change comes to repair at once if no line is written, and the hotfixes that come to repair a
known issue it held from them. `audit` asks whoever adopts which waits to
keep and writes them before `--adopt`, which refuses when the list cannot be computed. With explicit approval, add `--adopt`: it changes
`framework.yaml` and the framework's sections of `AGENTS.md`, the ones marked
`<!-- framework-section: ... -->` in the template,
and nothing else. The report lists those sections with the text to be written: a missing
one is added; one nobody edited is brought to the new text, keeping the framework's path
written in it (noted when it leads to no framework on this machine) and taking the exchange
from `.framework/sessions.yaml`; an edited one is left and named (`--replace-section <id>`
replaces it when asked), which is also how a project declines one: keep the marker and the
heading, and write why. Keep the marker line, above one section: `migrate.py` lists one above
two, and without the marker the section is found only by its heading. When there
is a section to write, `--adopt` refuses while `AGENTS.md` has uncommitted changes, and puts
`framework.yaml` back if `AGENTS.md` cannot be written. Afterwards commit both, and a person
rereads and attests `AGENTS.md` like any living document.
A pinned project needs a clean committed target Git checkout; a Gitless export cannot move
its pin. The strict profiles also require the actual approved Git objects; a package alone
cannot authenticate them.

**Splitting the shared files by product, from 4.16.0.** Nothing has to move to adopt 4.16.0.
Once the project pins it, `migrate.py --split` says what can move by itself from the root's
shared files into a product's folder, and writes nothing; `--split --apply` writes it. They are
apart from `--adopt`, and refused beside it: adopt first, then split, in two commands. Both
refuse, writing nothing, a `framework.yaml` that does not hold 4.16.0 by the framework given --
"adopt 4.16.0 first" -- and a check below that does not come back equal; `--split --apply`
refuses too a file to write that has uncommitted changes. Each thing moves only when it names
one folder under `products/` -- a
product's name read through the manifests, so that `alpha`, declared by
`products/p/product.yaml`, gives `products/p/`:

- a block of `mandates` in `.framework/contribution-policy.json` whose key is a change of
  `products/<p>/changes/` goes to `products/<p>/contribution-policy.json`, with the root's
  `schema`; the root keeps `mandates`, `{}` when it is left empty;
- an entry of `expected:` in `.framework/expected-findings.yaml` whose home is the product's
  file -- a path under `products/<p>/`, or a decision of that product alone -- goes to
  `products/<p>/expected-findings.yaml`, whole with its comments; `require_all` stays at the
  root, with every entry whose home is the root, an initiative's and a corpus's among them;
- a row of `STACK.md` or `COMMITMENTS.md` whose `used_by`, or `products`, names one product and
  no reserved word goes to `products/<p>/STACK.md` or `products/<p>/COMMITMENTS.md`, its key
  whole and its field as it is; a commitment takes with it its heading `### CMT-NNN` and the
  table right under it.

What stays, each named in the report with why: a key of the policy, a row's key or a `CMT` the
product's file has already -- the first a `CHG006` to settle by hand --; every row of `stack:`
when the root would be left with none, which its type does not admit; the rows of a root file
an annotation names as its `path`, whose finding would change file and leave the annotation
behind; a commitment whose heading is not followed by its table, or that the body does not
have; and the text between the table of a commitment moved and the next heading, which after
the last commitment of the template is the prose of `## Register`. A row of `STACK` moves in the
front matter alone: the tables of the body have no cell with its key, so the report lists the
capabilities whose table rows are moved by hand, in the same join. A product's file that does
not exist is created with the root's `schema`, `artifact_type`, `lifecycle`, `status`, `owners`
and `classification`, `created` at the time of the command, the root's headings its body needs,
and no `last_review` nor a `products:` of the document: the folder says whose the file is, and
each row names its own. It writes no decision,
not even a `proposed` one, and it does not move the parking lot: whose a line is, is a person's
to say. With `--json` the report carries `split`, with `moved` and `stayed`.

The write is all or nothing: each file beside itself first, then in place, and on an error the
files replaced go back and those created are removed. Before writing, the policy read must give
the same `mandates` with no problem it did not have, the annotations read the same entries, each
moved one in the file its home says, and the union of the maps be what it was, each `CMT` moved
with its heading in the new body. It does not validate the result: `join --finish` and
`--merge` stop on the validator's errors already. In the additive mode it is run and committed
on the branch of a join alone, by whoever holds `administer` (`references/additive.md`);
outside it, it is committed as any other change. The living documents it changed are reread and
attested like any other -- an `LC001` on each file created, an `LC006` on each root file
changed, until then. The
root's policy changes, so a request of the strict profile selected before the landing gets
`AUT001` -- the policy it selected has changed --, as after any new block at the root.

The normal migration and selfcheck gates still apply. No automated check can approve a new
architectural choice or declare that a human reviewed an annotation.

`tests/selfcheck.py` checks the comparison from a real complete export of the previous
version and from a commit named (`--from-framework`, `--from-commit`), wrong or missing
sources, the adoption refused onto a target with uncommitted bytes and, for a project that
pins a commit, onto a target that is no Git checkout, and `framework.yaml` put back when
`AGENTS.md` cannot be written. That an export imports its own package and not another
checkout's is checked in `tests/memory/test_references.py`, on a branch that ships the
documentary engine's CLI.

## 2. Turning on verification is a separate decision

Adopting the version does not enable a gate. To use `--profile strict-contribution` a
project must, in this order:

1. **Write the policy first.** `.framework/contribution-policy.json` binds an approved
   `CHG` to the repositories, paths, documentary obligations and tests it authorizes. The
   strict profile reads it from the mandate commit and checks that it still agrees with the
   approved tip, so it has to be committed **before** the work it governs. A policy written
   after the fact governs nothing. From 4.16.0 pinned the block of a change of
   `products/<p>/changes/` may sit in `products/<p>/contribution-policy.json` instead, which
   holds `schema` and `mandates` alone, the keys of the repositories staying in
   `.framework/contribution-policy.json`, where `mandates` is no longer required: each block
   once, in one of the two, and the file of the product of each change a request cites
   compared with the approved tip as the root is. Nothing has to move to adopt 4.16.0
   (`references/contributions.md`, *The approved policy*).
2. **Decide who produces the receipts.** The gate **compares** the declared test commands,
   it never executes them, and it requires the execution witness to be authenticated by
   whoever controls CI. Without an authenticated producer the gate fails closed, which is
   the intended behaviour and not a misconfiguration.
3. **Decide the reviewers for the `no-chg` exception**, or leave the list empty so that no
   contribution without a mandate can pass.

`references/contributions.md` owns the trust boundary and states which inputs the caller,
not the framework, must establish. Copying a workflow does not activate repository
protection, and nothing here performs a merge or a deployment.

**Know the limit before relying on it.** The path scope is per path: a contribution that
exceeds its mandate inside a file the mandate authorizes is not caught. An unfulfilled
documentary obligation is caught. Neither profile proves semantic preservation.

## 3. Adopting 4.0.0: the attestations of rereading

`4.0.0` adds an `error`, `LC007`, that fires on a `last_review` later than the commit that
introduced it, and a field, `review_scope`, that says what a reading covered. The migration
is three steps and one preliminary, in this order, because each one is what unblocks the
next. The check that recognises each step is named beside it.

0. **Remove the annotations that explain nothing any more, and the pin on `LC005`.**
   `LC005` is retired and never fires again; `LC006` no longer counts a change to
   `review_scope` as a change. `AN001` names every annotation in
   `.framework/expected-findings.yaml` whose finding is gone, and `--adopt` refuses while one
   stands. A `checks:` line in `framework.yaml` that pins `LC005` is listed by `migrate.py`
   under GONE and removed by `--adopt` with the number; while the project still declares the
   older version the validator ignores the line and says so on stderr, and once the project
   declares `4.0.0` the same line **stops the validator** before any report. Do not write the
   number by hand with the pin still there.
1. **Correct the attestations that cannot be true.** `LC007` names every living document
   whose `last_review` is later than the commit that carries it. Reattest each one with
   `skills/audit/scripts/attest.py`, run by a person after the content is committed: it
   writes the current instant with its offset and the coverage note, and does not commit;
   `attest.py --commit`, after the last one, commits the attestations on their own. From the
   plugin's 4.17.0 the session proposes each with `attest.py --propose`, which prints the lot
   and its code, and the person attests them all in one command, `attest.py --all <code>`, run
   from the documentation's root, which commits them on their own (`references/preamble.md`).
   This is the one step that comes **before** adopting the version, against the general
   rule that the field is written afterwards: an `error` cannot be annotated and blocks
   `--adopt`, and the field is not new -- its value was false.
2. **Say what the last reading covered.** `LC008` names every living document attested
   after its creation that carries no `review_scope`. Write the field with what the last
   reading covered, in a commit that touches only `last_review` and `review_scope`, so that
   `LC006` does not count the edit as a change to the attested text. Bare `last_review`
   values without an offset stay valid; the command no longer produces them. The two commits
   of the honest procedure have to reach the default branch as two: a squash merge folds
   them into one that changes text and stamp together, and `LC006` counts it. Merge commits
   or rebase merges keep them apart. From 4.8.0 a merge commit that produced a version of a
   document neither side had is itself a change, so a branch that the main line overtook on a
   document is brought up to date and reread before it lands.
3. **Fetch the full history where the validator runs.** `4.0.0` reads the commit behind
   every attested line and refuses to run in a shallow clone, with exit 2 and a message.
   No check reports this: the validator stops. `fetch-depth: 0` on every `actions/checkout`
   of the project, as `ci/pull-request.yml` already asks; `GIT_DEPTH: 0` on GitLab,
   `fetchDepth: 0` on Azure Pipelines. `migrate.py` needs the same history to compare.

## Distribution, dependencies and rollback

The distribution is the complete repository or a complete Git archive, also usable through
the existing plugin mechanism. Do not distribute `src/` or one script alone: schemas,
references, templates and skill bodies are runtime inputs. There is no new PyPI package,
autonomous installer, binary bundling or background service, and no third-party code is
redistributed.

```bash
python3 -m pip install -r /path/to/framework/requirements.txt -c /path/to/framework/constraints.txt
python3 /path/to/framework/schemas/generate.py --check
python3 /path/to/framework/schemas/generate_memory.py --check
python3 /path/to/framework/tests/selfcheck.py
```

Use an isolated environment. Rerun the full suite after any dependency update.
`constraints.txt` pins the versions of what the validator imports, the ones the framework's own
CI tests; it does not pin wheel hashes, OS packages or the rendering libraries, and it is not a
vulnerability audit.

Rollback the **tool** by selecting the preserved previous checkout and its environment; the
migration command intentionally refuses to disguise a downgrade as a forward adoption. A
maintainer may restore the matching earlier project pin with explicit approval. Do not
delete or rewrite historical artifacts. Rebuilding with new rule bytes or different
interpreter and dependency versions produces a new identity. Arbitrarily old versions,
custom scan overrides and project-promoted warnings require their own comparison. Tool
rollback does not undo a product deployment, and it does not preserve a gate that the older
tool never implemented.
