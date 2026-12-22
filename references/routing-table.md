# Routing table

Shared by `start`, `requirement` and `resolve`, and by `cycle` for §4. It answers one
question: **given a statement, where does it get written and what changes with it?**

This is the only source of that logic. Do not restate it inside a skill: if the copies
diverged, the corpus and the conversational notes would end up in different places, and
nobody would notice until an agent found two conflicting answers.

---

## 1 · Classification

The kind of a statement does not follow from its subject but from its **epistemic
strength**. The same sentence can be a promise, a belief or an observation, and the three
go to different places. "The system processes 10M rows a day" can mean *we promised it*,
*we believe it will be needed*, or *we measured it*. When the context does not tell them
apart, **ask**: it is the question that pays best in the whole skill.

| Kind | Recognisable by | Authoritative destination | Class |
|---|---|---|---|
| **Commitment** | it appears in a document shown to a customer; "we promised", "it is in the contract" | `COMMITMENTS.md` → `CMT-NNN` -- which file, below | living |
| **Decision taken** | "we decided", "we are using X", "we are going with" | new `DEC-NNN` | immutable |
| **Definition** | "an X is", "it is computed as", "by Y we mean" | `GLOSSARY.md` | living |
| **Observation about the present** | "today it works like this", "the data arrives hourly" | `WF.md#current` | living |
| **Evidence gathered** | "I interviewed", "I queried the table" | `EVD-NNN` or `DFB-NNN` | immutable |
| **Answers of a team outside the project** | a round of `consult`, from 4.18.0 pinned: "the team answered", "the questionnaire came back" | `ING.md` -- one row per answer, copied with its link and the registered summary's, its `Destination` the item --; the decision then by `resolve` or the item's thread, its `DEC` citing the rows in `derives_from` and its owners asked | append-only |
| **Proposals of a team outside the project** | from 4.24.0 pinned, a requirement the team proposes on the project's site, which `consult.py proposals` prints with its key | `ING.md` -- one row per proposal, on the person's yes: `Document` its link, `Position` its key and its day, `Verbatim` its text; the team and the link, never a person's name --; then routed as what it is, a request at most a `SIG`; a key already in `ING` is not brought again | append-only |
| **Customer problem** | "the problem is that", "they waste time on" | `PRB-NNN` | immutable |
| **Hypothesis** | "if we did X then Y" | `HYP-NNN` | immutable |
| **Request or feedback** | "the customer wants", "they asked for" | `LOG.md` → `SIG-NNN`, type `feedback` / `request` | append-only |
| **Incident or anomaly** | "it went down", "the numbers look wrong" | `LOG.md` → `SIG-NNN`, type `incident` / `drift` | append-only |
| **Constraint** | "we cannot", "the regulation requires", "it has to stay in the EU" | `RSK.md` -- the entry in `risks:` and its row in `#state` -- plus `PBR.md` constraints | living |
| **Risk** | "there is a risk that", "if it happened" | `RSK.md` -- the entry in `risks:` and its row in `#state`; from 4.17.0 pinned, or no version that reads, a rare case whose damage can be undone is a `KI` instead (`references/preamble.md`) | living |
| **Numeric target** | "a 30% reduction", "under 2 seconds" | `EVP.md` threshold, **and** `COMMITMENTS` if it was promised | living |
| **Promised capability** | "the system will do", "it includes the module" | `PBR.md` capability | living |
| **Correction of something written** | "actually no", "that changed" | depends on the document holding it → §3 | — |
| **Unfinished reasoning** | "maybe", "I am thinking", "we could look at" | `OPEN.md` §3 parking lot, **at the root** or, from 4.16.0, the product's (below), or nothing | living |

**Which open register.** `OPEN.md` is the one destination in this table that is not a single
file: one per product, one for the substrate, one at the root. The entry goes in the
register of the thing it is about — `products/<p>/OPEN.md` when it concerns one product,
`platform/OPEN.md` when it concerns the substrate, the root when it concerns no single one.
Numbering continues across all of them, never restarts. The parking lot follows the same
rule from 4.16.0 pinned, or no version that reads: a line about one product alone goes at the
end of the `# §3` of `products/<p>/OPEN.md`, and a line about several products, or about
none, in the `# §3` of the root's. A line written about one product belongs to it as an entry
does, and filed at the root it makes every piece of work that parks one write the file all
products share. The lines already written stay where they are; in the additive mode, whoever
runs a join that touches an old line of the root about one product alone moves it to that
product's register, since the join writes the root already. Below 4.16.0 pinned the parking
lot is the exception and it is always at the root: what sits there has not been qualified
yet, and deciding whose it is is part of qualifying it.

**Which commitments file, and which stack.** `COMMITMENTS.md` and `STACK.md` are one register
each, at the root. From 4.16.0 pinned, or no version that reads, the rows of one product alone
may sit in `products/<p>/COMMITMENTS.md` and `products/<p>/STACK.md` instead, and the others
stay at the root. A row says whom it binds in its own field wherever it sits -- `products:`
on a commitment, `used_by` on a tool --, and the folder does not replace it: every check that
joins commitments or tools reads the field. A `CMT` written in two of those files, or a key of
`stack:` in a product's file and at the root, where the root's row is that product's too, is
`REG017`. Below 4.16.0 pinned every row is at the
root, and one of those files under `products/<p>/` is a `LOC001`.

**The one most often got wrong.** A request is not a mandate. "The customer wants Excel
export" goes into `LOG` as a `SIG`, and at most produces a conditional increment in `RMP`.
It does **not** become a `CHG` and does not get implemented: that requires intake, triage
and the `ICG`. Skipping that step is how a product becomes the sum of the last things
anyone asked for.

**The most treacherous one.** A marketing sentence is often an architectural decision. "One
single experience across the three modules" is not a claim, it is a decision about tenancy
and identity, which means it belongs in `OPEN.md` as an `OD`. Whenever you classify a
commitment, ask **which technical constraint follows from it** and write that down next to
it. If that column is empty for every row, the classification is not finished.

---

## 2 · Cascade

Writing in one place is not enough: consistency lives in the linked writes. These are
mandatory, and the validator verifies some of them. In the additive mode a write this table
obliges into a living document is a pending effect, not an edit: `references/additive.md`.

| If you write | You must also |
|---|---|
| `DEC` with `scope: architecture` | update `ARC.md#current` in the same pass, and `#target` if the destination moved |
| `DEC` with `scope: product` | update `PBR.md` if capability, scope or outcome change |
| `DEC` with `scope: platform` | list **every** product in `products`, and update `PLATFORM.md` |
| a `DEC` that closes an `OPEN.md` entry | move the entry to §4 **of the register it is already in**, with the cross reference, and carry `derives_from: [OD-NNN]` on the `DEC` |
| a `GLOSSARY` entry for a term that is also a field of a `DC` | update the semantics of that `DC` and bump its version |
| a `GLOSSARY` metric used by more than one product | check every product computes it with that formula. If they cannot, they are two metrics and need two names |
| a `CMT` that is out of technical reach | open a risk -- the entry in `risks:` and its row in `RSK#state` -- **and** an entry in `OPEN.md`, and tell the user it is the most urgent thing in the project |
| a constraint on data (freshness, volume, residency) | update the **guarantees** of the relevant `DC`, not only its schema |
| a threshold in `EVP` | if it lowers an existing threshold, it needs a `DEC` with the reason. Never silently |
| a `SIG` that materialises a known risk | add a row to `RSK#events` |
| `WF#current` | check whether `#delta` is still true. A stale delta is a silent lie |
| `ARC#target` | check whether `ARC#delta` is still true, for the same reason |
| a `PBR` capability that depends on another product | check an internal `DC` exists for that contact point |

---

## 3 · Corrections, and the class rule

A correction is the most delicate operation, because the class of the document decides
**what you are allowed to do**.

| Class of the document | Allowed operation |
|---|---|
| **living** | edit in place. `last_review` and `review_scope` are proposed and not written: they attest a reading, and the proposal prints the text the sentence covers and carries the sentence for `review_scope` (what the reading covered, what it did not), as the preamble says. The person writes both with `skills/audit/scripts/attest.py`, which stamps the instant it runs at, with its offset -- from the plugin's 4.17.0 every document proposed in one command, `attest.py --all <code>`, the code of the lot the session shows, with the sentences it keeps for it with `attest.py --propose`, which writes no stamp --; `attest.py --commit`, which writes no stamp, commits them on their own, and the session runs it once the person has attested |
| **immutable** | **never edit.** Create a new document with `supersedes`, and move the old one to `status: superseded`. Only `status` moves in place, and on a `CHG` `verified_by`, `withdrawn_by`, `affects` and, from 4.15.0 pinned, or no version that reads, `depends_on` |
| **append-only** | **never rewrite a line.** Add a linked event (`ANA-NNN` on `SIG-NNN`) |

In the additive mode a living document is edited in place only on the branch of a join:
anywhere else the correction is a pending effect, `references/additive.md`.

A tracker the main line declares in `.framework/work.yaml`, from 4.18.0 pinned, or no version that
reads, is no document of the project and nothing is routed to it: the framework's commands tell
it what they did, never the session (`references/tracker.md`).

On immutables the temptation is strong and worth naming: if a `PRB` turns out to be wrong,
the repair is not to edit it. That document records what we believed then, and erasing it
destroys the only thing that makes it reconstructible why a decision looked sensible.
Write a new `PRB`.

**An `immutable` refers to identifiers, and states nothing that could change without a
decision.** The test is one question, and it is worth applying to every sentence in a document
that can never be edited:

> **Would this become false without anybody deciding anything?**

If it would, it does not belong here. It belongs to the living document that owns it, and the
immutable should name that document by id and stop. Not because the writer was careless -- the
sentence was true when it was written -- but because the class of document has no way to
follow the world, and a claim it cannot follow ages **by construction**.

Three shapes fail the test, and they are the ones that actually happen:

| Shape | Example | Why it fails |
|---|---|---|
| a **section title** of another document | «`PLATFORM.md §Three axes` already has the vocabulary» | sections get renamed, and nobody renaming one goes looking for immutables that cite it |
| **what currently exists** somewhere else | «none of these five artifacts exists today» | the artifact gets written, often the same afternoon |
| a **count read from** a living document | «the seven blocking entries» | the register gains an entry, and nobody was deciding the count |

The same test says what stays. A count the decision itself **creates** is fine: `DEC-018` is
titled «five artifacts are required», and that five is the decision's own content, not a
reading of somebody else's list -- it changes only if somebody decides differently, which is
what `supersedes` is for. Referring to `DEC-002`, `OD-026` or `products/atlas/ARC.md` by id is
fine for the same reason: an id is stable by decision, and if it stops resolving that is
`REF001` and a real repair, not ageing.

When such a contradiction does surface, the repair is **only** on the mutable side. The
immutable is not wrong and is not superseded: it recorded something true, and the world moved.

---

## 4 · Conflicts

Before writing, check whether the statement contradicts something already there. **A
detected conflict is the most useful output of the skill** and it is not resolved
automatically: it goes to the user.

Look in these six places, which is where conflicts hide:

1. **Data guarantees** — does it contradict the freshness or completeness declared in a `DC`?
2. **Definitions** — is the term already in `GLOSSARY` with a different definition, or with
   a "does not include" the statement violates?
3. **Commitments** — does it contradict a `CMT`? This is the most expensive one, because
   somebody said it to a customer.
4. **Decisions** — is there an `accepted` `DEC` saying the opposite? Then this is not new
   information, it is a change of decision, and it needs a `DEC` that supersedes.
5. **Out of scope** — does it concern something `PBR` or `RMP` explicitly exclude? That is
   not an oversight, it was decided.
6. **Open decisions** — is the necessary choice listed in `OPEN.md`? Then do not write it as
   a fact: it is still open, and this may be the information that closes it, but the user
   closes it, not you.

When you find one: **stop, show both versions with their provenance, ask which one holds.**
Do not default to the more recent. In a business corpus the most recent document is often
the sales deck, which is the least reliable one about facts.

---

## 5 · How much to apply without asking

This governs new classifications and their documentary cascades, not every technical step
of a separately approved implementation. The preamble and
`references/operational-memory.md` distinguish analysis, proposal and bounded execution.
Memory's structural matches and hypotheses inform classification; they do not choose its
destination, close an open decision or satisfy a cascade obligation.

**Autonomy is inversely proportional to the breadth of the cascade.**

**Apply directly**, without asking: one destination, append-only class, no interpretation, no
conflict. In practice that is recording a `SIG` in `LOG`, or an entry in the parking lot in `§3` of
the root `OPEN.md` -- from 4.16.0 pinned, or no version that reads, of `products/<p>/OPEN.md` when
the line is about that product alone (§1). These destroy nothing, and asking would only make them
annoying. From 4.17.0 pinned, or no version that reads, two more, in any mode
(`references/preamble.md`): a risk a fact makes false -- one the documentation writes, or one the
person tells, the correction then going with the write of that fact, on its yes where it is
proposed --, corrected in the same pass -- its grade, its category, its state `closed` where that fact, cited, closes it, with a
row of its `§events` --, where nobody accepted or transferred it, and in the additive mode as an
effect on it; and a `KI` for an edge case -- the review handed it back, the person told it, or the
run found it --, written in the open register of what it concerns, its number reserved, accepted by
that rule, and not a risk of `RSK.md`. Below that pin both are substance, and wait as below.

**One write is excluded from this whatever shape it takes:** `last_review` and
`review_scope`, and `skills/audit/scripts/attest.py`, which is how a person writes them. The
instant that command stamps is "already in the repository" only in the sense that a clock
is; the fact it records is that a named person finished reading, and no run supplies that
fact. A run prints the text the sentence covers, proposes the sentence for `review_scope`, as the
preamble says, and stops. It does not run the command to
attest; `attest.py --commit` alone, which writes no stamp and commits what the person attested,
it runs once they have, and `attest.py --propose`, which writes no stamp either and keeps the
sentence for the person's one command, `attest.py --all <code>` -- `attest.py --list` prints the
lot and its code, `attest.py --clear` forgets those of an earlier message --.

**Propose and wait** in every other case, and in particular: the cascade touches more than
one file · an immutable is involved · you detected a conflict · the classification was
ambiguous · the write would close an `OPEN.md` entry.

On the branch of a thread or of a parking line in the additive mode, where the project pins
4.12.0 or later, or no version that reads, what is placement or form -- the destination, the
anchor, the classification of an `ICG`, a cascade or an immutable that only carries what a
source says -- does not wait: it takes its default, written and noted in
`_filoni/<slug>/scelte.md`, which the join shows to whoever runs it (`references/preamble.md`,
*How to propose a write*). A conflict with what is written, an ambiguous classification -- the
strength of a piece of information, but for a risk no longer true, corrected without asking from
4.17.0 pinned, or no version that reads, where nobody accepted or transferred it
(`references/preamble.md`, *How to propose a write*) --, a decision and the entry it closes, what must not change
and a content no source gives are substance, and wait as above.

The reason is precise: the cascade is the point where an agent's confidence exceeds its
accuracy. A wrong classification writes a plausible fact into the authoritative place, and
from then on everyone, people and agents, reads it as true. Asking costs ten seconds. This
mistake costs a decision.

---

## 6 · The end-of-session sweep

In conversational mode, **do not record sentence by sentence.** A conversation is largely
reasoning out loud, and filing every claim produces a log of noise in which the real facts
become impossible to find. Since that log is what an agent will work from, the damage
propagates.

Keep track of what looks recordable, and when the conversation reaches a resting point, or
when the user asks, present the list:

> From this conversation four things look recordable:
> 1. *decision* — Postgres as the primary datastore → new `DEC` + `ARC` + closes `OD-005`
> 2. *definition* — "active customer" = login in the last 30 days → `GLOSSARY`, **in
>    conflict** with the formula already there for product-b
> 3. *request* — Excel export asked for by the customer → `SIG` in `LOG`
> 4. *reasoning* — consider splitting the reporting module → parking lot
>
> Which ones do I record?

Two exceptions get written immediately, without waiting: an **incident** (the value depends
on the exact time) and a commitment that has just turned out to be **out of reach**.
