## Findings the project has examined and left standing

The two moves above are the cheap ways to make a finding disappear, and they are forbidden
for the same reason: the finding stops being reported and nothing records that anybody
decided anything. There is a third way, and it is the one to use, because it is the only one
that leaves the decision where the next person will find it.

`.framework/expected-findings.yaml`, at the project's root:

```yaml
require_all: false        # optional; `true` makes every unannotated warning an error, but those AN003 names
expected:
  - code: REG015
    path: OPEN.md
    reason: >
      why it stays, in enough words that somebody who was not here can weigh it.
    clears_when: >
      the event after which it can no longer stay. An event, never a date.
```

All four fields are required on every entry. A warning named here is still reported, in its
own group, with the reason and the condition printed under it, and the report says how many
warnings carry an annotation whether or not `require_all` is on. Nothing is hidden and
nothing is silenced: what changes is that the report can now tell a finding somebody ruled
on from a finding nobody has read.

From 4.16.0 pinned, or no version that reads, a product may keep its own beside it:
`products/<p>/expected-findings.yaml`, with `expected:` alone, ruling on what is under
`products/<p>/` and on the decisions whose `products:` names the product whose folder is
`p`, alone, outside `scope: platform`. Not on an initiative, not on `_meta/corpus/<p>/`: those stay at the root.
The root still covers everything, a product's paths included, so the split is optional and a
project that moves nothing validates as before; what moving buys is that a product's file
changes nothing of how the root or another product is judged. A row of a product's file on
anything that is not that product's is not applied, and is an `AN001` on that file saying
where it goes; a row on a decision no longer on the disk is an `AN001` as stale, in whichever
file. A pair written both at the root and, in its place, in a product's file is no finding:
the product's reason is the one printed; out of place, the root's is, and the `AN001` stays. `require_all` is the root's alone: written in a product's file it
stops the validator, as an unknown key does, and so does a product's file that does not
parse. Below 4.16.0 pinned nothing under `products/` is read as annotations.

Three things it will not let you do, and each is an `error`:

| | |
|---|---|
| `AN001` | an annotation matching no finding. The claim is about nothing, and a reason left standing for a finding that is gone reads as current. When the finding is repaired, the annotation goes with it. From 4.16.0 pinned, or no version that reads, also a row of `products/<p>/expected-findings.yaml` on what is not `p`'s, which is not applied. Reported on the file that carries the row |
| `AN002` | an annotation on a finding reported at `error`. An error that can be explained away in one project has stopped being an error. If the check is wrong the repair is in the framework, not in a paragraph here. Reported on the file that carries the row |
| `AN003` | a warning with no annotation, only where `require_all: true` says the list has to be complete. Not on `EXC001`-`EXC004` and `EXC007`, the upkeep of the exchange, a folder that differs on every machine: a list in a shared file cannot rule on them; since 4.12.0 not on `FW001` and `FW003`, which say which validator and which commit of the framework a machine runs, while `FW004` and `FW005`, the version or the pin line that is wrong, are the document's and count -- below 4.12.0 pinned that pin line is still an `FW003`, and counts as it did --; and from 4.12.0 pinned, or no version that reads, on a thread's or a parking branch, whose warnings the join counts, only on `EXC005` and `EXC006`, which can say an exposure on that machine the join never sees, and whose way out is the repair |

**You may propose an annotation. You do not write one on your own.** It is a decision about
what this repository accepts, with the same weight as `XP003: off` in `framework.yaml`, and
the two failure modes are the same: an annotation written to make a report go green is the
deletion of a finding with extra steps. Show the finding, say what you think it is, and let a
person write the reason. What you may do without asking is the opposite direction: when a
finding named in that file is gone, say so, because the entry is now `AN001` waiting to
happen.

`clears_when` is an event and not a date, in the same form as `trigger` on an open entry and
for the same reason: a date written on something undecided is read as a promise by whoever
finds it next.

**A decision that leaves something unregistered says why itself.** From 4.16.0 pinned, or no
version that reads, `REG014` is not annotated on a decision that is new or still `proposed`:
the decision carries `unregistered_reason`, a sentence beside `[unregistered]` in its
`leaves_open`, and `REG014` is not reported on it -- the message on a `proposed` one says so.
Writing the field on a `proposed` one that is annotated, the annotation goes in the same
change, or it is an `AN001`. On a `proposed` decision already on the main line the field is
a change of an immutable other than its `status`: in the additive mode whoever holds `join`
writes it, at a join -- taking the annotation away is still `administer`'s --, and the strict
profile gives it `AUT003` in the diff of a request.
An `accepted` decision is not touched: it keeps its annotation, `REG014` goes on being
reported on it and the annotation goes on covering it. Below 4.16.0 pinned the field is not
read, and the annotation is the way. The sentence is a person's, as an annotation is: propose
it, do not write it on your own.
