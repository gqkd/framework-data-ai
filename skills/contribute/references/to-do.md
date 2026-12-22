## What there is to do

```bash
python3 "$F/work.py" --root <documentation> list      # fetches: the to-do reads what the clone has
python3 "$F/todo.py" --root <documentation> --to-read # 4.24.0: anything of the site to read?
<the line it printed after `to read:`>                # consult.py poll, alone, only on `to read`
python3 "$F/todo.py" --root <documentation> --who "<name>"   # --product <folder>, below
```

**The answers of the teams outside the project** (the plugin's 4.24.0, where the main line
declares `.framework/consult.yaml`): the to-do reads them by itself, the owner's choice, with no
gesture where a harness can spare one. `todo.py --to-read` says offline, in one line, whether
there is anything to read -- a round waiting on a team, a team that declares `proposals`. On
`nothing to read`, go on to the to-do. On `to read: ...: <line>`, run that line, `consult.py
poll`, alone and as printed, with its absolute paths: no `cd`, `&&`, variable or other option
around it -- then the to-do, which shows that reading. The gesture, by harness: in Claude Code
none where the person's settings hold the rule `allow` of `references/workstation.md`, otherwise
the permission it asks -- under the sandbox without the entry of `excludedCommands` for
`consult.py` it stays inside, where the site does not answer: not read, and never a line to
paste --; in Codex, whose sandbox has no network, the way out of it the person
approves in the window -- never «don't ask again»; in pi none for that form, asked for any other,
and where pi runs with no interface it is stopped. A refusal, a stop or no answer leaves the
reading before: say it in one line and go on -- the to-do shows that reading with its time --,
never retry it another way. Where the to-do says a team is not read: never `trust` before `show`
-- `consult.py show` prints every command of the team as it would run, you show it to the person,
and `trust` only on their yes, the one way of `consult` --; not set up, `consult.py setup` is the
person's to give. `poll` tells the tracker nothing and writes only `poll.json` in the clone's own
folder; the start of a session and a `todo.py` run by hand never read the site, and show the last
reading with its time.

Where the person named the product they work on -- or several --, run the to-do with
`--product <folder>`, once for each, the folder of `products/`: the to-do of those products
alone, the root's and the platform's threads among them where their `products:` names one of
them or every product, and one line counting the threads of the others with their products. The
join's state and the joins open stay the whole repository's. Without a product named, the whole
to-do; ask for it whole when the person wants to see the rest.

Show, in this order: the threads to take, those with a decision marked as such, each with its
notes -- a mandate that shares a code prefix with another, so that opening one makes the other
wait, or one with no code prefixes -- and the known issues a mandate repairs; the threads open,
in whose hands and whether ready -- from 4.13.0 pinned, or no version that reads, a hotfix's
parking branch ready is not landed by that: a join brings it in only once its code is merged,
which the to-do does not ask the forge, so a join it suggests for that branch alone may bring
nothing in; from 4.14.0 pinned, or no version that reads, a mandate's with the thread that holds a
decision its code rests on, which it lands with --; what waits after a thread or after the join;
what waits in a circle, each for another of the same circle, which is never to do until somebody
takes a `depends_on` off: say it as a thing to correct, not as work that waits;
the changes to approve at a join; the entries with no anchors, out of the threads until somebody
anchors them at a join -- from 4.11.0 pinned every entry with no `affects`, an exception the join
clears --; the effects waiting, per document; what a join brought and nobody has read; the
branches without claims, abandoned; from 4.12.0 the hotfixes approved, which are no thread to take
-- from 4.13.0 each with the name of its parking branch and whether it is open: whoever launches
its code opens it, and it is the claim (*The hotfix*); from 4.22.0 pinned, or no version that
reads, the known issues to read again, never checked or not for 90 days, a proposal and no
work: a reading that finds one still true writes today's `checked_on`, and `measured_at` where
it read the code, on a thread's or a parking branch as a state, not an effect -- a repaired one
is closed, as `REG022` says.
From 4.16.0 pinned on the main line, or no version that reads, the to-do also shows the joins
open side by side (*The join*, *Joins side by side*), under *Joins open*: each with its branch,
who opened it, since when, its areas -- `every area` for the single lock -- and the threads it
merged; one whose branch the remote no longer has with the line that lets its locks go; and,
beside a thread or a parking branch ready, where it stands: `in ricongiungimento-<n>`, where that
join merged it, or `after ricongiungimento-<n>`, with who opened it, where a join open holds an
area it forecasts -- it waits for that join to land, or enters it before that join's review has
spent a pass, `join --join <n> --who "<name>" <thread>` by whoever runs that join, which the
to-do gives only in the clone that has that join's branch, since another clone does not see what
the join merged before `--finish` pushes it --; with neither, `join` would open a new join for it.
The join's state is by area, a line for each under `Join:`, and what waits after a join names
the joins, or the areas, that release it; a hotfix approved has beside it the areas of its
`CHG`. `list` says the same joins, the branch of each with its `locks:`. Recommend a join by
area, to whoever holds `join` on it: say which areas, and which threads it lands.
Recommend one thread, and say why: the oldest decision first when the person holds `decide`,
otherwise the thread whose work unblocks the most -- the to-do, with `--who`, says beside each
thread to take whether it is theirs. Taking a thread wants an action of the main line's roles
(`references/additive.md`, *Who may do what*), which `open --thread` asks and the to-do names: a
thread with a decision `decide`, with the roles that hold it beside; a mandate's -- from 4.11.0
pinned, `mandate:` in the to-do -- `implement`; any other `write`. From 4.16.0 pinned, or no
version that reads, the action is held for the repository or by product, by a role of
`product_roles`, on the products of the thread's elements, which the to-do gives beside it as
its areas: whoever holds it on alpha alone takes a thread whose elements are all alpha's
(`references/additive.md`, *Roles by product*); a parking branch wants `write` for the
repository. Whoever does not hold
`decide` prepares a decision without taking it: a `DEC` in `proposed`, with the measures and the
alternatives in its body, on a parking branch; at the join whoever runs it accepts it, and the
entry closes, or leaves it proposed.

The threads are computed, never drawn: do not propose to move an element from one thread to
another, or to take part of one -- the one exception, from 4.14.0 pinned, or no version that
reads, an open decision a launch waits for, decided alone in its thread, the others of the thread
tied to it only by an anchor left (*A decision the launch waits for*). What holds a thread
together is the anchors its elements forecast in `affects`; if that is wrong, the repair is the
anchor -- the finest section the work touches, a section inside another named `<id>-<rest>`
(`references/additive.md`) --, on an entry written as an effect, on an approved `CHG` by
whoever runs a join, proposed on a parking line. From 4.11.0 pinned an approved `CHG` is a thread
alone, and what makes it wait for another is the code prefixes of its block in the contribution
policy, which whoever runs a join narrows there.
