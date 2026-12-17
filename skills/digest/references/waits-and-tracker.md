## 4b · Waits written by a command, and the tracker

From 4.18.0 pinned, or no version that reads, a wait may carry `ref`, a text the framework does
not read: the round of questions it waits on, as the project's commands name it. Below, `ref` is
an unknown key of a wait, refused as any other.

Two commands write one wait without the conversation, for the skill that takes questions to a
team outside the project (`consult`), which runs them on the person's yes:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/digest/scripts/digest.py" --root <project> --product <p> \
  --wait-add '{"what": ..., "owner": ..., "asked": "YYYY-MM-DD", "needed_by": "YYYY-MM-DD", "without": ..., "missing": ..., "blocks": [...], "ref": ...}'
python3 "${CLAUDE_PLUGIN_ROOT}/skills/digest/scripts/digest.py" --root <project> --product <p> \
  --wait-resolve <ref> [--date YYYY-MM-DD]
```

Each brings the store up to date from its remote first, checks the wait by the same rules as a
run of the digest, edits the `waits` block of the state file alone -- the rest of the file and
its comments as they were; where the text cannot be edited so it writes the block anew and says
that its comments were lost --, commits that state file and pushes it. Adding a wait already
there, the same values under the same `ref`, writes nothing; the same `ref` with other values is
refused, and so is a `resolved` given to `--wait-add`. Exit 0 done, 1 refused, 3 committed and
not pushed.

Where the main line's `.framework/work.yaml` declares a tracker (`src/framework_data_ai/tracker.py`), the
board of the product is sent its waits -- the whole list, resolved included -- after every run
that writes the workbook, after `--wait-add` and `--wait-resolve`, and with `--waits-send`; and
its plan with `--plan-send`, which `contribute` runs at its start and after a join that landed.
`--plan-json` prints that plan and writes nothing, the store not even brought up to date: the
threads to take and those open, the activities in order with the estimate of their size, the
milestones, the entries out of the threads with what they wait for, the arcs between them, and
the roadmap's increments by stage; from 4.21.0 pinned, or no version that reads, also
`projectStart`, `project.start`, asked once, which a tracker that refuses it receives once more
without (`references/tracker.md`). The threads of no product -- those of the root's register and
of the platform's, named `radice-` and `platform-` by the to-do -- have their own plan, for a board
that follows `radice` or `platform` as its product: `--product radice` or `--product platform`
gives the threads, those open, what waits and the arcs, with no estimate, milestone or roadmap.
Without `--product`, `--waits-send` goes to every product, and `--plan-send` to every product and
to the two homes that have threads. The tracker's lines go to stderr and never change the exit status; show the person
what they say, and for a round the tracker reports concluded (`to resolve in the digest`) propose
resolving its wait.

What the state file keeps out of anything sent stays out of what the tracker receives: an item
`excluded` goes with its identifier alone, no title and no activity, and a wait that blocks or
slows one is not sent at all, and its `what` is not the reason another item waits either; one
line says so. The hours worked day by day never leave. Run from a thread's worktree, which has no
`_meta/digest`, the script reads the store of the main checkout. A machine without the product's
state file cannot know what it excludes: it sends no waits and no plan -- one by identifiers
alone would take the board's titles, estimates and rows away until the next whole one --, and
says so; `--plan-json` still prints it, by identifiers alone. The plan of the root's or the
platform's threads is sent only where the state of every product is read.
