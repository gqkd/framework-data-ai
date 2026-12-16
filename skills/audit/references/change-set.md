## The change set and its contract

An operational context reports the declared mandate, not trusted approval. For an external
contribution, an approved CHG introduced only in that contribution cannot independently
authorize it. These legacy PR checks do not establish a trusted documentary base; state that
limit and use the project's review process. For the opt-in `strict-contribution` profile,
read `references/contributions.md`: it verifies an independent CI-selected documentary
base, exact path/artifact obligations and authenticated receipt witnesses. Use
`--profile strict-contribution` with `--trust-input` supplied by that trusted controller,
never reconstructed from the PR's own claims. Missing access or receipts blocks this
profile; do not substitute a legacy pass. Structural impact is not a semantic-preservation
proof and a reading report is not execution evidence.

A pull request is the one moment where the documents and the work are in the same place, and
until `PR001` to `PR004` existed nothing looked at them together. The framework has exactly
one authorization — a `CHG` at `status: approved` — and it was defended by people
remembering it.

```bash
git diff --name-only "origin/$BASE...$HEAD" > /tmp/changed.txt
python3 "${CLAUDE_PLUGIN_ROOT:?}/skills/audit/scripts/validate.py" --root <project> \
    --pr-text-file /tmp/pr.txt --changed-files /tmp/changed.txt --all
```

| | What it says |
|---|---|
| `PR001` | the change set cites no `CHG`, and carries no `no-chg: <reason>` line |
| `PR002` | it cites one that is not in this repository |
| `PR003` | it cites one that is `draft`, `rolled-back` or `withdrawn` |
| `PR004` | the `ICG` says the change touches architecture, data or risk, and the diff does not touch the artifact that owes an update |

`ci/PULL_REQUEST_TEMPLATE.md` and `ci/pull-request.yml` are the two files a project copies
in. They are not artifacts and carry no front matter, which is why they are not in
`templates/`.

**What none of them can check** is whether the change set stayed inside what the contract
said must not change. That is field 2 of the `CHG`, it is the most expensive gap in the
framework, and it is a reading. If you are asked whether a pull request is ready to merge,
run these, then read that field against the diff and say which of the two you did. The
plugin's `framework-data-ai:critic` does that reading: give it the diff, the `CHG` and the
absolute path of this framework, the parent of `references/`, and it says, item by item,
whether the change touches what must not move. Run the critic itself
here, not the reviser the preamble runs on your own work: the reviser fixes what the critic
finds, and a pull request somebody else wrote is not yours to fix. Say what it found, and
say so if it did not run;
the items it says it could not judge from the diff alone are not read, and are said as such.
An edge case it gives -- a rare case, with its conditions, whose damage can be undone --, from
4.17.0 pinned, or no version that reads, is said as one, not as a reason to stop the merge, and
proposed as the `KI` it would be, for whoever holds the change to write
(`references/preamble.md`, *An edge case is written down, not asked*); below, it is said as
substance.
If it says it left objections out, ask a new critic for a resumption with no corrections: the
diff, the `CHG`, the framework's path, its objections and the points it names. What is still
left out after that was not read, and is said as such.

The repair for `PR004` is not always the missing update. A classification can be wrong, and
then the `ICG` is what moves — but an `ICG` is `immutable`, so that is a new one that
supersedes it, not an edit. Propose, do not apply: which of the two is wrong is exactly the
question.
