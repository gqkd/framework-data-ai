## 3 · Classifying an item

Proposed from the register, confirmed or corrected by the person, written to the state file
and reused unchanged until the person changes it.

- **Theme**: `architettura` for what decides how the system is built, `sviluppo` for what
  builds it, `deploy` for what takes it into an environment and runs it there.
- **Scope**: the current release or `out`. Start from the changes the `IMP` selects for the
  cycle and the perimeter `DEC`, and say where the state file and the `IMP` disagree. A
  conditional increment is counted like any other, by the person's choice: the roadmap has
  no date for it, and the date the digest computes says it is conditional. An open `KI` in the
  perimeter means its fix is in this release, which the framework would write as a `CHG`;
  say so when proposing it. An item outside the perimeter needs `out_reason`, the why the
  workbook prints.
- **Size**, for every item in the perimeter, open or closed. The estimate counts every item
  at the middle of its size, S 1,5 hours, M 4, L 9, XL 26,5: one number, and one delivery
  date. The workbook gives the range of each size and never the number it counts, by the
  person's choice. An `XL` is flagged to be split; when it is split, `split_into` names the
  items that replace it.
- **Closing date** (`closed_on`), for every item closed in the perimeter: proposed from the
  commit that closed it in the register, and, where the registers are the main line's (§2,
  step 2), from the day it landed there, the join's merge that brought it; confirmed by the
  person. A commit that came late gives a late date, which is why it is confirmed.
- **Title**: the item in a few plain words, lowercase.
- **What it is** (`what`), the column "Che cos'è" wherever the item appears:
  1. one sentence, two at most;
  2. plain words without trivialising: the technical concept stays, explained in the same
     sentence;
  3. none of the register's jargon, no field name, no section anchor, no identifier;
  4. written for somebody who will never open the register.

  Good: *la regola con cui una domanda in linguaggio naturale viene ricondotta a un indicatore
  definito, da cui dipende che il numero in risposta sia quello giusto.* Jargon: *mappa
  deterministica applicata dopo il pianificatore.* Trivial: *una miglioria alle risposte.*
- **`seen`**: the register's title of the item at the time of confirming. When the register's
  title changes, the script stops until the classification is confirmed again.
- **Exclusion**: `excluded` with the reason, for an item that must not reach whoever the
  workbook is sent to, a security issue for one. It is neither printed nor counted by name.
  It holds for the mention too: a change excluded in its own product's digest is not listed
  under «Di altri prodotti» in another's, nor one that digest has not classified yet, and its
  own product's state file that does not read stops the run. A mention that was never an item
  here takes a row of `excluded` alone, with the reason, to be kept out of this one; any other
  row on it, `gone` included, is refused.
- **`gone`**, with the reason, for an item that left the registers without being closed, an
  increment moved out of the roadmap for one. Without it the script refuses.

A `DEC` that decides an open entry is the same item as the entry: classify the entry, and its
hours count once, on the entry's identifier.
