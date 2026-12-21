---
name: cycle
description: >
  Open a development cycle: take the candidate signals and roadmap increments, classify their
  impact at the ICG gate, reshape product and architecture where it says to, write the change
  contracts that authorize the work, plan the cycle, and brief each change for a code session it
  launches. Use to decide what to build next, to authorize work and, in a
  documentation session, to implement an approved CHG. Triggers on "cosa facciamo in questo
  ciclo", "cosa costruiamo adesso", "apriamo un ciclo", "prossimo sprint", "devo aggiungere",
  "apriamo un change", "pianifica il ciclo", "dammi i task per gli agenti", "vai pure e
  implementa", "implementa il CHG-021", "voglio implementare il CHG", "procedi con", "what do we
  build next", "open a change", "plan this cycle", "give me the agent tasks", "go ahead and
  implement", "go ahead and build". Use it whenever work is about to start on something not yet
  an approved CHG, including an instruction to go ahead and build a named thing, which leaves
  the authorization step out.
---

# cycle

Read `references/preamble.md`, which sits at `${CLAUDE_PLUGIN_ROOT}` --
outside Claude Code, at `../..` from this skill's folder --, first.

This skill implements the stretch of the loop that is easy to run in the wrong order:
**intake → triage → `ICG` → reshaping → `CHG` → `IMP` → briefs.** The plan comes *after* the
reshaping, not before. If you write the plan first and the reshaping then changes the scope,
the plan is already obsolete and everyone keeps reading it.

This file is the core of the skill: the steps in their order, each with the rule that costs most
when it is skipped and the file that says the rest. A step's file is in the `references/` folder
beside this file, the skill's own; every other file of a `references/` folder that is named,
the preamble among them, is at `${CLAUDE_PLUGIN_ROOT}`. A title in italics that a step's file
cites -- *A hotfix*, *The launch* --, or a step by its number, is found from here: each step
below names what its file holds, and "above" and "below" in a step's file follow the order of
the steps here.

- If the file of a step cannot be read, stop and say so: do not go on from memory.
- After a compaction, read again the file of the step you are in before continuing.
- `--help` of a command says what it does: do not read a script's source to learn it.

## Step 1 · Intake

Gather the candidates. Three documents hold them:

- **`LOG.md`** — signals: incidents, drift, feedback, requests, metrics, compliance.
- **`RMP.md`** — the increments already hypothesised, with the evidence each depends on.
- **`ARC#delta`**, once the architecture has a target: the structural increments that
  separate what is built from where it is going. `#delta` says *what* is missing, `RMP` says
  in what order and on what evidence. If a delta row has no corresponding `RMP` entry, that
  is worth surfacing: it means something structural is missing from the plan.

And a fourth source that is not a document: **the user, in the conversation that opened the
cycle.** "We also need to upgrade pandas" is a candidate and it is nowhere in `LOG.md`.
Take it, and before classifying it write it where it belongs, because a candidate that
exists only in a chat window is one nobody can audit afterwards: a request or an incident
is a `SIG` appended to `LOG.md`, an increment is an `RMP` row. Appending a `SIG` is one of
the two things the preamble lets you do without asking.

A signal is a candidate, not a mandate. Nothing here is authorized yet.

`LOG.md` records no triage state and, being append-only, could never carry one: a row
cannot be marked handled. So the state lives in the `ICG`, and every signal you read goes
into its `routing` even when it goes nowhere, as `not-a-candidate`. That is the only thing
separating a signal nobody has read from one somebody read and set aside, and `ICG001`
reports the first. Leave a signal out because it was obviously nothing and every cycle from
now on will read it again.

## Step 2 · Triage and the `ICG`

Read `PBR`, `ARC`, the relevant `DC`, `EVP` and `RSK`, then `COMMITMENTS.md` and the accepted
`DEC` records, before proposing a classification; a candidate that contradicts something already
written is a conflict, not resolved inside the classification: show both versions with their
provenance and ask which holds. Propose the classification, do not decide it: the `ICG`, one per
cycle, is written `status: proposed` and becomes `accepted` when the user says so -- in the
additive mode, when somebody who holds `decide` says so.

Read `references/triage.md`, beside this file, before the first write of this step. It holds
*Signed, and still standing*, the rows of `routing` and of `impacts`, and *Write the `ICG`*.

## Step 3 · Reshaping, before the plan

Where the classification says to reshape, update the documents first: `PBR` `WF` `ARC`
`EVP` `DC` `RSK` `DEC` `RMP`, whichever apply. This is the same document set F4 produces,
because reshaping and initial shaping are the same operation at different times.

If the reshaping requires a decision nobody has taken, stop and hand off to `resolve`. Do
not decide it here to keep the cycle moving.

## Step 4 · The change contract

One `CHG` per authorized change, naming the `ICG` it came from in its `icg` field, with its
three mandatory sections: fill *What must NOT change* from `ARC`, the `DC` and `EVP`, then ask
the user what else. A `CHG` starts at `status: draft` and becomes `approved` when the user
approves it, and only an approved one authorizes anything; in the additive mode a change stays
in draft on the thread, and whoever runs a join approves it there.

Read `references/change-contract.md`, beside this file, before the first write of this step. It
holds *A hotfix*, *A hotfix's code session* and the brief with `no-chg`, what is done when the
change reaches `implemented`, *The increment it realises* and *What it waits for*.

## Step 5 · The cycle plan

`IMP` says how the approved contracts get executed this cycle. It is living and replaced
each cycle, and it is an output of the reshaping, never an input. Include what is
**excluded** this cycle: a plan that lists only what is in is one somebody will read as
open-ended. In the additive mode `IMP` is a living document like the others: the new plan is a
pending effect, and reaches the main line at the next join -- from 4.22.0 pinned, or no version
that reads, with its text, `sostituisce` on each marked section it replaces or a passage, since an
effect never replaces a document whole (`references/additive.md`, *The effects*).

## Step 5b · The stages of the roadmap

This skill keeps the order of delivery in `RMP.md`, the `delivery_stages` and the `increments`
of its front matter: at the opening of every cycle, read them back to the person in one compact
view and ask whether the sequence still holds. Every change to `RMP.md` is a change to a living
document. In the additive mode, where the project pins 4.12.0 or later, or no version that
reads, a thread or a parking line does not touch the `delivery_stages`, nor asks whether their
sequence still holds: the join asks whoever runs it.

Read `references/roadmap-stages.md`, beside this file, before the first write of this step.

## Step 6 · The agent brief

For each approved `CHG`, the brief that lets a coding agent execute it without inventing
anything: it assembles what already exists, it does not compose. Its text is in two files, in
the order of the step; each is read before the first write of its part.

- **Writing the brief and having it reviewed**: the blocks of the brief, *The commands*, *The
  answers to its review*, *Where the brief goes* with the *Delivery* block, and the absolute
  paths it is written with. Where the project pins 4.13.0 or later, or no version that reads,
  the brief reaches the exchange only from `code`, never by your hand: write it in a file of
  your session, have it reviewed there, and at the end of the review keep it, `exchange.py
  --root <documentation> code <CHG> --brief <file>` alone. Read `references/brief-writing.md`,
  beside this file, before the first write of this step.
- **Launching it, its stops and the delivery**: *The launch* with its five steps, the stops a
  run ends on -- `negata`, `account`, `domanda`, `fine` -- and `consegna`, the delivery; the
  sandbox, *"Implementa il CHG-021"* and the two levels of evaluation. Where the project pins
  4.13.0 or later, or no version that reads, every code session starts from a documentation
  session, which launches it, answers what is its to answer and never approves by itself:
  nobody opens Claude in the code repository. Ask "lancio?": the person's yes is the gesture; a
  push or a merge request is never the code session's. Read `references/brief-launch.md`,
  beside this file, before the first write of this step.

When the person asks where things stand -- "quanto manca?", "a che punto è il codice?" -- and
before you answer after a wait, for a reviser or for a code session, run `python3
"${CLAUDE_PLUGIN_ROOT}/skills/audit/scripts/work.py" --root <documentation> status` and say its
lines: read only, nothing fetched, the reviews of this session from the witness's log -- a reviser
running for how long, its passes of the critic finished --, each code session launched and its
state, and the join on this checkout.

## What you must not do

**Do not authorize what was not classified.** A `CHG` with no `ICG` behind it is a change
whose blast radius nobody assessed.

**Do not write a `CHG` for an invalidated hypothesis.** That routing means re-entry into
discovery. Producing a change contract instead is how a product keeps getting built on a
premise that was already disproved.

**Do not leave "what must NOT change" thin because it is hard.** It is the section that
stops an agent from optimising what you asked for and breaking what you did not name, and
it is the most expensive gap in the framework.

## Handing back

Say what was classified and how each candidate was routed, including the ones routed
`not-a-candidate` and the ones that came back `not-classifiable` with the measurement that
would settle them. Then which documents the reshaping moved, which `CHG` are `approved` and
which are still `draft` waiting on the user, and what is excluded from this cycle. Then run
the validator.

**Then the two closing blocks the preamble describes, and they go last:** what changed in
plain words, one line per file, and what to do next with what each option buys and costs. The
first row is normally handing a brief to a coding agent -- from 4.13.0 pinned, or no version
that reads, launching its code session --, and it is only a row for a `CHG` the user has
actually approved: a `draft` in that position is this skill authorizing its own work.
A candidate routed back into discovery belongs in the table too, and its cost is the honest
one — building on a premise that was just disproved is more expensive than the re-entry.
