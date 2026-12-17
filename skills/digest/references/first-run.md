## 1 · The first run on a project

1. **The store.** Propose the private repository, named after the documentation repository
   with `-digest` at the end, and the account it goes under. On the person's yes, and only
   then, create it with `gh repo create <owner>/<name> --private`, and run:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT:?unset: point it at your framework-data-ai checkout}/skills/digest/scripts/digest.py" --root <project> --init-store <url>
   ```

   It clones the repository into `_meta/digest/` and adds that path to the project's
   `.gitignore`. Say that it did. Add one line to `_meta/README.md`, if the project has one:
   `digest/` holds what the person declared for the digest, kept in its own private
   repository.
2. **The inventory.** Run the script with `--inventory`, in the additive mode after the fetch
   and with `--who`, as in §2. With no state file every item of the product is unclassified.
3. **The classification**, as in §3. Items closed outside the release, which is most of the
   history, need `scope: out` and nothing else: propose that for all of them in one line and
   write it on one yes. Every item closed inside the release needs its size, its closing date
   and its hours, as `hours_before`; ask for them, all in one table.
4. **The release**: its name, the agreed delivery date and the first day of the project,
   `release.start`, from which the hours are rebuilt. From 4.21.0 pinned, or no version that
   reads, the first day of the project is also written as `project.start`: the same day, or an
   earlier one where the hours are rebuilt from a later day, with no hours for the days between.
   The plan the tracker receives starts the board there.
5. **The days before the baseline**, from the first day of the project: each one rebuilt in
   bulk, the hours on the product by theme and out of the perimeter, the hours outside it by
   category. A working day nobody worked is declared empty; a Saturday or a Sunday only when
   somebody worked. Theme by theme, these days add up to the `hours_before` of the items, and
   the script refuses until they do.
6. **The waits** already open, as in §4, and the order of the two lists: the items to do in
   the perimeter, then the items outside it. Propose an order: what is in progress first,
   then what unblocks the most. With stages in the roadmap, only the items in no stage are
   ordered here.
7. **The baseline:** `--baseline`. It freezes the state and prints a summary that is not
   sent. The first workbook is the next working day's.
