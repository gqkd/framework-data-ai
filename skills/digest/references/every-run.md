## 2 · Every run

1. **The validator**, as in `references/preamble.md`. An error in a file the digest reads (a
   register, a `DEC`, a `CHG`, the `RMP`, a release of the product) stops the run: the
   workbook would repeat it. Report any other error and go on. The validator reads the
   checkout. Where the registers are the main line's (step 2) the script checks them itself:
   `--inventory` refuses, naming the file and the main line, when a front matter there does
   not parse, and the script refuses where the checkout declares the additive mode and pins
   4.12.0 or later, or no version that reads, and has no main line to read. Say why, and stop.
2. **The inventory.** `--inventory` prints what the skill needs and nothing it should guess:
   the period and its working days still without hours, the items new, changed, closed or
   vanished since the last digest with the closing day its commit proposes, the `DEC` that are
   another name for an entry they decided, the items the commits cite day by day with the
   commits beside them, the repositories it could not read, the open waits with their status,
   whether the milestones were ever declared, from 4.21.0 pinned, or no version that reads,
   whether the first day of the project is still to ask (`project_start`: ask it once, and
   write `project.start`), and whether the store is set up -- where the
   project pins 4.12.0 or later, or no version that reads, also whether it was brought up to
   date from its remote, fast-forward only, and why not: say it when it was not. Every run
   brings it up to date first, with whatever other clones pushed -- another product's state
   file, and this product's own and its snapshots --, and `--check` and the runs that write say
   it on stderr where they could not. In the additive mode, where the main line pins 4.12.0 or
   later, or no version that reads, the registers are the main line's: fetch first, as
   `contribute` does, with
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/audit/scripts/work.py" --root <project> list`, and pass
   `--who "<name>"`, the person's name asked as `contribute` asks it, never read from git. The
   work proposed for hours in the documents, in `worked_by_day`, is that person's alone: the
   commits of the threads they hold, from when they took them, and, on each join they opened --
   where the main line pins 4.16.0 or later, or no version that reads, possibly several --, its
   branch's own commits, never those of the threads it merged: a lock another person took on it
   with `join --widen` does not make that person its holder. The code repositories are read
   whole, every branch and everybody's commits. `threads` says which it read -- the first join in
   `join` and, from 4.16.0 pinned, each in `joins` --, or why none; without `--who` nothing is
   proposed from the documents, and a parking branch, which no claim names, is not read. The
   main line's history is nobody's work: it gives the day an item landed, the closing day
   proposed. Say the threads' work in the
   conversation, with its hours on the items the thread holds, and close nothing before the
   join that lands it -- the workbook is what is true on the main line. A thread or a join that
   landed since the last digest is read no more, nor a thread released or a join abandoned:
   ask in the conversation for the hours worked on them after the last digest. A change in
   `mentioned` is an item of the digest of its folder's product: name it, without hours; the
   workbook lists it apart, under «Di altri prodotti», with the title its own product's state
   file confirmed for it, once that product's digest has classified it without excluding it;
   where it says `not_printed`, say why -- excluded by either state file, not classified yet
   by its own product's digest, which is where it is classified, or that product's state file
   not reading, which `--check` refuses. Where it was an item here and is among the vanished,
   it is `gone` here, with that reason.
3. **Propose, then write.** One compact table: each new or changed item with the theme, scope,
   size, title and description proposed, each item closed with its proposed closing date,
   where each new item goes in its list (at the end, unless the person says otherwise; with
   stages, only for an item in none of them), and every other change to the state file. A
   change in no increment of a roadmap in stages is worth naming: its increment is assigned
   through `cycle`, since this skill writes no artifact. Write nothing before the person agrees or corrects.
4. **Ask** the questions of §4, all of them in one message.
5. **Write the state file**, then `--check`. Fix what it reports in the state file, never by
   loosening a sentence to get past it.
6. **Render**: the same command with no mode, and `--copy-to` the folder the person opens
   files from, so the snapshot stays the original and the copy is the one to send:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/digest/scripts/digest.py" --root <project> --product <p> --copy-to <folder>
   ```

   Show what the script printed: the lines of "A che punto siamo", what changed since the
   last workbook (items closed, new, split, re-estimated, out of or into the perimeter), and
   the path of the copy as a link the person can open.
