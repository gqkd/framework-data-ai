# The additive mode

A project is in the additive mode when `.framework/work.yaml` on its main line declares
`mode: additive`. Every skill, and every session working on the documentation, reads this file
before writing in such a project: it prevails over the class table of the preamble and over the
cascade of `routing-table.md`, which say to edit a living document in place and to carry a write
into the documents it obliges in the same pass. Here those become pending effects.

Why the mode exists: several people work on the documentation at once, each on a thread the
to-do computes, and a living document rewritten on two branches is a conflict that only a person
can settle. So during a thread nobody rewrites a living document: what it should say waits, as
an effect, for a join -- from 4.16.0 pinned, or no version that reads, one per area at a time,
those whose areas do not meet side by side (*Joins side by side*) --, where shared documents
change, run by whoever holds `join` (*Who may do what*).

## Where you write

Never on the main line: it moves only at a join. On the branch of a thread, opened with
`work.py open --thread`; or, for what belongs to no thread -- new information, a new open
decision or issue, a line in `LOG`, a parking line --, on a parking branch, opened with
`work.py open --branch <slug>` and no element, and checked as a thread's is. Opening a branch
takes the person's name: a session with nothing open asks them first, and the `contribute`
skill does the rest. A parking branch is one short piece of work: `open` pushes it empty, and
from its first commit pushed it is ready and the next join -- from 4.16.0 pinned, or no version
that reads, the next on its areas (*Joins side by side*) -- lands it whole -- but, where the
project pins 4.13.0 or later, or no version that reads, a hotfix's, named `hotfix-...`, ready
with the line of its merge request and landed once its code is merged (*What a code session
delivers*) --, so its commits are pushed -- and the main line brought in with `sync --no-push` --
only when it is complete. Given up, it is deleted on the remote and where it was opened, by
whoever opened it or by whoever holds `join`. It claims nothing and forecasts nothing, so at the
join every effect it wrote is shown as outside the forecast. On a thread's branch goes what
belongs to that thread's work; what does not, a parking line found on the way included, goes on a
parking branch. The branch of a join is where living documents are rewritten, and where what only
whoever runs the join writes goes: a release, a change `verified`, the freeze of the evaluation
plan, an approval, a mandate withdrawn, the forecast of an approved one -- from 4.15.0 pinned, or
no version that reads, what it waits for, its `depends_on`, too --, and from 4.11.0 a mandate
no thread held written `implemented` once its code is merged; from 4.12.0, a hotfix, in a
lightning join (`contribute`, *The hotfix*), and written `implemented` at the first join after its
code is merged -- from 4.16.0 pinned, or no version that reads, at the first join on its areas
after it --, since no thread takes it; and, where the project pins 4.13.0 or later, or no
version that reads, the mandate of each thread the join brings in with its code, written
`implemented` with the `KI` it repairs closed, since the join merges that code -- the thread
writes the line of its merge request instead (*What a code session delivers*). Whoever holds
`join` opens one with `work.py join --no-threads` when no thread is ready.

| Written directly on the thread's branch | Written as a pending effect |
|---|---|
| new files: a `DEC`, `CHG`, `ICG`, `EVR`, `REL`, `RLM`, and any other new artifact -- a `PRB`, `HYP`, `EVD`, `CMP`, `DFB`, `SD`, a new `DC` --, but from 4.16.0 pinned, or no version that reads, a product's `COMMITMENTS.md` or `STACK.md` (right) | every other change to a living document: `ARC`, `PBR`, `WF`, `GLOSSARY`, `DC`, `RSK`, `RMP`, `EVP`, `RB`, `IMP`, `COMMITMENTS`, `STACK`, `PLATFORM`, `AGENTS.md`, `product.yaml`, and the **body** of an `OPEN` register: an entry moved from §1 to §4, an entry rewritten |
| new entries in the open registers -- in `entries:` and their section --, lines in `LOG` and `ING`, which are append-only, lines in the parking lot | a new key in another register that is a map: `commitments`, `risks`, `terms` of `GLOSSARY`, `stack`, `increments` and, below 4.12.0 pinned, `delivery_stages` of `RMP` -- from 4.12.0 pinned, or no version that reads, a thread or a parking line does not touch the `delivery_stages`: the join asks whoever runs it. From 4.16.0 pinned, or no version that reads, the rows of `products/<p>/COMMITMENTS.md` and `products/<p>/STACK.md` are effects as the root's are, on a file the main line holds: a product without its own writes them on the root's map, and the file is created by a join or by `migrate.py --split --apply` -- a thread that creates or changes one is a `BR005` |
| changes of state: `status` and `closed_by` of an entry -- from 4.22.0 pinned, or no version that reads, its `checked_on` and `measured_at` too, which a reading of the entry against reality writes --, `status` of an immutable -- but a `CHG` withdrawn is a join's, below, and from 4.11.0 so is a mandate no thread holds written `implemented`, above, and from 4.13.0 the thread's own mandate written `implemented` and a `KI` it repairs closed, but for a change with no code to merge --, the verification section of a `CHG`, from 4.13.0 with the line of its merge request | |
| `last_review` and `review_scope`, when a person attests a reading with `attest.py` | |

`BR005` reports, on the branch of a thread or of parking, a living document changed in a way
that is not additive. Never on those branches, and only on the branch of a join, with no thread
if need be: `.framework/work.yaml`, the adoption of a framework version -- `migrate.py --adopt`
run in the join's worktree --, from 4.16.0 pinned, or no version that reads, the split of the
shared files by product -- `migrate.py --split --apply`, run there too, since it writes
`.framework/` --, `.framework/contribution-policy.json` and, from 4.16.0 pinned,
or no version that reads, `products/<p>/contribution-policy.json`, the annotations in
`.framework/expected-findings.yaml` and, from 4.16.0 pinned, or no version that reads, in
`products/<p>/expected-findings.yaml`, from that pin an `unregistered_reason` written on a
decision still `proposed` already on the main line -- an annotation it leaves with no finding
is an `AN001` while it stays, and taking it away is still `administer`'s --, a `CHG` moving to
`approved`, a `CHG` moving to `withdrawn` or a new `withdrawn_by` on one, and the `affects` of
an approved `CHG` -- from 4.15.0 pinned, or no version that reads, its `depends_on` too. The
one exception is the commit that first writes `mode: additive`, which lands as any commit did
before the mode; the section of `AGENTS.md` on threads and joins arrives with the next
`--adopt`, on a join's branch.

A new entry, and a new `CHG` in its front matter, carries `affects`: the documents, or the
sections, it is expected to touch -- `products/<p>/ARC.md#current`, `products/<p>/OPEN.md#OD-042`,
or a path alone for a whole document. It is the one input of the threads a person writes -- but
for an approved `CHG` from 4.11.0, below --, and a forecast: the to-do puts in one thread the
entries that forecast one anchor, or two anchors of one document one of which is inside the
other by name, `AFF001` reports an anchor that does not exist, and the join shows an effect
written outside what its thread forecast. A section is an anchor on any living document when its
marker, `<!-- section: <id> -->`, is above its heading, with only blank lines between; a section
inside another is named after it, `<id>-<rest>` -- `delta-inc-17` inside `delta` --, and the two
meet, by name. `AFF001`, and `EFF001` for an effect, hold the name to the headings both ways: a
marked section inside another by its heading and not named after it is not an anchor, nor one
named after another and not inside it -- `scope-out` beside `scope` is renamed where it is in
use. So an anchor as wide as a section meets everything under it: anchor
at the finest section the work touches. The keys of a map -- an increment, a tool of `STACK`,
a term -- meet only themselves, not the section that shows them. A marker is an edit of a living
document like any other: on a thread an effect, which the join writes -- `BR005` reads only that
lines were added, and does not see one written directly --; and an `affects` names it once a
join has brought it to the main line, or `AFF001` reports it there. An entry with more anchors
than `thresholds.od_affects` is worth proposing to split, and `requirement`, `resolve` and
`cycle` propose it. From 4.12.0 pinned, or no version that reads, the skill that writes an entry
or a `CHG` writes its `affects` always, from the text, at the finest section, and never leaves it
empty, and on a thread notes it in `scelte.md` (below).
The `affects` of a `CHG` in draft is anybody's to write; that of an approved
one is written or corrected by whoever runs a join, there, and is fixed once it is past `approved`
-- `BR006` says it moving anywhere else. From 4.15.0 pinned, or no version that reads, the same
holds for its `depends_on`: what the mandate waits for besides what it derives from -- an `OD`, a
`DEC`, another `CHG`, an `INC` of its product, and a `KI` it does not repair, which is a wait there
even where `derives_from` names it too, and in `derives_from` alone a repair --; a thread or a
parking branch proposes it on a parking line, as the forecast. An `INC` the change carries -- one
it derives from, or one a withdrawn change handed on to it --, or one that lists it in `changes`,
the to-do does not read there, and it never reads a hotfix's. Only those five families: anything
else there is an `FM002`; and an `INC` that the `increments:` of the roadmap of the change's own
folder do not declare is a `REF001`, since the to-do reads it there. Written on a mandate whose
thread is open already, it is not read while that thread is open -- a thread open is fixed until
the join that lands it, and keeps the known issues its mandate repairs --: the wait holds a mandate
nobody has taken yet.

**A mandate is a thread by itself**, where the main line pins 4.11.0 or later, or no version that
reads. A `CHG` approved never shares a thread with a decision or an entry, nor with another
`CHG`: what two mandates change at the same time is code, so the to-do reads the code prefixes
of their blocks in the contribution policy, and not their `affects` or the `documents` of the
block. Two whose prefixes meet are two threads, and whoever opens one makes the other wait until
the join lands it -- the narrower the code prefixes of a block, the fewer wait; from 4.12.0 an
approved hotfix, which no thread takes, makes those whose prefixes meet its own wait the same
way, until a join writes it `implemented`, or withdraws it where its code will not reach
production (`contribute`, *The hotfix*); the field is the join's, and a thread or a parking
line that writes it or takes it off is a `BR006`. Two people
opening two such mandates in the same minute both pass that check, on two claims: the `open` whose
push lands second says it, unless its fetch or its computing of the to-do after the push fails;
the one that landed first may be told by nothing; who goes first is theirs to agree. A `KI` an
approved `CHG` derives from is not waited for -- the change is what repairs it --, unless, below
4.15.0 pinned, an increment of the change requires it, one it carries or one that lists it in
`changes`, or, from 4.15.0 pinned, or no version that reads, its own `depends_on` names it: then
it is a wait, the order a roadmap wanted or the one the mandate says. From that version the
`requires` of an increment composes it -- what the digest draws and counts -- and orders nothing,
and a change waits for its `depends_on` as for what it derives from: the roadmap groups the work,
and what a mandate waits for is on the mandate. An open one not waited for is what the change
repairs; a parked one is never listed, and is waited for only where, below that version, an
increment requires it, or a `depends_on` names it. While an approved change repairs
a `KI` and is to do, the issue is no node of its own, even where another change waits for it,
and the to-do lists it with every mandate to do that repairs it; while every change that
repairs it waits, the issue is a node, which anybody who holds `write` may take, so that nothing
a change waits for can wait on it in turn. Below 4.13.0 pinned the thread of the change closes it
on its branch -- `status: decided`, `closed_by` the change --, and where the project pins 4.13.0
or later, or no version that reads, the join that brings the change's code in and writes it
`implemented` -- but for a change written `implemented` on its thread's branch, one with no
code to merge among them, whose thread closes it as before --; either one when the to-do lists
that mandate alone for it -- a hotfix's, whoever runs the join that writes the hotfix
`implemented` --, so that of several listed together none closes it while another is still
listed; one its mandates land without closing is a node again. A mandate's thread does not claim it,
nor has it in its forecast at the join, and its own
`depends_on` and `decide_with` are not followed while it is in their hands. One a thread claimed
before -- while its change waited, before the change was approved, or before the adoption -- is
named with that thread, which releases its claim (`work.py release <KI> --who "<name>"`): the
mandate's thread closes it, once the code is merged -- from 4.13.0 the join that brings that
code in, but for a change written `implemented` on its thread's branch, as above; a hotfix's,
whoever runs the join, as above --, and two branches never write its row. These closings, and a
mandate written `implemented`, rest on who writes them, on whatever branch: no check reads them
-- but, from 4.13.0, `join --finish` and `--merge` refuse while a change the join brings in with its
code is not `implemented` on the join's branch, and `join` asks whoever
runs it about one written `implemented` on a thread's branch with no line of its merge request.
The change still waits for the decisions and the changes it derives from, and, below 4.15.0
pinned, for what its increments require -- and, from 4.15.0 pinned, or no version that reads, for
its `depends_on`, which is not read while an open thread holds it.
So a mandate whose code is merged, and whose closing is pushed on its branch, is ready -- from 4.13.0, one whose verification carries the line of its merge request,
pushed, its code merged by the join --, and the next join that lands the ready threads lands
it -- from 4.16.0 pinned, or no version that reads, the next on its areas, or the join open on
them, which takes it too (*Joins side by side*) --; one whose code was merged while no thread
held it -- it waited for another on the same code, or nobody opened it -- is written
`implemented` by whoever runs the first join after the merge, from that pin the first on its
areas. The other nodes meet only nodes of their kind -- decisions with decisions, the rest
with the rest --, and an entry with no `affects` is out of the threads, listed to be anchored: an
exception the next join clears, by writing its anchor, and that a skill writing an entry does not
leave behind. Below 4.11.0 the threads are computed as they were: a node with no `affects`
touches its whole product, and a mandate meets entries and other mandates by its `affects` and
its whole block.

## The effects

Rule 5 of `AGENTS.md` for a living document, its mandatory updates and its Definition of Done
hold on a thread as effects: a change is done on a thread once its effects are written, and
`verified` is written by whoever runs a join, there.

One file per thread, `_filoni/<slug>/effetti.md` on its branch, where `<slug>` is the branch's
name after the prefix: one heading per target, and its effect under it, each line once. From
4.22.0 pinned, or no version that reads, an effect carries its text, word for word what the
document will say, in the document's language, and the join writes it byte for byte
(*The join writes them*, below): nobody writes a living document from what an effect describes. On
its anchor:

````markdown
## products/beta/ARC.md#current-catalog
- Da: DEC-110, CHG-031
- Tipo: sostituisce
- Quando: dopo il merge di CHG-031
- Testo:
  ```markdown
  Il catalogo si legge dal servizio X, ogni ora (DEC-110).
  ```
- Perché: DEC-110 §2; atlas-svc@abc1234 src/catalog/
````

or on a passage, the lines it changes quoted as they are:

````markdown
## products/beta/PBR.md
- Da: DEC-110
- Tipo: sostituisce
- Prima:
  ```markdown
  - Il catalogo si aggiorna una volta al giorno.
  ```
- Testo:
  ```markdown
  - Il catalogo si aggiorna ogni ora (DEC-110).
  ```
- Perché: DEC-110 §2
````

The target is the document's path from the root of the documentation and, after `#`, the anchor:
the key of an entry in a register that is a map (`entries` of an `OPEN`, `commitments`, `terms`
of `GLOSSARY`, `risks`, `stack`, `increments` and `delivery_stages` of `RMP`), or the id of a
`<!-- section: ... -->` marker that labels a heading; no anchor where the effect is on the whole
document. An effect stands within its thread's forecast when its anchor is forecast or is inside
one forecast by name -- a passage, where its lines are: the finest entry or marked section that
holds them, else its document --; one on a section is within a forecast on its whole document,
and not the reverse. The join names the other threads whose forecast meets it, either way; from
4.12.0 `work.py meetings` writes, outside the repository -- from 4.16.0 pinned on the join's
branch, or no version that reads, with no `--out`, in the join's folder,
`_filoni/ricongiungimento-<n>/incontri/` --, one card for each place two threads meet,
within their forecasts or not, for the session of the join to put two texts that differ to
whoever runs it, and for its review (`contribute`, the join). `Da` names
the identifiers it comes from, `Perché` where what it says is written -- a decision and its
paragraph, a commit of the code and its path. The labels are Italian, as the fixed names of the
exchange are, and `EFF001` reports a file that does not read. The file is edited freely while
the thread is open; `_filoni/` is not scanned as documentation, and `join --finish` removes it,
leaving it in the history.

**The lines of an effect.** `Tipo` is `aggiunge`, `sostituisce` or `toglie`. `Testo`, `Prima`
and `Campi` are fenced blocks on the lines under their label, nothing after its colon, indented,
every line of the block as far in -- a block that holds a fence of its own opens with a longer
one --: `Testo` what the document will say; `Prima` whole lines of the document, word for word
as they are, the blank ones included; `Campi`, a `yaml` block, the fields of an entry's row in
its map as they will be, under its key and without it. `Quando` is optional (*When an effect is
written*, below). Two forms, chosen by what changes:

- **On its anchor**, with no `Prima`, for a section or an entry written whole; the script puts
  one blank line between `Testo` and the text around it:
  - on a section, `aggiunge` writes `Testo` at the end of the section's own lines, before the
    first section inside it -- a `Testo` opening with `|` right under a table that ends the
    section, with no blank line, so that the table goes on --; `sostituisce` writes it in place of
    every line under the heading, the sections inside it among them, the heading kept; `toglie`
    takes the section off with its marker, and carries no `Testo`;
  - on an entry of a register whose entry is a section of its body -- `OPEN`, `COMMITMENTS`, a
    roadmap, the glossary: `### <key> ...` --, only `sostituisce`: `Testo` its section from its
    heading, at the level the heading has there, to the next heading of that level or higher, or
    a rule (`---`), so that the paragraph opening the next group stays out; `Campi` its row,
    every other line of the front matter kept, its comments too; one or both. Where a closed
    entry keeps its body under a `####` of its key, its section is that of its highest heading;
  - with no anchor, only `aggiunge`, at the end of the document: a living document is taken off
    by an act, not by an effect.
- **A passage**, `Prima`, for everything else: a line or a paragraph inside a section, a row of a
  table, a row of a map in a front matter, lines of a `.yaml`, a new key of a register that is a
  map -- its row after the row before it, its section after the section before it --, the body of
  an entry closed taken off and its line added to §4 of its register, a row of `RSK` or `STACK`.
  `Prima` is found once in the document, or within what the anchor holds where the heading has
  one -- a section; an entry or a row, its row in the map, its section and the lines of the body
  that name its key --: where its lines repeat, a longer `Prima` or a narrower anchor.
  `sostituisce` writes `Testo` in its place; `toglie` takes it off, with no `Testo`; `aggiunge`
  writes `Testo` right after it, with no blank line between -- a row of a table after the row it
  follows, an entry after the one before it. Nothing around it moves: the blank lines are those
  `Prima` and `Testo` hold. A front matter, or a `.yaml`, still reads after it. `Prima` never goes
  with `Campi`: a row changed is a passage, or `Campi` on the entry.

Copy each `Prima` from the document as the thread's worktree holds it, never retyped. The
effects of one thread on one document are written in the order of its file, each on the text
those before it leave: two `aggiunge` after the same lines are one `Testo`, since the second
would go before the first, and a `Prima` that quotes what another effect writes is found only
where both go in the same commit -- not where that one waits for an act and goes in its cascade.
`check` reads the format and the anchor, not the passage: whether a `Prima` is there once is known
at the join. A `sostituisce` or a `toglie` on an anchor is held at the join to the text the thread
read, at the head the join merges: after a `sync` that changed those lines on the thread, its
`Testo` is written again on them, or it would take back what the main line wrote.

**When an effect is written.** `Quando`, one condition, or none:
- `dopo il merge di CHG-<n>`: at the join that merges that change's code -- whose line carries its
  merge request -- or, once the main line has the change `implemented`, at the next join; so are
  the effects drawn from a code delivery (*What a code session delivers*, below);
- `dopo l'atto su <ID>`, a `DEC`, a `CHG` or an `ICG`: at a join, where the main line holds the
  act already -- the decision or the classification `accepted`, the change `approved` or after
  --; or where the join brings it and does not take it off, in that act's cascade, `join: the
  cascade of <ID>`, which `join --drop-act` takes off with the act.

With none, an effect whose `Da` names a `DEC`, a `CHG` or an `ICG` that the join brings and the
main line has not taken waits for that act as if `Quando` named it: what follows from a decision
proposed on the thread needs no `Quando`. A `Da` naming two such stops the join until `Quando`
says which; two conditions are two effects. An effect whose condition does not hold at its join
waits (*Effects that wait*, below).

**Effects described.** Below 4.22.0 pinned an effect is three lines alone, `Da`, `Diventa vero`
-- what becomes true, in a sentence -- and `Perché`, and any other line is an `EFF001`. From that
pin an effect is written or described, never both, and one described -- a thread opened before
the adoption may carry one -- is an `EFF004`, on which the join stops: a document written from a
sentence is what the review corrected most. On `RSK` and `STACK`, whose
entries are rows of a table, an effect may stay described -- with an anchor or none, on `#events`
too --, and whoever runs the join writes it as a row was written before, a risk with the row of
its `§events` from the effect's `Perché:`; a row whose text the thread knows is a passage, which
the join writes as any other.

**The join writes them.** From 4.22.0 pinned on the join's branch, or no version that reads,
`work.py join --effects`, run by the session in the join's worktree, writes the effects of the
threads merged and those waiting in `_in-attesa/` of the areas the join holds, byte for byte, in
commits of their own: `join: the effects of <thread>` for each thread, an effect waiting for an
act in that act's cascade, those of an earlier join in `join: the effects of in-attesa`, each
commit naming what it writes in an `effect:` line, so that `join --drop`, `--drop-act` and a
thread that comes back at a later join take them, or write them, once. Run again, it writes only
what is left. It neither fetches nor pushes. Where anything stops it, it writes nothing, and says
each stop, `- <stop>: ...`, with its targets and, where two meet, their texts:

- `meeting`: effects of two sources -- two threads, or a thread and one waiting -- on what meets:
  one anchor, or one inside the other by name; a document whole and a section of it; a passage
  and the lines another effect writes, read on the texts before any is written. Whoever runs the
  join chooses, `--take <target>=<thread>` -- `in-attesa` for the one waiting --, one for each
  target, and the other is not taken, which the commit says; or the two become one text in one
  of them, on the person's yes, and that one is taken.
- `absent`: a document that is not there, an anchor not there now, a `Prima` not found, or found
  more than once -- lines changed after the thread read them, on the main line, by another
  thread, by an effect written before it. The effect rewritten on the text there is now, or with
  a longer `Prima`, or taken off; a text that exists only once the join has done something -- an
  adoption --, the person writes.
- `behind`: a `sostituisce` or a `toglie` on an anchor whose lines changed after the thread read
  them -- for one waiting, since `--finish` wrote its `Visto` --, which writing it would take
  back. The effect rewritten on the join's text, keeping what changed: rewritten there, it is not
  held again to what the thread read.
- `condition`: no `Quando`, and a `Da` naming two acts the join brings. `Quando` written, one, or
  the effect split in two.
- `unfit`: a text that cannot go where it is anchored -- `aggiunge` on an entry, a front matter
  that would not read, a region the validator generates --: rewritten in the form that fits,
  most often a passage.
- `described`: an effect with no text, but on `RSK` and `STACK`. The session proposes its text,
  shown as the difference from the sentence; on the person's yes it takes the sentence's place,
  with `Tipo` and `Testo`.
- `take`: a `--take` that names no effect of that source on that target or on what meets it.

A thread's effect is rewritten in its file, `_filoni/<slug>/effetti.md` in the join's worktree,
always on the person's yes, shown as the difference from what the thread wrote, and
`join --corrections` commits it -- a correction the thread's, taken off with it -- before
`join --effects` runs again. What the script wrote, the session does not rewrite: it reads each
effect written against the main line as it is now and says to the person those overtaken -- a
reservation the join's facts drop, a state an act changes, a fact changed on the main line after
the thread, what a code delivery could not know --, and each text written word for word that
does not follow the notation its document uses for the same kind of line -- a note on a decision
in a register without the marker the register's own section gives that kind of reading --; the
person corrects them, in the join's worktree and committed by `join --corrections`, or confirms
them. Once `join --effects` has written an effect, a correction goes in the document, never in the
effect: a `Testo` changed there would not reach the document, and a `Prima` or a `Tipo` changed
would write it again -- the join knows what it wrote by the target, and a passage by its `Tipo`
and its `Prima` too. What is described on `RSK` and `STACK` the session writes, as before.

**Effects that wait.** An effect whose condition does not hold at its join is kept by
`join --finish`, word for word -- with the `Quando` its `Da` implied written --, in
`_in-attesa/<area>/effetti.md` at the root: one file for each area, the area of the effect's
document as its lock names it -- `_in-attesa/prodotto/<folder>/`, `_in-attesa/piattaforma/`,
`_in-attesa/radice/` --, outside `_filoni/`, so that `--finish` does not take it off with the
threads' files. Only a join that holds the area writes the file, `--finish` alone, from what the
main line holds and what the join's threads leave waiting, and the next join on that area writes
those whose condition holds; a second `--finish` keeps the same. `--finish` signs nothing while
an effect does not read, while one whose condition holds was neither written nor settled by
`join --effects` -- which writes it --, while one's `Da` names two acts with no `Quando`, or while
one would wait in an area the join does not hold -- `join --widen <area>`. One waiting whose
condition can no longer hold -- its change withdrawn or rolled back, its decision or its
classification superseded -- is an `EFF005`, which `join --effects` and the to-do say too: put it
to the person, whose it is to take off or to rewrite for what holds now. A waiting effect is
rewritten, or taken off, in its file in the join's worktree, on the person's yes, and committed
by `join --corrections`: the join reads `_in-attesa/` from its own line, before `--finish` and
after it. Beside a `sostituisce` or a `toglie` on an anchor it keeps, `--finish` writes `Visto`,
what the anchor held as its thread read it, and the join that writes it stops `behind` where that
changed since; one kept before 4.22.0 has none, and is held to nothing.

Where the project pins 4.14.0 or later, or no version that reads, a mandate's thread whose code
rests on a decision another thread holds -- an open decision its brief's review asked, decided
at once in its own thread (*A decision a launch waits for*, below) -- says so in
`_filoni/<slug>/decisioni.md`, one line per `DEC`, the thread that holds it after the colon:

```markdown
- DEC-110: atlas-od-004
```

The skill that writes the brief writes it, on the mandate's branch. The name is Italian, as the
others; `EFF003` reports a file that does not read, a decision named twice, or a line that names
the thread whose file it is; `join --finish` removes it with `_filoni/`.

Between two joins the living documents are behind. Before reading one as current, look at the
effects waiting on it: the to-do lists them per document (`skills/audit/scripts/todo.py`), those
of the threads and those in `_in-attesa/`.

## The choices of form

Where the project pins 4.12.0 or later, or no version that reads, a session on the branch of a
thread or of a parking line does not ask what is placement, form or the classification of an
`ICG`: it takes the default, writes it, and notes it in `_filoni/<slug>/scelte.md`, one row of
one table per choice:

| Scelta | Preso | Alternative | Perché |
|---|---|---|---|
| l'incremento di CHG-031 | INC-004 | INC-005; nessuno | le decisioni da cui deriva vengono da INC-004 |

The defaults: the destination the routing table gives; the anchor of what the session creates,
from its text, never empty; the classification of an `ICG` that the rules of `routing` give; the
increment of a `CHG`, the one its decisions or issues derive from, none where there is not one
only. The stages of the roadmap are not touched on these branches: `delivery_stages` is
living, and the join asks whoever runs it, when a thread or a parking branch brings a new
increment or an effect on the roadmap -- the stages read back in the compact view of `cycle`,
and written on the join's branch (`contribute`, the join); a roadmap without them is asked
whether to set them up, as `cycle` does the first time --; a join that leaves the roadmaps as
they were asks nothing. What is substance stays a question, on the thread as before: a
contradiction with what is written, what must not change, the strength of a piece of
information -- but a risk no longer true, corrected without asking from 4.17.0 pinned, or no
version that reads, where nobody accepted or transferred it (`references/preamble.md`, *How to
propose a write*) --, a real decision, a
content of the product no source gives. `join` shows the
choices of each thread beside its effects, with what it brought with no anchor and the to-do's
whole list to anchor; whoever runs the join confirms or changes them on its branch, where the
whole review reads them. The labels are Italian, as those of the effects; every cell is written,
`nessuna` in `Alternative` where there is none; a `|` inside a cell is written `\|`. `EFF002`
reports a file that does not read, and `join --finish` removes it with `_filoni/`, leaving it
in the history.

## What a code session delivers

A code session works in another repository and writes nothing in this one. In the additive mode
the brief asks it for `documentazione.md` in the element's folder of the exchange, beside
`verifica.md`: what the documentation should say after the change, in its own words. The
documentation session of the thread copies it to `_filoni/<slug>/consegne/<CHG>/documentazione.md`,
commits it, and draws the effects from it with the rules of the `requirement` skill -- proposed
line by line, confirmed once; from 4.12.0 pinned, or no version that reads, written without
asking and said in the session's last answer, target by target, after the push, for whoever
followed the code to correct by a commit on the branch, pushed with the checks and the review
of any push (`contribute`), before the join, a row of substance still a question --, touching
no living document. From 4.22.0 pinned, or no version that reads, each is written with the text
that holds once the code is merged and `Quando: dopo il merge di <CHG>` (*The effects*), which the
join that merges that code writes; what the delivery could not know -- a fact changed after it --
the join's session says to the person as an effect overtaken. The check that holds is the
join's, whose review reads them beside the delivery. A `contribution-policy.json` delivered goes
to the same folder, not into the policy: whoever runs a join carries it there -- below 4.16.0
pinned on the join's branch into `.framework/`; from 4.16.0 pinned there, or no version that
reads, its block for a change of `products/<p>/changes/` into
`products/<p>/contribution-policy.json`, unless that key is at the root already, where it is
updated, and what it adds to the keys of the repositories, an address or a test, into
`.framework/contribution-policy.json` (`references/contributions.md`) --.
The delivery is copied and not moved, so the folder goes to `integrati/`: once the copy is
committed, and a `verifica.md` delivered written into the change's §Verification, which the
thread writes, `exchange.py --root <thread worktree> integrate <CHG>` moves it and writes its
`INTEGRATO`, which names `documentazione.md: _filoni/<slug>/consegne/<CHG>/` in `parts`. Where
the project pins 4.13.0 or later, or no version that reads, the verification carries the line
of the code's merge request, `Merge request: <link> @ <commit>` -- the link of `mr-link.txt`
and the commit of the code's branch the delivery was verified at, forty characters, the last
such line counting where there are several --, written once the merge request is open and
before `integrate`, which closes the launch; a change asked for after is a new launch, whose
delivery `integrate` joins to the first, one block more in `INTEGRATO`.

The exchange is one machine's, and the thread's branch is what carries the delivery to the
others: it reaches the join committed on the branch. Below 4.13.0 pinned, the usual way is that
whoever takes a thread with a change runs its code session too, on the same machine -- a
recommendation, not a role, and whoever writes only code does not enter `people` for it. When
somebody else writes the code, the brief is carried to that person's machine, with the absolute
paths of this one; the delivery is carried back by hand to the thread's machine, and its
`risorse.md`, which describes the machine it came from, goes as `references/contributions.md`
says (*What a mandate creates outside the repositories*): as it came, from 4.12.0 pinned, or no
version that reads; its rows in a note above the table, below.

Where the project pins 4.13.0 or later, or no version that reads, nothing is carried by hand,
neither the brief nor the delivery: every code session starts from a documentation session,
and whoever holds the thread of a change launches it from the thread's worktree, on the
thread's machine (`exchange.py code`, `contribute`). Everything goes through the threads, the
documentation the code changes included: the code session proposes it in `documentazione.md`
and never writes it. The code's branch has the thread's name; the documentation session pushes
it and opens its merge request on the person's yes, and the line in the verification makes the
thread ready without waiting for the merge: the join merges the code on the forge before the
documentation lands -- on a forge `join` does not call, whoever runs the join merges it there,
having read it, when `join` asks at its step 1, so there the code lands before the join's review
--, and writes the change `implemented` (*Who may do what*).

A hotfix has no thread: from 4.13.0 pinned, or no version that reads, its parking branch is its
claim and carries its delivery. The name is fixed, so that two people compute it alike:
`work.py open --branch hotfix-<home>-<change>` for an approved one, the name the to-do gives
beside it, and `hotfix-<reference>`, the reference in lower case and dashes, for one launched
with `no-chg`, whose number is reserved from that branch; opened, it is `parcheggio-hotfix-...`,
and whoever launches the hotfix's code -- anybody who holds `implement`, for an approved one --
opens it first, where
a second `open` of the same name is refused. The delivery goes in `_filoni/<slug>/consegne/<CHG>/`
on that branch: `documentazione.md`, from which the effects are drawn as on a thread,
`verifica.md`, `mr-link.txt`, whose last line is `Merge request: <link> @ <commit>`, and
`evidenze/`, which enters the history of the documentation: its text files are read for values
of credentials before it is committed, a file that carries one is deleted or cleaned by the
person in the exchange first -- `evidenze/` with it where it is left empty, which git would not
keep --, and an image is not read; `integrate` on the branch closes the launch. The branch is
ready with that line, and a join brings it in only once its code is merged -- by the project's
own way to production, never by a join --: there whoever runs the join carries the verification
and the link into the change's §Verification, with the texts of the join, which its review reads
-- for a `no-chg`, after writing the change, with the number reserved -- and writes it
`implemented` with the acts of decision. A parking branch named `hotfix-...` is read as a
hotfix's, so no other work goes on one named so. Outside the additive mode there is no branch:
a hotfix's delivery is integrated as always, and one with `no-chg` waits for its change first.

**The way the code is merged.** `merge_method` in `.framework/work.yaml` -- `merge`, `squash`
or `rebase`, optional, read only in the additive mode -- says how a join merges, from 4.13.0,
the merge requests of the threads it brings in. Whoever holds `administer` writes it, as every
line of that file, on the branch of a join they run, which wants `join` too (*Who may do what*):
it enters with the join that brings the project to
4.13.0, as the `exchange:` line does, its value theirs. Where it is missing, or the repository of
a merge request does not admit it, the join takes the one way that repository admits, or asks
whoever runs it once, `join --merge-method <way>`. A value it does not know is `WK001`, and the
key outside the mode `WK002`. Where it says `rebase`, a code branch behind its base is brought up
to date by re-applying its commits on the base, its push forced with lease on the person's yes,
not by joining the base into it (`contribute`, *The code behind its base*).

**Which merge request a join merges.** From the plugin of 4.16.0, whatever the pin, a join takes
and merges only a merge request of the thread's branch, not from a fork, and from a repository
the change's block in the contribution policy of the main line names -- `repositories` of the
block, read at the root or, from 4.16.0 pinned on the main line, or no version that reads, in
`products/<p>/contribution-policy.json` of the change's product, the one whose folder alone
holds the change on the main line, even where a thread names it by its bare identifier, each
with its address in the root's `repositories` --: one that is not waits at step 1,
which says why, and `join --merge`, which checks every request again before it merges the first,
refuses it, the way out `join --abandon` -- from 4.16.0 pinned on the join's branch, or no
version that reads, `join --drop <thread>`, which keeps the rest of the join --. Where the
policy says nothing of the change -- no
policy, no block, a block with no repository --, from 4.16.0 pinned, or no version that reads,
the thread waits until its block names the repository, and `join --merge` refuses it; below, the
join says so and merges as before. A merge request merged on the forge already -- found so at
step 1, a hotfix's always, or found at `join --merge` merged at the delivery's commit since step
1 -- is one the
join merges nothing of: where it comes from a fork, from a repository the block does not name, or
from one the policy says nothing of, the join says so and counts it merged; one of another branch
waits, or stops `--merge`, as any. And
before it merges any code, `join --merge` refuses a main checkout with changes, or with files
nobody tracks that the join would bring.

The reviewer's log of a thread is `_filoni/<slug>/revisione.md` on its branch, appended to and never
rewritten, and that of a join `_filoni/ricongiungimento-<n>/revisione.md`: both stay in the history
when `--finish` removes the folder. Where the project pins 4.12.0 or later, or no version that
reads, the review on a thread or on a parking line is one pass -- the slips fixed, the substance
left to whoever holds the thread or to the join --, and the join's is whole, up to three passes,
before anybody decides: on everything the threads and parking branches bring and on the substance
their logs left open -- from 4.17.0 pinned, or no version that reads, on what the join writes and,
of each branch, on what it brought after the last pass of its log, the commit its `read:` line
names, where whoever holds it holds `join` on its areas, a pass so trusted having read the rest, and
otherwise on the whole branch --, with the outcome of the join's rehearsal -- the acts of decision
applied without a commit and checked -- and the corrections of whoever runs the join read again, an
element still found wanting left in draft or proposed for a later join -- from 4.16.0 pinned on the
join's branch, or no version that reads, a whole pass and three at most after it, each on what the
one before changed, the corrections committed act by act and thread by thread by `join
--corrections`, the log naming the commit each pass read, an act left by `join --drop-act` with its
corrections, every removal followed by a whole pass, and once the passes are spent the substance
only taken off (`agents/reviser.md`) --, from the plugin of 4.17.0 after one correction more of what
the pass more on the corrections found, read by a last pass on it alone, once in a join --; a brief
keeps up to three passes wherever it is written (`references/preamble.md`, the review) -- but a
hotfix's, from 4.12.0 pinned, which has one, written in its lightning join -- a join where, from the
plugin of 4.17.0, the corrections to the substance of the join's one pass have one more, on them
alone, before the approval --, and from 4.13.0 pinned, or no version that reads, one too where it is
written again on another machine that launches the hotfix, and for the brief of a hotfix with
`no-chg`, whose change is written later (`contribute`, *The hotfix*); from 4.13.0, every brief one
pass more on the *Commands* the person changed at the launch proposed, on them alone; and, from
4.14.0 pinned, or no version that reads, a pass on what the person's answers to its review rewrote,
on that alone, once the brief holds every answer -- one of its passes where one is left, one more
where they are spent, and none after it: a brief changed after it, but for a command at the launch
proposed, is reviewed again whole (`cycle`, Step 6, *The answers to its review*).

**A join abandoned, and resumed.** From 4.16.0 pinned on the join's branch, or no version that
reads, the texts of a join are on its branch, under `_filoni/ricongiungimento-<n>/`: the log, the
outcome of its rehearsal in `prova.md`, the questions its review put to whoever runs it with the
answers in `domande.md`, and the meeting cards in `incontri/`, which `join --corrections` commits
after each launch of the reviser; the diffs of the code `join` writes stay outside the
repository. `join --abandon` keeps the join: it saves its tip in an annotated tag,
`salvataggio/ricongiungimento-<n>`, whose message names the tip and the lock (`tip:`, `lock:` --
a `lock:` line for each of its locks, from 4.16.0 pinned on the main line when the join opened,
or no version that reads, *Joins side by side*, below --), pushed with the branch and its locks
deleted, so that the commits made in one clone alone and the texts reach the remote; what the
worktree had not committed it names and does not carry. No command deletes a saved tip, as none
deletes a reservation, and the copy of `ci/refs.yml` from 4.16.0 opens an issue for one
deleted or moved. `join --from <n>` resumes it, whoever holds
`join`, on a new branch with a new number, from the commit it started from -- read on the
reservation `id/ricongiungimento-<n>`, which each `lock:` line has to match --: the merges of the
threads at the commits of then -- but a thread whose merge request now waits at the head of a
new delivery, the delivery read at the thread's head of now naming it: merged at that head,
which its `joined:` line says and the new review reads whole, once what `join` reads before a
merge passes there -- of the numbers the join's line created, those before that merge --, or
the resume stops with the line without it, or without a thread that stays resting on a decision
it does not hold accepted there --, the cascades, the corrections, the removals and
the texts taken again commit by commit, the signatures and the
commit `join: the acts of decision` skipped; then a commit `join: resumes
ricongiungimento-<n>` with its `resumes:` line, which moves the texts to the
new join's folder and begins its log again; last, where the main line moved, its merge. It takes
only the tip the tag names, started from the main line, with only the merges a join makes; a
commit that does not apply clean stops it with nothing opened, and
`join --from <n> --drop-act <ID>` resumes it without that act, its commits skipped and named by
the `skips:` lines of a commit `join: the removal of <ID>` after that of `resumes`, before the
merge of the main line, as `join --from <n> --without <thread>` resumes it without that thread
(below). The join resumed has a review of its own, from a whole pass. The numbers do not
change from one attempt to the next: on the branch of a join, `BR003` and `work.py renumber`
take a number reserved for the abandoned join it resumes, saved, as reserved for it -- a
`resumes:` line on the join's own line, its saved tip an annotated tag the run can see, once the
saved tips are fetched. `sync` on the branch of a join
wants `--who`, of somebody who holds `join`. Below 4.16.0 pinned, `join --from` refuses, saying to
pin it, and the rest goes as before: `join --abandon` deletes the branch and the lock, and keeps
nothing.

**The threads of a join, and one taken off.** From 4.16.0 pinned on the join's branch, or no
version that reads, `join` merges each thread at the head it read when it opened the join, which
it writes in the join's reservation `id/ricongiungimento-<n>`, a `head: <branch> <sha>` line for
each thread it names then, so that every clone reads the same heads before a merge is pushed: at
a later run a thread whose branch moved since waits, whole, for the next join, and `join` says
the two heads and the line without it. A thread named later, and the threads of a join opened
below the pin or resumed, which write no such line, are merged at the head read at that run.
Before it merges, `join` says of a thread that names an element only another open thread creates
-- a number reserved for that thread's branch, in a line it adds -- that this join does not
bring that thread, and goes on: the decision a mandate's code rests on stays the one tie that
stops it. Once the review has spent a pass -- a `read:` line in the join's log, committed or not
--, `join` merges no more threads: each waits for the next join, or the join is abandoned and
resumed with it, the late thread merged on the join resumed before its first pass, at the head
read then. `join --drop <thread>` takes off a thread the join merged, with no revert and no push
that rewrites: it builds the join again without it, as `join --from` resumes one, from the commit
it started from -- the other threads at the heads they were merged at, or, for one whose merge
request now waits at the head of a new delivery, at the head of its branch now, as above, and
the rest taken again commit by commit, but the thread's merge, the cascades of its acts (the
numbers reserved for its branch or claimed by it), the corrections of its text and of its acts,
and the commit
`join: the acts of decision`, whose acts the join built takes again after its own review; a
correction shared with another owner left whole --, the main line merged last where it moved.
It resolves no conflict, the views made again: a commit that does not apply stops it with
nothing changed, naming the commits of the join's line that wrote the files in conflict and
giving the line that takes off too the acts or the threads among their owners, `--drop-act`
going with it as with `join --from`; a thread that stays whose code rests on a decision of the
one taken off stops it too, with the line that takes off both. Only then does it abandon the
join, saved in its `salvataggio/`, and open the one built, with the same reservations and a
review of its own, from a whole pass; where the one built cannot be opened -- another join opened
in between --, the join stays abandoned and saved, and `join --from <n> --without <thread>`
resumes it once it can.
`join --from <n> --without <thread>` does the same for a join already abandoned. The ways out
that left a thread out by abandoning the join say `join --drop`. Below 4.16.0 pinned,
`join --drop` and `join --from <n> --without` refuse, saying to pin it, and the rest goes as
before: no `head:` line, a thread merged at the head read at each run, after a pass too, and
`join --abandon` the way to leave a thread out.

**Joins side by side.** From 4.16.0 pinned on the main line when a join opens, or no version that
reads -- read then, and kept for the whole life of that join --, a join holds only the areas it
writes (*Roles by product*): a product by its folder, `prodotto:<p>`, the platform, the root,
from 4.20.0 pinned on the main line, or no version that reads, the configuration,
`configurazione`, and each code repository whose merge request it merges, `codice:<id>`. Joins whose areas do not meet,
those of two products, are open together, each on its branch, in its own worktree and its own
session, and each lands on its own; below that pin, one join at a time. `join` takes the areas of a
join when it opens it, all or none, as locks: tags on the remote at the commit of its reservation,
`claim/ricongiungimento/prodotto/<p>`, `claim/ricongiungimento/piattaforma`,
`claim/ricongiungimento/radice`, `claim/ricongiungimento/configurazione` and
`claim/ricongiungimento/codice/<id>`, each `:` of the id written `/`. It forecasts them from what its threads write -- their diffs, their effects, their merge
requests but a hotfix's, which comes in merged already, and what the join writes for them with the
acts of decision: the change of a mandate's thread or of a hotfix's parking branch written
`implemented` and each `KI` that change alone repairs closed, so that a `KI` of the root's
`OPEN.md` takes `radice`
--; a join with no thread declares them, `join --no-threads --widen <area>`, and so a change of
the configuration under `.framework/` or `.github/` from 4.20.0 pinned, `--widen configurazione`.
A join that writes `tutto` -- the configuration every area reads, `framework.yaml`, `work.yaml`,
the root's policy and the framework's sections of `AGENTS.md`, and below 4.20.0 pinned all of
`.framework/` and `.github/`; a code repository nobody declares, an area whose lock would be no name
git takes, a join with no thread that declares nothing -- takes the single lock,
`claim/ricongiungimento`, the one every join takes below the pin, which keeps out every other join
and is taken only when the join opens, with no other open. A join on an area another holds is not
opened, and `join` names the join that holds it. A thread ready whose areas a join open holds waits
for that join, or enters it before its review has spent a pass, `join --join <n> <thread>`, the
locks of its areas taken before it is merged; with more than one join open every step names its own,
`--join <n>`, or runs in its worktree. What a join really writes is held to its locks at `--finish`
and at `--merge`, and `join --widen <area>` takes the lock of an area more where it is free. The
first join to land moves the main line, and the second finds it moved: `--merge` refuses, as for any
join behind the main line, and the second goes the way there is, `sync`, `check`, `--finish` and the
yes of whoever runs it asked again, `sync` making the views again. From 4.16.0 pinned on the main
line, or no version that reads, the to-do says the joins open, under *Joins open*, each thread ready
`in ricongiungimento-<n>` where a join merged it or `after ricongiungimento-<n>` where a join open
holds an area it forecasts, and the state of the join by area; `list` says each join with its areas,
its branch with its `locks:`, and a join that `has no branch on` the remote with the line that lets
its locks go, `join --abandon --join <n>`; at every pin `release <lock>` takes off a join's lock
whose branch is not on the remote -- the line `list` gives below 4.16.0 pinned, and for the locks
of a branch that is no join's -- and refuses one whose branch is there. From 4.16.0 pinned on the main line, or no version that
reads, the whole review reads the hotfixes of its areas: one approved by a lightning join with one
pass is listed, `- <CHG>, approved by <join>, <areas>`, to every join with the whole review on an
area of the file of its `CHG`, until a join signed `Revisione: completa` lands whose `area:` lines
name its areas -- where the main line it lands onto pins 4.16.0, or no version that reads, neither
`area: tutto`, which a join of views alone writes, nor a landing with no `area:` line covers one:
a reading more, never one less --. A join abandoned saves a `lock:` line for each lock, and `join --from <n>` takes
them again in their form, one another join holds stopping it. And, from 4.16.0 pinned on the main
line, or no version that reads, `join --merge` reads each merge request again before it merges any:
one behind its base, which wants it up to date, or in conflict with it, stops it --
`Nothing was merged on the forge` --, and the way out is a new delivery, the join abandoned and
resumed, `join --from <n>`, which merges the thread at the head of the new delivery with a review of
its own (`contribute`, *When it goes wrong*). What it reads is the forge before the first merge: a
request that a merge of the same `--merge` puts behind, on the same base, is refused by the forge
at its merge, as below the pin, and what was merged stays merged and is said. Below the pin `--join <n>` and `--widen <area>` are
refused, every join holds every area, and a merge request behind its base is refused by the forge at
its merge.

## A decision a launch waits for

Where the project pins 4.14.0 or later, or no version that reads. A question the review of a
mandate's brief hands back that an open entry already asks -- where the SQL runs, which an open
`OD-004` asks -- is that entry's, put to the person as the entry, and nothing goes on on its
`default_in_force`. Whoever holds `decide` decides it at once, in the thread that holds it, taken
whole as every thread -- opened for it where it is free, worked in its worktree where it is
already theirs --: the `DEC` `accepted` with them in `approvers`, the entry closed, the cascade
as effects, the thread's one pass of review and its push. The entries decided with it
(`decide_with`) are decided then too. Those tied to it only by an anchor are left: their claims
released (`work.py release <ID> --who "<name>"`, which refuses to leave one of a `decide_with`
group while another stays held on the branch), the thread is ready with the one decision taken,
and they are a thread to take again once that join lands -- the one exception to a thread taken
whole, for an entry a launch waits for. Where the thread is somebody else's, the decision is
theirs, on their branch; where the person does not hold `decide`, the entry has no `affects`
yet, or its thread is not one to take now -- it waits on its `depends_on`, or after another
thread, and `open` refuses it --, the launch waits -- for the `DEC` `accepted` and pushed on the
thread's branch, for the join that anchors the entry, or until the to-do lists its thread to
take -- and the brief stays reviewed and not launched. Nothing keeps count
outside this repository: the next session reads, after the fetch, whether the entry is closed
(`contribute`, *A decision the launch waits for*).

The brief cites the `DEC`, with the branch that holds it until a join brings it to the main
line -- what it decides written out in the brief where no worktree of that branch is on the
machine, since the code session reads no branch --, and the mandate's thread names it in
`decisioni.md` (*The effects*): the to-do says the two threads go together, and `join` brings the
mandate's in only with that thread, or after it landed -- only after, where its code lands before
the join's review: on a forge `join` does not call, or answered `--merged` or
`--merged-elsewhere`. A join that keeps the decision's thread out -- a decision whoever runs it
does not share, or substance its review found -- keeps the mandate's out too, and its code is not
merged; `--finish` and `--merge` read the ties again, and stop on a decision the join's branch
does not hold accepted. A thread no longer open, the decision not accepted on the main line, is a
decision to take again, and one taken differently wants a new launch, on a brief that cites it. A
`DEC` of the mandate's own, written on its branch for a choice its change does not take (`cycle`,
Step 6, *The answers to its review*), comes in with the thread and needs no tie; where the code
lands before the join's review, the review reads it after the merge, as it reads everything a
thread brings there. A hotfix does code alone, and closes no open decision nor takes one: whoever
runs its lightning join, or whoever launches it, for one with `no-chg` or one launched later,
chooses what its code does for the incident, and its brief says the choice taken for it, its
`CHG`, where there is one when the brief is written, approved before it and not edited; the entry
stays open, decided in its own thread as any other, with a line in its prose in §1 -- not a field:
the entry's map takes no other key -- saying what the hotfix's code does, and a choice of product
the change does not take becomes a new open entry whose `default_in_force` is the choice made --
both written with the hotfix's delivery on its parking branch, the line as an effect drawn from
it, landing with the branch only once the code is merged and read by the whole review of the
join that brings it in; whoever runs that join leaves out the line on an entry a `DEC` decided
meanwhile, closes with that `DEC` a new entry whose question it decided, and writes a `KI` where
the code does otherwise than it; whoever launches later,
without the lightning join's brief at hand, chooses again, and a hotfix withdrawn takes them
with its branch, deleted without landing --; nothing ties the hotfix's code
to a thread, and a decision that goes elsewhere later is a mandate that changes the code.

## The rereading

With `rereading: required` a join's text owes a reading as any other text does; below 4.12.0
pinned it is the default. With `rereading: optional` -- from 4.12.0 pinned, or no version that
reads, the default, which `required` written overrides -- it does not: `LC006` and `PR005` are
quiet about what a join brought, `LC001` about a document a join brought into being and whose
last change came from a join, and all three on a thread's or a parking branch about everything,
since what is written there reaches the main line through a join. On the branch of a join, from
4.12.0 pinned, or no version that reads, and read with `--base` -- as `join --finish` and
`join --merge` read it --, the documents are read one by one as on the main line after the
merge: what the join brings is a join's, and the rest speaks, so an annotation finds its
finding before the merge and not after.

The warnings of a thread's or a parking branch are the join's to count, from 4.12.0 pinned, or
no version that reads: there `require_all` makes no `AN003`, since a thread cannot annotate --
an annotation is a join's, by whoever holds `administer` --, but on `EXC005` and `EXC006`, which
can say an exposure on the machine of whoever holds the thread that the join, run on another
one, never sees, and whose way out is the repair; and an
annotation on what `rereading: optional` silences on that branch is not looked for -- nor on
the branch of a join read without `--base`, silenced there as on a thread. With
`rereading: required` `LC006` still speaks on a thread, as a warning, and `sync` draws from it
the readings a merge makes due. `LC009` reminds of a join's text nobody has read once it has waited
longer than `thresholds.unread_days`, and the to-do lists it. Text that reached the main line
outside a join -- a direct commit, a join signed by somebody who does not hold `join` on what it
writes (*Roles by product*), one landed by a fast-forward -- is read as before. From the plugin of
4.16.0, whatever the pin, a join's
lines and signature count only on its own line -- from its tip along the first parent, down a
merge with no `joined:` line, never into the thread a merge of `join` brought --: a `joined:` or
`merge-request:` line written in a merge inside a thread does not make `join` take a thread for
merged or merge its code, a trailer written in a thread with the name of whoever holds `join`
does not make the thread's commits a join's, and what a `sync` brings of another join's landing
is that join's. A signature a plugin before 4.16.0 wrote may carry such a line, copied from every
merge of the branch: a `joined:` or `merge-request:` line of the signature that no merge of `join`
on its line carries counts as one it lacks -- `join --finish` signs again without it, `join
--merge` refuses before it calls the forge, and `join --close`, on a join landed already, deletes
and releases only the threads the merges of `join` brought and names the lines it left.

## Who may do what

What a person may do on the framework is one of five actions, by the moment it is done at. A role
is a name, the people who hold it and the actions it can take, and a person who holds several has
their union. These are permissions in the documentation repository, not the responsibilities of
`PROCESSES.md`, and they are read only in the additive mode: for the repository and, from
4.16.0 pinned, or no version that reads, by product too, with `product_roles`, a role held on
one product alone (*Roles by product*, below).

| Action | What it allows | How it is seen |
|---|---|---|
| `write` | bringing information in: a new `OD` or `KI`, a requirement, parking lines, a `CHG` or an `ICG` in draft, a `DEC` `proposed`; taking a thread of work -- a `KI` to repair, an entry to write -- and writing its effects; proposing to split an open decision or to change its question, dependencies or `affects`, as an effect, and the forecast of an approved `CHG` -- from 4.15.0 pinned, or no version that reads, what it waits for, too -- on a parking line (`requirement`, `start`, `contribute`) | `open --branch` of a parking branch and `open --thread` of a thread of work refuse whoever does not hold it; from 4.16.0 pinned, or no version that reads, a thread's for the repository or by product on the products of its elements, a parking branch's for the repository |
| `implement` | taking a mandate's thread: writing its brief, launching its code session, opening its merge request; opening the parking branch of an approved hotfix and launching its code (`cycle`, `contribute`) | `open --thread` of a mandate's thread and `open --branch hotfix-...` refuse whoever does not hold it, from 4.16.0 pinned, or no version that reads, for the repository or by product on the products of the thread's elements or, for an approved hotfix, on the areas of its `CHG` |
| `decide` | taking a thread with a decision and deciding it -- a `DEC` `accepted`, the entry closed --; accepting a `DEC`, one deriving from a `CHG` included; superseding a `DEC`; accepting a risk, or transferring it; closing a `KI` without repairing it; confirming the classification of an `ICG`; settling a substantive objection of the reviewer on a decision (`resolve`, `cycle`) | `open --thread` of a thread with a decision refuses -- from 4.16.0 pinned, or no version that reads, whoever holds it neither for the repository nor by product on the products of the thread's elements --; `BR004` on a `DEC` accepted, from that pin by product on the products it binds |
| `join` | running a join, a lightning one included: choosing its threads, settling effects that contradict each other, sorting the parking lot, merging the code, landing it on the main line; and what is written there: approving a `CHG`, withdrawing it, writing or correcting its `affects` -- and, from 4.15.0 pinned, or no version that reads, its `depends_on` --, writing it `hotfix: true`; freezing the `EVP`, saying yes or no to a release, `verified`; the mandates and code paths of the contribution policy; from 4.16.0 pinned, or no version that reads, an `unregistered_reason` on a decision still `proposed` already on the main line; releasing somebody else's claim, deleting an abandoned thread's branch, and from 4.16.0 pinned, or no version that reads, resuming an abandoned join, `join --from` (`contribute`, `release`) | `join` refuses -- from 4.16.0 pinned on the join's branch, or no version that reads, `sync` on it too, asking `--who`; from 4.16.0 pinned on the main line, or no version that reads, on the areas the join writes, forecast when it opens and real at `--finish` and `--merge`, whoever signed included --, and from 4.14.0 pinned, or no version that reads, `release --theirs`; `BR004` on a `CHG` approved or past it, from 4.16.0 pinned by product on the areas of its file; `LC006` and `PR005` quiet only on a join signed by whoever holds it -- from 4.16.0 pinned in the first parent of the merge that landed it, or no version that reads, by product on every area the `area:` lines of that merge name --; the main-line job of `ci/branches.yml`, in a copy from 4.16.0 or later on the areas the join writes |
| `administer` | `.framework/work.yaml` and its roles; giving and revoking a delegation -- whoever holds one may give it up --; adopting a framework version; annotating an expected finding (`audit`), in `.framework/expected-findings.yaml` and, from 4.16.0 pinned, or no version that reads, in `products/<p>/expected-findings.yaml`, and taking one away, the one an `unregistered_reason` leaves with no finding included; from that pin, splitting the shared files by product with `migrate.py --split --apply`, on the branch of a join they run; what is under `.github/`, the workflows among it; from 4.18.0, `.framework/consult.yaml`, the commands `consult` runs on everyone's machine | held for the repository alone: no role by product gives it; `delegate` and `revoke` refuse; the main-line job reports a join that changes `.framework/work.yaml`, `framework.yaml`, the annotations at the root or -- in a copy of `ci/branches.yml` from 4.16.0 or later -- a product's annotations, `products/<p>/expected-findings.yaml`, or what is under `.github/` -- and, in a copy from 4.18.0, `.framework/consult.yaml` -- signed by whoever does not hold it |

`join` brings `decide` with it: whoever runs a join accepts there the decisions proposed and
closes the known issues of the parking lot, and decides the directions of the product. The other
actions are apart. Every person of `people`, whatever their role, rereads and attests, leaves
their own thread (`work.py release`), deletes their own parking branch given up, and produces the
reports -- `digest`, `business`, `presentation` -- which write nothing in the documentation.

The four roles the framework brings:

| Action | `admin` | `product-owner` | `contributor` | `developer` |
|---|---|---|---|---|
| `write` | yes | yes | yes | yes |
| `implement` | yes | yes | yes | yes |
| `decide` | yes | yes | yes | no |
| `join` | yes | yes | no | no |
| `administer` | yes | no | no | no |
| without `roles`, it is | `admins` | `deputies` | nobody | every other person of `people` |

A `contributor` decides the open decisions, repairs and closes known issues and implements, and
runs no join; a `developer` writes and implements -- takes a `CHG` and implements it -- and
decides nothing. A project may write roles of its own, with the same five actions: an
`analyst`, say, with `write` and `decide`, who decides and does not touch the code. A name
carries nothing: a role written in `roles` holds what its `can` lists, whatever it is called, so
`contributor: { people: [sara] }` with no `can` gives sara only what every person does, and no
check says it; the matrix is what is read where no `roles` are written.

Where the project pins 4.14.0 or later, or no version that reads, `.framework/work.yaml` may say
them, beside `people`:

```yaml
mode: additive
people: [anna, luca, marco, sara]
roles:
  admin:         { people: [anna],  can: [write, implement, decide, join, administer] }
  product-owner: { people: [luca],  can: [write, implement, decide, join] }
  contributor:   { people: [sara],  can: [write, implement, decide] }
  developer:     { people: [marco], can: [write, implement] }
```

A role names only people of `people`, and only the five actions: an action this version does not
know is a `WK001`. A role naming somebody not in `people`, nobody who holds `administer` or `join`
for the repository -- a role by product counts for neither --, `admins` or `deputies` beside
`roles` -- read no more there: say them as roles --, and `roles` outside the mode are a `WK002`. A
person of `people` with no role does only what every person does. Without `roles`, or below 4.14.0
pinned, where it is not read -- a validator of an older version reads it as a `WK001` --, the keys
of before are read as the last row of the matrix: a project that writes no `roles` sees nothing
change, but `release --theirs`, which from 4.14.0 pinned wants `join`. So `roles` is written after
the adoption, on the join that brings 4.14.0 or a later one. A delegation (`work.py delegate`,
given by whoever holds `administer` to somebody who does not hold `join` for the repository) gives
`write`, `implement`, `decide` and `join`, for the repository, until it is revoked. The roles are
changed as every line of `.framework/work.yaml`, by whoever holds `administer`, on the branch of a
join they run -- which wants `join` as well, the two apart in a role: `join` refuses whoever does
not hold `join` for the repository, the file being `tutto` (*Roles by product*), and the main-line
job reports a join that changes the file signed by whoever does not hold `administer` --; every
command reads them from the main line, so they hold once that join lands. Asked of `contribute` --
"sara può decidere le OD", "aggiungi un ruolo di analista" --, the skill proposes the line and
writes it there on the yes.

**Roles by product.** From 4.16.0 pinned, or no version that reads, `.framework/work.yaml` may also
give a role on one product alone, beside those of the repository: `product_roles`, keyed by the
product's folder, `products/<p>/` -- never the name its manifest declares --, each role by its name
with its people, a list or a mapping as `people` is:

```yaml
product_roles:
  alpha:
    product-owner: [sara]
  beta:
    developer: [marco]
```

A role by product takes the actions of the role of the same name in `roles`, where `roles` is read
and declares it, else those of the built-in one, `join` bringing `decide`, and holds them on that
product alone; never `administer`, the repository's alone: a role that carries it gives on the
product its other actions. What does not read gives nothing, so that a doubt closes, and the
validator says it as a warning, `WK003`: `product_roles`, a product or the people of a role that do
not read as a mapping, or as a list or a mapping; a key that is not a first-level folder of
`products/` holding a file; a role neither `roles`, where it is read, nor the framework knows; and
`administer`. Somebody it names who is not in `people` is a `WK002`, as in `roles`, and so is a mode
where nobody holds `join` or `administer` for the repository. Below 4.16.0 pinned the key is a
`WK001`, and nobody holds a role by product. The commands read it as they read `roles`, with the pin
and the `.framework/work.yaml` of the main line, so that a branch that writes a role does not give
it to itself; a key that is not a folder of `products/` there gives nothing. A delegation stays of
the repository, as before.

An act held by product is held on its areas: what it writes, each path a value. `prodotto:<p>` is
what is under `products/<p>/`, by the folder, and under `_meta/corpus/<p>/`, but the product's
`product.index.yaml`, a view; `piattaforma`, what is under `platform/`; `radice`, every other file
of the root -- `OPEN.md` only where it changes outside the region the generator writes, `AGENTS.md`
outside the framework's sections --, and from 4.23.0 pinned on the main line, or no version that
reads, an `AGENTS.override.md` wherever it is, with its folder's area; `codice:<id>`, a code
repository whose merge request a join
merges; `configurazione`, from 4.20.0 pinned on the main line, or no version that reads, what is
under `.framework/` and `.github/` but `.framework/work.yaml`, the root's annotations,
`.framework/expected-findings.yaml`, and the root's `.framework/contribution-policy.json`; `tutto`,
`framework.yaml`, those three files, below 4.20.0
pinned the rest of `.framework/` and `.github/`, the framework's sections of
`AGENTS.md`, a `.claude` folder or a `.mcp.json` at any depth -- from 4.23.0 pinned, or no
version that reads, a `.codex`, `.agents` or `.pi` folder too, whose hooks, rules and extensions run in Codex and pi --, a merge
request of a repository
nobody declares and whatever does not read. A decision and an initiative count also for the products
their `products:` binds -- `[all]`, `scope: platform` or none named, every product and the platform;
`[none]`, the root --; the generated views, `decisions/INDEX.md`, `TRACEABILITY.md` and the
products' `product.index.yaml`, and `_filoni/` give none; in doubt an area widens. Each path is read
at both trees, where the act starts and where it arrives, and summed: a file moved from one product
to another gives both, a decision narrowed from `[all]` to `[alpha]` every product still. The code
of a repository of a product counts as that product.

A role by product gives its action on a set of areas only where every one of them is `prodotto:<p>`
of a product it holds it on: what binds two products wants it on each, and `radice`, `piattaforma`,
`configurazione`, `tutto`, the code of a platform repository, and no area at all, read as `tutto`, want it held for
the repository. So sara, `product-owner` of `alpha` alone, takes a thread whose elements are all
`alpha`'s -- an entry of `products/alpha/OPEN.md`, one of the root's register bound to `[alpha]` --
and decides it, and runs and lands a join whose areas are all `prodotto:alpha`, the code of a
repository of `alpha` included; a join that writes the root's `STACK.md` or the platform waits for
whoever holds `join` for the repository, and one that writes a decision bound to `beta` as well for
whoever holds it for the repository or on both products. `write`, `implement` and `decide` take a thread so, on the products of its elements, which
the to-do gives beside it, and the parking branch of an approved hotfix on the areas of its `CHG`;
any other parking branch, an emergency hotfix's with no `CHG` yet included, wants the action for the
repository. `join` checks the areas its threads forecast when it opens and when threads are added,
and the areas of its real diff at `--finish` and `--merge` -- of whoever lands it and of whoever
signed it, so that `--finish` signs again a signature by somebody who does not hold them --, at a
resume, at `sync --who` and at `--abandon`; a join whose diff is empty is abandoned only by whoever
opened it or holds `join` for the repository, and one whose diff came to write outside the areas of
whoever opened it is signed, taken a thread off or abandoned only by whoever holds `join` on those
areas.

From 4.16.0 pinned on the main line, or no version that reads, `join --merge` writes in the merge
that lands a join a line `area: <value>` for each area of its real diff -- `area: tutto` where there
is none --, for every join, whether or not the project writes `product_roles`. `LC006`, `PR005`,
`LC001`, `LC009` and the to-do's list of what a join brought and nobody has read count a landing as
a join's, as before, where its signature names somebody who holds `join` for the repository, by a
role or a delegation -- one name of the trailer is enough --, or, from 4.16.0 pinned in the first
parent of the merge, or no version that reads, by product on every area its `area:` lines name, each
a folder of `products/` there; a merge without them reads as `tutto`, which wants the repository, as
a landing by hand or by an older plugin does. The lines are text, as the trailer is: a false one
silences every one of those readers, the `LC006` the main-line job repeats in its issue included,
and not the job's own line on who joined, which reads the areas the landing writes.

The guarantee is that of every role: `work.py` refuses on the honest machine, and the main-line job
reports after the landing -- a report, not a block. In a copy of `ci/branches.yml` from 4.16.0 or
later, where the first parent of a landing pins 4.16.0 or later, or no version that reads, somebody
holds `join` by product there and the last signature on the join's line names nobody who holds it
for the repository, the job asks the framework, `validate.py --landing`, the areas the landing
writes -- from that first parent to the merge: what arrived, a merge by hand included, with the code
the `merge-request:` lines of that last signature name, which are text -- and who holds `join` by
product on them. A join by one of them is a join, its branch named for the validator where the
merge is the one `join --merge` leaves, as for any join. The job takes for who joined every trailer
of what the merge brought, as before -- an earlier signature's, one written by hand in a thread --,
and one of them naming somebody who holds `join` for the repository or by product on those areas
makes it a join; one none of whose trailers does is reported, as a join by somebody
"who does not hold `join` -- by a role, a role by product or a delegation -- on what it writes",
each area with the first paths that give it, or saying "the areas it writes were not read" where the
framework did not give them -- an error, a framework checked out at a `ref:` before 4.16.0. The job
takes each value of the trailer as one name, so a trailer that carries several names in one value is
nobody's there and reported, as before; and a join by product that changes what is under `.github/`,
`tutto`, is reported as one by somebody who does not hold `join` on what it writes, beside the line
on `administer`, its branch not named. A copy before 4.16.0 reads a landing by a role by product as
reaching the main line outside a join: it opens the issue, and validates the merge without the
join's branch, every living document the join rewrote a `BR005`. So `product_roles` is written after
the copy of `ci/branches.yml` is that of 4.16.0, made again by whoever holds `administer` --
`work.py doctor` says a copy that differs from the pin's --, on the join that brings the version or
a later one.

Nothing blocks but the refusals of the commands, each saying the action missing and the roles that
hold it -- from 4.16.0 pinned, or no version that reads, on an act with areas, the areas too, the
first paths that give each, and for each product the roles by product that hold the action there,
or none. The rest is seen one way or another: a check reports -- `BR004`, on who approved: a `DEC`
accepted names in `approvers` somebody who holds `decide`, a `CHG` approved or past it somebody
who holds `join`, each for the repository or, from 4.16.0 pinned, or no version that reads, by
product on the areas of its file, read at the head and where it left the main line; `BR006`, on a
mandate withdrawn, a forecast moved or, from 4.15.0 pinned, or no version that reads, what it
waits for moved --, or the join shows it before merging: a classification confirmed and a `KI`
closed without a change, and, from 4.14.0 pinned, or no version that reads, first and apart, the
decisions a thread brings to `accepted` whose `approvers` names nobody who holds `join`. Taken by
a role that holds `decide` alone, they come in without a yes; whoever runs the join who does not
agree, or a review that finds substance on one, keeps that thread out until it is talked over.
`approvers` is declared, not proven, as `--who` is. Some acts are a convention nobody checks:
deleting an abandoned thread's branch; `.framework/work.yaml`, an adoption, an annotation, at the root or, from 4.16.0 pinned, or no version that reads, in a product's file, and from
that pin an `unregistered_reason` on a decision still `proposed` already on the main line, written on a
thread's or a parking branch instead of a join's; below 4.14.0 pinned, releasing somebody else's
claim; and, from 4.11.0, a mandate written `implemented` or a `KI` it repairs closed, on whatever
branch -- from 4.13.0 but a mandate written `implemented` with no line of its merge request on the
branch of the thread that claims it, which `join` names and asks whoever runs it about; one
written so on a parking branch, or at a join for a mandate no thread held, and a `KI` closed,
still rest on who writes them.

What the actions leave to say:
- **A decision, without `decide`**, is prepared: a `DEC` in `proposed`, its measures and
  alternatives in the body, deriving from the entry, on a parking branch. `join` shows it, and
  whoever runs the join accepts it on the join's branch with its cascade -- the entry moved,
  the documents it obliges; from 4.12.0 pinned, or no version that reads, the cascade written
  with the texts, before the review, and the acceptance after it -- or leaves it proposed, where
  the to-do lists it until a later join accepts it or another decision supersedes it. With
  `decide`, it is taken on the thread that holds the entry, taken whole: the `DEC` `accepted`,
  the entry closed on the branch, the cascade as effects, and the thread ready as any other.
- **A split, a question, dependencies or `affects` changed; the order and stages of `RMP`**:
  proposed as an effect, which the join applies; from 4.12.0 pinned, or no version that reads,
  the `delivery_stages` are no effect, written at the join on the answer to its question.
- **A `CHG` withdrawn** -- one that will never be carried out, `withdrawn`, naming in
  `withdrawn_by` the accepted `DEC` or the `CHG` that replaces or absorbs it -- or its
  `withdrawn_by` changed, at a join. Without `join`, a withdrawal is proposed as a `DEC`
  `proposed` deriving from the `CHG`, on a parking branch -- accepted, it is the `withdrawn_by`
  --, and a forecast on a parking line, as, from 4.15.0 pinned, or no version that reads, what it
  waits for. One a thread holds is withdrawn once the thread is released or joined, and one the
  thread carried out lands `implemented`, to be `rolled-back` if its work must go.
- **A `CHG` written `implemented`, a `KI` a change or a commit repaired closed**: by whoever holds
  the thread -- from 4.13.0 pinned, or no version that reads, not for a mandate with code to
  merge: whoever runs the join that brings its code in, on every forge, closing the `KI` it
  repairs, the thread writing the line of its merge request instead --; at a join, one no thread
  holds whose code is merged.
- **A substantive objection of the reviewer**: on a decision, whoever holds `decide` settles it;
  on one's own effect, whoever holds the thread fixes it or brings it to the join; at the join,
  whoever runs it.
