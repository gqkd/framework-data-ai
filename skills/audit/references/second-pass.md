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
