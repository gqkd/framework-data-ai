# The workstation: what a person needs to work with the framework

What a machine needs before a person writes documentation or code with the framework, the
hooks the plugin brings into every session, and the rules on where an agent may write. Read
it once per machine, and again when the plugin's version changes: the hooks follow the plugin,
and the version a project pins decides whether the hook at the start of a session says the to-do
and, where a version brought a new rule -- the threads of 4.11.0, a code in a heading --, which
one the to-do and the validator apply (`validate.rules_hold`).

## What to install

A harness, at least one, with the framework in it. From the plugin's 4.23.0 the framework knows
which one a session runs in -- by the signs the harness puts in its commands, or the person's
declaration -- and does what that one can hold (`hooks/harness.py`): Claude Code all of it, Codex
all but the messages between sessions, pi the documentation and no launch of a code session; one
it does not recognise is given the most prudent profile, with no launch and no critic.

- **Claude Code**, with the framework installed as a plugin at the version the project pins in
  `framework.yaml` at the root of the documentation or a later one, the latest release best --
  from the plugin of 4.19.0, at most one minor version ahead of the pin, since a plugin carries
  the rules of its own minor version and of the one before: further ahead, adopt a recent version
  or use the plugin at the tag pinned --: the hook at the start of a session says where it stands. The README says how to install it and how to
  update it: from a release's tag, in a checkout of its own. Not from the folder where the
  framework is developed, read in place: each of its edits reaches every session that reads it,
  and the code session `exchange.py code` launches, which loads the same folder with
  `--plugin-dir`, in the middle of its run -- a guard changed under a launch. `work.py doctor`
  says it, from the plugin's 4.16.1. The symlink into `~/.claude/skills/` the README also describes brings the skills and
  not the hooks: no guard. Tested with Claude Code 2.1.310 on Linux, the hook at the start of a
  session with 2.1.317, the launch of a code session with 2.1.319 and 2.1.321 on Linux under
  WSL2; the earliest version that works is not known. Where the project pins 4.13.0 or later,
  or no version that reads, its command line, `claude` on the PATH, is a requirement to
  implement: every code session is launched with it (*The code session*, below), and the
  desktop app or an editor's extension alone does not bring it -- from Codex too, where the code
  session is Claude Code's all the same.
- **Codex**, from the plugin's 4.23.0, with the framework as a plugin of Codex's, its hooks trusted
  and the person's configuration set once (*Codex*, below). Tried with Codex 0.150.1 and 0.179.0
  on Linux under WSL2.
- **pi**, from the plugin's 4.23.0, for the documentation alone, with the framework as a package of
  pi's (*pi*, below). Tried with pi 1.5.2 on Linux under WSL2.
- **Python 3** with the framework's dependencies, from the framework's directory:
  `python3 -m pip install -r requirements.txt -c constraints.txt`. The write guard runs as
  `python3 -I` and needs nothing else: with no `python3` on the PATH the hook fails, and a
  hook that fails lets every write through, which only the last check below notices. The
  scripts of the skills need PyYAML and the rest. In Codex, Python 3.11 or later: `exchange.py
  code` and `doctor` read Codex's configuration with its `tomllib`, and without it the launch
  refuses where Codex's `config.toml` is there.
- **`bubblewrap` and `socat`**, on Linux and WSL2, for whoever implements: from the plugin's
  4.22.2 the code session runs only under the Bash sandbox the launch passes, which needs them
  there (*The code session*, below): without them `--launch` and `--resume` refuse, and
  `work.py doctor` says them missing.
- **git**, with worktrees: `work.py open` creates one beside the documentation repository for every
  work it opens. Where the project pins 4.17.0 or later, or no version that reads, for whoever runs
  a join in the additive mode, git 2.36 or later: a whole pass of a join's review reads what the
  join writes, and of a thread whose holder holds `join` on its areas the commits after its last
  pass, with `git log -p --remerge-diff`; a git before 2.36 does not run it, and the pass reads the
  diff of the whole join, as before (`contribute`, *What a whole pass reads*). Ubuntu 22.04 ships
  2.34.
- **`gh`**, where the project's workflows or a skill open pull requests -- from 4.13.0 the
  documentation session opens the merge request of the code with it, on GitHub -- and, where
  the project pins 4.13.0 or later, or no version that reads, for whoever runs a join in the
  additive mode, who holds `join`, logged in: on GitHub a join reads with it the
  merge request of each thread with a change, and merges its code, and reads where the code of
  a hotfix was merged. Without it, or without access, `join` says so with the remedy and opens
  and merges nothing; run again with the line it prints, it lands the others, and those threads
  and parking branches wait for a later join.

## The folders

The documentation repository, the code repositories and the exchange sit side by side in one
parent folder:

```text
<parent>/
  <documentation>/      the repository with .framework/
  <code>/               each code repository of the project
  <documentation>--<slug>/   the worktrees work.py open creates
  _scambio/             the exchange between sessions
```

That parent folder is the **working folder**: the documentation repository and every
repository beside it. The exchange is `_scambio` beside the repositories, so that
`exchange: ../_scambio` in `.framework/sessions.yaml` names the same place from every
repository and every worktree, on every machine; a project that declares another name
leaves the code sessions a person opens, which read no `sessions.yaml`, without it, unless
every person adds it to `allowed_dirs` -- the one `exchange.py code` launches writes its own
folder in the exchange wherever it is, which the launch gives its guard, from the plugin's
4.16.0, and is given no `allowed_dirs` on the exchange.

**One project per parent folder.** A second repository with `.framework/` goes into another
parent folder: two projects would share `_scambio`, where each element has a folder named by
its identifier, and the `CHG-021` of one would land on the `CHG-021` of the other. Every
repository in the parent folder is under the guard, those that have nothing to do with the
project included.

**The temporary folders.** The framework's commands make folders in the system's temporary folder
-- a worktree detached to run the validator on a branch, the files of a commit -- and remove each
when they are done with it; one interrupted leaves them. From the plugin's 4.16.1 each is named
`framework-data-ai-<what>-<process>-<random>`, and the commands that write already -- `work.py` but
for `doctor`, `list`, `check` and `status`, and `migrate.py` with `--adopt` or `--apply` -- remove at their
start those a day old whose process has ended, a worktree one held removed first by `git worktree
remove --force` on that worktree alone, which leaves every other record of its repository as it is;
never those of `join-commits`, the diffs a join leaves for its review, nor a link, nor another
user's, and never in the code session `exchange.py code` launches. The commands that only read --
`validate.py`, `todo.py` and with it the hook at the start of a session, `digest.py`, `doctor`,
`list`, `check` -- remove nothing. Those an older plugin left -- `check-*`, `join-*`,
`join-commits-*`, `framework-adopt-*`, `framework-migrate-*`, `framework-contribution-*`, and among
the `tmp*` that any program in Python makes those of a snapshot or of `migrate.py` -- carry no name
the sweep reads, and are removed by hand, with no command of the framework running: in the
documentation repository after, `git worktree prune --dry-run --verbose` says what `git worktree
prune` would drop -- every worktree whose folder is gone, not only the framework's --, before it is
run.

You work under one name: the one `--who` takes, among the `people` of `.framework/work.yaml`.

## The hooks the plugin brings

**The write guard** (`hooks/guard.py`, a `PreToolUse` hook on Write, Edit and NotebookEdit,
and from the plugin's 4.14.0 on Bash, where it judges the commands of the code session
`exchange.py code` launched alone). In a session started inside the working folder it lets an
agent write:

- in the repository the session started in, and in that repository's worktrees, the main
  checkout among them -- read from their files, from the plugin's 4.16.0, not asked of git: a
  main checkout is a folder whose `.git` is a folder, not a link, with no `commondir`; a worktree
  is a folder whose `.git` file points at `<main>/.git/worktrees/<name>`, and that entry points
  back at it. A `.git` of any other shape is the folder alone, and a `.git` or an entry of
  `.git/worktrees/` rewritten widens nothing;
- in the exchange: `_scambio` beside the repository, and the place `.framework/sessions.yaml`
  declares, for the repository that declares it, as committed on the branch the session works
  on; each only when it is a folder beside the repository that is not a repository itself,
  links followed;
- in what Claude Code itself keeps for a session: its scratchpad, in the temporary folder;
  and under `~/.claude` or `CLAUDE_CONFIG_DIR`, the memory of its project -- named after the
  main checkout, which the worktrees share -- and the plans, a folder Claude Code shares among
  all projects. A memory moved with `autoMemoryDirectory`, and the memory of subagents
  (`agent-memory`), go into `allowed_dirs`. Outside Claude Code, from the plugin's 4.23.0, the
  session's own folder in their place (*Codex* and *pi*, below);
- in the folders of the plugin option `allowed_dirs`, absolute or relative to the parent
  folder: Claude Code asks for it when the plugin is enabled, and `/config` changes it. It is
  the way out for a write meant to land elsewhere, a folder of deliverables for instance.
  Outside Claude Code, from the plugin's 4.23.0, the folders of `FRAMEWORK_DATA_AI_ALLOWED_DIRS`
  in its place (*Codex*, below).

Never, for any session, in a repository's git folder, compared without regard to case --
`.GIT/config` on a file system that ignores it --; nor, from the plugin's 4.16.0, in
`.claude/skills/` or `.claude/rules/`, which Claude Code loads as instructions, outside the
session's repository and its worktrees.

Anything else it stops, and tells the agent to ask the person. It grants nothing: a write it
lets through outside the session's folder, in the exchange for one, still needs Claude
Code's own permission, which `/add-dir` or a permission rule gives. It runs in subagents too, and
before every call whatever the permission mode. Outside the working folder it does nothing at
all, and neither does it in a session started in the parent folder itself, which is no
repository: start sessions in a repository.

The code session `exchange.py code` launches, from the plugin's 4.16.0, it holds wherever it
started, from what the launch gives it alone: beside its mark, the launch puts in its
environment its worktree, its folder in the exchange and the person's `allowed_dirs` it grants,
absolute, without those that are, hold or sit inside the main checkout of the code repository, the
documentation or one of its worktrees, the exchange, Claude Code's folder, Codex's folder --
`CODEX_HOME`, `~/.codex` without it, from the plugin's 4.23.0 --, the framework's state folder or
the plugin's checkout -- the launch names those it leaves out. With Write, Edit and
NotebookEdit that session writes there and in its scratchpad, and nowhere else: not Claude Code's
memory nor its plans -- what it would keep goes in the evidence of its delivery --, not the main
checkout of the code repository, not a file a link brings into its worktree, which is read and
never written, never anything in a folder named `.claude` nor `CLAUDE.md`, `CLAUDE.local.md`,
`AGENTS.md` or `.mcp.json`, at any depth; with the mark and without those folders, nothing. The guard runs no git
for it.

It judges Write, Edit and NotebookEdit; of Bash, only the commands of the launched code session,
and of those only a read that writes a file through an option (*What the copy of the brief rests
on*, below), reading the line as written, and, from the plugin's 4.16.0, a command written with
what the shell expands before it runs -- `$'...'`, `$"..."`, brace expansion outside quotes --,
which it does not read and asks to be written again: not a denied action, and no stop on its own. Any other command run through Bash, or a tool of an
MCP server that writes files, writes wherever the operating system lets it. The limit for Bash
is the rule below, which an agent follows and nothing enforces; the sandbox Claude Code
offers for Bash is what can enforce it.

**The versions, and the to-do, at the start of a session** (`hooks/session_start.py`, a
`SessionStart` hook). In a project of the framework -- a `framework.yaml` with a
`framework_version:` line, or `.framework/work.yaml`, above the folder the session started in; a
`framework.yaml` of another tool, with no such line, leaves it silent; from the plugin's 4.16.0,
only where the folder's repository is a main checkout, or a true worktree of one that is itself
the framework's, read from the files as the write guard reads them, and never in the code session
`exchange.py code` launches -- it puts in the session's
context, from 4.12.0, three versions: the plugin's, from its `plugin.json`; the latest release,
the highest `v<x>.<y>.<z>` tag where the plugin comes from, read with `git ls-remote --tags`, with
no terminal and git's and ssh's prompts turned off -- a credential helper of another system, as
Git Credential Manager from Windows under WSL, may still open a window for a private source with
no password in its URL; from the plugin's 4.23.0 the user and the token of an http or https
source's URL go to git through a credential helper of the start's own, and a user with no password
through git's configuration from its environment, never among the arguments of a process; a
source whose URL has a query or a fragment is not read --,
from the plugin's 4.16.0 with no hook and no fsmonitor, as every git the hook runs itself, and,
given a URL, in the data folder, git climbing to no repository above it, so that no repository's
configuration says what it runs; at most once a day whether the read succeeds or not, the day and the last answer kept in the plugin's
data folder (`CLAUDE_PLUGIN_DATA`) -- when it cannot be read it says so and uses the last answer
kept --; and the one the project pins. The mode and
the pin are read as the to-do reads them: from the main line's `.framework/work.yaml` and, in the
mode, its `framework.yaml`; from the checkout's where the main line does not read, and the
checkout's pin outside the mode. From the plugin's 4.20.0 the pin is a version where the line
holds three numbers and nothing after them but a comment, as the validator and every script read
it (`src/framework_data_ai/pin.py`): up to 4.19.x the hook took the three numbers a value began
with, so `4.19.0-rc1` was 4.19.0 for the hook and no version for the validator. A value that does
not read so is no version that reads -- every rule of the plugin holds --, and the line of the
versions says what is written and that it is read so. A plugin older than the latest release is said first, and older
than the pin more strongly, since there the problems are certain: the agent tells the person and
asks them to accept going on with it or to update first, an answer recorded nowhere, which is a
fact of their machine. It asks when the session starts, and on a resumption, a `/clear`, a
compaction or a fork puts the versions back without asking. Where Claude Code says nobody attends
the session -- `CLAUDE_CODE_SESSION_ATTENDED` is `0` under `claude -p`, seen with 2.1.317 and not
in its documentation --, nobody is asked: the agent says it at the top of its final answer. Where
that variable is missing or says anything else, the session counts as attended, and the person is
asked. The evaluations' runners, which run `claude -p`, do not turn it off: where the plugin is
installed as a plugin, and not through the symlink alone, the line of the versions is in their
sessions as in anybody's. The commands it gives, for the person
to run, follow the way the plugin was installed, read from Claude Code's
`known_marketplaces.json` and from where the plugin's files are: from a marketplace added by URL,
`claude plugin marketplace update` and `claude plugin update`; from a local folder that is a git
checkout, read in place, `git fetch --tags` and `git checkout v<latest>` there where it follows
no branch -- at a tag, as recommended, or at another commit --, from the plugin's 4.16.1, and `git
pull` where it follows a branch; from one that is not, as
from a URL; with `--plugin-dir`, none. Then a new session or `/reload-plugins`.

In a project in the additive mode, read as above, whose pin is the version that brought the mode
or a later one -- or none --, it also runs `skills/audit/scripts/todo.py --summary` and puts its
lines in the session's context: the threads open and who has them, the threads to take, whether a
join is needed, the effects waiting by document. In another project of the framework it says the
versions alone, and outside one nothing. The whole to-do is
`python3 <framework>/skills/audit/scripts/todo.py --root <documentation>`; where the hook could
not compute it -- the scripts' dependencies missing, no main line in the clone -- it says so in
one line, with the reason. The summary is computed by the plugin's `todo.py`; a `<framework>`
checkout at another version may compute the whole to-do differently.

**The review witness** (`hooks/witness.py`, from the plugin's 4.19.0: `PostToolUse` of `Agent` and
of `SubagentHandback`, `PreToolUse` of `SubagentHandback`, `SubagentStop` and `Stop`; from the
plugin's 4.20.0 `PreToolUse` of `Agent` too). That the
critic ran was said by the reviser alone, the agent whose work it checks, in a log it writes
itself; the witness keeps it outside the model. Every launch of `framework-data-ai:critic`, of
`framework-data-ai:reviser`, or of an agent whose prompt names `agents/critic.md` -- the fallback
of the preamble -- is a line of a log in the framework's state folder, the one `exchange.py` keeps
its launches in, one file per session: `revisioni/<session_id>.jsonl`, outside every repository
and outside what the launched code session may write. A launch that finished in the foreground is
a pass finished; one in the background is a pass running until that agent hands back its report or
stops. It refuses no launch -- a harness may launch every subagent in the background, and a refusal
would leave the critic unlaunched --, and holds that nobody answers before their critic:
- a reviser about to hand back its answer, or to stop, while a critic it launched is still running
  is sent back to wait for the report; one with no pass of its own finished, whose first line does
  not begin with `nessun critico` -- the sign `agents/reviser.md` has it write, with the reason,
  when it legitimately launched none --, is sent back to launch it or to say why. The first once
  per critic it waits for, the second once per reviser, so that none is shut in a loop;
- a session about to answer while a critic or a reviser it launched in the background is still
  running is sent back once per agent to wait for the report -- the case of `claude -p`, where the
  session ended before its reviser: a turn more, not a hold, since its next end goes through;
- whoever launched a reviser, or a critic, in the foreground reads with the result a line that
  nobody's model wrote: how many passes of the critic finished for that reviser, and, with none,
  that its answer is not a reviewed one;
- from the plugin's 4.20.0 the start of each of those launches is a line of the log too, `start`,
  written before the agent runs, with the hour: of a reviser in the foreground nothing else is
  written until it ends, and from its start `work.py status` says it running, for how many
  minutes, with the passes of the critic finished for it. The start refuses nothing and prints
  nothing; a launch that never came back -- refused, interrupted -- stays a start with no end,
  which `status` says running, with its hour.

A launch seen twice -- two copies of the plugin -- counts once, by its `tool_use_id`. Where the
log cannot be written it says so on stderr and stops nobody, since an empty log would read as a
reviser with no pass; an input it cannot read, or an error of its own, lets everything through. It
runs no git and no network and reads nothing of the repository, with the standard library alone,
isolated (`python3 -I`): up to five short processes for each launch of an agent -- its start,
the launch, the handback before and after, the stop --, twice as many with two copies of the
plugin, and one at the end of each turn. Nothing removes the files of `revisioni/`: one per session, a few lines
each, they are kept. It does not check that the critic's text has its fixed shape, whose closing line
has no fixed words. It holds at every pin, as the guard does: it is a tool, not a rule of a
document, and it changes the outcome of no check of the validator. Outside Claude Code the same
log is written, from the plugin's 4.23.0, by `critic.py`, the script that launches the critic as
a process (*Codex* and *pi*, below).

**Updating the plugin changes the sessions of the working folder** -- as the README says, then
a new session or `/reload-plugins` -- whatever version a project pins and with no `--adopt`: the
guard follows the plugin. A session started with
`claude --plugin-dir <checkout>` has the hooks of that checkout instead.

## The code session

Where the project pins 4.13.0 or later, or no version that reads, nobody opens Claude in a code
repository: a documentation session launches every code session with `exchange.py code`, on the
brief of an approved change, answers it and brings its delivery in
(`references/contributions.md`, *The code session, launched*). Below 4.13.0 pinned the code
session is opened by hand, as before. To implement, a machine needs, besides what is above:

- **the exchange declared**, `exchange: ../_scambio` in `.framework/sessions.yaml`: the brief
  waits there and the delivery comes back there. It is the project's, committed: in the additive
  mode whoever runs a join writes it there, and outside it the documentation session proposes
  it;
- **`claude`, the command line of Claude Code**, on the PATH (*What to install*, above);
- **a session of Claude Code, or of Codex in its TUI**, from the plugin's 4.23.0 (*Codex*,
  below): from pi or in a harness the framework does not recognise nothing is launched, and
  under `codex exec` nothing while Codex's sandbox is on;
- **Linux, macOS or WSL**: on Windows outside WSL `code` refuses, since it watches the code
  session's process with POSIX calls, and there asking whether a process runs ends it. Tried on
  Linux under WSL2; macOS not yet;
- **the person's subscription, and no other way to the model.** The launch takes out of the code
  session's environment `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL` and the
  `CLAUDE_CODE_USE_BEDROCK`, `_VERTEX` and `_FOUNDRY` that choose a cloud, and stops it at its
  start, on `account`, when its first event says its credential comes from elsewhere. Claude Code
  reads the same variables from the `env` block of its settings too, where no environment
  reaches them and the first event names none of them but the key -- tried with 2.1.319: a
  cloud, an address or a token set there still read as the subscription --, and `apiKeyHelper`
  from the same files. Where one of them sets a provider, an address, a key, a token or an
  `apiKeyHelper`, `--launch` and `--resume` refuse, saying the file, the line and the name, never
  the value, and the first call says so ahead. The files are the organisation's managed settings
  (`/etc/claude-code/managed-settings.json`, on macOS under `/Library/Application
  Support/ClaudeCode/`), the person's `~/.claude/settings.json` -- under `CLAUDE_CONFIG_DIR` where
  that is set --, and the worktree's `.claude/settings.json` and `.claude/settings.local.json`,
  which the code repository may commit. A `CLAUDE_CODE_USE_*` set to a value that turns it off is
  no provider. Whoever uses another provider for other work keeps it out of those files on the
  machine where they implement; managed settings that set one are above anything the launch can
  pass, and leave that machine without the launch.

Whoever runs a join in the additive mode, who holds `join`, needs `gh` as well, logged in,
where the code is on GitHub (*What to install*, above); on another forge, whoever runs the join
merges a thread's code there, at the join's first step, and says that it is merged, and
says too whether a hotfix's code, merged by the project's own way, is.

`work.py doctor` checks them (*How to check a machine*, below): `claude` on the PATH, a `todo`
when it is missing; the exchange declared, a `todo` outside the additive mode and, in it, for
whoever `--who` names among those who may run the join that declares it; `gh` on the PATH and an
access its files declare -- `hosts.yml` in its configuration folder, or a token in `GH_TOKEN`,
`GITHUB_TOKEN` or `GH_ENTERPRISE_TOKEN` --, a `todo` in the additive mode for those who hold
`join`, read without the network, so that whether the access holds is what `gh` says when the join
uses it; the `merge_method` declared, as a note; and whether the launch leaves the sandbox
(below).

What else the launch does on the machine, as the trial of 4.13.0 saw it:

- the code session loads the plugin the command runs from, with `--plugin-dir`, whatever the
  scope it is installed in, so that the write guard holds it: a copy named
  `framework-data-ai@inline`, which does not receive the value given to `allowed_dirs` for the
  plugin installed: from the plugin's 4.16.0 the launch gives its guard the value of the person's
  `~/.claude/settings.json` in a variable of its own, filtered, and no longer as the plugin's
  option;
- the code session runs in a session of its own: a documentation session closed while it works
  -- tried with one under `claude -p` --, it goes on to its stop, which is written in the launch
  file, and any documentation session of the machine resumes it;
- the output of each run waits in `~/.local/state/framework-data-ai/uscite/`, under
  `XDG_STATE_HOME` where that is set, the person's alone, until its stop is written: not in
  `$TMPDIR`, which a sandbox moves and a restart empties;
- from the plugin's 4.14.0, the copy of each launch's brief, with the state the launch is decided
  from, waits beside them, in `~/.local/state/framework-data-ai/brief/`
  (`references/contributions.md`, *The copy of the brief, out of the code session's reach*):
  neither the guard nor the recommended sandbox opens it to the code session, as long as the
  sandbox's `allowWrite` does not cover it, or a folder above it -- from the plugin's 4.16.0 the
  launch gives the code session none of the person's `allowed_dirs` that does, and before it as
  long as they did not either;
- every git command `code` runs, and every one it prints for the code session's worktree and
  the code repository, carries `-c core.hooksPath=/dev/null -c core.fsmonitor=false -c
  protocol.ext.allow=never` -- the last from the plugin's 4.16.0 --, a diff `--no-ext-diff
  --no-textconv` too, and from the plugin's 4.24.0 `-c filter.<driver>.clean=` with `smudge`,
  `process` and `required=false` for each content filter the configuration names but git-lfs's
  own -- a driver whose name holds more than letters, digits, `.`, `_` and `-` refused --,
  `status` and a diff of the worktree `--ignore-submodules=all`, a merge `-c
  submodule.<name>.ignore=all` for each name of `.gitmodules`, the step of a rebase concluded
  with `-c commit.status=false`, and the git it runs a `PATH` without its empty and relative
  entries and those inside the worktree or the code repository, where git looks up git-lfs: run
  outside the sandbox, it would otherwise run a hook, an fsmonitor or a filter -- `python -m`
  importing a file the code session wrote, a repository it nested in its worktree with filters
  of its own, a `git-lfs` it left there -- in its repository, or a remote's command, with the
  person's whole access; and from the plugin's 4.16.0 none runs there before the repository's
  `.git` is read from its files as its own folder, with its `config.worktree` as the first call
  found it. From the plugin's 4.14.0 the write guard stops Write and Edit in a repository's git
  folder, for every session;
- before the plugin's 4.22.2 an `allow` rule in the person's own settings added to what the
  launch grants; from it the code session loads none of the person's settings, and an `allow`
  rule of the worktree's does. From the plugin's 4.17.0 the launch itself grants
  `git commit -F <folder>/.messaggio-commit`, whole, with the message in that file of the delivery
  folder, and the git commands the guard stops are said below: with them, whatever an `allow` rule
  says. A hook not the framework's that stops a write of the code session -- from 4.22.2 the
  worktree's or the organisation's -- is said apart, at its stop.

**Nothing stops the code session physically.** What it may do without asking is a list it
follows, and a rule of Bash is no security boundary, by Claude Code's own documentation: nothing
in the framework keeps it from a commit or a push. The boundary on the code is the code tool's
-- the branch protection of the forge, on GitHub a rule that wants a merge request, which the
project sets as it protects the branches of the documentation --, and the code arrives by a
merge request. The framework adds no stop of its own, and no fallback.

## The Bash sandbox, recommended

Recommended in this version and not required, for the sessions a person opens; the code session
`code` launches has its own, which the launch passes (below). No tool of the framework writes it:
each person puts it in their own settings, `~/.claude/settings.json` -- not the documentation
repository's
`.claude/settings.local.json`, which is not committed, and so a thread's worktree, where the
sessions of a thread start, does not have it --, and `work.py doctor` says whether the settings
files declare it. The exchange is the one folder outside the repository it has to open,
written as an absolute path, since a relative one is not documented to resolve against the
project:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "filesystem": { "allowWrite": ["/absolute/path/to/<parent>/_scambio"] },
    "network": { "allowedDomains": ["<the tracker's host>"] },
    "excludedCommands": [
      "python3 *work.py* reserve *",
      "python3 *work.py* renumber *",
      "python3 *exchange.py* code *",
      "python3 *consult.py* *"
    ]
  },
  "permissions": { "disableBypassPermissionsMode": "disable" }
}
```

`allowUnsandboxedCommands: false` stops a command the sandbox blocked from being retried outside
it; `failIfUnavailable: true` stops a session whose sandbox cannot start from running Bash with
none, which is what happens on Linux and WSL2 without `bubblewrap` and `socat`;
`disableBypassPermissionsMode` takes away the mode that answers every question yes. `/sandbox`
in a session shows whether it is active and what it is missing.

From 4.18.0, two entries for what a project declares, each only where the project uses it.
`network.allowedDomains` holds the host of the tracker of `.framework/work.yaml` -- the host
alone, `tracker.example.com`, as the address gives it --, so that the framework's commands tell it
from inside the sandbox: the command stays in, and reaches that host and no other. The fourth
entry of `excludedCommands`, `python3 *consult.py* *`, lets every step of `consult` out: they run
the commands of a team's site in its checkout, outside the repository, which the sandbox does not
let them write. Let out, those commands have the person's whole access, their tokens included;
what guards them is the confirmation of the team's commands on this machine (`consult.py show`
and `consult.py trust`), asked again whenever they change, and the permission each call asks.
Without the entry each step is a line the person pastes.

From the plugin's 4.24.0 one rule `allow`, for the to-do's reading alone: `consult.py poll`, which
`contribute` runs before the to-do wherever `todo.py --to-read` finds something to read
(`skills/contribute/references/to-do.md`). The owner chose the to-do that reads the teams'
answers by itself, with no gesture where one can be spared: with the rule the team's scripts run
at each such to-do with the person's whole access, unasked, guarded by `trust` alone, which
covers the lines of `consult.yaml` and not what they run. The rule is the line `--to-read` prints,
written whole, in `permissions.allow` of the person's settings:

```json
{
  "permissions": {
    "allow": [
      "Bash(python3 /absolute/path/to/<plugin>/skills/consult/scripts/consult.py --root /absolute/path/to/<documentation> poll)"
    ]
  }
}
```

With no `*`, which Claude Code reads in a rule as any text: `Bash(python3 *consult.py* poll)`
would grant `consult.py --root <documentation> publish --team <t> --product <p> --id poll` too,
unasked. So the rule names one call: the plugin's folder, which an update may move, and the
checkout the to-do runs in -- a thread's worktree is another; there, and after an update until
the rule is written again from the line `--to-read` prints, the reading asks the permission, as
every step of `consult` does without the rule. A path that holds `*`, `?` or `[` has no rule. The
fourth entry of `excludedCommands` lets it out of the sandbox already; without that entry `poll`
stays inside, where the site does not answer, and unlike the other steps it is never a line to
paste: the to-do says the site was not read, and `work.py doctor` names the entry. By Claude
Code's documentation a rule with no `*` matches that command alone; the rule beside the entry of
`excludedCommands` is read so, not tried.

`excludedCommands`, from 4.12.0, lets two commands out of the sandbox: the reservation of a
number and the renumbering, which reserves one first, so that writing an identifier needs no
line pasted by the person. By Claude Code's documentation an entry is matched on the text of
the call, with the syntax of a `Bash(...)` rule, where a `*` stands for any text -- the plugin's
path included, whatever it is on the machine --; the call has to be that command alone, since a
`cd`, a redirect or a `$(...)` keeps the whole of it inside, so the agent runs it with the
absolute path written out, not through a shell variable, and nothing around it. A command let
out has the person's whole access, and asks for permission as any other: `reserve` fetches and
pushes one tag, `id/<ID>`; `renumber` does the same, then writes and commits in the worktree it
runs in. The match is on the text alone, so any `python3` call whose text holds `work.py` and
then ` reserve ` or ` renumber ` is let out as well: what guards those calls is that prompt,
which is to be answered on the command it shows. Every other command stays inside, and its
pushes and fetches are the person's. Where the entries are missing, or the sandbox stops a
command anyway, the skill gives the line to paste, as before. `work.py doctor` says whether the
settings files hold both.

From 4.13.0 a third, `python3 *exchange.py* code *`, lets out every call of the code session's
launch (*The code session*, above). Its first call fetches and creates the code session's
worktree beside the code repository, in the parent folder, where the sandbox does not let Bash
write -- with `--join-base` it joins the base there too --; `--launch` and `--resume` start the
code session, which as the child of a command in the sandbox would stay in it, and could not
write its own worktree. Let out, it has the person's whole access and asks for permission as
any other. The rule an `--allow` carries and the answer of a `--reply` are files, so that no
quote, `$(...)` or heredoc of a commit enters the call, which has to be the command alone. What
the documentation session runs around it stays inside, and under the sandbox is the person's to
run, as the push and the fetch of a thread are: the push of the code session's branch, the
preparation the brief names, joining a branch with its remote or keeping the remote, each `git
rebase --continue` and the commit that concludes a merge of the base, the regeneration of the
generated files -- each writes in the code session's worktree, outside the session's folder, or
reaches the network. `work.py doctor` says whether the settings files hold it. Where they do not,
each call of `code` is a line the skill gives the person to paste in a terminal of theirs, and
from the plugin's 4.23.0 that line begins `FRAMEWORK_DATA_AI_HARNESS=claude-code python3 ...`:
a terminal carries no harness's sign, and where it has none `code` launches nothing
(`hooks/harness.py`), so the line declares the harness the skill runs in, for the person to
paste by their own gesture. A call the session runs itself carries no declaration: the entry
matches the command alone, and Claude Code's sign is in it already.

**Apart from the person's own Claude Code**, from the plugin's 4.22.2. The code session loads
none of the person's settings: `--setting-sources project,local`, the worktree's two files, which
`code` holds to the base, and the organisation's, which nothing leaves out. So none of the
person's plugins, skills, hooks, allow rules, agents, output style, `CLAUDE.md` or rules of their
own folder, nor the plugins `CLAUDE_CODE_PLUGIN_DIRS` names: of the `CLAUDE_*` variables of its
environment the launch passes only those it needs -- `CLAUDE_CONFIG_DIR`, the login of
`claude setup-token`, the organisation's settings named elsewhere than the system's folder, the
certificates and the proxy of the organisation's network -- and two that only limit or watch it,
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` and `CLAUDE_CODE_ENABLE_TELEMETRY`; every other is
dropped. No MCP server and no claude.ai
connector: `--strict-mcp-config` with no configuration, `ENABLE_CLAUDEAI_MCP_SERVERS=false` and
`disableClaudeAiConnectors`, together -- which of the three cuts the connectors was not tried
apart --, the worktree's `.mcp.json` too. No auto memory, by `autoMemoryEnabled: false` and
`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`; the guard stops a write in Claude Code's memory as before.
This plugin by `--plugin-dir`, Claude Code's built-in ones, and those the worktree's settings
enable, the project's. Denied besides `SendMessage` and `ListAgents`, by name, the tools that
reach outside the worktree or outlive the run -- `RemoteTrigger`, `PushNotification`,
`CronCreate`, `CronDelete`, `CronList`, `ScheduleWakeup`, `Workflow`, `Monitor`, `PublishPlugin`,
`SavePlugin`, `ShareOnboardingGuide`, `ReportFindings`, `McpTaskCheck`, `ExitWorktree` -- and
those of the web, `WebSearch`, `WebFetch` and the agent `web-fetch` (`Agent(web-fetch)`); every
other agent runs under the same rules. The settings the launch passes, after the worktree's: the
sandbox, the three keys above and `autoAllowBashIfSandboxed: false`, and the hosts the worktree's
settings allow and deny (`sandbox.network.allowedDomains` and `deniedDomains`), the code
repository's own, which `code` holds to the base: the launch passes them itself, since Claude
Code ignores the network of a folder's `.claude` files while nobody trusted the folder, and nobody
trusted the worktree. With the organisation's, those are the hosts its commands reach -- never the
person's. A host the code's tests need is declared in the code repository's
`.claude/settings.json`, `sandbox.network.allowedDomains`, committed on the base of the branch.
Then
`crossSessionInbound: refuse`; `disableBypassPermissionsMode: "disable"`; `EnterWorktree` denied,
the witness that Claude Code took them -- a first event that still lists it, or lists no tools,
stops the run at its start; and of the person's settings only the rules that deny or ask and the
paths their sandbox denies reading (`sandbox.filesystem.denyRead`), each entry a string, which can
only take away. Their model passes by `--model`, which comes before a model the worktree's
settings name too. Nothing else of theirs: not the effort, the language or the attribution of
commits, and never their allow rules, hooks, `env`, plugins or the rest of their sandbox, its
hosts among it.

The code session opens its sandbox in the folder it starts
in, its worktree: there Bash writes the worktree, of the shared `.git` what a commit needs --
under `worktrees/` the worktree's own folder, where its index is, not the others' --, `$TMPDIR`
and the delivery folder the launch adds, and not the main checkout
of the code repository, where the files the launch links are only read. With the recommended
configuration the trial of 7/12 found `git add` and `git commit` succeeding in the worktree, and
its `.git` file, another folder under `.git/worktrees/`, `git config --local` and
`.claude/settings.local.json` closed.
With the default `autoAllowBashIfSandboxed`, a command in the sandbox runs without asking -- in
the trial every Bash did, `git commit` included --: the launch passes
`sandbox.autoAllowBashIfSandboxed: false`, so that a command outside what it grants is denied,
and is a stop. A step of network that sandbox stops is a command that fails: the code session
says it, and the documentation session gives the person the command, without retrying it outside.

**What the copy of the brief rests on**, from the plugin's 4.14.0. The copy, its state and the code
repository's configuration are out of the code session's reach only with the sandbox on,
`allowUnsandboxedCommands: false` and `failIfUnavailable: true`, and as long as `allowWrite` does
not cover the state folder -- nor, before the plugin's 4.16.0, which leaves them out at the launch,
the person's `allowed_dirs`. Without the sandbox, where a
command it blocks is retried outside, or where a sandbox that cannot start leaves Bash with none, a
`test:` the launch grants runs the code the code session writes with the person's whole access, and
that code can write the copy. The first call of each launch says so, as a fact, where the settings
the code session reads do not declare the three, and `--launch` and `--resume` say it again while
they do not -- from the plugin's 4.17.0 once per launch, again only where the keys missing
changed. From the plugin's 4.22.2 the launch passes the three itself, after the worktree's
settings, whose other sandbox keys apply as Claude Code reads them -- their hosts the launch
passes itself -- but for their `excludedCommands`, which Claude Code's own text says it ignores
under `allowUnsandboxedCommands: false` passed this way, not tried: only the organisation's can
weaken the three, and only then is it said. The first event says whether the sandbox is on, and
whether the launch's settings were taken: off where the launch expects it, or the witness of the
settings still listed, the run is stopped at its start, a `fine` that says why. On Linux and WSL2
without `bubblewrap` and `socat` the sandbox cannot start, and `--launch` and `--resume` refuse
before starting anything. Even with the sandbox, what
the person runs outside it in the code session's worktree runs what the branch holds, the code
session's lines included -- the `prepare:` of a new launch on the same branch, say --, as a `test:`
without the sandbox would; the hooks there are off. The reads that write a file through an option,
which the rules the launch grants would let through -- git's `--output`, the validator's
`--emit-index` under any prefix it takes --, the write guard stops in the launched code session,
from the plugin's 4.14.0 a hook on Bash too, which in every other session returns in the shell,
before Python starts; it reads the line as the shell splits it, quotes and backslashes taken off,
and an option a variable, an alias or `eval` builds it does not see. The launch also passes rules
that deny them, a second layer which alone was not tried. A stop says such a command apart, and
proposes no rule. From the plugin's 4.17.0 it stops too every command whose output the shell
sends to a file -- `>`, `>>`, `&>`, `>&<file>`, at the head of the command too, inside `$(...)`, a
backtick or the quoted command of `bash -c` --, but to `/dev/null` or a descriptor, `2>&1`:
Claude Code checks the target of a redirection against the rules of `Edit`, which the launch
grants whole; the validator with a word the shell builds as it runs, `$` or a backtick; a commit
while a merge or a rebase is in progress in the worktree, read from its git folder without git:
the launch grants the commit, `git commit -F <folder>/.messaggio-commit`, and the commit of such a
step stays the documentation session's, a stop as before; every git command but `status`,
`diff`, `log`, `show`, `add` and `commit` -- an alias, which the guard cannot tell from git's own,
among them --, an option of git's before its command (`-c`, `--config-env`, `-C`, `--git-dir`,
`--work-tree`), a `GIT_...=` on the line and `--continue` with no step in progress; and a commit
that rewrites the one before, passes by the hooks or has git read a file outside the worktree and
the folder in the exchange -- `--amend`, `--no-verify`, `-n`, `-F`, `-t` or `--pathspec-from-file`
elsewhere, or not named in full, a word the shell builds as it runs, which may become an option.
`code` proposes no rule for git beyond those the launch grants. After a stop `account`, the resume may
take another Claude Code of the person's, `--claude <executable> --claude-config <folder>`: the
documentation session gives it on the person's yes, and it runs, as `code` does, outside the
sandbox by the third entry of `excludedCommands`; `code` refuses one that lies, or whose settings
lie, where the code session writes, or may -- the worktree, the exchange, the code repository and
its worktrees' folders, a folder the launch grants, a temporary folder of the system --, or whose
settings take the code session off the subscription or differ from those the launch checked on
`sandbox`, `permissions`, `hooks`, `disableAllHooks`, `env`, `apiKeyHelper` or `enabledPlugins` --
which executable it is, the person chooses.
The guard stops, besides, the launched code session's Write and Edit on what Claude Code reads at
its next run -- from the plugin's 4.16.0 anything in a folder named `.claude`, its skills, rules,
agents and commands with its settings, and `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, `.mcp.json`
--, and `code` compares the files Claude Code loads from the worktree by their names, which the code session's shell can
write without the recommended sandbox -- under it, the trial of 7/12 found
`.claude/settings.local.json` closed, the rest untried --: from the plugin's 4.16.0 the worktree's
two settings files whole, every file under a `.claude` folder -- but in the `.cc-writes` right
under one, Claude Code's probe of the file system, unless the settings name it --, every
`CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md` and `.mcp.json` outside `.git`, `node_modules` and the
folders beginning with a dot, and the files of the worktree those settings and `.mcp.json` name, kept at the first call out of the code session's reach. One written, removed or changed
between two commands of the launch is an alarm at `--launch`, at `--resume` and at a first call
made again, naming the files and the keys; the next first call, a new launch, puts the two
settings files back whole to the version of the base the branch stands on, or sets one aside where
the base has none, says so and goes on, and takes the rest as it finds it, once you have looked at
what the alarm named -- a `.claude` that is a link, or no folder, set aside first. A preparation of
the brief, or a change of yours, that writes there between two runs is not told from the code
session's: it costs a new launch, and a change the project's `.claude/` needs is made on the base.
The framework's variables, `FRAMEWORK_DATA_AI_*`, in the `env` of those settings are refused
always. The sandbox weaker in the organisation's settings, which alone come after the
launch's, is only said, as a fact -- before the plugin's 4.22.2, in your own settings or the
project's as the base has it too.

What it lets Bash write, by Claude Code's documentation: the folder the session started in and what
is below it, `$TMPDIR`, the directories added with `--add-dir` or
`permissions.additionalDirectories`, those in `allowWrite`, and the shared `.git` of the repository
a worktree belongs to, but for its `hooks/` and `config` -- with the recommended configuration,
the trial of 7/12 found, under `.git/worktrees/` the worktree's own folder alone, and
`git config --local` closed --: by that, a commit in a thread's worktree succeeds, where the plan of this version had assumed it would not. What it does not let through,
with this configuration and no network allowed: `work.py open` and `join`, which create a worktree
beside the repository, in the parent folder; a push and a fetch -- `work.py list`, `sync`,
`release`, `delegate`, `revoke` and the steps of `join` that reach the remote, from 4.16.0 pinned
on the join's branch, or no version that reads, `join --drop` among them, which builds the join
again in a worktree beside the repository, then abandons the one open and opens the one built,
and from 4.16.0 pinned on the main line, or no version that reads, `join --widen <area>`, which
takes the lock of an area on the remote --, which need the
network or, for a remote on disk, a folder outside the repository. Those are the person's to run,
and the `contribute` skill says so rather than retrying them; `reserve` and `renumber` are let out,
above. `--join <n>`, which says which join a step is for where more than one is open, changes
none of this: a step is the person's, or the agent's, with it as without it; nor does what
4.16.0 pinned on the main line adds to two of them, `join --finish` deleting in its push the locks
of the areas the join does not write, and `join --abandon` of a join whose branch is gone from the
remote pushing the tag that keeps this clone's tip. `work.py check`
reaches no remote: it writes in the worktree, in `$TMPDIR` and in the shared `.git`, so by the
same documentation it passes, and the agent runs it. `work.py meetings` reaches no
remote either; it writes in `$TMPDIR` while it reads the threads, and its cards in the folder
`--out` names: given one the sandbox lets Bash write -- `$TMPDIR` or a folder below it --, it
passes too. From 4.16.0 pinned on the join's branch, or no version that reads, with no `--out` it
writes them in the join's worktree, `_filoni/ricongiungimento-<n>/incontri/`, the folder the
session of the join started in, so it passes as well. **Part of this was tried with 4.13.0**,
on Claude Code 2.1.319 on Linux under WSL2, with `bubblewrap` and `socat` installed: a write of
the session's Bash outside its folder, in the code session's worktree beside the code
repository, fails with `Read-only file system` -- a file
created, the preparation, a commit, a ref updated after a push --; the network fails as a
command that fails, naming the host, not as a permission denied; and the entry
`python3 *exchange.py* code *` lets that command out, with the network and writes in the
worktree. The rest -- the two commands of 4.12.0 let out, a commit in a thread's worktree,
`check` and `meetings` -- is still what the documentation says, and the sandbox stays
recommended for the sessions a person opens: requiring it is for a later version. The code
session's, from the plugin's 4.22.2, is the launch's.

## Codex

From the plugin's 4.23.0 the framework runs in Codex: its skills, the write guard, the start, the
witness, the critic and, from the TUI, the launch of a code session. Tried with Codex 0.150.1
and 0.179.0 on Linux under WSL2. What it does not have: messages between sessions, so no bell
after a join, and the launch from `codex exec` while Codex's sandbox is on.

**Installing.** As a plugin of Codex's, from a release's tag -- `codex plugin marketplace add
<owner>/framework-data-ai --ref v<N>`, or `codex plugin marketplace add <checkout>` for a checkout
of its own at the tag, never the folder where the framework is developed -- then `codex plugin
add framework-data-ai@<marketplace>`, enabled for the person: enabled for a project, it holds only
in the projects Codex trusts. Codex reads `.codex-plugin/plugin.json`, which names the skills and
the hooks of `hooks/codex.json`, and copies the plugin whole into its cache, a folder per version
under `CODEX_HOME`. Once, in the person's `config.toml` (`CODEX_HOME`, `~/.codex` without it):

```toml
approval_policy = "on-request"
sandbox_mode = "workspace-write"

[shell_environment_policy]
set = { FRAMEWORK_DATA_AI_HARNESS = "codex", CLAUDE_PLUGIN_ROOT = "<the plugin's folder>" }

[features]
omit_skill_descriptions = false
```

`set` puts the two variables in every command of the session, not in the hooks: the declaration
of the harness, and the folder of the copy Codex installed, which the skills' commands name as in
Claude Code and the hook at the start names where it is missing -- a folder per version, so its
value changes with every update (below). `omit_skill_descriptions = false`
gives the model the skills' descriptions, which Codex 0.176 and later leave out by default --
0.150.1 gives them --: without them a skill is chosen by its name alone; the framework's eleven are
about ten thousand characters, which no model tried cut. `approvals_reviewer` stays out, or
`"user"` (*The sandbox*, below). The folders the guard lets a session write besides its own --
`allowed_dirs` in Claude Code -- are in `FRAMEWORK_DATA_AI_ALLOWED_DIRS`, exported by the shell
profile Codex starts from, read as the plugin's option of Claude Code is.

**Updating.** From a marketplace on git added at a tag, as above, `codex plugin marketplace remove
<marketplace>`, then `codex plugin marketplace add <owner>/framework-data-ai --ref v<N>` at the
new tag: an upgrade fetches the same tag again -- read so, not tried --; from one that follows a
branch, `codex plugin marketplace upgrade <marketplace>`. From a checkout, the same checkout moved
to the new tag -- `upgrade` holds for a marketplace on git alone, and `codex plugin marketplace
add` of another folder refuses, «already added from a different source» --; then, either way,
`codex plugin add framework-data-ai@<marketplace>`. The start of a session behind the latest
release gives the road of the way it was installed. The
cache keeps a folder per version, so a checkout moved to another commit of the same version is
taken again only by a new `codex plugin add`; and `codex plugin add` of a new version takes the
old version's folder away (0.179.0). So, before the next session, set `CLAUDE_PLUGIN_ROOT` in
`config.toml` to the folder of the version added: left on the old one, the skills' commands would
fail with «can't open file», or run the old version's scripts where its folder is still there. **Then
close the session of Codex, open a new one and choose «Review hooks» at its start, before
working**: the window, «Hooks need review», lists each hook new or changed with its Source, and
«Trust all and continue» trusts them all -- another plugin's, a project's `.codex/` -- and they run
outside the sandbox; choose it only where every hook listed is the framework's (`Plugin -
framework-data-ai@…`) or one already looked at, and otherwise look at the others first. Codex
0.179.0, after every update of the plugin, fails each of its hooks --
«plugin contents changed; hook approval required» -- until the person trusts them again, and the
session goes on with no guard, no start and no witness; the start's line missing is the sign, and
the framework's commands that write refuse (below). `/hooks` in a session already open does not
trust them again: it shows them «Trusted», offers no trust, and the failure stays, a hook turned
off and on again included (G-13); a new session asks at its start. Codex 0.150.1 asks the trust once per hook, kept in
`config.toml` under `[hooks.state."…"]` by a hash that covers neither the scripts nor the version:
an update that leaves `hooks/codex.json` as it was does not ask again, and `/hooks` does not show
a script that changed.

**The hooks.** `hooks/codex.json` -- named by the manifest in place of `hooks/hooks.json`, whose
matchers are Claude Code's -- runs the guard on `apply_patch`, each file a patch adds, updates,
moves or deletes judged as a write of Claude Code's, a patch for another environment stopped; the
guard on Bash too, where it judges nothing and leaves its mark, the hour it ran in this session;
the start; and the witness at the `Stop` of a turn, which sends the session back once while a
`critic.py` it started still runs. Each command gives the harness as its argument, `--harness
codex`: a hook never reads it from `FRAMEWORK_DATA_AI_HARNESS`, the commands' declaration, which
a Claude Code started from a shell of Codex would inherit. Each runs only once the person has
trusted it. A guard that
fails -- `python3` missing, a timeout, an error other than its stop -- lets the patch through, as
in Claude Code: only its stop, exit 2, stops it. The guard does not judge Bash: Codex's sandbox
holds it. The session's own folder, which the guard lets it write as Claude Code's scratchpad, is
`framework-data-ai-sessione-codex-<id>` in the temporary folder, which the start makes, and a
later start of Codex removes once unused for seven days. The `Stop` and the start of a plugin's
hooks run under `codex exec` and in the TUI of 0.179.0; the start's text stays under the ~2,500
tokens Codex gives it, which the model reads and does not quote: the refusal of the commands that
write, not the start's line, is what holds where the hooks are off.

**The mark, and the commands that write.** In Codex every command of the framework that writes
outside the person's state folder or sends anything out -- `work.py` but for `list`, `status` and
`doctor`, `check` included; every form of `exchange.py` that writes, the removal of the copies by
`code --status` included, which without the mark closes no run, puts back no brief and writes no
launch file, keeps an alarm in the state as before, and says what waits; `attest.py` but for `--list`; `migrate.py --adopt` and `--split
--apply`; `validate.py --emit-index`; each run of `digest.py` that commits, pushes or sends; what
`consult.py` publishes or sends, from the plugin's 4.24.0 `publish-decisions` among them, and
`print-decisions`, which sends nothing to the team's site but brings the digest's store up to
date from its remote, a fetch out of the sandbox too -- looks first for the guard's mark of this
session, by `CODEX_THREAD_ID`, of the last five minutes, and without it refuses before writing. The
reads pass -- `todo.py`, from the plugin's 4.24.0 `consult.py poll`, the to-do's reading, which writes
only `poll.json` in the clone's own folder, the validator, `exchange.py` with no command, `draft
--list` and what `code
--status` reads, `attest.py --list`, `digest.py --inventory`, `--check` and `--plan-json` --, and
so does `critic.py`, which writes only the witness's log. On a refusal, after an update of the
plugin or in a session started without trusting the hooks, close the session, open a new one and
choose «Review hooks» at its start, then «Trust all and continue» only where every hook listed is
the framework's or one already looked at (*Updating*); run the command again only where the
session started
with the hooks trusted and the yes to its window came more than five minutes after it was asked,
which lets the mark expire -- the guard runs when the command is asked, before the window. A
command the person gives with `!` in the TUI carries `CODEX_THREAD_ID` and does not pass the guard,
so it leaves no mark, and one of the framework that writes refuses there unless a command of the
model left a fresh one. A command that has the declaration and no `CODEX_THREAD_ID` has
no session to look in, and refuses too: one the person runs themselves goes from a normal
terminal -- but `exchange.py code`, which launches nothing from a terminal with no declaration of
the harness. It is a rule against a mistake, not a boundary: it
says the guard is off, and the boundary stays the sandbox.

**The sandbox.** `workspace-write` keeps `.git`, `.codex` and `.agents` read only and the network
off, so a commit, a fetch and a push -- each command of `work.py` that does one, `reserve` and
`renumber` too --, `work.py open` and `join` (the worktree beside the repository),
`exchange.py code`, `consult.py`, each run of `digest.py` that commits, pushes or
sends, and `critic.py` go out of it on a request to leave the sandbox the session makes and
the person approves in the window -- the equivalent, here, of `excludedCommands`. `work.py check`
runs inside it, the main line read in a repository apart where `.git` is read only, and goes out
only where it says it did not compare with the main line (`not_compared` in its JSON) or could not
write the views: a worktree outside the folder the session started from. Never a rule
`allow` in `rules/*.rules`, which runs a command outside the sandbox without asking; never «Yes,
and don't ask again» in the window, which keeps that yes for every later command with the same
start -- read so, not tried --; never the automatic reviewer of approvals Codex 0.179.0 offers,
`approvals_reviewer = "auto_review"`, whose yes is not the person's: `exchange.py code` refuses to
launch where `config.toml` sets the key to anything but `"user"`, naming it -- a key a profile of
Codex's or `-c` on its command line sets is not read. A rule `prompt` (`prefix_rule(...,
decision="prompt")`) asks and keeps the command in the sandbox, and does not take the forms the
skills write, with `${CLAUDE_PLUGIN_ROOT}` or `$F`: kept, it is a warning on the literal form
alone. Under `codex exec`, and with `approval_policy = "never"`, no request is approved and nothing
leaves the sandbox. From the plugin's 4.24.0 the to-do's reading, `consult.py poll`, leaves it the
same way, on each to-do that has something to read (`todo.py --to-read`): the owner chose no
gesture where one can be spared, and here none can, the sandbox having no network; refused, or
under `codex exec`, the to-do shows the reading before, with its time.

**The critic.** `critic.py` runs `codex exec --strict-config --sandbox read-only --ephemeral
--ignore-rules --disable plugins --disable hooks --disable apps`, with no web search, no MCP
server, the approval policy `never` and `agents/critic.md` as its instructions, on the person's
model and provider: the read-only sandbox keeps it from writing; `--ignore-rules` keeps a rule
`allow` from letting a command out; `--disable apps` takes away the apps Codex 0.179.0 gives even
with no MCP server, which act outside the sandbox; `--strict-config` stops an option Codex does not
know before the model. Twenty minutes at most. Codex 0.150.1 waits for a long command by polling
it, a turn of the model each time; 0.179.0 waited fifteen minutes in one call, under `codex exec`
and in the TUI. In the TUI it runs out of the sandbox on the person's yes: where it says the state
folder cannot be written, the session runs it again asking to leave the sandbox
(`require_escalated`). Only where the person refuses that -- the session telling them first that
the review then runs on Codex's subagent, less isolated --, where no way out can be approved --
under `codex exec`, with `approval_policy = "never"` --, or on an option refused, the critic is a
subagent of Codex's, read only by its instructions alone, held to the tree's fingerprint before
and after its pass (`references/preamble.md`, the review): kept less apart than in Claude Code.
Codex 0.179.0 leaves
its `app-server` daemon running after a session; it does not change the critic's sandbox.

**The launch** of a code session, from the TUI alone: each call of `exchange.py code` goes out of
the sandbox on the person's yes in the window, and the code session is Claude Code's, `claude -p`,
as from Claude Code -- `claude` on the PATH and, on Linux and WSL2, `bubblewrap` and `socat`, since
the code session opens its own sandbox inside the command that left Codex's, tried with 0.179.0
(`references/contributions.md`, *From Codex*). Nothing is launched under `codex exec` while
Codex's sandbox is on: with `sandbox_mode = "danger-full-access"` nothing stops it.

## pi

From the plugin's 4.23.0 the framework runs in pi for the documentation -- a thread and a join
too --, never for a code session: pi has no sandbox of its own around what it runs, so
`exchange.py code` refuses there, and `--status` answers. Tried with pi 1.5.2 on Linux under WSL2.
What it does not have: a sandbox, a subagent of the plugin -- the session follows the reviser's file
itself --, messages between sessions, the launch; its `powershell` tool, on Windows, is not
covered.

**Installing.** As a package, for the person, which waits on no project's trust: `pi install
git:github.com/<owner>/framework-data-ai@v<N>`; or `pi install <checkout>`, a checkout of its own at
a tag, read in place, which pi's `settings.json` registers by a path relative to pi's folder. To
update, the same `pi install` at the new tag, or the checkout at it and `/reload`, then a new
session. pi reads `package.json` at the root: the skills of `skills/` and the extension
`pi/framework.js`.

**The extension** holds what the hooks hold in Claude Code: the guard on `write` and `edit`, which
blocks on every answer of the guard but its yes -- its stop, an error, a signal, a timeout, no
`python3` --, since nothing else stands behind it; `CLAUDE_PLUGIN_ROOT` and
`FRAMEWORK_DATA_AI_HARNESS=pi` in each Bash command, to which pi gives the session's id,
`PI_SESSION_ID`, itself; the start's text in the
session's context, with `FRAMEWORK_DATA_AI_ATTENDED=0` where pi runs with no interface -- `-p`,
json, rpc --, so that nobody is asked; the witness before the session settles; and the person's
confirmation before `git push`, `fetch` and `pull`, `gh`, `consult.py` but for the to-do's
reading (below) -- `print-decisions` and `publish-decisions` asked as every other step --, each
run of `digest.py`
that commits, pushes or sends -- all but `--inventory`, `--check` and `--plan-json` --, `work.py
reserve` and `renumber`, which push a tag, and the commands the recommended sandbox of Claude Code
leaves to the person (*The Bash sandbox, recommended*, above), asked in pi's window, where «No»
comes first and is chosen by Enter -- tried on a fake pi alone, not yet in pi itself; only «Yes»
chosen lets the command through --, and blocked
in `pi -p`, json and rpc, where nobody answers -- a list matched on the command's text,
`pi/confirm.json`, read by the extension and by a check. The session's own folder is
`framework-data-ai-sessione-pi-<id>` in the temporary folder, and the folders the guard lets it
write besides are those of `FRAMEWORK_DATA_AI_ALLOWED_DIRS`, as in Codex.

**The to-do's reading**, from the plugin's 4.24.0, runs with no yes asked, in one form alone:
`python3 <absolute path>/skills/consult/scripts/consult.py --root <folder> poll`, the paths
unquoted, with nothing after `poll` but `--product <name>`, `--json` and `--line` -- the line
`todo.py --to-read` prints, run as printed. Another step or option, a `;`, `&&`, `|`, `$` or
quote, another interpreter, the same line inside `bash -c`, or a path with a space, which the
line prints quoted, asks, as every other run of `consult.py` does; where pi runs with no
interface the form is stopped, as the rest, and the to-do shows the reading before. It is the
`except` of the entry of `consult.py` in `pi/confirm.json`, matched on the whole command. The
owner chose the to-do that reads by itself (D1 B, 22/12), which takes this form alone out of the
yes of 4.23.0: the team's scripts run at each such to-do with the person's whole access, guarded
by `trust`, which covers the lines of `consult.yaml` and not what they run.

**No sandbox.** A command pi runs writes wherever the operating system lets it and reaches the
network: the guard judges the file tools alone, and where an agent writes (below) is a rule the
agent follows. A container is the way to a cage, by pi's own documentation, not the framework's.

**The critic.** `critic.py` runs `pi -p --no-session --tools read,grep,find,ls --no-mcp -ne -ns
-na`, `agents/critic.md` appended to its system prompt and `AGENTS.md` read as Claude Code's critic
reads it, on the person's model and provider: the read tools are what keep it from writing, as in
Claude Code, and the tree's fingerprint says where they did not. Its stdin is closed -- `pi -p`
with stdin open waits for ever --, and the request goes on its command line: a plan or a diff
longer than one argument goes in a file the request names. Twenty minutes at most; fifteen
tried.

**The files pi loads by itself**: one per folder, `AGENTS.override.md` before `AGENTS.md`, as
Codex does -- in the documentation `AG004` says one.

## The tracker, where the project declares one

From 4.18.0 pinned, or no version that reads, a project may declare in `.framework/work.yaml` the
board its work is followed on, `tracker: {url: https://...}`, and the framework's commands tell
it what they did (`references/tracker.md`). On each machine:

- **The key** is the person's own, given by the tracker, in the environment variable
  `FRAMEWORK_TRACKER_KEY`: exported by the shell profile the sessions start from, and in no file
  of a repository. Not in the `env` block of Claude Code's settings either -- the worktree's a
  code session reads too, and the person's before the plugin's 4.22.2 --: the launch drops the
  variable from the environment it hands over, not from there, and `work.py doctor` says it, a
  `todo`, where a settings file it reads holds it. Without the key the commands tell nothing, each saying so in one line.
- **The address** is the project's, and only `https` -- or `http` to the machine itself -- is
  sent a key; and only once the person has confirmed it on this clone, `work.py tracker trust`,
  which `contribute` proposes after showing it. A join that changes it asks again: the copy of
  `ci/branches.yml` only reports, after it lands, a change to `work.yaml` by somebody without
  `administer`. The same holds for the commands of `.framework/consult.yaml`: `consult.py show`
  prints them and `consult.py trust` confirms them, per team, before any runs here.
- **Under the Bash sandbox** the commands reach the network only where the person's settings let
  the tracker's host through: `sandbox.network.allowedDomains` in the block above, recommended.
  Without it each call fails, said in its line, and nothing else changes. The framework does not
  write the person's settings.
- **Whether the harness has the tracker's server among its tools** changes nothing here: the
  commands call it, never the session.

`work.py doctor` says what the main line declares, whether the address is accepted and whether
the key is set, without calling the tracker.

## Where an agent writes, and why

An agent writes in the repository it was started for, its worktrees included but for one
where another session is working, and asks the person before writing anywhere else. Several
sessions work side by side on one machine, each in its repository or worktree: a file one of
them writes in another's folder is a change the other did not make, did not review and may
commit. The exchange is the one place they share, and what a session leaves outside the
repositories is listed in the exchange and removed when its work is done
(`references/contributions.md`, *The exchange between sessions*).

The guard lets a session into every worktree of its repository: whether another session is
working in one is for the agent to know and for this rule to hold, not for the guard.

- Never write outside through the shell, a copy or a script because the guard stopped a
  write: the stop is the question to ask the person.
- Never start a session with `--dangerously-skip-permissions`. The guard still runs, but
  every other question Claude Code would have asked is answered yes, including those about
  the shell.
- A folder you mean agents to write in goes into `allowed_dirs`, not into a habit of
  approving one write at a time.

## How to check a machine

- `python3 <framework>/skills/audit/scripts/work.py --root <documentation> doctor --who "<name>"`
  reads, offline, what the files of the machine say of everything below but the last point: the
  plugin against the pin and its hooks, the settings, the folders and the exchange, the
  versions of Python, PyYAML, jsonschema and git -- without the first three it stops at once,
  saying which is missing --, the name, and the copies of `ci/branches.yml` and, where this
  checkout shows that the pin ships one, of `ci/refs.yml`: of the second, where the pin's commit
  cannot be read, it says nothing. Where the project pins 4.13.0 or later, or no version that
  reads, it also says what the code session asks (*The code session*, above): `claude`, the
  exchange as a requirement, `gh` and the access its files declare, the way of merging, and the
  third entry of `excludedCommands`.
  Since the plugin's 4.13.0 it runs in a project with no `.framework/work.yaml` too, without the
  lines of the branches, the claims and the workflows. A `todo` line is what the framework
  needs, and makes it exit 1; a `note` is what it recommends, or only tells. It does not see the
  settings an organisation manages, nor a plugin a session loaded with `--plugin-dir`. From the
  plugin's 4.16.1 it reads the framework it runs from -- the plugin the session that runs it
  reads, and the one the code session is launched with, by `--plugin-dir` --, and says in a
  `note` where it is a git checkout with changes not committed or commits that no remote branch
  holds, a folder where the framework is developed.
  From the plugin's 4.23.0 it says too which harness it runs in, how it told it and what its
  profile lacks. In Codex it reads `config.toml` with `tomllib`, and never runs `codex plugin
  list`, which Codex 0.179.0 can hold for minutes: the plugin enabled, the trust of its hooks,
  `features.omit_skill_descriptions`, `approval_policy`, `sandbox_mode`, `approvals_reviewer` and
  `shell_environment_policy.set`, and a rule `allow` of `rules/*.rules` that takes a command of
  the framework; whether the hooks run in this session it reads from the start's record and the
  guard's mark, since `/hooks` says «Trusted» where Codex 0.179.0 fails them. In pi, the package
  in pi's `settings.json` and the start's record; `claude` is a `note` there, since nothing is
  launched from pi.
  From the plugin's 4.24.0, in every harness, where the main line declares
  `.framework/consult.yaml`, a line for each team: whether this machine has its `setup` and its
  `trust`, and when `consult.py poll` last read its site, from `poll.json` -- no call to the site.
- `claude plugin details framework-data-ai` shows the version installed and where it is read
  from; it should be the version the project pins or a later one. `doctor`, for the plugin, and
  the hook at the start of a session read the pin as the to-do does: in the additive mode on the
  main line, `origin/main` or `main` where there is none. The copies of the workflows `doctor`
  compares with this checkout's pin, which a join moves with them.
- `python3 -c "import yaml, jsonschema"` from the environment the scripts use.
- `git worktree list` in the documentation repository.
- From a session in the documentation repository, ask the agent to write a file in the
  parent folder: the guard stops it, and its message names what it may write. In Codex the same
  patch stops; where it does not, and the session started with no line beginning
  `framework-data-ai:`, the hooks are not trusted: a new session, «Review hooks» at its start and
  «Trust all and continue» only where every hook listed is the framework's or one already looked
  at (*Codex*, *Updating*).
