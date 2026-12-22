# The tracker a project declares

From 4.18.0 pinned, or no version that reads (`TRACKER_SINCE` in `validate.py`), a project, in any
mode, may follow its work on a board outside the repository -- threads as tasks, the
joins, the waits on people outside the team, the questionnaires sent to them, the plan -- and the
framework's commands tell that board what they did. The framework names no tracker: any server
that offers the tools below, as *How the commands speak to it* says, is one.

## The declaration

In `.framework/work.yaml`, on the main line:

```yaml
tracker:
  url: https://tracker.example/api/mcp
```

- **Read from the main line the command reads** -- `origin/main`, or `work.py`'s `--remote` and
  `--main` --, as the roles are, never from the working tree: a branch cannot point the commands
  at an address of its choosing. It is written at a join, as every line of
  `work.yaml`, by whoever holds `administer`; the copy of `ci/branches.yml` reports, after it
  lands, a change by anybody else -- it does not refuse it.
- **Each person confirms the address on their machine.** The key goes only to the address this
  clone confirmed, kept in `trust.json` in the clone's own folder (`<git common dir>/
  framework-data-ai/`): an address at the main line that is not that one sends nothing, and its
  line names it. `contribute` shows the address to the person and, on their yes, runs `work.py
  tracker trust`. A join that changes the address asks each person again; a key once sent is not
  taken back.
- **`url` is the only key.** `https`, or `http` to the machine itself, which is how the tests run
  a fake one. Anything else, no `url`, or a `tracker` that is not a mapping is a `WK004`: the
  commands tell nothing. Another key is a `WK001`. Below 4.18.0 pinned the whole key is a
  `WK001`, and nothing is sent.
- **The key is each person's**, in the environment variable `FRAMEWORK_TRACKER_KEY` of their
  machine, never in a file of the repository. The name is the framework's: a committed file that
  named the variable to read could make a command send any secret of the person's environment
  to any address. The code session a launch starts does not inherit it (`exchange.py`,
  `DROPPED_ENV`): it tells the tracker nothing, and a command it ran would tell it as the person.

## How the commands speak to it

The server speaks the Model Context Protocol over HTTP, and takes what the client sends: a `POST`
to `url` with the key as a `Bearer` and `Accept: application/json`, a JSON-RPC 2.0 array of at
most twenty calls of the method `tools/call`, each with the tool's `name` and `arguments`, with
no `initialize` and no session; it answers with the array of results. A refusal is a result
with `isError`; an argument the server does not know is refused. An answer that redirects is not
followed, since the request carries the key: it is said as the call not sent. The request names
the client, `User-Agent: framework-data-ai/<version>` (4.18.2): a proxy in front of a server may
refuse Python's default name before the server sees the request. A refusal in plain text, a
proxy's, is said with the start of what it says, so that the line shows whose it is.
`src/framework_data_ai/tracker.py` is the client every command uses.

**The commands call it, not the model.** A command knows what it did and what to send; a model
told to relay it can forget, can retype a long payload wrong, and does not see what a command the
person pasted in a terminal printed. Where the harness also has the tracker's server among its
tools, the session does not call the framework's tools below itself: the commands do. The person
may use the board for anything else.

**It never changes a command's outcome.** It speaks after the command has done its own work. A
tracker that does not answer or refuses, a key not set, an address refused, a product no board
follows, are each a line on stderr -- never stdout, which `--json` readers parse -- beginning with
`tracker:`; a tracker not declared, or declared below 4.18.0 pinned, is silence, but for `work.py
tracker`, which says it. The exit status is the command's own. Every call can be repeated without harm, and the tracker only moves forward: the next plan
puts a board that missed a call back in step -- but for a join whose `landed` was lost, which a
lead of the board approves by hand.

**The first day of the project (4.21.0).** From 4.21.0 pinned, or no version that reads, the plan
carries `projectStart`, `YYYY-MM-DD`, the first day of the project: `project.start` of the
product's state file, asked once and moved by no release; with several products, each board its
own. It is never guessed from `release.start`, the first day whose hours the digest counts, later
than the project's where the digest came to a project already under way. A machine without the
state file, a state file without `project.start` -- `--inventory` says it is to ask --, and the
plans of the root's and the platform's threads leave it out, and the board chooses its own first
day. A tracker that does not know an argument refuses the
whole call, so a tracker that does not take `projectStart` yet would lose the plan: one that
refuses the plan with it, answering -- an error of the protocol, `isError`, an HTTP 4xx --, gets it
once more without, and the one line is `sync_framework_plan sent without projectStart`, not a
"not sent". After no answer, or a failure of the server's (5xx), it is not sent again: the first
may have arrived. What a tracker does with a plan without `projectStart` is its own; the next
plan sent with it says the date again.

## The tools, when, and who sends them

| Tool | Arguments | When | Sent by |
|---|---|---|---|
| `get_framework_board` | `repo`, `product` | before the others, once per product and command: the board that follows the product, and whether the person is one of its leads; none, and nothing is sent | every command that tells |
| `framework_thread_taken` | `boardId`, `thread`, `who`, `branch`, `effects`, `needs`, `nodes`, `title` | a thread taken | `work.py open --thread` |
| `framework_thread_ready` | `boardId`, `thread` | the thread pushed and ready for a join | `work.py tracker ready`, by `contribute` |
| `framework_pending_reservations` | `repo`, `mine: true` | at the start of `contribute`: the reservations the board asked for the person whose key it is | `work.py tracker pending` |
| `framework_reservation_result` | `boardId`, `thread`, `ok`, `branch` or `error` | one of them done or refused | `work.py tracker reserved`, by `contribute` |
| `framework_join` | `join`, `repo`, `state`, `threads`, `who` | a join opened (`open`), its review starting (`review`), landed (`landed`), abandoned (`abandoned`); the threads it merged, the parking branches left out | `work.py join`, `join --from` (`open`); `join --drop` (the join left `abandoned`, its resume `open`); `join --merge` and `join --close` (`landed`, once the main line holds the join, whatever the step said after); `join --abandon`; `work.py tracker join-review`, by `contribute` |
| `sync_framework_plan` | `boardId`, the plan; from 4.21.0 pinned, or no version that reads, `projectStart` | after a join landed, and at the start of `contribute` | `digest.py --plan-send` |
| `sync_framework_waits` | `boardId`, `waits` | a wait written, changed or resolved: the whole list, the resolved ones too | `digest.py` |
| `sync_questionnaires` | `boardId`, `questionnaires` | a round of questions published, followed, summed up, its answers closed | `consult.py` |

- **The to-do's reading tells nothing.** `consult.py poll` (the plugin's 4.24.0), which reads the
  teams' sites for the to-do, tells the tracker nothing: `sync_questionnaires` goes with the steps
  of `consult` that publish, follow -- `status` among them, as before --, sum up and close.
- **The products.** A thread goes to the board of the product its name starts with -- a thread
  is named after its first element's home --; one of the root or the platform to the boards of
  the products it touches, which `open` keeps in the clone for `tracker ready` and `reserved`;
  taken elsewhere, they want `--product`. A join names the repository, not a board: it may touch
  several.
- **The leads' tools** -- the plan, the waits, the questionnaires -- are sent only by a person
  `get_framework_board` says is one of the board's leads; for anybody else they are left out,
  said in one line: the next lead who works sends them. A join, which names no board, is sent by
  whoever runs it, and refused, in its line, where that person leads none of the boards.
- **The reservations are each person's own.** The tracker gives, with `mine: true`, only those
  asked for the owner of the key. `tracker pending --who <them>` gives each with a thread named as
  the to-do names threads and a board id of letters, digits and `-_.:`, three keys alone, `who`
  the name given -- what the tracker says is written into a command line, so anything else is left
  out, and said. Where the tracker names the person otherwise, the line says so and where the two
  should agree: on the board, the name it links to the framework's people, which a lead of the
  board changes; or the name in `work.yaml`, if that one is wrong. The session runs each, `work.py open
  --thread <thread> --who <them>`, with the worktree on their machine, then `tracker reserved`;
  one `open` refuses is answered with `--error` and the reason in plain words. Those asked for
  somebody else wait on the board for that person's session.

## What leaves, and what never does

- **Leaves**: the threads, who holds them and their branches, the elements by their id and their
  title, the to-do, the estimates and the milestones, the first day of the project, the joins,
  the waits -- what is waited, of
  whom, since when and until when, what it blocks or slows -- and the state of the
  questionnaires.
- **Never leaves**: the hours somebody worked, day by day; the person's key; anything else of the
  digest's private store.
- **An item the digest keeps out of anything sent** -- `excluded` in its state -- leaves by its id
  alone: no title, no row among the activities; a wait that blocks or slows it is not sent, since
  what it says would tell it. A command that cannot read that state -- no digest store on the
  machine, a product without its state file -- sends the element by its id alone as well: a
  title once on a board is not taken back. The plan is the exception: without the state it is not
  sent at all, since one by ids alone would take the board's titles and estimates away until the
  next whole one; the plan of the root or the platform, without the state of every product.
  From a thread's worktree the digest reads the store of the main checkout. It reads the store as
  the machine holds it; the digest is what brings it up to date.

## Under the Bash sandbox

A command that calls the tracker reaches the network, and the sandbox reaches only what the
person's settings let through: the tracker's host in `sandbox.network.allowedDomains`,
recommended (`references/workstation.md`), keeps the command in the sandbox and lets it reach
that host alone. The framework does not write the person's settings: where the host is not let
through, the calls fail, each said in its line, and nothing else changes. `work.py doctor` says
whether it is.
