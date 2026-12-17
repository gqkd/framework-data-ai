## The tracker, where the project declares one

From 4.18.0 pinned on the main line, or no version that reads, where its `.framework/work.yaml`
declares `tracker`, the board it names is told what the framework's commands did
(`references/tracker.md`): `open --thread` and the steps of a join tell it themselves. What no
command knows, you run, each alone, after the step it follows:

```bash
python3 "$F/work.py" --root <documentation> tracker trust                    # once seen
python3 "$F/work.py" --root <documentation> tracker pending --who "<name>"   # at the start
python3 "$F/work.py" --root <documentation> tracker reserved --thread <thread> --ok --board <id>
python3 "$F/work.py" --root <documentation> tracker reserved --thread <thread> --error "<why>" --board <id>
python3 "$F/work.py" --root <documentation> tracker ready --thread <thread>   # pushed and ready
python3 "$F/work.py" --root <documentation> tracker join-review [--join <n>] --who "<name>"
python3 "$F/../../digest/scripts/digest.py" --root <documentation> --product <p> --plan-send
```

- **The address, confirmed on this machine.** The key goes only to the address this clone
  confirmed. Where a line says the main line declares the tracker at an address not yet confirmed
  here, or another than the one confirmed, show the person that address and ask whether it is
  their team's board; on their yes, `tracker trust`, then go on; on anything else, nothing is
  sent, and say so. A join that changes the address asks again: the copy of `ci/branches.yml`
  only reports such a change after it lands.
- **At the start**, after `list`: `tracker pending` gives, as JSON, the reservations the board
  asked for the person you work for -- a lead assigned them a thread, or they took it there --,
  each a `boardId`, a `thread` and `who`, checked by the command before you write them into a
  line; where the tracker names the person otherwise, its line says so and where to make the two
  agree -- tell the person. Take each, `open --thread <thread> --who "<name>"`, then `tracker reserved --ok` with the board the
  reservation came from; where `open` refuses, `tracker reserved --error` with the reason in plain
  words. The assignment on the board is the request: say in the answer which you took. Those
  asked for somebody else are not in the list, and wait for that person's session.
- **The plan**, `digest.py --plan-send` for each product the to-do has threads of: at the start,
  and after a join landed. A person who leads no board sends nothing, said in one line.
- **A thread pushed and ready** (*When the thread is done*): `tracker ready`.
- **A join**: `tracker join-review` before the reviser is launched on it (*The join*).

Every line beginning `tracker:` is the tracker's, on stderr: one that says something was not sent,
or could not be asked, is said to the person in a line of the answer, and the work goes on --
`sync_framework_plan sent without projectStart` is a plan sent, without the first day of the
project (`references/tracker.md`) --; the
tracker never stops it, and the next plan puts its board back in step. Do not call the tracker's
tools for these yourself, even where this harness has its server: the commands do. A thread of
the root or the platform taken in another clone, or before the tracker was declared, names no
board: `tracker ready` and `tracker reserved` then want `--product <folder>` for each product it
touches, which the to-do's areas say.
