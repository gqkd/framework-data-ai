## Running it

```bash
python3 "${CLAUDE_PLUGIN_ROOT:?unset: point it at your framework-data-ai checkout}/skills/audit/scripts/validate.py" --root <project> --json
```

`python3`, not `python`: the script's shebang already says `python3`, and on most systems
`python` alone is not on PATH at all. `${CLAUDE_PLUGIN_ROOT}` is set for you when this runs
as an installed plugin and unset when you are working inside a checkout of the framework
itself, which is exactly where the skill gets tested. The `:?` is what makes that second
case say so. Without it the path collapses to `/skills/audit/scripts/validate.py` and the
shell reports `command not found`, which names neither of the two things that went wrong.

`--root` is the project being checked, not the framework. `--json` when you are going to
process the output, plain when a person is going to read it. Four more flags matter:

- `--emit-index` regenerates `decisions/INDEX.md`, `TRACEABILITY.md`, each
  `products/<p>/product.index.yaml`, and the `§5` region inside the root `OPEN.md`
- `--list-checks` prints the catalog with the severity in force
- `--delivery <folder>`, from the plugin's 4.17.0, prints only the findings on one delivery
  folder of the exchange, `in-arrivo/<ID>/`, and on the exchange as a whole: what a launched
  code session runs before it delivers
- `--all`, from the plugin's 4.20.0: as text, the warnings of one code past three are printed
  as one group -- the code, how many, the first three in full --; `--all` prints every one.
  Errors and notes are always whole, and `--json` and the exit code do not change

Three more supply a context the repository does not contain, and without them the checks
that need it stay quiet: `--pr-text` and `--pr-text-file` for what a change set says it is
doing, `--changed-files` for the paths it touches. See *The change set and its contract*.

The known issues to read again, from 4.22.0 pinned, or no version that reads: the `KI` open or
parked whose `checked_on` is missing, or older than 90 days. No finding: a proposal to the
person, which you show beside the report.

```bash
python3 "$F/todo.py" --root <project> --reread          # --json for the same as JSON
```

`$F` is the folder of the validator. It reads the registers where the to-do reads them -- in the
additive mode the main line, where the to-do already lists them; outside it the working tree,
with no `.framework/work.yaml` and no repository needed. Those never checked come first, then
the oldest check; ten shown, the rest counted. What to do with one: *Fix directly, or propose*,
`REG022`.

If `--root` is not obvious, ask. Running it against the wrong directory produces a clean
report, and a clean report on the wrong repository is worse than an error.
