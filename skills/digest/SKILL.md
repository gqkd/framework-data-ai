---
name: digest
description: >
  Prepare the daily status workbook of one product, an Excel file for people who will not
  open the registers: when the release can be delivered against the agreed date and why,
  what waits on other people, progress by theme, where the hours go, every item to do, done
  and out of the perimeter, the hours day by day, and a Gantt with the milestones.
  Computed from the registers and from a state file the person fills through this skill;
  the person sends it, never the skill. Triggers on "prepara il digest", "digest
  giornaliero", "digest di oggi", "fammi il digest di atlas", "consuntivo di ieri", "daily
  digest", "prepare today's digest", "the daily digest for the product". Do not use for the
  weekly SAL for management, which is `business`; for deciding what to build in a cycle,
  which is `cycle`; for a presentation to a customer, which is `presentation`; or for a
  digest of pull requests, commits or a container image.
---

# digest

Read `references/preamble.md`, which sits at `${CLAUDE_PLUGIN_ROOT}` --
outside Claude Code, at `../..` from this skill's folder --, first.

The digest is where the work on one product stands today, written for the person doing it
and for whoever they send it to: a functional team and a direction that read the first sheet
and little else. It is not an artifact and has no owner, like the SAL of `business` and the
deck of `presentation`: do not ask who is responsible for it, and do not put an owner, an
approver or a "prepared by" on it. The `owner` of an item, which the Gantt prints, is another
thing: who follows that piece of work. It is never a source either. A fact that appears in it
first goes back to the register that owns it, through `requirement` or `resolve`, and comes
back into the next digest from there.

**This skill writes no artifact.** The register is read, never edited: not a status, not a
title, not the parking lot. That is a deliberate exception to rule 4 of the project's
`AGENTS.md` and to the preamble's license to append to the parking lot without asking. A
contradiction found while preparing the digest goes into the hand-back, as the line ready to
paste; "aggiungi al parcheggio" takes it to `requirement`.

This file is the core of the skill: the steps in their order, each with the rule that costs
most when it is skipped and the file that says the rest. A step's file is in the `references/`
folder beside this file, the skill's own; every other file of a `references/` folder that is
named, the preamble among them, is at `${CLAUDE_PLUGIN_ROOT}`. A step that a step's file cites
by its number -- §2, §3, §4 -- is found from here: each step below names what its file holds,
and "above" and "below" in a step's file follow the order of the steps here.

- If the file of a step cannot be read, stop and say so: do not go on from memory.
- After a compaction, read again the file of the step you are in before continuing.
- `--help` of a command says what it does: do not read a script's source to learn it.

## Where it stops and `business` begins

`business` is the weekly SAL for the people who steer: movement, needs and decisions,
retold from the artifacts, with no hours and no estimates. This skill is the daily account of
the work itself: hours, sizes, a delivery date and what it waits on. They do not share a
sentence and they do not share a reader; neither one feeds the other.

## What the person declares, and where it lives

The person declares, through this skill, in `_meta/digest/state-<product>.yaml`, what has no
source among the artifacts and must not acquire one there: hours, sizes, themes, the perimeter
of a release, closing dates, what was asked of whom, the plan of the next days and the
milestones. `_meta/digest/` is a clone of a **private** repository, which the documentation
repository ignores. A snapshot is never edited, and a day that disappears from the state file
is refused.

Read `references/state-file.md`, beside this file, before the first write of this step. It
holds the state file, format 2, with one item of each shape, what changes when the roadmap
orders its increments in stages, and the five categories of the hours outside the product.

## 1 · The first run on a project

Propose the private repository and the account it goes under, and create it on the person's
yes, and only then. Then the inventory, the classification, the release, the days before the
baseline, the waits and the order of the two lists, and `--baseline`, which prints a summary
that is not sent.

Read `references/first-run.md`, beside this file, before the first write of this step.

## 2 · Every run

The validator first: an error in a file the digest reads stops the run. Then `--inventory` --
in the additive mode, where the main line pins 4.12.0 or later, or no version that reads,
after the fetch and with `--who "<name>"`, the person's name, never read from git --; one
compact table of what is proposed, and nothing written before the person agrees or corrects;
the questions of §4, all of them in one message; the state file written, then `--check`, and
what it reports fixed in the state file, never by loosening a sentence to get past it; then
the render, with `--copy-to`.

Read `references/every-run.md`, beside this file, before the first command of this step.

## 3 · Classifying an item

A classification is proposed from the register, confirmed or corrected by the person, written
to the state file and reused unchanged until the person changes it. `what` is written for
somebody who will never open the register: none of the register's jargon, no field name, no
section anchor, no identifier. A `DEC` that decides an open entry is the same item as the
entry: its hours count once, on the entry's identifier.

Read `references/classifying.md`, beside this file, before the first write of this step.

## 4 · What to ask, and only this

What the commits and the registers say is never asked. Ask, in one message:

1. **Real hours, day by day, on the items the inventory found worked on.** Show the list by
   day and let the person answer with the numbers alone; they may add an item the list
   missed. Every working day of the period is declared, an empty one included.
2. **Hours outside the product**, day by day, in the five categories.
3. **Waits on other people**, new or resolved. For a new one: what is needed, from whom, when
   it was asked, by when it is needed, what cannot be done without it, and which items it
   blocks or only slows, with what the item lacks in a few words. A decision asked of
   somebody is a wait like any other.
4. **The plan** for the digest's day and the next working day: which items, how many hours
   each, and whether that day closes it. Proposed from what is in progress, what was planned
   and not done, and the order of the list.
5. **The milestones**, name and date: at the first workbook, which is the first Gantt, and
   afterwards only when the person says they want to change them. Never every day. A
   milestone a stage of the roadmap names needs only its date, asked the first time the stage
   appears; until then the script refuses, and says which.
6. **The owner** of an item, an increment or a milestone, the team or the person who follows
   it, technical or functional: once, when it first appears, together with its
   classification, and afterwards only when the person changes it. Optional: an item without
   one shows `gantt.owner` when declared, an increment the owner of its items when they have
   one, and otherwise the cell is empty; nothing is refused for it. Who answers for the agreed
   delivery is `release.owner`, asked with the date.

The agreed delivery date is asked at the first run and when the release changes; `release.start`
does not change with the release: it is the first day of the hours. From 4.21.0 pinned, or no
version that reads, the first day of the project, `project.start`, is asked once -- at the first
run, or where `--inventory` gives `project_start` -- and never guessed from `release.start`,
which is later where the digest came to a project already under way: the plan sends it to the
tracker as `projectStart`, and sends none until it is written. If the delivery date was promised
to a customer, it is a commitment: name the `CMT` in `release.commitment` and say
whether the register's wording carries the same date.

Never ask which items were worked on, closed or opened.

## 4b · Waits written by a command, and the tracker

From 4.18.0 pinned, or no version that reads, a wait may carry `ref`, and two commands,
`--wait-add` and `--wait-resolve`, write one wait without the conversation, for `consult`,
which runs them on the person's yes. What the state file keeps out of anything sent stays out
of what the tracker receives. The tracker's lines go to stderr and never change the exit
status: show the person what they say.

Read `references/waits-and-tracker.md`, beside this file, before the first write of this step.

## 5 · The workbook

Fixed: sheets, sections, positions, formulas, colours and fonts are those of the reference
workbook the script is tested against. Every number is the script's: do not compute one in the
conversation and do not round one by hand. If a number is wrong, a declaration in the state
file is, and that is what gets corrected.

Read `references/workbook.md`, beside this file, before the first command of this step. It
holds the five sheets: Riepilogo, Gantt, Attività, Ore lavorate and Come leggerlo.

## From the digest of 4.1.0

The state file of 4.1.0 is refused, with the command that converts it:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/digest/scripts/digest.py" --root <project> --product <p> --migrate
```

It converts what is mechanical (the theme `infrastruttura` becomes `deploy`, a period of one
day becomes that day, the activities outside the register take the category their name
suggests) and lists the rest, which this skill then asks: the first day of the project, the
days before the first digest rebuilt in bulk, a period of several days split by day, the
closing dates and sizes of the items done, the reasons of the items outside the perimeter,
the order of the lists, the plan with its hours, the milestones, and the decisions asked of
others that are still pending, as waits. The snapshots of 4.1.0 stay as they are and still
anchor the chain of hashes.

## What not to do

- Do not edit an artifact, the parking lot included.
- Do not edit a snapshot. A day already sent is corrected in the state file, never in the
  snapshot, and only when the person says it was wrong.
- Do not send, upload or publish the workbook. Pushing the store is the script's, to a
  private repository; the copy is for the person. What the tracker receives is the script's
  too: never call a tracker's tool from the conversation with the state file's content.
- Do not put a date, an estimate or an hour into an artifact.

## Handing back

The path of the snapshot and of the copy, and whether the store was pushed; what changed
since the last workbook; the items the inventory named and the person said were not worked
on; the days already sent that the script counted again; any disagreement between sources the
script reported, and any contradiction found, each as the line ready for the parking lot; the
result of the validator.

Then add the two closing blocks required by the preamble.
