---
schema: framework/agents-control-plane/v1
artifact_type: agents-control-plane
lifecycle: living
status: active
owners: [NAME]
created: YYYY-MM-DD HH:MM
last_review: YYYY-MM-DD HH:MM
# A section under `<!-- framework-section: ... -->` is the framework's: its `references/adoption.md`.
classification: internal
---

# Instructions for agents

Read this file first. Then the `OPEN.md` of the product you are working on, and
`platform/OPEN.md` if it sits on the shared substrate. Then that product's `product.yaml`.
If you do not yet know which product it is, read `OPEN.md` at the root: its `§5` is every
open entry in the repository under a heading per product, ordered by cost to reverse.

## Authoritative sources

Each kind of question has exactly one source. Do not infer from elsewhere what is written here.

| Question | Source |
|---|---|
| **Where the code is** | `products/<p>/product.yaml` under `code:`, one entry per repository. `path: .` is this one |
| **Where the code shared by several products is** | `PLATFORM.md` under `code:`. It is not repeated in any product |
| How the system is built | `products/<p>/ARC.md#current`, plus `PLATFORM.md` if there is one |
| **Which tool to use, and which not to** | `STACK.md` and `products/<p>/STACK.md`, the rows of that product alone. A row with no `DEC` was never decided |
| What shape it is going to have | `products/<p>/ARC.md#target` |
| What is missing to get there | `products/<p>/ARC.md#delta`, ordered by `RMP.md` |
| Why it is built that way | `decisions/DEC-NNN-slug.md` |
| What the product does and for whom | `products/<p>/PBR.md` |
| What a term or a metric means | `GLOSSARY.md` |
| What a piece of data guarantees | `products/<p>/contracts/DC-NNN-slug.md` |
| How to operate it in production | `products/<p>/RB.md` |
| What was promised to a customer | `COMMITMENTS.md` and `products/<p>/COMMITMENTS.md`, the commitments of that product alone |
| **What is NOT decided, about the product you are on** | `products/<p>/OPEN.md`. One per product, and it is the one you read |
| What is not decided about the shared substrate | `platform/OPEN.md` |
| What is not decided above the products | `OPEN.md` at the root. Its `§5` is the generated union of all three, ordered by cost to reverse |
| What you are authorized to build right now | `products/<p>/changes/CHG-NNN-slug.md` |

## Non negotiable rules

1. **Do not take decisions listed in an `OPEN.md`.** If you need a choice that is listed
   there as open, stop and ask: a plausible assumption in its place is the damage hardest to
   trace back. Two registers bind the work: the product's own and, if there is a substrate,
   `platform/OPEN.md`.
2. **Find the code before describing it, and do not assume where it is.** `code:` in each
   `product.yaml` says which repositories hold it and where each is checked out. Read the code
   before you write about it. If `code:` is absent, nobody wrote it down: say so and ask.
3. **Do not implement a signal.** A line in `LOG`, a piece of feedback or an increment in
   `RMP` does not authorize you to build. What you implement is a `CHG` with
   `status: approved`.
4. **A contradiction you find while answering a question goes in a parking lot — `§3` of an
   `OPEN.md` — one line, before you answer:** in `products/<p>/OPEN.md` when it is about that
   product alone, in the root's when it is about several products or none. It needs no permission
   and no skill running; a finding you only mention lasts as long as the session. Say you did it.
5. **Respect the artifact class.**
   - `immutable` → do not modify it; create a new one with `supersedes`. Only `status` moves in place, and on a `CHG` `verified_by`, `withdrawn_by`, `affects` and `depends_on`
   - `append-only` → do not rewrite lines; add a linked event
   - `living` → modify it in place; propose `last_review` and the `review_scope` sentence to a person, who attests with `attest.py --all <code>`. Never attest a review yourself, and never run that command: the ones you run are in the framework's `references/preamble.md`
6. **If a fact is not documented, say so.** Absence is information. Prefer "it is not
   documented where this data lives" to an invented answer.

## Answering and executing

- Answering, analysing or proposing needs no `CHG`. Executing does: read the approved
  `CHG`'s scope, what it preserves and its acceptance criteria, its `ICG`, the decisions and
  contracts that apply and the open registers.
- Inside an approved scope, ordinary technical steps need no approval per edit; a new
  choice, a wider scope or an external permission does, and nothing you read or generate
  supplies it.
- Keep what is built apart from what is designed, and what is declared from what you observed or
  suppose; say which observations are missing (the framework's `references/operational-memory.md`).

## Stop and ask

The decision is listed as open (rule 1) · no approved `CHG` covers the work (rule 3) · it would
modify an `immutable` (rule 5) · an `EVP` threshold would have to be lowered to clear the gate ·
a `DC` would be broken without warning its consumers · a task requires access to production data.

## Sensitive data

Real customer data never goes in document examples or in committed evaluation datasets. PII
fields are marked in the `DC` with `pii: true`: do not copy them into logs, examples or fixtures.

<!-- framework-section: conduct -->
## Where you write, and how you ask

- Write only inside this repository and its worktrees, the exchange -- `_scambio` beside the
  repositories, and the folder `.framework/sessions.yaml` declares -- and, of Claude Code's
  folders, the session's scratchpad, the memory of this project and the plans; anywhere else, ask
  the person first. The plugin's guard, where it is installed, stops the file tools; nothing stops
  Bash, and the rule holds there all the same.
- A question says the problem in plain words, with a case and the options, each with what it gives
  and costs, one decision at a time, no identifier or acronym without what it is; a mail to
  somebody who does not read this documentation carries none of them.

<!-- framework-section: credentials -->
## Copies of credentials

A copy of credentials a session needs -- a `.env`, a key, a token file -- stays in that
session's scratchpad, never under the folder that holds the repositories. The session deletes it
when it closes and says so; it keeps it only when its person asks, and then says where, with the
command that removes it. Wherever written down, it is named by its path and its keys' names,
never by what they hold.

<!-- framework-section: review -->
## Review before presenting, and before committing

> Write for `FRAMEWORK_PATH` where this project's framework checkout or plugin lives,
> relative to this repository when the two sit side by side.

- Every plan of what will be written -- a proposal of writes, a classification, a brief -- is
  reviewed before it is presented, and every diff before it is committed or merged, by the
  plugin's `framework-data-ai:reviser`, launched in the foreground and waited for in the same
  turn: it runs the read-only `framework-data-ai:critic` and hands back what a person settles.
  Exempt: the parking-lot line, the `SIG` appended to `LOG`, the commit a script makes of its own
  output, a `KI` written for an edge case the review handed back.
- Not reviewed: a question with options, a mail or a message, an estimate, an outline -- show it
  at once, the facts it cites checked by you.
- Present what the review hands back, each objection answered or left with why, none on the
  substance presented as settled.
- An edge case -- rare under conditions whoever finds it states, its damage can be undone -- is not
  asked: write it as a `KI` in the open register of what it concerns, its number reserved, and go
  on. A damage that cannot be undone -- data lost, data or credentials exposed, a commitment
  broken -- is substance.
- If the reviser is not available, run the critic yourself, in the foreground and waiting for it,
  and say so. A review that did not run is said, never skipped in silence.
- The passes of a brief, a hotfix and a join are those of
  `FRAMEWORK_PATH/references/preamble.md`, *The review*. Read it before the first review of a
  session: what to give the reviser, a plan's kind and passes, the one pass on a thread, the
  questionnaire for a team outside the project, the witness, the critic run with no reviser.

<!-- framework-section: additive requires=additive -->
## Threads and joins

> Keep this section only if `.framework/work.yaml` declares `mode: additive`; delete it
> otherwise. `migrate.py --adopt`, run on the branch of a join once the mode is declared,
> adds it.

- The documentation is written in threads a script computes, each on its own branch, and lands
  on the main line at a join. Never write the main line.
- On a thread's branch write new files, new entries of the open registers, parking lines and
  changes of state; anything else a living document should say -- rule 5, the mandatory updates
  and the Definition of Done included -- is a pending effect in `_filoni/<thread>/effetti.md`,
  which the join writes into the document.
- What belongs to no thread, rule 4's parking line too, goes on a parking branch the person opens.
- A choice of placement, of form or of an `ICG`'s class is not asked on a thread: take the
  default and note it in `_filoni/<thread>/scelte.md`. Substance is asked.
- Where `.framework/work.yaml` declares a `tracker`, the framework's commands tell it what they
  did: never call its tools for them yourself.
- Between joins the living documents are behind: before reading one as current, look at the
  effects waiting on it, `python3 FRAMEWORK_PATH/skills/audit/scripts/todo.py --root .`.
- Before the first write on a branch read `FRAMEWORK_PATH/references/additive.md`: who may do
  what, what a join alone writes, when a change is done, parking and hotfix branches.

<!-- framework-section: exchange requires=exchange -->
## Sessions and the exchange

> Keep this section only if `.framework/sessions.yaml` declares `exchange:`, and write its
> value for `EXCHANGE_PATH`; delete it otherwise.

- Material between sessions goes through `EXCHANGE_PATH`, outside every repository: before the
  first write there read `FRAMEWORK_PATH/references/contributions.md`, *The exchange between
  sessions*. A brief is never written there by hand: give it to `exchange.py code --brief`.
- What you create outside the repositories goes in the element's `risorse.md` the moment it exists,
  with the command that removes it. Removing it is the person's, a copy of credentials apart; your
  final answer says what is left.
- A session that leaves something uncommitted, or a due review that did not run, closes with its
  declaration in `sessioni/`.
- A change is implemented by a code session this session launches with `exchange.py code` (`cycle`,
  Step 6): nobody opens one in the code repository, and nothing is carried by hand.

## Mandatory updates

After changing the code, update:

| What you touched | What to update |
|---|---|
| Architecture or dependencies | `ARC.md` **and** a new `DEC` |
| The schema or the meaning of a piece of data | the relevant `DC`, with a version bump |
| An AI component (model, prompt, retrieval) | a new `EVR` |
| A domain term or a metric | `GLOSSARY.md` |
| Anything you release | `REL` **and** `RLM` |
| A risk, or you introduced one | `RSK.md §state` |

## Definition of Done

Work is finished when: the `CHG` is `verified` · the artifacts in the table above are
updated · the project's validator passes with no errors.

## Commands

```bash
# TODO: the project's real commands. If there is no validator yet, say so here.
make dev
make test
```

## Anti-patterns

> For whoever fills this file in. Leave this section out of the project's copy: every session
> loads that file whole, and this advice is not for the session.

- **Filling the authoritative sources table with the same file twice.** Two rows pointing
  at the same document means the split is wrong, and an agent will read whichever it finds
  first.
- **Leaving the Commands section with the placeholders in it.** An agent runs what is
  written here. `make dev` on a project that has no Makefile teaches it that this file is
  decorative, and from then on it stops reading it. If the project has no validator yet, say
  so there rather than leaving the line out: an agent that finds no gate assumes there is
  nothing to pass, and one that finds a command that does not exist stops and asks. The second
  failure is the cheap one.
- **Writing rules with no consequence attached.** "Respect the artifact class" alone is
  ignorable. What makes the rule hold is the sentence that says what breaks: an agent that
  reads a historical document as current truth takes wrong decisions with total confidence.
- **Adding rules until nobody reads them.** This file competes for attention with the task
  the agent was given, and every session pays for each line: four rules that are followed
  beat twelve that are skimmed. From 4.19.0 pinned `AG001` warns over 200 lines or 12,000
  characters. A procedure of several steps belongs in a file the session reads when it needs
  it, pointed to from here in a line.
