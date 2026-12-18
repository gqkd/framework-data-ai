---
schema: framework/open-register/v1
artifact_type: open-register
lifecycle: living
status: active
products: [product-a, product-b, product-c]
owners: [NAME]
created: YYYY-MM-DD HH:MM
last_review: YYYY-MM-DD HH:MM +HH:MM
# review_scope: written beside `last_review` by `attest.py`, after a person rereads a
# document that already exists: what the reading covered and what it did not. Not on
# day one, because a creation is not a reading.
classification: internal
# The two facts a check needs, per entry. The body below is where the reasoning goes: the
# question, the alternatives and what the default costs are what somebody reads while
# deciding, and no field replaces them. `REG002` and `REG003` read this map and nothing else,
# because they used to match the prose and went quiet the first time a label was reworded.
entries:
  # A FIELD NO VALUE OF WHICH IS TRUE IS DECLARED, NOT LEFT EMPTY. Leaving it out is the
  # honest thing to write and the most invisible: nothing can tell it from a row nobody
  # read. If there is an event after which the field would have a true value, say so and
  # name the event; if there is none, the answer is a value that names the state, such as
  # `products: [none]` for an entry whose subject is the tooling.
  #
  #   OD-002:
  #     status: open
  #     unanswerable:
  #       cost_to_reverse:
  #         reason: > what makes it composite, in enough words to be weighed
  #         settled_by: > the event after which it has one answer
  #
  # `UNA001` reports a field declared unanswerable and filled in anyway, `UNA002` a field
  # this map does not have or one it requires, `UNA003` a date where `settled_by` wants an
  # event.
  OD-001:
    status: open
    cost_to_reverse: high
    default_in_force: none            # `none` is a legitimate value. Absent is not
    trigger: the event after which this can no longer be deferred. Never a date, in
             any form and not even beside the event -- `REG009`
    decide_with: [OD-004]             # entries that have to be decided in one sitting.
                                      # Write it on both of them
    products: [product-a]             # REQUIRED in the register at the root, where nothing
                                      # else answers the question -- `[all]` when it really
                                      # binds every product, including ones not created
                                      # yet, and the names when it binds some. Absence is
                                      # `REG011`: it binds everything by rule, and reads
                                      # exactly like a question nobody asked. In a
                                      # product's own register the directory already said
                                      # it, and naming another product there is `REG008`
  OD-002:
    status: open
    cost_to_reverse: medium
    default_in_force: whatever is already happening today
    depends_on: [OD-001]
  OD-003:
    status: open
    cost_to_reverse: low
    default_in_force: whatever is already happening today
  KI-001:                             # a known issue has no default and no cost to reverse:
    status: open                      # those are properties of a choice, and this is not one
    # From 4.22.0 pinned, three keys of a known issue, each written only when it is true
    # (`§2` says them):
    # closes_when: dopo il merge di CHG-NNN   # or `dopo l'atto su DEC-NNN` / `ICG-NNN`
    # measured_at: "product.<name>@<commit>"  # quoted: a commit of digits alone is a number
    # checked_on: YYYY-MM-DD                  # the day it was last checked against reality
---

# Open decisions and known issues

**What it is for.** It holds everything that is still undecided or knowingly broken. It is
the information no other document in the framework contains: `decisions/` records what has
been *decided*, `ARC` how the system is built, `RSK` what can go wrong. Only this file says
**what has not been chosen yet**. Without it, an agent fills the gap with a plausible
assumption and implements it with conviction.

**It is the only document in the framework that gets shorter.** When a decision is taken,
the entry leaves `§1` and becomes a `DEC-NNN`, leaving one cross-reference line in `§4`. If
the file never gets shorter, you are accumulating instead of deciding.

That is about the **body**. The row in `entries:` stays, moved to `status: decided` with its
`closed_by`, because it is what the `depends_on` of other entries resolve against and
because the front matter is the only part of this file a check can read. Drop the row when
nothing depends on it any more.

**One per product, and the entry lives in the register of the thing it is about.** There
are three placements and one rule:

| The entry is about | It is filed in |
|---|---|
| one product | `products/<p>/OPEN.md` — **mandatory**, one per product. `REG006` |
| the shared substrate | `platform/OPEN.md`, if you decided to have one. See `PLATFORM.md` |
| no single product | `OPEN.md` at the root — including "do we share a substrate at all" |

The reason it is per product and not per repository: this is the file an agent reads before
deciding anything, and an agent working on one product has to find it beside that product.
It is also how you read it yourself. Sitting down to work through what is open on one
product should not mean filtering out three other products first, and a register you have
to filter is a register you skim.

The reason the root still exists: the entries that name no product do not belong to any of
them, and filed per product they end up in whichever register you happened to have open
that day. "Do these products share a substrate" is the clearest case — it cannot live in
`platform/OPEN.md`, because whether that file exists is what the entry is about.

**Scope is read off the directory, not off `products:`.** In `products/<p>/OPEN.md` the
field is left off: the entry is about `p` by virtue of sitting there. An entry that names a
different product is filed under the wrong heading — `REG008` — and one that binds several
belongs at the root, where naming them is what the field is for.

**Numbering is one sequence across all three.** `depends_on` and the `derives_from` of a
`DEC` name an entry by its id and nothing else, so two registers that both start at
`OD-001` make every reference to either one ambiguous, and the ambiguity resolves itself
silently. `REG007` reports it. A register adopted from before the framework continues the
numbering and keeps its old labels in the prose beside the heading — `### OD-033 · (was
K7) Title` — because the id is what a check resolves and the label is what a person
recognises.

**`§5` at the root is generated, and it is the only part of any of these files that is.**
Three registers ordered by cost to reverse do not compose into one ordered list, and
nothing else composes them: without that view there is no such thing as "the most expensive
thing still open", there are three of them and nothing says which comes first.

## How to use it

1. **An agent reads this file before taking any structural decision.** If the choice it
   needs is listed here as open, it does not take it: it raises it.
2. **The `Default in force` field is mandatory.** A decision not taken does not mean the
   absence of behavior: something is already happening, even if that something is
   "nothing". Writing down what it is is the difference between a deliberate deferral and a
   hole.
3. **The cost to reverse drives urgency, not importance.** High-cost entries have to be
   decided even on incomplete information, because the cost of waiting exceeds the cost of
   getting it wrong. Low-cost ones can be deferred as long as you like.
4. **When you decide:** write the `DEC`, replace the entry in `§1` with a cross-reference
   line in `§4`, delete the rest of the prose. In `entries:`, set `status: decided` and
   `closed_by`, and leave the row: deleting it turns every `depends_on` pointing at it into
   a dangling reference, which reads as a typo rather than as a decision taken. An entry
   decided whose body is still in `§1` or `§2` is a `REG021`, from 4.22.0 pinned.
5. **An entry is a card.** One fact a line, each line with its label, and the reasoning in
   at most three sentences under its own label. A fact that needs a paragraph is two facts,
   or the argument of a document of its own -- an `ING`, a `DEC` in draft -- that the line
   names. New entries are written so; one written before passes to the card when a session
   touches it, and nobody rewrites the register for it.

---

# §1 · Open decisions

Grouped by cost to reverse, not by topic: it is the cost that tells you which ones to look
at first. The heading says what changing your mind costs, and nothing about when to decide
-- a tier is a price, and a price has no calendar. When each entry has to be decided is its
own `trigger`, which names an event, and `REG009` and `REG010` report a date written in
either place.

**The heading is navigation, and `cost_to_reverse` on the entry is what anything reads.**
This is the one repetition 3.0.0 left in place, deliberately: the grouping is the reading
order of the document, and the generated `§5` at the root composes the same field across
three registers into the only list that answers "what is the most expensive thing still
open". Removing it would leave this section unordered to close a duplication nobody has ever
got wrong. If the two ever disagree, the field is right.

## Cost to reverse HIGH: changing it later means redoing work that already exists

### OD-001 · Title of the decision, in the form of a choice

- **Question:** the actual choice, phrased as a question with at least two answers.
- **The problem the default introduces:** why leaving it open costs something. The default
  itself is a field in `entries:` above, not a line here: when nothing really is happening
  it is `none`, and together with a high cost that is the most expensive combination there
  is, which the validator flags for you.
- **Leaning:** the direction we lean toward, and why. Optional, and it is not a decision:
  it is there so you do not start the reasoning over from scratch in two weeks.
- **What the alternatives cost:** the comparison somebody will want in two weeks, and the
  one thing no field can hold.

**The four labels are the card of an open decision**, and each line holds one fact: the
problem and the alternatives in at most three sentences each, the rest in what the line names.

**`trigger`, `depends_on` and `decide_with` are fields of the entry above and are not
bullets here.** They were both until 3.0.0, which is the same duplication `default_in_force`
was pulled out of one version earlier and for the same reason: the checks read the map, so a
bullet rewritten or translated changed nothing and looked like it had. `REG009` reads
`trigger`, `REG005` resolves `depends_on` and `decide_with`, and this section is where the
reasoning lives -- the question, the leaning, and what the alternatives cost.

## Cost to reverse MEDIUM: changing it later costs a migration, not a rewrite

### OD-002 · Title

- **Question:**
- **The problem the default introduces:**

## Cost to reverse LOW: changing it later costs an afternoon

### OD-003 · Title

- **Question:**

---

# §2 · Accepted known issues

Real problems we have chosen not to fix now. **Every entry has a trigger that reopens it:**
without a trigger it is not an accepted problem, it is a forgotten one.

### KI-001 · Title

- **What is broken:** what is broken or missing, in one line.
- **Why we accept it:** for now, in at most three sentences.
- **Who bears it:** who or what bears the effect.
- **Reopening trigger:** the observable condition that makes fixing it necessary.
- **Reference:** whatever records that it was dealt with. A `CHG`, a `DEC` or a `SIG` when
  there is one; a commit, or a line of `LOG.md`, when the thing was a file operation and
  there was never a decision to write. `closed_by` on a `KI` is free text and no check
  resolves it -- on an `OD-` it must name an accepted `DEC` and `REG005` says so, because a
  decision that cannot be reached is a decision nobody can revisit. A known issue is not a
  choice, and demanding a decision record for having deleted two files is how a rule gets
  worked around instead of followed.

**What closes it, and when it was last checked: three keys of the entry**, from 4.22.0 pinned,
or no version that reads. A trigger written only in prose is read by nobody, and the entry stays
open after what closes it has happened.

- `closes_when` holds what closes the entry when that is a known act, one condition:
  `dopo il merge di CHG-NNN` -- the change `implemented` --, `dopo l'atto su DEC-NNN` or
  `dopo l'atto su ICG-NNN` -- the act accepted. Not the *Reopening trigger*, which is the
  condition that makes fixing necessary. A trigger no act settles stays in the prose.
- `REG022` says an entry still open once its `closes_when` holds; without one, once every
  change deriving from it is `implemented` -- one that also names it in `depends_on` waits for
  it, and does not count. It also says an open entry that names a `closed_by`.
- `measured_at` is the commit of the code a premise on the code was measured at,
  `"product.<name>@<commit>"`, quoted: no document can say the premise still holds, and it
  tells whoever reads the code where to start again.
- `checked_on` is the day somebody last checked the entry against reality, in the documents
  or in the code. The to-do lists the open entries with none, or one older than 90 days, to
  reread: still true, write today's day, and `measured_at` where the code was read; repaired,
  close it.
- `REG023` says a value that does not read, a day to come, or a `closes_when` that can no
  longer hold -- its change withdrawn, its decision superseded --: rewrite it or close the
  entry. Repaired only in part: close it, and open what is left as a new `KI` with a new
  number, as `§4` says for a decision.

---

# §3 · Parking lot

Ideas and questions that have surfaced and are not yet qualified. They are not open
decisions: they are things to look at. One line each, a list item, no format, and at most 600
characters: a line that needs more has become an entry, in `§1` or `§2`. An idea that comes
back is not a second line: write where it came from on the line already there, as a reference
-- on the branch of a thread or of a parking line, an indented line right under it that names
the idea in a few words, `- again, <idea>: <where from>`, an addition that still says its idea
if a merge puts another line between them. If one sits here for 60 days without anyone touching it, delete it or make it an
entry. A parking lot that never empties is a second backlog nobody reads. From 4.22.0 pinned,
or no version that reads, `REG019` says a line over its length and `REG020` one over its days.

Which register a line goes in: from 4.16.0 pinned, or no version that reads, a line about one
product alone goes here in `products/<p>/OPEN.md`, that product's register, and a line about
several products, or about none, here in the register at the root. The lines already written
stay where they are. Below 4.16.0 pinned every line goes in the register at the root.

---

# §4 · Closed decisions

One line per closed entry, with the date and the `DEC` that closed it. Do not copy the
content across: it lives in the `DEC`. The body leaves `§1` or `§2` whole, and a heading of an
entry decided still there is a `REG021`.

- **YYYY-MM-DD · OD-NNN** → [`DEC-NNN`](decisions/DEC-NNN-slug.md) · one line on what was
  decided. If the decision closed the entry only in part, say so here and open the
  remaining part as a new entry in `§1`, with a new number.

---

# §5 · Everything open, by product

**Only in the register at the root, and only between the markers.** A product's register
and the substrate's end at `§4`: delete this whole section from them, heading and markers
included, before the first commit. It is the composition, and a composition inside one of
the things being composed is a second copy that goes stale; the markers left in a product's
register are `REG018`, because what is written between them there is read by no check.

Written by `validate.py --emit-index`. The markers are the boundary and they are also the
permission: everything outside them is yours, and a file that does not carry them is not
written to at all. Do not edit between them — the next run overwrites it, and the last
column of every row says which register owns the entry.

It holds no `entries:` of its own, and that is deliberate rather than an omission. A second
copy of a row is a second thing for `REG002`, `REG003` and `REG005` to report, and two rows
with the same id for a `depends_on` to resolve against.

<!-- generated: open-union -->
Run `validate.py --emit-index` to fill this in.
<!-- /generated -->

---

## Anti-patterns

- **Omitting `Default in force`.** This is the error that makes the whole file useless.
  "Not decided" sounds like "nothing is happening", and instead something is already
  happening: usually the implicit choice made by whoever wrote the first piece of code.
- **Using the cost to reverse to say how important the decision is.** They are different
  things. A choice that matters little but is expensive to overturn has to be decided
  before an important, reversible one.
- **Leaving the entry in `§1` after writing the `DEC`.** The register then says that
  something is open which is closed, and an agent will stop to ask permission for a
  decision already taken. The validator catches it, but only if the `DEC` declares it in
  `derives_from`.
- **Putting an `OD-NNN` into the `derives_from` of a `DEC` that does not close it.** A
  `DEC` names an open entry for three different reasons (it closes it, it depends on it, or
  it opens a narrower one) and `derives_from` means the first. For the other two, the
  cross-reference goes in prose.
- **Recording risks here.** A risk is something that can go wrong and it belongs in `RSK`;
  an open decision is something that has to be chosen. If the entry does not have at least
  two possible answers, it does not belong in this file.
- **Letting it grow.** A register that gets longer at every session and never gets shorter
  is not a decision register: it is the proof that no decisions are being taken.
- **Restarting the numbering in each register.** It is the one thing that looks tidier and
  breaks the references. Three `OD-001` make every `depends_on` naming one of them
  ambiguous, and nothing raises its voice: whichever file was read last wins.
- **Editing `§5` instead of the register it names.** The edit survives until the next
  `--emit-index` and disappears without anybody being told, which is worse than not having
  made it. The last column exists so there is never a reason to.
