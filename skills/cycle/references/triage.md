## Step 2 · Triage and the `ICG`

For each candidate, classify the impact. Read `PBR`, `ARC`, the relevant `DC`, `EVP` and
`RSK` before proposing a classification: the question "does it touch the architecture" is
too narrow, because a change can leave the architecture untouched and still invalidate an
outcome, a price, a data contract or the risk profile.

Read `COMMITMENTS.md` -- from 4.16.0 pinned, or no version that reads, every
`products/<p>/COMMITMENTS.md` with it, each row binding the products its `products:` names,
wherever it sits -- and the accepted `DEC` records too. They are where the hardest calls
are settled and neither is visible from the five above. A candidate that contradicts a
signed commitment is not a change to classify, and a candidate that contradicts an accepted
decision needs a `DEC` that supersedes rather than a `CHG` — an agent reading only `ARC`
would file it as a routine increment and never see either.

**Signed, and still standing.** Read the row before you stop on it. What stops a
classification is a promise still standing: issued, and not written off. `not-yet-issued`
was said to nobody; `renegotiated` and `met` are closed conversations; and a row that is
`unsatisfiable` or whose `feasibility` is `out-of-reach` is a promise this project has
already judged it will not deliver — owed a conversation with whoever received it, and not
a boundary on the build, because stopping the candidate does not make the promise possible.
Cite it in the `ICG` with the risk that owns the exposure and classify the candidate; where
no risk owns it, `XP007` reports that, and it is a finding about responsibility rather than
a reason to stop. The share of commercial promises that were never buildable is small and it
is never zero, and a triage that treats each of them as binding stops the same candidates
every cycle, on a call that has to be made once.

When a candidate contradicts something already written, that is a conflict, and
`references/routing-table.md` §4 says what to do with one: show both versions with their
provenance and ask which holds. Do not resolve it inside the classification.

The classification has two halves and they are not the same question. **Routing** is where
the candidate goes, and there is one answer per candidate. **Impacts** are what it touches
on the way, and one candidate can touch several.

| `routing` | Path |
|---|---|
| `none` | no structural impact: technical `CHG`, straight to `IMP` |
| `product` | product reshaping → `PBR`, `WF` |
| `architecture` | architecture reshaping → `ARC`, `DEC` |
| `both` | joint reshaping |
| `hypothesis-invalidated` | re-entry into F3. **Not** a `CHG` |
| `problem-invalidated` | re-entry into F2. **Not** a `CHG` |
| `not-classifiable` | the evidence to decide does not exist yet |
| `not-a-candidate` | looked at, and it is not a change proposal at all |

| `impacts` | What it obliges |
|---|---|
| `architecture` | an updated `ARC` **and** a `DEC` |
| `data` | a `DC` version bump and notice to its consumers |
| `ai` | a new `EVR` |
| `risk-compliance` | a risk: the entry in `risks:`, and its line in `RSK §state` |

A data contract breaking with no product and no architecture movement routes `none` and
carries `data`. Filing it as an architecture change because that was the closest available
word is how the obligation attached to it gets lost.

`not-classifiable` is the honest answer to the most common thing at triage: a candidate
nobody has measured. Three people saying a number feels wrong is not an invalidated
hypothesis, and it is not a bug either. Say what measurement would settle it and route it
there. Forcing it into one of the other rows either closes a real signal or tears up a
working product.

**Write the `ICG`.** One per cycle, at `products/<p>/cycles/ICG-NNN.md`, from
`templates/ICG.md`. It carries `routing` and `impacts` in its front matter, keyed by
candidate, plus what was considered and what is unresolved. This is what makes the gate a
gate: before it existed the classification survived only inside the `CHG` documents that
came out of it, so a candidate routed back into discovery, and every triage a user stopped
after reading, left nothing behind at all.

**Propose the classification, do not decide it.** The `ICG` is written `status: proposed`
and becomes `accepted` when the user says so -- in the additive mode, when somebody who holds
`decide` says so: one written by somebody who does not stays proposed, and the join shows one
accepted on a thread.
On a thread, where the project pins 4.12.0 or later, or no version that reads, the classification
the rules above give is written without asking and noted in `_filoni/<slug>/scelte.md`; an
ambiguity that only a decision settles stays a question. A gate crossed automatically is a gate that
does not exist. The two invalidation rows especially: if the hypothesis is invalidated, the
honest outcome is that this is not a change, it is discovery starting again, and saying so
is more valuable than producing a change contract that pretends otherwise.
