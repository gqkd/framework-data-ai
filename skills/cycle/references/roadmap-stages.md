## Step 5b · The stages of the roadmap

This skill keeps the order of delivery in `RMP.md`: the `delivery_stages` and the
`increments` of its front matter, which the daily digest draws its Gantt from. The template
says what each field means; what follows is when to touch them.

- **At the opening of every cycle**, read them back to the person in one compact view:
  the stages in their sequence, the increments of each with their state, and under each
  increment what composes it, open and closed. Ask whether the sequence still holds. An
  increment with nothing under it is worth zero hours in the digest's estimate: name the
  ones in the stages that come next, and propose breaking them down, into the `OD` and `KI`
  they require and into `CHG` in draft.
- **When a change of the cycle is written**, it names its increment itself (Step 4). Only a
  change written before the roadmap had `increments:` goes in that increment's `changes`.
- **When every component of an increment is closed**, propose `state: delivered`. `RMP004`
  reports an increment marked delivered with work still open.
- **The first time**, on a roadmap that has no `delivery_stages` yet:
  1. If its body already orders the increments, in a table of phases or in prose, propose
     the two maps from it, and quote the lines each stage and each dependency comes from.
     Ids of stages are short lowercase slugs: a phase called «0b» becomes `t0b`.
  2. List the existing changes, decisions and issues that no increment can be read from,
     in one table, with the increment you propose for each and an empty cell where you
     cannot tell. The person fills the table; do not infer what the documents do not say.
  3. Say what the digest will show the day after: increments that were estimated with a
     size of their own become the sum of what composes them, so one with nothing under it
     leaves the estimate, and the expected delivery moves earlier with no work done.
  4. Write the maps on the person's confirmation, and run the validator: `RMP001`-`RMP005`
     report what does not agree.

  In the additive mode, where the project pins 4.12.0 or later, or no version that reads, a
  thread writes no stage, so the first time is a join's: it asks whoever runs it whether to
  set them up, when a thread or a parking branch brings a change to a roadmap without them,
  and follows these four steps on its branch (`contribute`, the join).

Every change to `RMP.md` is a change to a living document: the person rereads it and
attests it, as for any other (`LC006`). That is the reason to touch the stages at the pace
of the cycles, and not every day. In the additive mode it is a pending effect, and the stages
change at a join; where the project pins 4.12.0 or later, or no version that reads, a thread
or a parking line does not touch the `delivery_stages`, nor asks whether their sequence still
holds: the join asks whoever runs it, when a branch it lands brings a new increment or an
effect on that roadmap, and one that leaves the roadmaps as they were asks nothing
(`contribute`, the join). The rest of this step -- the increments, their breaking down, `state:
delivered` -- stays on the branch: what it changes in `RMP.md` as pending effects, the entries
and the changes it creates written on the branch.
