#!/usr/bin/env python3
"""What waits in the exchange between sessions, and for how long.

    python3 exchange.py --root path/to/documentation
    python3 exchange.py --root . --json
    python3 exchange.py --root <thread worktree> integrate CHG-021
    python3 exchange.py --root <thread worktree> code CHG-021 --brief <file>
    python3 exchange.py --root <thread worktree> code CHG-021 --repo ../app [--brief <file>] [--base <branch>] [--join-base [auto|merge|rebase]]
    python3 exchange.py --root <thread worktree> code CHG-021 --launch
    python3 exchange.py --root <thread worktree> code CHG-021 --resume [--allow <file>]... [--reply <file>]
    python3 exchange.py --root <thread worktree> code CHG-021 --status
    python3 exchange.py --root <documentation> draft CHG-021 --save <file>      # from 4.20.0
    python3 exchange.py --root <documentation> draft CHG-021 --list
    python3 exchange.py --root <documentation> draft CHG-021 --restore <file> [--name <draft>]

THE QUESTION IT ANSWERS. A project that declares `exchange:` in `.framework/sessions.yaml` keeps
there what its sessions hand each other: a brief going to a code session, a verification, the text of
a merge request, evidence, a contribution policy coming back. Each element has a folder named by
its identifier in `in-arrivo/` until the documentation session has integrated it, and in
`integrati/` afterwards, with an `INTEGRATO` file saying where each part went. This lists, in
the order they are worth reading:

    1. the elements the documents already call done whose folder is still in `in-arrivo/`:
       integrated and not moved, or waiting behind a state that says they are done;
    2. the deliveries waiting for integration, the oldest first, with how many days;
    3. the elements with a brief and nothing delivered yet: at a code session;
    4. below 4.12.0 pinned, the resources of elements done still there, with the command that
       removes each one, which is the removal the documentation session proposes and runs only
       on approval; from 4.12.0 pinned, or no version that reads, they belong to whoever
       created them, `EXC004` is retired, and this section is not listed;
    5. the closing declarations in `sessioni/` that no element holds, with their age;
    6. the findings `validate.py` reports on the same place, `EXC001`-`EXC007`, with the ones the
       project has annotated in `.framework/expected-findings.yaml` apart, as it prints them --
       the root's file alone, at every pin, which covers every path.

"For how long" is the oldest modification among the delivered files, read off the disk: a copy
that does not preserve times resets it. The listing moves, deletes and writes nothing, and a row
of `risorse.md` that carries the value of a credential is never repeated: `EXC005` says where it
is.

`integrate <ID>`, SINCE 4.12.0, IS THE CLOSING OF ONE ELEMENT, done by hand before. Once the
documentation has integrated what `in-arrivo/<ID>/` delivered, and committed it, it moves the
folder to `integrati/` and writes `INTEGRATO` with the commit -- `HEAD` of `--root`, the
thread's worktree in the additive mode, or `--commit` -- the day, and the place of each part:
`verifica.md`, `mr-link.txt` and `evidenze/` the change's verification, where they are cited;
`documentazione.md` and `contribution-policy.json` the folder that holds them in the
documentation at that commit, `_filoni/<slug>/consegne/<ID>/`. A change `withdrawn` integrates
nothing: each part is said dropped, and the commit named holds the withdrawal, as the commit
that withdrew it does. Left for a person to place, with `EXC003` saying so until
`parts` does: `mr.md`; what a verification cites for an entry, which has no verification
section; and a policy outside the additive mode, which goes to `.framework/` -- from 4.16.0
pinned, or no version that reads, its block for a change of `products/<p>/changes/` to
`products/<p>/contribution-policy.json`, unless that key is in `.framework/` already, where it
is updated, and what it adds to the keys of the repositories, an address or a test, to
`.framework/` --, where nothing here can tell the one delivered from one already there. Since
4.13.0 it also places `documentazione.md` outside the additive mode, written into the documents
by the commit it names; on the parking branch of a hotfix it takes the verification, `mr-link.txt` and
`evidenze/` where the branch's delivery folder holds them, while the change has no verification
yet or is not written; and an element already in `integrati/` -- a change asked for after a
launch closed is a new launch -- is joined there, one block more in `INTEGRATO`, a part
delivered again taking the place of the one with its name and `evidenze/` adding up, a file
whose name is taken getting the number of its block. The launch file goes with the folder and
says the launch closed. It refuses, with exit 2 and nothing moved, below 4.13.0 pinned an
element already in `integrati/` -- a second integration joins the folders by hand, one block
more in `INTEGRATO` --, a name the folder should not hold, uncommitted changes in `--root`
when the commit is its `HEAD`, a `--commit` outside the history of that `HEAD`, a change
withdrawn in the working tree and not at the commit, a verification delivered for a change
whose `## Verification` is empty at the commit -- what `templates/CHG.md` puts there, its
sentence and a comment, is not a verification --, and a delivered file the documentation does
not hold at the commit.

`code <ID>`, SINCE 4.13.0, IS THE CODE SESSION LAUNCHED BY THE DOCUMENTATION SESSION, which
runs it and answers what is its to answer: the person never opens Claude in the code
repository. Five forms, each one call:

    --brief   alone, keeps the brief the documentation session wrote and had reviewed in a file
              of its own -- never one in the exchange, in a repository of code beside the
              documentation or in the person's `allowed_dirs` the launch grants the code
              session -- in the person's state folder, until the first call takes it.

    --repo    prepares: the code session's worktree `<repository>-<id>` beside the code repository,
              on its branch -- the thread's in the additive mode, the parking branch of a hotfix,
              `<id>` outside the mode --, from `--base` or the remote's default branch, after a
              fetch; the files the brief links, from the main checkout; their rows in `risorse.md`;
              the launch file; and the brief, written into the delivery folder and kept as the copy
              of the launch from the same text: the one given with `--brief`, else the one kept,
              else the copy of the launch before -- from 4.14.0 pinned, or no version that reads,
              refused with none; below it, with none given nor kept, the brief found in the
              delivery folder before the copy, as 4.13.0 took it. It compares the branch with the
              remote's: behind or level is a new launch on the same branch, ahead is brought
              forward and its commits said to the code session as not its own, diverged is said
              with both sides and the two commands -- join, a rebase of the local commits on the
              remote's, or keep the remote -- that the documentation session runs on the person's
              choice. It says how far the branch is behind its base --
              `--base`, or else the start an earlier launch of the change recorded, or else the
              remote's default branch --; with `--join-base`, on the person's yes, it joins the
              base into the branch -- a merge, with the person's `rerere` off --, the base's
              commits said to the code session as not its own, and a merge stopped on conflicts
              given to the code session first, whose concluding commit is the documentation
              session's, as the step of a rebase (V-5), and pushed at once: refused there, the
              remote is kept and the base joined again, never the two joined by a rebase (V-6).
              Where the code is merged by a rebase -- `merge_method: rebase` in the additive mode,
              or `--join-base rebase` --, the branch's commits are re-applied on the base instead,
              with the steps of a rebase, and its push is forced, with lease, on the person's yes
              (V-7); not pushed while the remote moved, or refused, the same: the remote kept and
              the branch re-applied again. `--join-base` alone, or `auto`, takes the way from
              `merge_method`; `merge` or `rebase` names it, against the key too. Re-applied, the
              commits that were on the branch before -- the code session's and others' -- have new
              ids, which the code session is told. This is for where the forge wants the branch up
              to date with its base, or its merge request conflicts with it. A launch closed by the
              integration is prepared again from the copy of its brief, or with `--brief`. A
              merge in progress that no `--join-base` made is the person's to conclude or abort
              first. It stops there: the push and the preparation the brief names are the
              documentation session's commands, in view.
    --launch  runs `claude -p` in the worktree, under `dontAsk`, with the plugin this command
              runs from, the delivery folder, and what the code session may do without asking:
              read, write -- the guard is the limit --, the reviser, the git commands that
              read, `git add`, the validator and the brief's tests. Never a credential or a
              provider of the environment: it runs on the person's subscription, is refused
              where Claude Code's settings set one, and is stopped at its start when its
              first event says otherwise. From the plugin's 4.22.2 apart from the person's own
              Claude Code: none of the person's settings -- the worktree's and the
              organisation's alone, and of the person's the rules that deny or ask, the paths
              their sandbox denies reading and their model --, no MCP server, no claude.ai
              connector, no auto memory, none of the person's plugins, no `CLAUDE_*` variable
              but those it needs -- from the plugin's 4.23.0 none of the harness that launches
              it either, `CODEX_*`, pi's, `AI_AGENT`, `FRAMEWORK_DATA_AI_HARNESS` --, and the
              tools that reach outside the worktree or outlive the
              run and those of the web denied; the sandbox is the launch's, with the three keys
              recommended and the hosts the worktree's settings allow, does not approve a
              command by itself, and a first event that says it off, or the launch's settings
              not taken, stops the run at its start. On Linux and WSL2 it refuses without
              bubblewrap and socat. A rebase in progress, or
              a merge of the base, is the first
              thing the code session is given; the join, each `--continue` and the commit
              that concludes the merge are printed with the person's `rerere` off, so that no
              resolution of another rebase or merge comes back by itself.
    --resume  the same session, with the rule the person approved now, written whole, for
              this run only (`--allow`, a file), or the answer to its question (`--reply`), or
              neither: after the documentation session ran `git rebase --continue`, or the
              commit that concludes the merge of the base, or after a stop with nothing to
              approve or answer. A brief changed since the stop is put back from the copy, and
              resumes nothing in that call (W-9): a change of the brief after the launch is a
              new launch's, from the documentation session.
    THE COPY, SINCE 4.14.0 (W-10), whatever the version pinned (D-5). The code session can
              write its brief, which sits in the delivery folder, and its launch file. The copy
              of the brief and the state the launch is decided from -- its code repository and
              branch, its session, the print of its *Commands*, its runs and whether each
              ended, the rules the last stop proposed, each run's process group, what the
              worktree's settings files said of the sandbox at the first call, and from 4.16.0
              the inventory of what Claude Code loads from the worktree -- are kept in
              the person's state folder, `framework-data-ai/brief/<key>/`, out of the code
              session's reach where the sandbox is on. What is granted, and the lines a stop
              prints to run, come from the copy; at every stop, at `--launch`, `--resume` and
              `--status` a brief found different is put back, never through a link, its text
              kept and its lines said without saying who wrote them, and the first call writes
              the brief of its launch in its place, keeping and saying one found that is
              neither it nor the copy -- below 4.14.0 pinned, with no brief given nor kept, it
              takes the brief found as the launch's, as 4.13.0 did. The launch file, read again
              from the disk at a stop read by the run, the worktree's git files and the
              delivery folder are compared with what the state keeps -- the file's repository
              and branch at `--status` and the first call too, which go on with the state's --:
              what differs is an alarm, the launch stops there and a new one starts from the
              copy; a `config.worktree` of blanks alone counts as none. The processes a run leaves are
              stopped at its end, and at the resume. git runs with no hook, no fsmonitor and,
              from 4.16.0, no `ext` protocol -- from 4.24.0 no content filter but git-lfs's own
              either, a driver with a name its command line cannot hold refused, and no
              submodule entered by `status` or a diff of the worktree; the `PATH` of the git it
              runs, not of those it prints, never finding git-lfs in the worktree or the
              repository --, and is
              printed so for the worktree and the code
              repository, `risorse.md` too; and from 4.16.0 nowhere in the code repository the
              state names -- at the first call the one given too -- nor in its worktree before
              the repository's `.git` is read from its files: its own folder, not a file or a
              link sending git elsewhere, with no `commondir`, and its `config.worktree` by its
              keys as the first call found it. Not so, git is not run there: an alarm, kept in
              the state, `--status` says it and `--launch` and `--resume` refuse; at the first
              call, a refusal, and a `.git` that is a file -- a worktree, the checkout of a bare
              repository, a submodule -- is no code repository. The keys of the forced push --
              its lease, the base and how it was joined, the start, the commits the code session
              did not make -- are kept in the state too: the first call made again, or the
              first after a close, reads the state's, and one the launch file says otherwise,
              or the closed launch's in `integrati/`, is said with its two values and holds
              the forced push for that call. A launch with no state, made before 4.14.0
              or its state folder removed, is not launched nor resumed, and `--status` reads
              its launch file and runs no git: the first call again. A copy goes, with its
              texts found, its state kept, by the next call once its change is closed on the
              documentation's main line, read from `--root`, and its folder is in neither
              `in-arrivo/` nor `integrati/`, its last run ended and no alarm standing; a brief
              kept and never launched, once its change is closed or, launched, its folder gone.
              The first call says which brief it took. The worktree's settings files, which
              the code session can write, are held at every first call to the version of the
              base the branch stands on, one whose text is not the base's -- or a link -- put
              back whole to it (4.16.0; before, one weakening the sandbox), or set aside where
              the base has none, kept in `trovati/` and said, and the call goes on. What Claude
              Code loads from the worktree -- those two files, anything under a `.claude`
              folder, a `CLAUDE.md`, a `.mcp.json`, a file those name -- is compared by
              `--launch`, `--resume` and a first call made again, before they write there, with
              what the last command of the launch left: what changed between two commands is an
              alarm, naming the files and the keys (4.16.0; a launch prepared before compares
              the three keys of the sandbox alone, and says so). `FRAMEWORK_DATA_AI_*` in the
              `env` of those settings is refused always. The sandbox weaker in the
              organisation's settings, which alone come after the launch's, is said, as a
              fact. Processes of the last run nothing could stop are named by the first call,
              which goes on.
    --status  whether it runs, and where it stopped; a run whose end was never written, its
              process gone, is read from its output. From the plugin's 4.23.0, in Codex where
              the guard has left no mark of the session in the last five minutes, the run is
              not closed, the brief not put back, the launch file not written, and what waits
              for the guard is said; an alarm is kept in the state, as before.

Each run ends on a stop, said in a few lines and written into the launch file, exit 0: `negata`
(each action denied with the rule that would grant it, but a command holding `*`, a wildcard in
a rule, or `?` or `[`, held alike, said to be written again without, since 4.16.0; a block of the
framework's guard, or of a hook of the person's, said apart; `git rebase --continue`, and with a
merge of the base in progress the commit that concludes it -- `git commit` or `git merge
--continue` --, which the documentation session runs on the person's yes and never grants,
said with its command; a push or a merge request, never the code session's, said apart and no
question, and with other commands on its line no rule), `account` (a limit or a credential of
the account), `domanda` (the last entry of `domande.md`, said with any stop of its run),
`consegna` (the fixed names delivered since the first run after the last stop on `consegna` --
from the launch's start where none was, 4.16.1 --, never with a rebase or a merge of the base in
progress) and `fine` (with an error of the run, if one ended it; a hook that stopped the prompt,
or a subagent not finished, from 4.16.1). The
launch file, `sessione-codice.json`, holds no value: one beside a name is withheld. The output of
a run waits in the person's outputs folder, the person's alone, until its stop is written.
`--allow` takes only the rules the last stop proposed, and none holding `*`, `?` or `[` -- a
stop of a plugin before 4.16.0 proposed such rules --, compared as the launch file keeps them:
with their values withheld, so that a rule differing from one in a value alone passes. A resume
that finds a stop nobody read says it and resumes nothing. `code` refuses, exit 2 and nothing
launched: a project below 4.13.0, no exchange or no brief, a change not approved
(`--no-chg "hotfix <reference>"` launches a hotfix whose change is not written yet, and is
refused for one written), in the additive mode a change the thread of `--root` does not hold,
or a hotfix launched from outside its parking branch, a `--repo` that is not a repository
beside the documentation, or another repository than the launch's before, a repository with no
`origin`, or whose `origin/HEAD` is not set and no `--base` given, a `--base` that does not
exist, a launch running, a branch or a folder that is not this launch's, a worktree not on its
branch, at `--launch`, `--resume` and `--status` a launch file not as this command writes it --
its shape, a session or a commit that is no id -- (the first call writes a new one in its
place, without its history; the listing says it, and `integrate` moves it as it is), a launch
closed at `--launch`, `--resume` and `--status`, a branch that diverges from its remote at
`--launch` with no choice made, a rule `--allow` was not proposed, a resume after a
`--continue` that did not move the rebase, or after it was aborted and the branch holds its own
commits again without the remote's, or, re-applied on the base, without the base, a resume
after a commit that did not conclude the merge of
the base, or after the merge was aborted and the branch does not hold the base, from 4.14.0
pinned a first call with no brief given, kept or copied, `--brief` with a file where the code
session writes, at the first call a code repository whose `.git` is not its own folder, at
`--launch` and `--resume` a launch with no state, an alarm, a copy removed or never kept, a
brief put back at the resume, processes of the last run that could not be stopped, `--join-base`
with a rebase or a merge in progress or a branch diverged from its remote, a join of the base
that fails short of a conflict (aborted, nothing else changed), at the first call and at
`--launch` a merge in progress that no `--join-base` made, `claude` not found, at
`--launch` and `--resume` a settings file of Claude Code's -- the organisation's, the person's,
the worktree's -- whose `env` sets a provider, an address, a key or a token, or that sets an
`apiKeyHelper`, or that opens and does not read (each said with its file and line, and by the
first call ahead; one the person cannot open is skipped, as the code session, the person's
process, cannot open it either), Windows outside WSL, where asking whether a process runs
ends it, and, from the plugin's 4.23.0, at the first call, `--launch` and `--resume`, a session
whose harness the profile (`hooks/harness.py`) gives no launch -- pi, or a harness it does not
recognise --, where `--status` answers all the same, a copy of the plugin without
`.claude-plugin/plugin.json` or `hooks/hooks.json`, and, from Codex, an `approvals_reviewer` in
Codex's `config.toml` that is not `user`, or a `config.toml` that does not read or that this
Python, without `tomllib`, cannot read. A run is told from a process that took its
number after a restart by its session, on its command line.
`integrate` refuses an element whose last run is running or was never read -- read, since
4.16.0, from the state beside the copy, never from a `fine` of the launch file; for a launch with
no state, from its process alone, which must have gone --, one whose state keeps an alarm, and a
link in the exchange, in either folder of the element or in place of one, said where; on Windows
outside WSL, one a code session ran on: `--status`, under WSL, Linux or macOS, says how it stands.

WHAT IT REFUSES, WITH EXIT 2. A project that declares no exchange, or an `--root` that is not a
directory. A declared exchange that is not on this machine is not a refusal: it is said, and
the exit is 0, because nothing waits in a place that does not exist yet.

Requires the same environment as `validate.py`, whose helpers it uses.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import tempfile
import re
import secrets
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as v  # noqa: E402  (the validator's helpers, not its main)

X = v._exchange


def ago(day: date, today: date) -> str:
    n = (today - day).days
    return "today" if n <= 0 else "1 day ago" if n == 1 else f"{n} days ago"


def waited(day: date, today: date) -> str:
    n = (today - day).days
    return "since today" if n <= 0 else "1 day" if n == 1 else f"{n} days"


# Where each delivered part goes by default, when it is cited by the element's verification.
CITED = {"verifica.md": "§Verification", "mr-link.txt": "§Verification",
         "evidenze": "§Verification, cited"}
# Delivered parts that the documentation holds as files: their place is where they are.
HELD = ("documentazione.md", "contribution-policy.json")


def _verification_written(body: str | None) -> bool:
    """Whether a change's `## Verification` holds anything but what `templates/CHG.md` puts
    there: comments, rules and the template's own sentence are not a verification."""
    if body is None:
        return False

    def bare(text: str) -> list[str]:
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        return " ".join(line for line in text.splitlines()
                        if not re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})?\s*", line)).split()

    def section(text: str) -> str | None:
        lines = text.splitlines()
        span = next((s for s in v.locate_sections(text)
                     if s.level == 2 and s.title == "Verification"), None)
        return None if span is None else "\n".join(lines[span.heading_line:span.end_line])

    own = section(body)
    if own is None:
        return False
    template = section(v.parse_front_matter(
        (v.FRAMEWORK / "templates" / "CHG.md").read_text(encoding="utf-8"))[1] or "")
    return bool(bare(own)) and bare(own) != bare(template or "")


def integrate(root: Path, path: Path, shown: str, ident: str, commit: str | None,
              report: v.Report, states: dict, places: dict[str, str]) -> int:
    """Move `in-arrivo/<ident>/` to `integrati/` and write its `INTEGRATO`. Exit 2, with
    nothing moved, on anything that would leave the integration unreadable. Since 4.16.0 it
    follows no link in the exchange, which the code session can write: a link in either folder
    of the element, or in place of one, stops it before anything is read or moved, said where,
    and every name is looked at as it stands before it is written or moved (`_join_into`). And
    whether the last run of a code session ended it reads from the state beside the copy of the
    brief, which the code session cannot write -- an alarm kept there refuses --, never from a
    `fine` of the launch file; without a state, from the process alone (`run_standing`)."""
    if not X.ELEMENT.match(ident):
        v.refuse(f"{ident!r} is not an element's identifier, as `CHG-021`.")
    folder, target = path / X.INCOMING / ident, path / X.INTEGRATED / ident
    linked = [p for p in (path / X.INCOMING, folder, path / X.INTEGRATED, target)
              if p.is_symlink()]
    if linked:
        v.refuse(_links_said(linked))
    if not folder.is_dir():
        v.refuse(f"{folder}: no such folder. Nothing of {ident} waits in `{X.INCOMING}/`.")
    linked = _links_under(folder) + _links_under(target)
    if linked:
        v.refuse(_links_said(linked))
    # A launch whose state keeps an alarm: nothing is moved until the person has looked at what
    # the alarm names and a new launch's first call has read and stopped its last run.
    code = Code(root, path, shown, ident)
    if code.state is not None and code.state.get("allarme"):
        v.refuse("\n".join([f"{ident}: nothing is moved.", *code.alarm_lines(),
                            "  `integrate` takes the delivery after that new launch's first "
                            "call."]))
    # A run of the code session not ended, or, by the state, whose stop nobody read: the launch
    # file would be moved under it, and its output left behind. Without a state only its process
    # tells: one gone is integrated, its stop read or not.
    try:
        launched = json.loads(_read_unfollowed(folder / X.LAUNCH) or "null")
    except Unsafe:                            # a link put there since the look above
        v.refuse(_links_said([folder / X.LAUNCH]))
    except (OSError, ValueError, RecursionError):
        launched = None
    standing, _ = run_standing(code.state if code.decides else None, launched)
    if standing == "untold":                  # Windows outside WSL, where `code` does not run
        v.refuse(f"a run of the code session of {ident}: whether its process still runs is not "
                 "told on Windows outside WSL" + ("" if code.decides else
                                                  ", and no state of its launch is here to say "
                                                  "whether it ended")
                 + ". Wait for it to end, and integrate under WSL, Linux or macOS, where "
                 f"`code {ident} --status` says it first. Nothing is moved.")
    if standing in ("running", "unread"):
        said = "is running" if standing == "running" else "ended and its stop was not read"
        v.refuse(f"a run of the code session of {ident} {said}: `code {ident} --status` says "
                 "it first. Nothing is moved.")
    # Since 4.13.0 pinned, as every rule follows the version a project pins: a second
    # integration of the same element -- a change asked for after a launch closed is a new
    # launch, R-2 -- is joined here, one block more in `INTEGRATO`; below, by hand.
    since = v.rules_hold(v.load_project(root), CODE_SINCE)
    blocks: list = []
    if os.path.lexists(target) and not since:
        v.refuse(f"{target} already holds an integration of {ident}. A second one joins the "
                 "folders by hand, one block more in `INTEGRATO`, as "
                 "`references/contributions.md` says: nothing is moved.")
    if os.path.lexists(target):
        try:
            blocks = X._blocks(v.read_yaml(_read_unfollowed(target / X.MARK) or "")) or []
        except Unsafe:                        # a link put there since the look above
            v.refuse(_links_said([target / X.MARK]))
        except (OSError, v.yaml.YAMLError, UnicodeError):
            blocks = []
        if not blocks:
            v.refuse(f"{target} is in `{X.INTEGRATED}/` without an `{X.MARK}` that reads: "
                     "nothing says what the first integration placed, and nothing is moved.")
    el = X._element(X.Exchange(path, shown), X.INCOMING, folder, report)
    strays = [f for f in report.findings if f.code == "EXC006"]
    if strays:
        v.refuse("the folder holds names an element folder does not: "
                 + "; ".join(f.path for f in strays) + ". Move them into `evidenze/` or remove "
                 "them first: nothing is moved.")
    if commit is None:
        dirty = v._git(["status", "--porcelain", "--untracked-files=no"], root)
        if dirty is None or dirty.returncode != 0:
            v.refuse(f"{root} is not a git repository that can be read: the commit that "
                     "integrated the material cannot be named.")
        if dirty.stdout.strip():
            v.refuse(f"{root} has changes not committed. Commit the integration first: "
                     "`INTEGRATO` names the commit that holds it.")
        commit = "HEAD"
    sha = v._git(["rev-parse", "--verify", "-q", f"{commit}^{{commit}}"], root)
    if sha is None or sha.returncode != 0:
        v.refuse(f"{commit} is not a commit of {root}.")
    sha_full = sha.stdout.strip()
    ancestor = v._git(["merge-base", "--is-ancestor", sha_full, "HEAD"], root)
    if ancestor is None or ancestor.returncode != 0:
        v.refuse(f"{commit} is not in the history of {root}'s HEAD: `INTEGRATO` would name an "
                 "integration nobody reading this branch can find.")
    listed = v._git(["ls-tree", "-r", "--name-only", sha_full], root)
    tracked = set(listed.stdout.split("\n")) if listed is not None else set()
    # A policy outside the additive mode goes to `.framework/` -- from 4.16.0 pinned, or no
    # version that reads, a new block of a change of `products/<p>/changes/` to
    # `products/<p>/contribution-policy.json`, a key `.framework/` holds already updated there,
    # addresses and tests to `.framework/` --, where an older one may already be, and the
    # committed policy may rightly differ from the one delivered: nothing here can tell that it
    # was carried, so a person places it. In the mode it is in the `consegne/` of
    # the thread or of the join. A `work.yaml` that does not read is a refusal, exit 2.
    # Since 4.13.0 `documentazione.md` is read the same way: outside the mode the documentation
    # session writes it into the documents (R-4). Elsewhere the mode is read only for the
    # parking branch of a hotfix, and a `work.yaml` that does not read means none.
    additive, work = False, {}
    needs_mode = "contribution-policy.json" in el.delivered or (
        since and "documentazione.md" in el.delivered)
    try:
        work = v.load_work(root, report) or {}
    except SystemExit as e:              # `load_work` stops the validator with exit 1
        if needs_mode:
            v.refuse(f"{e.code} Nothing is moved.")
    additive = work.get("mode") == "additive"
    # The parking branch of a hotfix (R-14), since 4.13.0: what the change's verification will
    # cite is kept in the branch's delivery folder until the join writes the change, or its
    # verification.
    branch = v._git(["rev-parse", "--abbrev-ref", "HEAD"], root)
    parking = since and additive and branch is not None and branch.returncode == 0 and \
        branch.stdout.strip().startswith(
            f"{work.get('branch_prefix') or 'work/'}{v._branches.PARKING}hotfix-")
    # What the documents say of the element: a change withdrawn integrates nothing, and each
    # part is said dropped (`references/contributions.md`); an entry has no verification
    # section to cite, so what a verification cites there is a person's to place.
    change = ident.startswith("CHG-")
    rel = places.get(ident) if change else None
    # The change as the commit `INTEGRATO` names holds it: `<commit>:<path>` reads from the top
    # of the repository. None where the commit does not hold it.
    read = (v._git(["show", f"{sha_full}:{v._branches.prefix(root)}{rel}"], root)
            if rel else None)
    then_meta, then_body = (v.parse_front_matter(read.stdout)[:2]
                            if read is not None and read.returncode == 0 else (None, None))
    withdrawn = change and X.state(states, ident) == "withdrawn"
    if withdrawn and (then_meta or {}).get("status") != "withdrawn":
        # Withdrawn in the working tree, and so at the commit `INTEGRATO` names, which is the one
        # that withdrew it (`references/contributions.md`), never one before it.
        v.refuse(f"{ident} is withdrawn in {root} and not at {sha_full[:12]}: `INTEGRATO` "
                 "names the commit that withdrew it. Commit the withdrawal first, or name "
                 "that commit with `--commit`. Nothing is moved.")
    cited = [n for n in el.delivered if n in CITED]
    kept = parking and not _verification_written(then_body)
    if change and not withdrawn and cited and not kept and not _verification_written(then_body):
        # `INTEGRATO` says the change's verification holds what was delivered: a section still
        # empty at the commit would make it say what nobody wrote.
        where = f"{rel} at {sha_full[:12]}" if then_body is not None else \
            f"the documentation at {sha_full[:12]}, which does not hold {ident}"
        v.refuse(f"{ident} has no verification written under `## Verification` in {where}, "
                 "and " + ", ".join(f"`{n}`" for n in cited) + " would be said integrated there. "
                 "Write the verification from `verifica.md` into the change and commit it "
                 "first -- on a thread that is a text of its own -- or name with `--commit` "
                 "the commit that holds it. Nothing is moved.")
    parts: dict[str, str] = {}
    by_hand: list[str] = []
    missing: list[str] = []
    for name in el.delivered:
        key = name + ("/" if X.DELIVERED.get(name) == "dir" else "")
        if withdrawn:
            parts[key] = f"dropped: {ident} was withdrawn"
        elif name in CITED and kept:
            whole = X.DELIVERED.get(name) == "dir"
            inside = f"/consegne/{ident}/{name}" + ("/" if whole else "")
            held = sorted({t[: t.index(inside) + len(f"/consegne/{ident}/")] for t in tracked
                           if (inside in t if whole else t.endswith(inside))})
            if len(held) == 1:
                parts[key] = held[0]
            else:
                missing.append(name)
        elif name in CITED:
            if change:
                parts[key] = f"{ident} {CITED[name]}"
            else:
                by_hand.append(name)
        elif name in HELD:
            held = sorted(t[: -len(name)] for t in tracked
                          if t.endswith(f"/consegne/{ident}/{name}"))
            if len(held) == 1:
                parts[name] = held[0]
            elif name == "contribution-policy.json" and not additive:
                by_hand.append(name)
            elif name == "documentazione.md" and not additive and since:
                # Outside the additive mode the documentation session writes what the code
                # session proposed into the documents themselves (R-4): the commit says where.
                parts[name] = f"written into the documents by {sha_full[:12]}"

            else:
                missing.append(name)
        else:
            by_hand.append(name)
    if missing:
        v.refuse(f"the documentation at {sha_full[:12]} does not hold "
                 + ", ".join(f"`{n}`" for n in missing) + f" of {ident} in one place: copy it "
                 f"to `_filoni/<slug>/consegne/{ident}/` and commit it first; where a join has "
                 "already landed that "
                 "folder, which the main line no longer holds, name with `--commit` the commit "
                 "of the thread or of the join that does. Nothing is moved.")
    marked = False
    try:
        _unlinked(target.parent)
        target.parent.mkdir(parents=True, exist_ok=True)
        if blocks:
            _join_into(folder, target, len(blocks) + 1)
            block = {"commit": sha_full[:12], "date": date.today().isoformat(), "parts": parts}
            _write_unfollowed(target / X.MARK, _blocks_text([*blocks, block]))
        else:
            _unlinked(folder)
            if _unlinked(target) is not None:
                raise Unsafe(f"{target} is there already")
            shutil.move(str(folder), str(target))
            lines = [f'commit: "{sha_full[:12]}"', f"date: {date.today().isoformat()}",
                     "parts:" + ("" if parts else " {}")]
            # Quoted where YAML would not read it back as written -- `dropped: ...` holds `: `.
            lines += [f"  {_plain(k)}: {_plain(where)}" for k, where in parts.items()]
            _write_unfollowed(target / X.MARK, "\n".join(lines) + "\n")
        marked = True
        _close_launch(target)
    except Unsafe as e:
        # A link put there after the look above: where it stopped is said.
        if marked:
            v.refuse(f"{e}: `integrate` follows no link in the exchange. The integration is "
                     f"done, `{X.MARK}` written, and the launch file is left as it was, not "
                     "closed. Remove the link -- the link alone, its target as it was.")
        v.refuse(f"{e}: `integrate` follows no link in the exchange, and stopped there: what "
                 f"it had moved is in {target}, what it had not in {folder}, and `{X.MARK}` is "
                 "not written. Remove the link -- the link alone, its target as it was --, look "
                 "at the two folders, and integrate again.")
    print(f"{ident}: moved to {target}, with `{X.MARK}` naming {sha_full[:12]}"
          + (f", block {len(blocks) + 1}." if blocks else "."))
    for k, where in parts.items():
        print(f"  {k}: {where}")
    for name in by_hand:
        print(f"  {name}: not placed. Write in `parts` where it went; `EXC003` says it until "
              "then.")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# `code`, since 4.13.0: the code session launched by the documentation session.

CODE_SINCE = "4.13.0"
# Since 4.14.0 pinned, or no version that reads, the brief reaches the exchange only from the
# documentation session: the first call is given it, `--brief <file>`, or finds the reviewed one
# kept, or the copy of the launch before, and refuses with none of them. Below it, the brief the
# first call finds in `in-arrivo/<ID>/` is the launch's, as in 4.13.0. What protects the launch
# -- the copy, the brief put back, the processes stopped, git without hooks, the alarm -- follows
# the plugin, as the guard does (D-5): only the way the brief is given follows the pin.
BRIEF_SINCE = "4.14.0"
# The copy of the brief a launch was given, beside the state that decides the launch, in the
# person's state folder, which neither the guard nor the recommended sandbox opens to the code
# session (W-10): `brief.md`, the copy; `rivisto.md`, a brief reviewed and not launched yet,
# kept there at the end of its review so that a launch that waits -- for a decision, for the
# person -- does not lose it with the session's scratchpad (D-4); `cartella.txt`, the delivery
# folder it is for, for whoever looks; `stato.json`, the state `code` decides from; `trovati/`,
# each text of the brief found different from the copy, as it was found, and each settings file
# of the worktree, or `.claude`, a first call put back or set aside (`hold_settings`). One folder
# per delivery folder and per machine, named by a print of its path, which the launch file does
# not hold.
COPY, REVIEWED, FOLDER_NAME, STATE, FOUND = ("brief.md", "rivisto.md", "cartella.txt",
                                             "stato.json", "trovati")
# Beside them, from the plugin's 4.17.0, the brief the last launch ran on, written at `--launch`:
# a first call after it says the parts of its brief changed since, and the new launch's first
# prompt names them first (D11).
LAUNCHED = "lanciato.md"
# Beside them, from the plugin's 4.20.0, the drafts the documentation session keeps out of its
# scratchpad, which a restart empties (`draft`): a brief before the end of its review, the
# person's answers to it. Written and read back by this command alone, never in the exchange,
# which the code session writes; removed with the brief kept, by `sweep_copies`.
DRAFTS = "bozze"
DRAFT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
# Every process of a run carries it in its environment, so that those still alive when the run
# ends are found and stopped: the code session's children that left its process group too,
# unless they cleared their environment.
MARK_VAR = "FRAMEWORK_DATA_AI_TRANCHE"
# Beside the mark, the folders the launch gives the code session, which its guard reads alone
# (`hooks/guard.py`, 4.16.0): its worktree, its folder in the exchange, and the person's
# `allowed_dirs` granted, a JSON list of absolute paths, put even empty.
TREE_VAR, FOLDER_VAR, DIRS_VAR = (f"{MARK_VAR}_COPIA", f"{MARK_VAR}_SCAMBIO",
                                  f"{MARK_VAR}_CARTELLE")
# git as this command runs it, and as it prints the commands the documentation session runs in
# the code session's worktree and in the code repository, or gives the person to paste: outside
# the sandbox, with the person's whole access, so with no hook and no fsmonitor, which the code
# session could have written in the code repository, and no `ext` protocol, by which a remote's
# URL runs a command (4.16.0); and a diff with no external driver and no `textconv`. A hook of
# the project still runs on the code session's own commits, inside its sandbox.
SAFE_GIT = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")
NO_DRIVERS = ("--no-ext-diff", "--no-textconv")
# And from the plugin's 4.24.0 no content filter (`filter.<driver>.clean`, `smudge`, `process`):
# a program the configuration names, which `status`, `diff`, a checkout, a merge or a rebase run
# on the files `.gitattributes` gives the driver -- `python -m <module>`, as nbstripout's, imports
# a file of that name the code session left in its worktree, with the person's whole access. Each
# git turns off every driver its configuration names, in any scope, but git-lfs's when its
# commands are git-lfs's own, a program git looks up along the `PATH` -- that `PATH` without its
# empty and relative entries and those inside the worktree or the code repository (`clean_path`),
# so never a file of theirs --: a checkout gives the files and not their pointers. Another
# filter's files are read raw. `critic.py` holds a copy of the reader, and a check holds the
# copies equal.
FILTER_KEYS = r"^filter\..+\.(clean|smudge|process)$"
LFS_COMMANDS = {"clean": "git-lfs clean -- %f", "smudge": "git-lfs smudge -- %f",
                "process": "git-lfs filter-process"}
# And no submodule entered (after the review of the diff of 4.24.0): `status` and a `diff` of the
# worktree run `status` in each submodule -- a repository the code session nested in its worktree
# and added, a gitlink, counts as one --, with that repository's configuration, whose filters
# the keys above, read where the command runs, do not name. `--ignore-submodules=all` on the
# command line, which a `submodule.<name>.ignore` of `.gitmodules` or of the configuration does
# not override, where `-c diff.ignoreSubmodules=all` it does; a submodule's changes, its commit
# and its files, are then not shown -- one in conflict still is. Where git reads the worktree
# alone: a `diff` between commits, or of the index, `--cached`, enters none, and shows a gitlink
# staged. The step of a rebase concluded after a conflict writes the status in the template of
# its message, entering them too, unless `commit.status` is false. And a merge keeps the
# worktree's changes first with `git stash create`, which enters each submodule whose
# `.gitmodules` -- a file the code session writes -- says `ignore = none`: `merge` takes no
# `--ignore-submodules`, and `diff.ignoreSubmodules` yields to that `ignore`, which the
# configuration overrides by name, `-c submodule.<name>.ignore=all` (`merge_options`); the tree
# the merge gives does not change.
NO_SUBMODULES = ("--ignore-submodules=all",)
NO_STATUS_IN_MESSAGE = ("-c", "commit.status=false")


# The folders of a `PATH` read through their links once a process (`clean_path`), but those on a
# drive of Windows mounted in WSL -- `9p` or `drvfs` in the process's table of mounts, `/` aside
# (`SLOW_MOUNTS`) --, compared by their path alone: read through its links each costs tens of
# milliseconds there, half a second a command with the folders of Windows in the `PATH`
# (measured on 2026-12-22), and a link from there into a worktree is not made by chance.
REAL_FOLDERS: dict[str, str] = {}
SLOW_MOUNTS: list[tuple[str, ...]] = []


def slow_mounts() -> tuple[str, ...]:
    """Where the drives of Windows are mounted in WSL (`SLOW_MOUNTS`), read once a process from
    `/proc/self/mounts` (`mounts_of`); none where it does not read."""
    if not SLOW_MOUNTS:
        try:
            with open("/proc/self/mounts", encoding="utf-8", errors="replace") as f:
                SLOW_MOUNTS.append(mounts_of(f.read()))
        except OSError:
            SLOW_MOUNTS.append(())
    return SLOW_MOUNTS[0]


def mounts_of(table: str) -> tuple[str, ...]:
    """The places of a table of mounts whose file system is `9p` or `drvfs`, `/` never: a root on
    one is read through its links, as any."""
    found = []
    for line in table.splitlines():
        parts = line.split()
        if len(parts) > 2 and parts[2] in ("9p", "drvfs"):
            place = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), parts[1])
            if place != os.sep:
                found.append(place)
    return tuple(found)


def clean_path(value: str | None, *places) -> str:
    """`value`, a `PATH`, without its empty and relative entries, which git and Python read as
    the folder a program runs in, and without those that are, or are inside, one of `places`,
    each compared by its path and read through its links (`REAL_FOLDERS`), one on a drive of
    Windows by its path alone (`slow_mounts`); where none is left, the system's default,
    `os.defpath`, read the same way."""
    tops = ({os.path.realpath(p) for p in places}
            | {os.path.normpath(os.path.abspath(p)) for p in places})

    def inside(path: str, top: str) -> bool:
        return path == top or path.startswith(top.rstrip(os.sep) + os.sep)

    def kept(path: str) -> str:
        out = []
        for entry in path.split(os.pathsep):
            if not entry or not os.path.isabs(entry):
                continue
            plain = os.path.normpath(entry)
            if any(inside(plain, t) for t in tops):
                continue
            if not any(inside(plain, m) for m in slow_mounts()):
                if entry not in REAL_FOLDERS:
                    REAL_FOLDERS[entry] = os.path.realpath(entry)
                if any(inside(REAL_FOLDERS[entry], t) for t in tops):
                    continue
            out.append(entry)
        return os.pathsep.join(out)
    return kept(value or "") or kept(os.defpath)


def filters_off(cwd, env: dict) -> tuple[list[tuple[str, str]], str | None]:
    """The keys, each with its value, that turn off the content filters git would run in `cwd`
    with `env`: for each driver the configuration names in any scope -- the system's, the
    person's, the repository's, a worktree's, the environment's --, its three commands empty
    and `required` false, which a filter turned off and still required would make fail; none
    for a driver whose every command is git-lfs's own (`LFS_COMMANDS`), the last value of each
    key counting, as git reads it. Reading the configuration runs nothing. Or, where git does
    not read it, what git said: no key, and the git that follows is not run."""
    try:
        r = subprocess.run(["git", "-C", str(cwd), *SAFE_GIT, "config", "-z", "--get-regexp",
                            FILTER_KEYS], env=env, capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        return [], f"git does not read its configuration in {cwd}: {e}"
    # 1 with nothing printed: no key matches.
    if r.returncode and not (r.returncode == 1 and not r.stdout):
        said = r.stderr.decode("utf-8", "replace").strip()[:300]
        return [], f"git does not read its configuration in {cwd}: {said or r.returncode}"
    drivers: dict[str, dict[str, str]] = {}
    for entry in r.stdout.split(b"\0"):
        if entry:
            key, _, value = os.fsdecode(entry).partition("\n")
            name, _, command = key[len("filter."):].rpartition(".")
            drivers.setdefault(name, {})[command] = value
    off: list[tuple[str, str]] = []
    for name, commands in drivers.items():
        if any(LFS_COMMANDS[c] != value for c, value in commands.items()):
            off += [(f"filter.{name}.{c}", "") for c in ("clean", "smudge", "process")]
            off.append((f"filter.{name}.required", "false"))
    return off, None
# The commands that can write a file through an option of a read: git's `--output`, which
# `log`, `diff` and `show` take, `--output-directory` and `-o` of `format-patch` and `archive`,
# and the validator's `--emit-index` under any prefix argparse takes for it, `--e` the shortest,
# no other option of the validator beginning so. The write guard stops them in the launched
# code session (`hooks/guard.py`, which reads the line as the shell does), and the launch denies
# git's `--output` and the validator's by rule besides, a second layer that alone was not tried
# (`forbidden`). Never proposed, and said apart at the stop (point 8 of the review of 4.14.0):
# what the guard stopped by its own words, what a rule denied by this pattern.
WRITES_A_FILE = re.compile(r"(?:^|\s)git(?:\s+\S+)*?\s+(?:log|diff|show|format-patch|archive)\b"
                           r".*\s--output(?:-directory)?(?![\w-])"
                           r"|(?:^|\s)git(?:\s+\S+)*?\s+(?:format-patch|archive)\b[^;&|\n]*"
                           r"\s-[^-\s]*o|validate\.py\b.*\s--e")
# The `claude` to launch, where the environment names one: the behaviour runner points it at a
# fake that records the call, so that a skill that does not stop at "launch?" starts nothing.
# Not the `PATH`, which the shell of a run takes again from the person's profile.
CLAUDE_VAR = "FRAMEWORK_DATA_AI_CLAUDE"
# Never passed to the code session. The first six take a session off the person's subscription
# or onto another provider: the code session runs on the subscription alone, and the first
# event it writes says where its credential comes from (T-2). `CLAUDECODE` marks a nested
# session, and `CLAUDE_PROJECT_DIR` is read by the hooks before the folder a session starts in:
# kept, the guard of the code session would make its relative paths absolute, and look for its
# scratchpad, from the documentation.
# The last two, and the prefixes below, are the documentation session's own, which Claude Code
# puts in the environment of what it starts (4.16.1): its session and its process, and the
# socket and the token by which another session sends it messages -- kept, the code session, or
# any command it runs, would speak to the session that launched it, or to the others of the
# machine, as that session. The names are Claude Code's, read in its 2.1.346, where
# `CLAUDE_CODE_CHILD_` begins more than one: by prefix, those and any it adds.
# And the person's key to the tracker the project declares (4.18.0, `tracker.ENV_KEY`): the code
# session tells the tracker nothing, and a command it runs would tell it as the person.
# From the plugin's 4.22.2 every other `CLAUDE_*` too, but those the launch needs (`CLAUDE_KEPT`):
# what the person's settings, their profile or the documentation session's own Claude Code put
# there -- the folders of more plugins, `CLAUDE_CODE_PLUGIN_DIRS`, what its starter says of itself
# -- is not the code session's, and the launch sets its own after.
DROPPED_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
               "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
               "CLAUDECODE", "CLAUDE_PROJECT_DIR", "CLAUDE_CODE_SESSION_ID", "CLAUDE_PID",
               "FRAMEWORK_TRACKER_KEY")
DROPPED_PREFIXES = ("CLAUDE_CODE_MESSAGING_", "CLAUDE_CODE_CHILD_")
CLAUDE_PREFIX = "CLAUDE_"
# Kept, of Claude Code's 2.1.353: the folder of its settings; the subscription's login where
# `claude setup-token` gave it; the organisation's settings where they are not in the system's
# folder; and the certificates and the proxy by which an organisation's network reaches
# Anthropic. Without them the code session would not start where the documentation session does,
# or would start without the organisation's settings.
# Kept too, as the person's rules that deny are carried: what turns off the traffic that is not
# the work, and the telemetry an organisation collects, which the person or the organisation set
# in the environment to limit or watch Claude Code.
CLAUDE_KEPT = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_MANAGED_SETTINGS_PATH",
               "CLAUDE_CODE_CLIENT_CERT", "CLAUDE_CODE_CLIENT_KEY",
               "CLAUDE_CODE_CLIENT_KEY_PASSPHRASE", "CLAUDE_CODE_CERT_STORE",
               "CLAUDE_CODE_HTTPS_PROXY", "CLAUDE_CODE_HTTP_PROXY",
               "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "CLAUDE_CODE_ENABLE_TELEMETRY")
# From the plugin's 4.23.0, the signs and the variables of the harness the documentation session
# runs in, which the code session, Claude Code, is not, from Claude Code and from Codex alike:
# Codex's by their prefix -- the thread a command would reach the session that launched it by,
# the switch of the network it leaves set even outside its sandbox (gate G-8), what its 0.179.0
# adds, `CODEX_TOOL_CALL_ID` and `CODEX_VERSION` among them --; pi's, its sign, its session's by
# their prefix, its provider, model and level of reasoning; `AI_AGENT`, which pi and Claude Code
# set, the 4.22.2 let through; and the declaration of the harness. Kept, a command of the code
# session's would read as run in another harness (`hooks/harness.py`), whose session it is not:
# Claude Code gives the code session its own sign, `CLAUDECODE=1`. Apart from `DROPPED_ENV` and
# `DROPPED_PREFIXES`: a `codex` the framework starts itself needs Codex's own, `CODEX_HOME` first.
HARNESS_ENV = ("PI_CODING_AGENT", "PI_PROVIDER", "PI_MODEL", "PI_REASONING_LEVEL", "AI_AGENT",
               "FRAMEWORK_DATA_AI_HARNESS")
HARNESS_PREFIXES = ("CODEX_", "PI_SESSION_")
# Nor does the code session send or take a message of another session's (4.16.1): its tools to
# send and to list the sessions denied, by their bare names, which Claude Code's rules take for
# them, and what comes from another session refused, in the settings the launch passes.
CROSS_SESSION_TOOLS = ("SendMessage", "ListAgents")
CROSS_SESSION_SETTING = ("crossSessionInbound", "refuse")
# Apart from the person's own Claude Code (the plugin's 4.22.2). The code session loads no
# settings of the person's: of the sources Claude Code reads, the worktree's two files alone,
# which this command holds to the base (`HELD_SETTINGS`), and the organisation's, which nothing
# leaves out -- so none of the person's plugins, hooks, allow rules, `env`, skills or
# instructions. No MCP server, by `--strict-mcp-config` with no configuration given, and the
# variable and the setting Claude Code names for the connectors of a claude.ai account. No auto
# memory, by its setting and its variable: the code session neither reads nor writes the memory
# the person's sessions load. This command's plugin by `--plugin-dir`; the person's model, where
# their settings name one, by `--model`.
SETTING_SOURCES = "project,local"
MCP_ISOLATION = ("--strict-mcp-config",)
LAUNCH_ENV = {"ENABLE_CLAUDEAI_MCP_SERVERS": "false", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
# The sandbox the launch passes itself: the three keys `references/workstation.md` recommends and
# a command in it never approved by itself. The launch's settings come after the worktree's, so
# that only the organisation's can weaken it (`sandbox_settings`).
LAUNCH_SANDBOX = {"enabled": True, "allowUnsandboxedCommands": False, "failIfUnavailable": True,
                  "autoAllowBashIfSandboxed": False}
# Its network: the hosts the code repository's own settings declare, and the organisation's --
# never the person's, whose settings are neither loaded nor carried (the owner, 20/12). Claude
# Code ignores the network of a folder's `.claude` files while the folder is not trusted ("This
# folder is not trusted, so these settings in its .claude files are ignored", its 2.1.353), and
# the code session's worktree is a folder nobody trusted: a run on 20/12 found the host the
# project allows refused. So the launch reads them itself from the worktree's two files, which
# `code` holds to the base, never through a link, and passes them: the hosts allowed and those
# denied, each entry a string.
PROJECT_NETWORK = ("allowedDomains", "deniedDomains")
LAUNCH_SETTINGS = {CROSS_SESSION_SETTING[0]: CROSS_SESSION_SETTING[1],
                   "disableClaudeAiConnectors": True, "autoMemoryEnabled": False}
# The witness that the launch's settings were taken whole: a tool of Claude Code's own, listed
# whatever the account or the provider, that they deny and nothing else the launch passes does.
# Claude Code drops a `--settings` it refuses whole: its 2.1.353, the sandbox they configure then
# missing, does not start, and says why (trial of 20/12) -- a stop `fine` with its error. A Claude
# Code that starts without them all the same lists this tool in its first event, or lists none,
# and the run is stopped at its start. It opens another worktree than the one the launch gives,
# which the code session never does.
SETTINGS_WITNESS = "EnterWorktree"
# The programs Claude Code's Bash sandbox needs on Linux, WSL2 included, by the name `which`
# finds and the package's: without them the code session cannot start.
SANDBOX_PROGRAMS = (("bwrap", "bubblewrap"), ("socat", "socat"))
# The tools of Claude Code's 2.1.353 that reach outside the worktree or outlive the run, denied by
# their bare names beside those of the messages; the rest, the code session's work, stays.
OUTSIDE_TOOLS = (
    "RemoteTrigger",         # starts an agent in the cloud
    "PushNotification",      # reaches the person's devices
    "CronCreate", "CronDelete", "CronList",  # prompts on a schedule, after the run, the person's
    "ScheduleWakeup",        # wakes the session after its stop
    "Workflow",              # agents run by a script, beyond what the launch watches
    "Monitor",               # runs a shell command the guard, matched on Bash, does not read
    "PublishPlugin", "SavePlugin",  # write a plugin to a marketplace or the person's Claude Code
    "ShareOnboardingGuide",  # shares with other people
    "ReportFindings",        # findings to a host, where the delivery is the exchange alone
    "McpTaskCheck",          # tasks of MCP servers, none connected
    "ExitWorktree")          # leaves the worktree the launch gives; to enter one, the witness
# No web: the search, the fetch, and the agent that fetches where the session has no fetch of its
# own (Claude Code's 2.1.353 lists it, `web-fetch`). Every agent the code session starts has its
# tools under the same rules, so none reaches the web either.
WEB_TOOLS = ("WebSearch", "WebFetch", "Agent(web-fetch)")
# The same by name, as a stop reads a denial: the tools, and the agents by their type.
LAUNCH_DENIED = frozenset((*CROSS_SESSION_TOOLS, *OUTSIDE_TOOLS, SETTINGS_WITNESS,
                           *(t for t in WEB_TOOLS if "(" not in t)))
LAUNCH_AGENTS = frozenset(t[len("Agent("):-1] for t in WEB_TOOLS if t.startswith("Agent("))
# Of the person's settings, what the launch carries into its own: the rules that deny or ask,
# which under `dontAsk` can only take away, and the paths their sandbox denies reading, which can
# only restrict it -- each entry a string, one that is not left out alone. Nothing else of theirs
# but the model, on the command line, where Claude Code says a value it refuses.
CARRIED_RULES = ("deny", "ask")
MODEL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@\[\]-]{0,127}")
# The first six again, as Claude Code reads them from the `env` block of its settings too, where
# no environment of this command's reaches them: there the first event says `none` for all but
# the key (trial of 9/11, after the review of step 1), and the run goes to another provider, an
# address or a token unseen. A settings file that sets one is refused before any launch, said
# with its file and line; `apiKeyHelper` with them, which the first event names, refused before
# rather than stopped after. A `CLAUDE_CODE_USE_*` set to a value that turns it off is no
# provider.
PROVIDER_ENV = DROPPED_ENV[:6]
TURNED_OFF = ("", "0", "false", "no", "off")
# Where the code session's process is watched with POSIX calls: on Windows outside WSL
# `os.kill(pid, 0)` ends the process it asks about, and process groups do not exist. `code` is
# refused there, and the listing does not ask.
WINDOWS = os.name == "nt"
GIT_ENV = {"LC_ALL": "C", "LANG": "C", "GIT_TERMINAL_PROMPT": "0"}
STOPS = ("negata", "account", "domanda", "consegna", "fine")
# The output of one run, in the outputs folder, under the name the command gives it and no other.
OUTPUT_NAME = re.compile(r"^[A-Z]{2,3}-\d{3,}-[0-9a-f]{8}-\d+\.jsonl$")
# A session and a commit as this command writes them in the launch file, which the code session
# can write too: never an option on a command line, `claude --resume` or `git log`.
SESSION_ID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
COMMIT_ID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
# Never the code session's, even on a yes: the push and the merge request, which the
# documentation session makes (R-1). Denied, they are said apart, and are no question, where
# they are the whole line, read at the start of each of its commands.
# What may stand before a command -- `env`, assignments -- and git with its own options, those
# whose value may follow a space named.
_LEAD = r"^\s*\(?\s*(?:env\s+(?:-\S+\s+)*)?(?:[A-Za-z_]\w*=\S*\s+)*"
_GIT = (r"git(?:\s+-[Cc]\s+\S+|\s+--(?:git-dir|work-tree|namespace|config-env|exec-path)"
        r"(?:=|\s+)\S+|\s+--[A-Za-z][\w-]*(?:=\S+)?)*")
_NOT_B = (rf"{_GIT}\s+push|gh\s+pr\s+(?:create|merge)|glab\s+mr\s+(?:create|merge)")
NOT_B = re.compile(rf"{_LEAD}(?:{_NOT_B})\b")
# The commit of a step of a rebase, which the documentation session runs on the person's yes and
# never grants (R-27): its `--continue`, and with a rebase in progress a `git commit` too; with
# a merge of the base in progress, the commit that concludes it, `git commit` or `git merge
# --continue` (V-5).
CONTINUE = re.compile(rf"{_LEAD}{_GIT}\s+rebase\s+--continue\b")
COMMIT = re.compile(rf"{_LEAD}{_GIT}\s+(?:commit|merge\s+--continue)\b")
# The same anywhere on a line -- among other commands, inside `bash -c "..."`, or only in the
# text of a message, which nothing here tells apart --: such a line gets no rule, which would
# grant it too, and the stop says so.
NOT_B_ANYWHERE = re.compile(rf"(?:^|[^\w-])(?:{_NOT_B}|{_GIT}\s+rebase\s+--continue)\b")
COMMIT_ANYWHERE = re.compile(rf"(?:^|[^\w-]){_GIT}\s+(?:commit|merge\s+--continue)\b")
# Where a line of the shell holds more than one command. A separator inside quotes splits a
# message too: what is read here is only whether every command, or some, is one of the above.
SEPARATORS = re.compile(r"&&|\|\||;|\||\n")
# `*`, which Claude Code reads in a Bash rule as a wildcard -- `Bash(rm -rf build/*)` grants
# other commands than the one denied --, and `?` and `[`, held alike as the shell's pattern
# characters: a command holding one becomes no rule (4.16.0).
PATTERN = re.compile(r"[*?\[]")
# A value beside a name, in a command denied or an answer: withheld in the launch file, which
# like `risorse.md` never holds one. The name stays, so the prose still reads.
WITHHELD = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)(\s*=\s*)(\"[^\"]*\"|'[^']*'|[^\s,;)]+)")
COMMAND_KINDS = ("test", "prepare", "generated", "link")
GUARD_SAYS = "The framework's write guard"
# How the guard stops a read that writes a file (`hooks/guard.py`, `decide_bash`).
GUARD_STOPS_A_READ = "The framework's write guard stops this command"
# How the guard asks the code session to write a command again, without what the shell expands
# before it runs (`hooks/guard.py`, `REWRITE`, 4.16.0): said apart, never a stop on its own.
GUARD_ASKS_A_REWRITE = "The framework's guard cannot read this command as written"
# How the guard stops a write of the launched code session whose launch folders it does not find
# (`hooks/guard.py`, `decide_launched`, 4.16.0): a stop of its own, with no rule to propose.
GUARD_LOST = "the launch did not give this code session the folders it writes"
# How Claude Code says that a hook stopped the prompt of a run before the code session read it
# -- `UserPromptSubmit operation blocked by hook: <why>`, a text of its 2.1.346, not seen in a
# run --: the run did nothing, and its stop is no delivery and no limit of the account (4.16.1).
HOOK_BLOCKED = re.compile(r"\b([A-Z][A-Za-z]+) operation blocked by hook:?\s*(.*)", re.S)
# What the result of a run says of the subagents the code session started, seen in a run of
# Claude Code's 2.1.346: `subagent_stats`, with `spawned`, `completed`, `failed` and `killed` by
# `parent`, `user` and `system`, as they stood when the result was written. Whether they count
# the run or the whole session a resume continues is not known: the stop reads them so as to be
# right either way, against the counts of the stop before, which the state keeps (4.16.1). A
# result without them says nothing of the subagents.
SUBAGENT_STATS = "subagent_stats"
SUBAGENT_COUNTS = ("spawned", "completed", "failed")
SUBAGENT_KILLED = ("parent", "user", "system")
# How the guard stops a commit of the launched code session while a merge or a rebase is in
# progress in its worktree, or where it cannot tell (`hooks/guard.py`, `STEP`, 4.17.0): the
# commit of that step stays the documentation session's, a stop as before the commit was granted.
GUARD_STOPS_A_COMMIT = "The framework's guard stops this commit"
# How the guard stops a git command in a form the launch does not grant (`hooks/guard.py`, `FORM`,
# 4.17.0): a git command not granted, an alias among them, an option of git's before its command,
# a `GIT_*=` on the line, `--continue` with no step in progress, a commit with `--amend`,
# `--no-verify`, `-n`, or a file git reads outside the worktree and the folder. No rule.
GUARD_STOPS_A_FORM = "The framework's guard stops this git command"
# How the guard stops a command with its output redirected to a file (`hooks/guard.py`,
# `REDIRECT`, 4.17.0): every command but to `/dev/null` or a descriptor; no rule, and the stop
# says to run it without.
GUARD_STOPS_A_REDIRECT = "The framework's write guard stops this redirection"
# The diff the launched code session writes for its reviser, which runs no command, in its folder
# in the exchange (4.17.0): written by `review_diff.py`, a command the launch grants whole, which
# takes the worktree and the folder from the run's environment -- never a redirection of the
# shell, whose target Claude Code checks apart from the rule and whose fate under `dontAsk` and
# the sandbox was not tried. Its name begins with a dot, which the exchange's readers have passed
# over since 4.6.0: no finding at any version pinned -- a validator of a copy at an earlier
# version included --, and no delivery. `review_diff.py` holds the same name.
REVIEW_DIFF = ".revisione.diff"
REVIEW_DIFF_SCRIPT = Path("skills") / "audit" / "scripts" / "review_diff.py"
# The file of the code session's commit message (4.17.0): in its folder in the exchange, under a
# fixed name beginning with a dot -- no delivery, no finding --, so that the worktree stays clean
# and the rule that grants the commit names one file, whole.
COMMIT_MESSAGE = ".messaggio-commit"
# The choices a launched code session takes in the documentation's name (the plugin's 4.22.0):
# what the brief and the change leave open and the code cannot, one entry each -- the choice, why,
# what it costs if it is wrong --, in `evidenze/`, whose names are free, so that no new fixed name
# and no new check come with it, and a delivery with no choice writes no file. Not `scelte.md`:
# `work.py` reads every file of `_filoni/` with that name as a thread's table of the choices of
# form, and the delivery of a hotfix comes onto its branch under `_filoni/`. The documentation
# session reads it before it writes what the delivery brings, and puts each choice to its person.
CODE_CHOICES = "evidenze/scelte-di-codice.md"


def _withhold(text: str) -> str:
    return WITHHELD.sub(lambda m: f"{m.group(1)}{m.group(2)}<trattenuto>", text)


def _now() -> str:
    """To the microsecond: a stop compares it with the times of the files a run wrote, and a
    question written in one run must not read as new in the run that answers it."""
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="microseconds")


def _when(text: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(text) if text else None
    except ValueError:
        return None


# The launch whose code repository git is held to (4.16.0): before git runs in that repository,
# or in the code session's worktree, `Code.held_git` checks the repository's `.git`, reading
# files alone. One per command, set by `Code`.
_HELD: list = []


def _git_in(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    """git with no prompt and no translation, never an exception: a failure is its exit code.
    With no hook, no fsmonitor and no `ext` protocol (`SAFE_GIT`): this command runs outside the
    sandbox, in the code repository the code session works in, and a hook it wrote there would
    run with the person's whole access. The only place this command starts git from: in the code
    repository of the launch, or in the code session's worktree, never before the repository's
    `.git` is checked, reading files alone (`Code.held_git`, 4.16.0) -- not as it should be,
    git is not run, and the command stops. From the plugin's 4.24.0 with no content filter but
    git-lfs's own (`filters_off`), and a driver whose name the command line cannot hold stops the
    command too."""
    for code in _HELD:
        code.held_git(Path(cwd))
    return _run_git(cwd, *args)


def git_env(cwd) -> dict:
    """The environment of a git run in `cwd`, or printed for it: the person's, `GIT_ENV`, and a
    `PATH` with no folder of the code session's (`clean_path`, after the review of the diff of
    4.24.0) -- `cwd`, and each code repository git is held to with the code session's worktree
    of it --, where git would find git-lfs, the one filter it leaves on, and Python git itself."""
    env = {**os.environ, **GIT_ENV}
    places = [cwd, *(p for code in _HELD for repo in code.held
                     for p in (repo, code.tree_of(repo)))]
    env["PATH"] = clean_path(env.get("PATH"), *places)
    return env


def _run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    """`_git_in` without the check: only for git's own word on the folder the check found. With
    no content filter but git-lfs's own (`filters_off`, 4.24.0): its configuration not read, git
    is not run, a failure; and with no folder of the code session's on its `PATH` (`git_env`)."""
    env = git_env(cwd)
    off, problem = filter_options(cwd, env)
    if problem is not None:
        return subprocess.CompletedProcess(args, 1, "", problem)
    try:
        return subprocess.run(["git", "-C", str(cwd), *SAFE_GIT, *off, *args],
                              capture_output=True, text=True, env=env, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        return subprocess.CompletedProcess(args, 1, "", str(e))


def merge_options(tree: Path) -> list[str]:
    """`-c submodule.<name>.ignore=all` for each name of a submodule that `.gitmodules` declares,
    where git looks for it -- the worktree's file, the index's, `HEAD`'s --, read as a
    configuration, which runs nothing: given to each merge this command runs in `tree`. A name
    the command line cannot hold, with a `=` or a line's end, refuses the command, git not run
    but to read it."""
    names: set[str] = set()
    for source in (("--file", ".gitmodules"), ("--blob", ":.gitmodules"),
                   ("--blob", "HEAD:.gitmodules")):
        if source[0] == "--file" and not (Path(tree) / ".gitmodules").is_file():
            continue
        r = _git_in(tree, "config", "-z", *source, "--name-only", "--get-regexp",
                    r"^submodule\.")
        for key in (r.stdout.split("\0") if r.returncode == 0 else []):
            name, _, _ = key[len("submodule."):].rpartition(".")
            if key.startswith("submodule.") and name:
                names.add(name)
    for name in sorted(names):
        if "=" in name or "\n" in name:
            v.refuse(f"`.gitmodules` in {tree} names a submodule, {name!r}, that this command "
                     "cannot give git on its command line, where each merge leaves submodules "
                     "out of its reading (`-c submodule.<name>.ignore=all`): rename it, or "
                     "remove it; git is not run.")
    return [x for name in sorted(names) for x in ("-c", f"submodule.{name}.ignore=all")]


# The name of a filter's driver as this command gives it to git on its command line, and prints
# it for the person to paste: `-c filter.<name>.clean=` cannot hold a `=` in the name, and a line
# pasted in a shell not a space nor a quote. Any other name -- the configuration takes it, quoted
# -- refuses the command (4.24.0).
FILTER_NAME = re.compile(r"[A-Za-z0-9._-]+")


def filter_options(cwd: Path, env: dict) -> tuple[list[str], str | None]:
    """`filters_off` as options of git's command line, `-c key=value` each; a driver whose name
    `FILTER_NAME` does not take refuses the command, git not run."""
    off, problem = filters_off(cwd, env)
    for key, _ in off:
        name = key[len("filter."):].rpartition(".")[0]
        if not FILTER_NAME.fullmatch(name):
            v.refuse(f"the git configuration of {cwd} names a content filter, {name!r}, whose "
                     "name this command cannot give git on its command line, where it turns "
                     "every filter off but git-lfs's (`-c filter.<name>.clean=`, letters, digits, "
                     "`.`, `_` and `-` alone). Rename the driver, in the configuration and in "
                     "`.gitattributes`, or remove it; git is not run.")
    return [x for key, value in off for x in ("-c", f"{key}={value}")], problem


def _out(cwd: Path, *args: str) -> str:
    r = _git_in(cwd, *args)
    return r.stdout.strip() if r.returncode == 0 else ""


def shown_git(tree: Path) -> str:
    """git as a command the documentation session runs in the code session's worktree or in the
    code repository, or gives the person to paste, is printed: with no hook, no fsmonitor and no
    `ext` protocol, as this command runs it -- every such line, `risorse.md`'s too (4.16.0) --,
    and from the plugin's 4.24.0 with the filters turned off as this command turns them off, the
    configuration read where the repository's `.git` was checked (`Code.held_git`); not read,
    none, and the line fails as git would."""
    for code in _HELD:
        code.held_git(Path(tree))
    off, _ = filter_options(tree, git_env(tree))
    return f"git -C {tree} {' '.join((*SAFE_GIT, *off))}"


def config_keys(path: Path) -> tuple[list[str], str | None]:
    """The keys a git configuration file gives, read without git, each `section.name=value` in
    the file's order, and a line that does not read as a section or a key kept whole, so that
    what this reading misses still counts: none where the file is missing, or holds nothing but
    blanks and comments, which git reads as none -- Claude Code writes one empty at its start.
    Or what is wrong with it: a link, not a file, a file that does not read (4.16.0)."""
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        return [], None
    except OSError:
        return [], f"{path} does not read"
    if not stat.S_ISREG(mode):
        return [], f"{path} is not a file" + (" but a link" if stat.S_ISLNK(mode) else "")
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return [], f"{path} does not read"
    keys: list[str] = []
    section = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line[0] in "#;":
            continue
        head = re.fullmatch(r'\[\s*([A-Za-z0-9.-]+)(?:\s+"((?:[^"\\]|\\.)*)")?\s*\](.*)', line)
        if head:
            section = head.group(1).lower() + (f".{head.group(2)}" if head.group(2) is not None
                                               else "")
            line = head.group(3).strip()
            if not line or line[0] in "#;":
                continue
        key = re.fullmatch(r"([A-Za-z][A-Za-z0-9-]*)\s*(?:=\s*(.*))?", line)
        keys.append(f"{section}.{key.group(1).lower()}" + (f"={key.group(2)}" if key.group(2)
                                                           is not None else "")
                    if key and section else f"?{raw}")
    return keys, None


def _config_key_name(entry: str) -> str:
    """A key of `config_keys` by its name alone, never its value; a line that is no key, said
    so."""
    return "a line that reads as no key" if entry.startswith("?") else \
        f"`{entry.split('=', 1)[0]}`"


_MAIN_GIT: list = []


def main_git(repo: Path) -> Path | None:
    """The git folder of a main checkout, as the write guard defines it (`hooks/guard.py`,
    `main_git`): its `.git`, a folder, not a link, with no `commondir`. The guard loaded once."""
    if not _MAIN_GIT:
        _MAIN_GIT.append(_guard())
    return _MAIN_GIT[0].main_git(repo)


def state_folder() -> Path:
    """The person's state folder for the framework: the same for every session of the machine,
    since a resume is made from any of them, and outside the folder of the repositories, where
    neither the guard nor the recommended sandbox lets the code session write. Not `$TMPDIR`,
    which a sandbox moves and a restart empties."""
    state = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(state) / "framework-data-ai"


def outputs_folder() -> Path:
    """Where the output of each run of a code session is written while it runs: the person's,
    because an output holds what the run read."""
    return state_folder() / "uscite"


def copies_folder() -> Path:
    """Where the copy of each launch's brief is kept, beside the state that decides it."""
    return state_folder() / "brief"


def copy_key(folder: Path) -> str:
    """The name of a delivery folder's copy: the first sixteen characters of the sha-256 of its
    absolute path, so that nothing written in the exchange moves it."""
    return hashlib.sha256(str(folder).encode("utf-8")).hexdigest()[:16]


def _private(path: Path) -> None:
    """A folder of the person's alone, as the outputs are."""
    path.mkdir(parents=True, exist_ok=True)
    try:
        path.chmod(0o700)
    except OSError:
        pass


def _write_whole(path: Path, text: str) -> None:
    """A file of the state folder, written whole or not at all."""
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(6)}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        with open(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


class Unsafe(Exception):
    """The delivery folder, or a name in it, is not what this command writes: a link, or not a
    folder. Nothing is written through it."""


def read_at(folder: int, name: str) -> tuple[str | None, str]:
    """A file of the delivery folder, opened from the folder's descriptor without following a
    link: its text and `file`, or `None` and what stands there instead -- `missing`, `a link to
    <target>`, `not a file`. Opened without blocking, so that a fifo in its place does not hold
    the documentation session."""
    try:
        st = os.stat(name, dir_fd=folder, follow_symlinks=False)
    except FileNotFoundError:
        return None, "missing"
    if stat.S_ISLNK(st.st_mode):
        try:
            return None, f"a link to {os.readlink(name, dir_fd=folder)}"
        except OSError:
            return None, "a link"
    if not stat.S_ISREG(st.st_mode):
        return None, "not a file"
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    except OSError as e:
        return None, f"not readable ({e.strerror or e})"
    with open(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None, "not a file"
        return f.read().decode("utf-8", errors="replace"), "file"


def write_at(folder: int, name: str, text: str) -> None:
    """A file of the delivery folder written whole: into a name of its own, created new and
    never through a link (`O_CREAT|O_EXCL`, as `tempfile.mkstemp`), which then takes the place
    of `name` -- a link standing there is replaced, its target left as it was. This command
    writes there outside the sandbox, with the person's whole access, where the code session
    could have put a link in place of the name, or of the name a fixed temporary file would have."""
    tmp = f".{name}.{secrets.token_hex(6)}"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=folder)
    try:
        with open(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, name, src_dir_fd=folder, dst_dir_fd=folder)
    except IsADirectoryError as e:
        os.unlink(tmp, dir_fd=folder)
        raise Unsafe(f"`{name}` is a folder") from e
    except BaseException:
        try:
            os.unlink(tmp, dir_fd=folder)
        except OSError:
            pass
        raise


def _differences(was: str, found: str | None, kind: str) -> list[str]:
    """The lines of a brief as they were (the copy) and as they were found, without saying who
    wrote them: nothing here knows."""
    if found is None:
        return [f"    in its place: {kind}"]
    lines = list(difflib.unified_diff(was.splitlines(), found.splitlines(), "as it was",
                                      "as it was found", n=0, lineterm=""))
    shown = [f"    {line}" for line in lines[2:] if not line.startswith("@@")]
    return shown[:40] + ([f"    ... and {len(shown) - 40} line(s) more"] if len(shown) > 40
                         else [])


def _marked(marker: str) -> list[tuple[int, int]] | None:
    """The processes of this user whose environment carries `marker`, each with its process
    group, read in `/proc`: `None` where there is none, and so nothing can be told. A process
    ended and not reaped is not among them."""
    proc = Path("/proc")
    if not (proc / "self" / "environ").is_file():
        return None
    needle, me, found = f"{MARK_VAR}={marker}".encode(), os.getuid(), []
    for entry in proc.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            if entry.stat().st_uid != me \
                    or needle not in (entry / "environ").read_bytes().split(b"\0"):
                continue
            line = (entry / "stat").read_text()
            state, _, group = line[line.rindex(")") + 2:].split()[:3]
        except (OSError, ValueError):
            continue
        if state != "Z":
            found.append((int(entry.name), int(group)))
    return found


def stop_run(group, marker, fresh: bool) -> list[int]:
    """Stop every process of a run that is still alive: its process group, and every process of
    this user that carries its mark, which finds those that left the group too, where `/proc`
    tells (Linux, WSL). `SIGTERM`, then `SIGKILL`. The group is signalled only where it is the
    run's: just after its first process ended (`fresh`), or where a process carrying the mark
    is still in it -- a group whose processes are all gone may have given its number to another.
    The processes still alive after both, which a resume waits for."""
    if WINDOWS or not isinstance(group, int) or isinstance(group, bool) or group <= 1:
        return []
    marker = marker if isinstance(marker, str) and marker else None

    def group_alive() -> bool:
        try:
            os.killpg(group, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        return True

    for sig in (signal.SIGTERM, signal.SIGKILL):
        found = _marked(marker) if marker else None
        ours = fresh or any(g == group for _, g in found or [])
        if ours:
            try:
                os.killpg(group, sig)
            except (ProcessLookupError, PermissionError):
                ours = False
        for pid, _ in found or []:
            try:
                os.kill(pid, sig)
            except (ProcessLookupError, PermissionError):
                pass
        if not found:
            # None carrying the mark, or nothing can tell: the group's own, if it was signalled
            # and still has some, get the second signal.
            if ours and sig == signal.SIGTERM and group_alive():
                time.sleep(0.3)
                continue
            return []
        for _ in range(30):
            time.sleep(0.1)
            if not _marked(marker):
                return []
    return [pid for pid, _ in _marked(marker) or []]


def sandbox_notice(missing: list[str]) -> str:
    """What the copy of the brief rests on, said as a fact where the settings do not declare
    the sandbox as recommended (risposta 4)."""
    return ("The settings the code session reads do not declare " + ", ".join(missing)
            + " (`references/workstation.md`, *The Bash sandbox, recommended*): only with the "
            "sandbox on are the copy of the brief, its state and the code repository's "
            "configuration out of the code session's reach; without it, a `test:` the launch "
            "grants runs the code it writes with the person's whole access.")


# The three keys `references/workstation.md` recommends for the Bash sandbox: the key, the value
# recommended, and how it is said.
SANDBOX_KEYS = (("enabled", True, "`sandbox.enabled: true`"),
                ("allowUnsandboxedCommands", False, "`allowUnsandboxedCommands: false`"),
                ("failIfUnavailable", True, "`failIfUnavailable: true`"))


# The settings files of the code session's worktree, which it can write itself -- its Write and
# Edit no more, since 4.14.0, and its shell without the recommended sandbox; under it the trial of
# 7/12 found `.claude/settings.local.json` closed, `.claude/settings.json` untried --: held by
# this command, put back whole to the version of the base the branch stands on at every first
# call (4.16.0), and kept whole in the state with the rest of the worktree's configuration
# (`take_inventory`), which `--launch`, `--resume` and a first call made again compare before
# they write. The organisation's are theirs, and only said; the person's, from the plugin's
# 4.22.2, the code session does not load.
HELD_SETTINGS = (".claude/settings.json", ".claude/settings.local.json")
_NONE = object()
# What Claude Code loads from the worktree at a resume besides those two (4.16.0): every file
# under a folder `.claude`, at any depth -- skills, rules, agents, commands, hooks' scripts --,
# and these files wherever they are, the `CLAUDE_FILES` the launched session's guard never lets
# it write (`hooks/guard.py`). Names compared without regard to case, as a disk that ignores it
# loads them. From the plugin's 4.23.0, as the guard, what Codex and pi load in a session the
# person opens there: every file under a folder `.codex`, `.agents` or `.pi`, at any depth, and
# `AGENTS.override.md`, which they read in place of `AGENTS.md` -- a change between two runs is
# seen as one of `.claude`.
CLAUDE_FILES = ("CLAUDE.md", "CLAUDE.local.md", ".mcp.json", "AGENTS.md", "AGENTS.override.md")
HARNESS_FOLDERS = (".claude", ".codex", ".agents", ".pi")
# The key an inventory taken by the plugin's 4.23.0 or later holds, with the folders it visited:
# one without it was taken before, and the files only the later visit counts are not read as
# written since (`inventory_changes`) -- they were there, and nobody counted them.
INVENTORY_FOLDERS = "cartelle"
# The folders the visit of the worktree does not enter: git's, the packages' a preparation
# installs, and every folder whose name begins with a dot -- `.venv` among them -- but those of
# `HARNESS_FOLDERS`.
UNVISITED = (".git", "node_modules")
# Under a `.claude` folder, the one Claude Code writes as a probe of the file system and reads
# no configuration from: written during a run, it is no change a resume should stop on. A file
# there that a settings file names is kept all the same, as every file named (`_named`).
CLAUDE_PROBE = ".cc-writes"
# The framework's variables, which the launch gives the code session and its guard alone (the
# mark and the three beside it, `MARK_VAR`): a settings file of the worktree never sets one.
FRAMEWORK_ENV = "FRAMEWORK_DATA_AI_"


def read_held(tree: Path, rel: str) -> tuple[str | None, str]:
    """A settings file of the worktree, read from the worktree's descriptor without following a
    link, neither `.claude` nor the file: its text and `file`, or `None` and what stands there
    instead -- `missing`, `a link to <target>`, `not a file`, or `.claude` a link or no folder."""
    folder, name = rel.split("/")
    try:
        top = os.open(tree, os.O_RDONLY | os.O_DIRECTORY)
    except OSError as e:
        return None, f"not readable ({e.strerror or e})"
    try:
        try:
            st = os.stat(folder, dir_fd=top, follow_symlinks=False)
        except FileNotFoundError:
            return None, "missing"
        if stat.S_ISLNK(st.st_mode):
            try:
                return None, f"`{folder}` a link, to {os.readlink(folder, dir_fd=top)}"
            except OSError:
                return None, f"`{folder}` a link"
        if not stat.S_ISDIR(st.st_mode):
            return None, f"`{folder}` not a folder"
        try:
            fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=top)
        except OSError as e:
            return None, f"not readable ({e.strerror or e})"
        try:
            return read_at(fd, name)
        finally:
            os.close(fd)
    finally:
        os.close(top)


def settings_box(text: str | None) -> dict:
    """What a settings text declares of the three keys, as it declares them: nothing where it
    does not read as JSON."""
    try:
        data = json.loads(text) if text is not None else None
    except ValueError:
        return {}
    box = data.get("sandbox") if isinstance(data, dict) else None
    return {k: box[k] for k, _, _ in SANDBOX_KEYS if isinstance(box, dict) and k in box}


def held_weakened(was: dict | None, now: dict | None) -> list[str]:
    """Of the three keys, those a settings file of the worktree weakens against what it said
    before -- the base's version, or the file at the first call --: one it declared as
    recommended and declares otherwise now, or no more; or one it left out and now sets
    otherwise. Each said with what the file says now."""
    was, now = was or {}, now or {}
    out = []
    for key, want, shown in SANDBOX_KEYS:
        before, after = was.get(key, _NONE), now.get(key, _NONE)
        if after is want:
            continue
        if before is want or (before is _NONE and after is not _NONE):
            out.append(f"{shown} " + ("no longer declared" if after is _NONE
                                      else f"set to {json.dumps(after)}"))
    return out


def held_link(kind: str) -> bool:
    """A link at a settings file's name, or in place of `.claude`: never read through. From
    anything else that is no file -- a folder, a file the person cannot open, `.claude` no
    folder -- Claude Code, the person's process, reads no settings, as from none."""
    return kind.startswith(("a link", "`.claude` a link"))


def held_now(tree: Path) -> dict:
    """What each settings file of the worktree says of the three keys, kept at the first call
    for `--launch` and `--resume`: what stands there where it is a link, `None` where it says
    nothing, missing or no file."""
    out = {}
    for rel in HELD_SETTINGS:
        found, kind = read_held(tree, rel)
        out[rel] = kind if held_link(kind) else (settings_box(found) if kind == "file" else None)
    return out


def held_text(found: str | None, kind: str) -> str | dict | None:
    """A settings file of the worktree as the inventory keeps it: its text; what stands in its
    place, `{"posto": ...}`, where that is a link, never read through -- never a string, so that
    no text a file holds reads as one --; `None` where Claude Code reads nothing there --
    missing, or no file (`held_link`)."""
    if kind == "file":
        return found
    return {"posto": kind} if held_link(kind) else None


def _same_text(a, b) -> bool:
    """Two texts of a settings file the same but for the ends of their lines, which git may check
    out as Windows has them; what stands in place of one (`held_text`) the same as itself."""
    if not isinstance(a, str) or not isinstance(b, str):
        return a == b
    return a.replace("\r\n", "\n") == b.replace("\r\n", "\n")


def _settings_object(text) -> dict | None:
    """A settings text as the JSON object it holds: empty for none, or for what stands in place
    of the file (`held_text`); `None` where it does not read as one."""
    if not isinstance(text, str):
        return {}
    try:
        data = json.loads(text)
    except (ValueError, RecursionError):
        return None
    return data if isinstance(data, dict) else None


def _key_name(key: str) -> str:
    """A key a settings file names, as a message says it: escaped, and short."""
    return json.dumps(key, ensure_ascii=False)[1:-1][:80]


def _shown(name) -> str:
    """A name the code session may have chosen -- a path in the worktree or the exchange, a
    link's target -- as a message says it: its control characters escaped, so that it adds no
    line to what an alarm or a refusal says (4.16.0)."""
    return re.sub(r"[\x00-\x1f\x7f]", lambda m: f"\\x{ord(m.group()):02x}", str(name))


def held_keys(was: str | None, now: str | None) -> list[str]:
    """The keys that differ between two texts of a settings file: those of the first level, and
    those of `sandbox` and of `permissions` one by one. Names alone, never a value."""
    a, b = _settings_object(was), _settings_object(now)
    if a is None or b is None:
        return ["the whole file, which does not read as a JSON object"]
    out = []
    for key in sorted(set(a) | set(b)):
        inner_a, inner_b = a.get(key, {}), b.get(key, {})
        if key in ("sandbox", "permissions") and isinstance(inner_a, dict) \
                and isinstance(inner_b, dict):
            out += [f"`{_key_name(key)}.{_key_name(k)}`"
                    for k in sorted(set(inner_a) | set(inner_b))
                    if inner_a.get(k, _NONE) != inner_b.get(k, _NONE)]
        elif a.get(key, _NONE) != b.get(key, _NONE):
            out.append(f"`{_key_name(key)}`")
    return out


def framework_env(text: str | None) -> list[str]:
    """The framework's variables (`FRAMEWORK_ENV`) a settings text sets in its `env`, named, never
    their values."""
    data = _settings_object(text)
    env = data.get("env") if isinstance(data, dict) else None
    if not isinstance(env, dict):
        return []
    return sorted(_key_name(k) for k in env if k.upper().startswith(FRAMEWORK_ENV))


def held_env(tree: Path) -> list[str]:
    """Each settings file of the worktree that sets the framework's variables in its `env`, with
    their names: always refused (4.16.0), as they would hand the code session's guard another
    worktree, delivery folder or folders than the launch's, or mark another process as its."""
    out = []
    for rel in HELD_SETTINGS:
        found, kind = read_held(tree, rel)
        names = framework_env(found if kind == "file" else None)
        if names:
            out.append(f"{tree / rel}: " + ", ".join(f"`env.{n}`" for n in names))
    return out


def _print_at(top: int, name: str, keep: bool = False) -> tuple[str | None, bytes | None]:
    """A name in a folder of the worktree as the inventory keeps it, never through a link and
    never opening what is no file: `link:<target>`; `sha256:<hex>`, with the bytes where `keep`
    asks for them, the file read a piece at a time otherwise; `None` for anything else -- a
    folder, a fifo, a file the person cannot open, nothing."""
    try:
        st = os.stat(name, dir_fd=top, follow_symlinks=False)
    except OSError:
        return None, None
    if stat.S_ISLNK(st.st_mode):
        try:
            return f"link:{os.readlink(name, dir_fd=top)}", None
        except OSError:
            return "link:", None
    if not stat.S_ISREG(st.st_mode):
        return None, None
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=top)
    except OSError:
        return None, None
    digest, pieces = hashlib.sha256(), []
    with open(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None, None
        for piece in iter(lambda: f.read(1 << 20), b""):
            digest.update(piece)
            if keep:
                pieces.append(piece)
    return "sha256:" + digest.hexdigest(), (b"".join(pieces) if keep else None)


def _visit(top: int, prefix: str, inside: bool, found: dict, servers: dict) -> None:
    """The visit of a folder of the worktree for the inventory (`take_inventory`): never through a
    link, each folder opened from its parent's descriptor."""
    try:
        names = sorted(os.listdir(top))
    except OSError:
        return
    claude = {n.casefold() for n in CLAUDE_FILES}
    for name in names:
        rel, folded = prefix + name, name.casefold()
        here = inside or folded in HARNESS_FOLDERS
        try:
            st = os.stat(name, dir_fd=top, follow_symlinks=False)
        except OSError:
            continue
        if stat.S_ISDIR(st.st_mode):
            if not here and (folded in UNVISITED or name.startswith(".")):
                continue
            if inside and folded == CLAUDE_PROBE and prefix.rstrip("/").rsplit("/", 1)[-1] \
                    .casefold() == ".claude":
                continue
            try:
                fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=top)
            except OSError:
                continue
            try:
                _visit(fd, rel + "/", here, found, servers)
            finally:
                os.close(fd)
        elif here or folded in claude:
            kept, data = _print_at(top, name, keep=folded == ".mcp.json")
            if kept is not None:
                found[rel] = kept
                if folded == ".mcp.json" and data is not None:
                    servers[rel] = data


def _strings(data) -> list[str]:
    """Every string a JSON value holds, at any depth, its keys left out."""
    if isinstance(data, str):
        return [data]
    if isinstance(data, dict):
        return [s for value in data.values() for s in _strings(value)]
    if isinstance(data, list):
        return [s for value in data for s in _strings(value)]
    return []


def _named(tree: Path, top: int, word: str) -> tuple[str, str] | None:
    """A word of the configuration that names a file of the worktree, against the worktree or
    with `$CLAUDE_PROJECT_DIR`: its path and how the inventory keeps it, the first link on the way
    kept at its own path; `None` where it names no file of the worktree. A `..` names none: the
    shell would read it through the links on the way."""
    for var in ("${CLAUDE_PROJECT_DIR}", "$CLAUDE_PROJECT_DIR"):
        word = word.replace(var, str(tree))
    if os.path.isabs(word):
        if not word.startswith(str(tree).rstrip(os.sep) + os.sep):
            return None
        word = word[len(str(tree).rstrip(os.sep)) + 1:]
    parts = [p for p in word.split("/") if p not in ("", ".")]
    if not parts or ".." in parts or any("\0" in p for p in parts):
        return None
    fd = os.dup(top)
    try:
        for n, part in enumerate(parts):
            at = "/".join(parts[:n + 1])
            try:
                st = os.stat(part, dir_fd=fd, follow_symlinks=False)
            except OSError:
                return None
            if stat.S_ISLNK(st.st_mode) or n == len(parts) - 1:
                kept, _ = _print_at(fd, part)
                return (at, kept) if kept is not None else None
            if not stat.S_ISDIR(st.st_mode):
                return None
            try:
                inner = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except OSError:
                return None
            os.close(fd)
            fd = inner
        return None
    finally:
        os.close(fd)


def take_inventory(tree: Path) -> dict:
    """What Claude Code loads from the worktree at a resume, as the state keeps it (4.16.0):
    `testi`, the two settings files whole (`held_text`); `file`, by path, `sha256:<hex>` or
    `link:<target>`, every file under a folder `.claude`, at any depth, every file of
    `CLAUDE_FILES`, and every file of the worktree a string of the two settings files or of a
    `.mcp.json` names -- the string, or a word of it as the shell splits it, against the worktree
    or with `$CLAUDE_PROJECT_DIR`: the scripts of `hooks`, `statusLine`, `mcpServers`,
    `apiKeyHelper`, and of whatever key Claude Code adds. A visit of the disk that follows no
    link and skips `UNVISITED` and every folder beginning with a dot but those of
    `HARNESS_FOLDERS`. From the plugin's 4.23.0 every file under `.codex`, `.agents` and `.pi`
    and `AGENTS.override.md` too, which Codex and pi load, and `cartelle`, the folders visited."""
    texts, sources = {}, []
    for rel in HELD_SETTINGS:
        found, kind = read_held(tree, rel)
        texts[rel] = held_text(found, kind)
        if kind == "file":
            sources.append(found)
    files: dict[str, str] = {}
    servers: dict[str, bytes] = {}
    try:
        top = os.open(tree, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return {"testi": texts, "file": files, INVENTORY_FOLDERS: list(HARNESS_FOLDERS)}
    try:
        _visit(top, "", False, files, servers)
        sources += [data.decode("utf-8", errors="replace") for data in servers.values()]
        for text in sources:
            try:
                strings = _strings(json.loads(text))
            except (ValueError, RecursionError):
                continue
            for s in strings:
                try:
                    words = shlex.split(s)
                except ValueError:
                    words = s.split()
                for word in dict.fromkeys([s, *words]):
                    hit = _named(tree, top, word)
                    if hit is not None:
                        files.setdefault(*hit)
    finally:
        os.close(top)
    return {"testi": texts, "file": files, INVENTORY_FOLDERS: list(HARNESS_FOLDERS)}


def _shown_print(kept: str) -> str:
    return f"a link to {_shown(kept[5:])}" if kept.startswith("link:") else "a file"


def _counted_since_harnesses(rel: str) -> bool:
    """A file of the worktree only the inventory of the plugin's 4.23.0 counts: under a folder
    `.codex`, `.agents` or `.pi`, and not under `.claude`, or named `AGENTS.override.md`."""
    parts = [p.casefold() for p in rel.split("/")]
    if ".claude" in parts[:-1]:
        return False
    return parts[-1] == "agents.override.md" or any(p in HARNESS_FOLDERS[1:] for p in parts[:-1])


def inventory_changes(was: dict, now: dict, tree: Path) -> list[str]:
    """What differs between two inventories of the worktree (`take_inventory`): each file written,
    removed or changed, by its path; the two settings files with the keys that changed
    (`held_keys`), or what stands in their place."""
    out = []
    was_texts, now_texts = was.get("testi") or {}, now.get("testi") or {}
    was_files, now_files = was.get("file") or {}, now.get("file") or {}
    if INVENTORY_FOLDERS not in was:
        # Taken by a plugin before 4.23.0, which counted neither `.codex`, `.agents`, `.pi` nor
        # `AGENTS.override.md`: what of them it did not count is compared from the next one.
        now_files = {rel: kept for rel, kept in now_files.items()
                     if rel in was_files or not _counted_since_harnesses(rel)}
    for rel in HELD_SETTINGS:
        a, b = was_texts.get(rel), now_texts.get(rel)
        if _same_text(a, b) and was_files.get(rel) == now_files.get(rel):
            continue
        if isinstance(b, dict):
            said = f"{_shown(b.get('posto'))}, not read through it"
        elif isinstance(a, dict):
            said = ("removed" if b is None else "a file now") \
                + f", where there was {_shown(a.get('posto'))}"
        else:
            keys = held_keys(a, b)
            said = ("written, where there was none" if a is None else
                    "removed" if b is None else "changed")
            said += (f": the keys {', '.join(keys)}" if keys else
                     ", its keys the same")
        out.append(f"{_shown(tree / rel)}: {said}")
    for rel in sorted(set(was_files) | set(now_files)):
        a, b = was_files.get(rel), now_files.get(rel)
        if rel in HELD_SETTINGS or a == b:
            continue
        out.append(f"{_shown(tree / rel)}: " + (f"written, {_shown_print(b)}" if a is None else
                                        f"removed, {_shown_print(a)} before" if b is None else
                                        "changed" if a.startswith("sha256:")
                                        and b.startswith("sha256:") else
                                        f"{_shown_print(b)} now, {_shown_print(a)} before"))
    return out


def base_version(tree: Path, commit: str, rel: str) -> str | None:
    """A settings file as `commit` has it, `None` where it has none or not as a file."""
    line = _out(tree, "ls-tree", commit, "--", rel)
    parts = line.split(None, 3)
    if len(parts) < 3 or parts[1] != "blob" or not parts[0].startswith("100"):
        return None
    r = _git_in(tree, "cat-file", "blob", parts[2].split("\t")[0])
    return r.stdout if r.returncode == 0 else None


def sandbox_settings(tree: Path, config: Path | None = None) -> dict[str, tuple[object, Path]]:
    """What the settings the code session reads say of the three keys, each with the file that
    says it: the worktree's and its local ones, a later file winning, then the launch's own,
    which declare the three as recommended (`LAUNCH_SANDBOX`, said `--settings`), and the
    organisation's above them all. From the plugin's 4.22.2 the person's are not among them:
    the code session does not load them (`SETTING_SOURCES`), and the launch passes the sandbox
    itself. The worktree's are read never through a link. `config`, the folder of another Claude
    Code's settings (4.17.0, `--claude-config`), whose settings the code session no more loads."""
    files = _settings_files(tree, config)
    merged: dict[str, tuple[object, Path]] = {}
    for at in (2, 3):
        text, _ = read_held(tree, HELD_SETTINGS[at - 2])
        merged.update({k: (value, files[at]) for k, value in settings_box(text).items()})
    merged.update({k: (LAUNCH_SANDBOX[k], Path("--settings")) for k, _, _ in SANDBOX_KEYS})
    try:
        text = files[0].read_text(encoding="utf-8")
    except (OSError, ValueError):
        text = None
    merged.update({k: (value, files[0]) for k, value in settings_box(text).items()})
    return merged


def sandbox_missing(tree: Path, config: Path | None = None) -> list[str]:
    """Of the three keys, those the settings the code session reads do not declare as
    recommended."""
    merged = sandbox_settings(tree, config)
    return [shown for key, want, shown in SANDBOX_KEYS
            if merged.get(key, (None,))[0] is not want]


def claude_binary() -> str | None:
    named = os.environ.get(CLAUDE_VAR)
    return named if named else shutil.which("claude")


# The *Commands* of a brief as 4.16.1 reads them: the label of the brief's columns, with its
# first item or alone, bold or not, or a markdown title; an item indented under it or a list
# item, its kind bold or between backticks too. A line that only begins with the word --
# "Commands are run by ..." -- is no block.
_COMMANDS_TITLE = re.compile(r"^\s{0,3}#{1,6}[ \t]+[*_`]*Commands[*_`]*[ \t]*:?[*_`]*[ \t]*#*\s*$")
_COMMANDS_LABEL = re.compile(r"^\s{0,3}[*_`]*Commands(?!\w)[*_`]*[ \t]*:?[*_`]*[ \t]*(.*)$")
_LIST_MARK = re.compile(r"^\s*(?:[-*+]|\d+[.)])[ \t]+")
_COMMAND_ITEM = re.compile(r"^[*_`]*(test|prepare|generated|link)[*_`]*[ \t]*:[*_`]*[ \t]*(.+)$",
                           re.I)
# What looks like an item, of a kind read or not: `<word>: ...`.
_ITEM_LIKE = re.compile(r"^[*_`]*[A-Za-z][\w -]{0,30}[*_`]*[ \t]*:")


def read_commands(text: str) -> tuple[dict[str, list], bool, list[str]]:
    """The `Commands` block of a brief: the tests the launch grants, the preparation of the
    worktree that the documentation session runs, the generated files with the command that
    regenerates them, and the files git ignores that are linked from the main checkout; whether
    the brief has such a block; and the lines of the block that are none of the four.

        Commands           test: `pytest -q`
                           prepare: `uv sync`
                           generated: `uv.lock`, by `uv lock`
                           link: `.env`

    or, from 4.16.1, under a markdown title or a label alone, with list items:

        ## Commands

        - test: `pytest -q`
        - **prepare**: `uv sync`

    One item per line; the block ends at the first line that is neither indented, a list item,
    nor empty -- a title, the next label of the brief --, and only the first block of the brief
    is read, as before 4.16.1. A command or a file is what is between
    backticks; a line without them is taken whole. Before 4.16.1 only the first form was read,
    and a block written in the second gave no item, with nothing said (`_commands_before`)."""
    out: dict[str, list] = {k: [] for k in COMMAND_KINDS}
    found, unread, inside = False, [], False
    for line in text.splitlines():
        label = _COMMANDS_LABEL.match(line)
        title = _COMMANDS_TITLE.match(line)
        if found and (title or label):
            break                       # one block, the first, as `_commands_before` reads
        if title:
            inside, found, rest = True, True, ""
        elif label:
            rest = _LIST_MARK.sub("", label.group(1).strip())
            if rest and not _ITEM_LIKE.match(rest):
                continue                # prose that begins with the word
            inside, found = True, True
        elif inside and not line.strip():
            continue
        elif inside and (line[:1] in (" ", "\t") or _LIST_MARK.match(line)):
            rest = _LIST_MARK.sub("", line.strip())
        elif found:
            break                       # the block ended: a later one in the brief is not read
        else:
            continue
        if not rest:
            continue
        item = _COMMAND_ITEM.match(rest)
        if not item:
            unread.append(rest)
            continue
        kind, value = item.group(1).lower(), item.group(2)
        ticked = re.findall(r"`([^`]+)`", value)
        if kind == "generated":
            if ticked:
                out[kind].append((ticked[0], ticked[1] if len(ticked) > 1 else None))
            else:
                unread.append(rest)
        else:
            out[kind].append((ticked[0] if ticked else value).strip())
    return out, found, unread


def brief_commands(text: str) -> dict[str, list]:
    """What the `Commands` block of a brief gives, as `read_commands` reads it."""
    return read_commands(text)[0]


def refuse_empty_commands(text: str | None, what: str) -> None:
    """A brief whose `Commands` block is there and gives nothing -- written in a form no reader
    takes, its kinds misspelt -- would launch a code session granted no test, and before 4.16.1
    nothing said so: refused, with the form expected. A brief with no block is not refused."""
    commands, found, unread = read_commands(text or "")
    if found and not any(commands.values()):
        v.refuse("\n".join(
            ["the brief's *Commands* block gives no item: none of its lines reads as `test:`, "
             "`prepare:`, `generated:` or `link:`, and the launch would grant no test without "
             "saying so (4.16.1)."]
            + (["  Its lines not read: " + "; ".join(f"`{u}`" for u in unread[:10]) + "."]
               if unread else [])
            + ["  Expected, one item per line, each command or file between backticks:",
               "    Commands           test: `<command>`",
               "                       prepare: `<command>`",
               "                       generated: `<file>`, by `<command>`",
               "                       link: `<file>`",
               "  or a title `## Commands` with list items, `- test: `<command>``. The "
               "documentation session writes the block again, has the brief reviewed again and "
               f"gives it with `--brief`, and makes the first call again. {what}"]))


def granted_said(rules: list[str], commands: dict, unread: list[str]) -> list[str]:
    """What the first call and `--launch` say of what the launch grants (4.16.1): every rule,
    the tests of the brief among them, said apart where there is none, and the lines of the
    block that were not read."""
    lines = [f"The launch grants the code session, without asking: {', '.join(rules)}."
             + ("" if any(commands.get("test") or []) else
                " No test of the brief's among them: its *Commands* name none.")]
    if unread:
        lines.append("Of the brief's *Commands*, not read -- none of `test:`, `prepare:`, "
                     "`generated:` with its file between backticks, `link:` --: "
                     + "; ".join(f"`{u}`" for u in unread[:10]) + ".")
    return lines


def _commands_before(text: str) -> dict[str, list]:
    """The `Commands` block as 4.16.0 and before read it, the brief's columns alone: kept for a
    launch made with it, whose print is of that reading, so that a resume grants what its launch
    granted (4.16.1)."""
    out: dict[str, list] = {k: [] for k in COMMAND_KINDS}
    inside = False
    for line in text.splitlines():
        head = re.match(r"^\s{0,3}Commands\b[ \t]*(.*)$", line)
        if head:
            inside, rest = True, head.group(1).strip()
        elif inside and line[:1] in (" ", "\t") and line.strip():
            rest = line.strip()
        elif inside:
            break
        else:
            continue
        item = re.match(r"^(test|prepare|generated|link):\s*(.+)$", rest)
        if not item:
            continue
        kind, value = item.groups()
        ticked = re.findall(r"`([^`]+)`", value)
        if kind == "generated":
            if ticked:
                out[kind].append((ticked[0], ticked[1] if len(ticked) > 1 else None))
        else:
            out[kind].append((ticked[0] if ticked else value).strip())
    return out


def granted(framework: Path, commands: dict, tree: Path | None = None,
            validators: list[str] = (), folder: Path | None = None) -> list[str]:
    """What the code session may do without asking (piano 4.11.0 v2 §6, and the trial of 9/11):
    read, write -- the guard is the limit --, the reviser the brief asks for, the git commands
    that read, `git add`, the validator, and the tests the brief names, each as written. From
    the plugin's 4.17.0 (D10), given the worktree and the folder in the exchange, also the commit
    with its message in `COMMIT_MESSAGE` of the folder, the rule naming that one command whole --
    the guard stops it while a merge or a rebase is in progress there, whose commit stays the
    documentation session's --, `ls`, `grep` and `cat`, which no option of theirs makes write --
    the guard stops every redirection of the output to a file --, `review_diff.py`,
    whole and with no argument, which writes the diff for the reviser in the folder the run's
    environment names, and the validators the brief names of copies of the framework at the
    version pinned (`brief_validators`)."""
    rules = ["Read", "Glob", "Grep", "Write", "Edit", "Agent",
             "Bash(git status *)", "Bash(git diff *)", "Bash(git log *)", "Bash(git show *)",
             "Bash(git add *)",
             f"Bash(python3 {framework / VALIDATOR} *)"]
    if tree is not None and folder is not None:
        rules += [f"Bash(git commit -F {folder}/{COMMIT_MESSAGE})", *READS,
                  f"Bash(python3 {framework / REVIEW_DIFF_SCRIPT})"]
    rules += [f"Bash(python3 {p} *)" for p in validators]
    rules += [f"Bash({c})" for c in commands.get("test", []) if c]
    return list(dict.fromkeys(rules))


# Where the framework keeps its validator, from the folder of a copy of it.
VALIDATOR = Path("skills") / "audit" / "scripts" / "validate.py"
# What the launch grants to read the worktree from its shell (4.17.0, D10): no option of the
# three writes a file -- GNU's and the BSDs' alike --, and a redirection to a file, which Claude
# Code checks against the rules of `Edit` the launch grants whole, the guard stops on every
# command (`hooks/guard.py`, `read_redirected`).
READS = ("Bash(ls *)", "Bash(grep *)", "Bash(cat *)")
# An absolute path a brief writes: the framework it names -- the folder itself, its validator,
# `<framework>/agents/critic.md` as `cycle` writes the brief -- is the folder above it, at most
# four levels, that holds the validator.
NAMED_PATH = re.compile(r"(?:^|(?<=[\s`'\"(=]))(/[^\s`'\"(),;]+)")


def _registry_version(framework: Path) -> str | None:
    """The version the registry of a copy of the framework says, read as text: `None` where it
    has none, or no registry."""
    try:
        text = (framework / "schemas" / "artifact-types.yaml").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
    m = re.search(r"""^version:\s*["']?(\d+\.\d+\.\d+)["']?\s*(?:#.*)?$""", text, re.M)
    return m.group(1) if m else None


def _folded(path: Path) -> str:
    return os.path.normcase(str(path)).casefold().rstrip(os.sep)


# The keys of a Claude Code's settings that decide what a code session may do and what runs beside
# it (4.17.0): another Claude Code's settings, taken after a stop `account`, differ from those the
# launch checked on none of them, so that its runs hold as the launch's did.
SECURITY_KEYS = ("sandbox", "permissions", "hooks", "disableAllHooks", "env", "apiKeyHelper",
                 "enabledPlugins")


def security_settings(config: Path) -> dict[str, str] | None:
    """What the person-level settings of a Claude Code's folder say of `SECURITY_KEYS`, each as
    canonical JSON -- `true` is not `1` --: none where the file is not there, `None` where it does
    not read, and what it sets cannot be told."""
    try:
        text = (config / "settings.json").read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    return {k: json.dumps(data[k], sort_keys=True) for k in SECURITY_KEYS if k in data}


def temporary_folders() -> list[Path]:
    """The system's temporary folders (4.17.0): `/tmp`, `$TMPDIR` where it is set, and the one
    Python finds. The code session's sandbox lets its shell write in a temporary folder whose path
    is not this command's to read: nothing it runs from outside it is taken from there."""
    import tempfile
    found = [Path("/tmp"), Path(tempfile.gettempdir())]
    if os.environ.get("TMPDIR"):
        found.append(Path(os.environ["TMPDIR"]))
    return found


def _within(path: Path, places: list[Path]) -> bool:
    """Whether `path` is, holds or is inside one of `places`, compared resolved and without
    regard to case, on the side of what is refused."""
    p = _folded(Path(os.path.realpath(path)))
    for place in places:
        f = _folded(Path(os.path.realpath(place)))
        if p == f or p.startswith(f + os.sep) or f.startswith(p + os.sep):
            return True
    return False


def brief_validators(text: str, pinned, closed: list[Path]) -> tuple[list[str], list[str]]:
    """The validators of the copies of the framework a brief names by an absolute path -- the
    framework's folder, its validator, a file in it, as `<framework>/agents/critic.md` --
    (4.17.0, D10): the first folder up from the path, four levels at most, that holds the
    validator. Granted as the plugin's is, where that copy is at the version the documentation
    pins -- the version its registry says -- and lies nowhere the code session writes, or may
    (`closed`, `Code.closed_places`): there it could rewrite what it then runs. Each as the brief writes the folder, so that the rule
    matches the command written from it; those left out, each with why."""
    own = Path(os.path.realpath(v.FRAMEWORK))
    homes: list[str] = []
    for raw in NAMED_PATH.findall(text):
        given = Path(raw)
        home = next((h for h in [given, *given.parents][:5]
                     if h != h.parent and (h / VALIDATOR).is_file()), None)
        if home is not None and str(home) not in homes:
            homes.append(str(home))
    kept, left = [], []
    for home in homes:
        if Path(os.path.realpath(home)) == own:
            continue
        version = _registry_version(Path(home))
        named = str(Path(home) / VALIDATOR)
        why = ("no registry of the framework that reads beside it" if version is None else
               f"its framework is at {version}, and the documentation pins "
               f"{pinned or 'no version that reads'}" if version != pinned else
               "it lies where the code session writes, which could rewrite it"
               if _within(Path(home), closed) else None)
        if why is None:
            kept.append(named)
        else:
            left.append(f"{named} ({why})")
    return kept, left


def _guard():
    """The write guard, loaded from its file: one function decides, here and in the code
    session, what the guard does not read (4.16.0). It uses the standard library alone."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("framework_data_ai_guard",
                                                  v.FRAMEWORK / "hooks" / "guard.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


# THE HARNESS THAT LAUNCHES (the plugin's 4.23.0). The code session is Claude Code, launched with
# `claude -p` from a session of Claude Code or of Codex, the harnesses with a sandbox of their own
# around what they run; never from pi, which has none, nor from a harness the profile does not
# recognise, which is given the most prudent profile (`hooks/harness.py`). At the first call,
# `--launch` and `--resume`; `--status`, which launches nothing, answers in every harness: a
# session in pi may ask how a launch made from Claude Code on the same machine stands. A rule
# against a mistake, not a boundary: whoever runs the command sets its environment.
def _harness():
    """The profile of the harness, `hooks/harness.py`, loaded from this checkout of the plugin,
    as the hooks load it: standard library alone, never from `sys.path`."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("framework_data_ai_harness",
                                                  v.FRAMEWORK / "hooks" / "harness.py")
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    return harness


def refuse_where_no_launch(env):
    """Refuse, before anything is read or prepared, where the profile of the harness of `env`
    does not hold the launch of a code session; a profile that does not load refuses too. The
    profile, where it holds it."""
    try:
        profile = _harness().detect(env)
    except (OSError, ImportError, SyntaxError) as e:
        v.refuse(f"the profile of the harness, hooks/harness.py, does not load from "
                 f"{v.FRAMEWORK} ({e}): which harness this session runs in is not known, and "
                 "nothing is prepared or launched.")
    if profile.ha("lancio_codice"):
        return profile
    why = {"pi": "this session runs in pi, which has no sandbox of its own around what it runs",
           "sconosciuto": "this session runs in a harness the framework does not recognise, "
                          "which is given the most prudent profile, with no launch"
           }.get(profile.nome, f"this session runs in {profile.nome}, whose profile has no launch")
    v.refuse("`code` prepares and launches a code session only from a session of Claude Code or "
             f"of Codex: {why}. Launch it from a session of Claude Code or of Codex; `--status` "
             "says how a launch stands from here too. Nothing is prepared or launched.")


# THE COPY OF THE PLUGIN THE CODE SESSION LOADS (the plugin's 4.23.0). The launch gives the code
# session the checkout of the plugin this command runs from (`--plugin-dir`), and its guard with
# it: Claude Code reads the plugin by `.claude-plugin/plugin.json` and its hooks, the guard
# among them, by `hooks/hooks.json`. From Codex that checkout is Codex's copy in its cache, whole
# in its 0.150.1 and 0.179.0 (gate G-5): a defence, which does not fire today. At the first
# call, `--launch` and `--resume`, in every harness.
PLUGIN_FILES = (".claude-plugin/plugin.json", "hooks/hooks.json")


def refuse_incomplete_plugin() -> None:
    """Refuse, before anything is read or prepared, where the checkout of the plugin lacks a
    file by which the code session would load it with its guard."""
    missing = [rel for rel in PLUGIN_FILES if not (v.FRAMEWORK / rel).is_file()]
    if missing:
        v.refuse(f"the copy of the plugin this command runs from, {v.FRAMEWORK}, lacks "
                 f"{' and '.join(missing)}: the code session loads the plugin from it, its guard "
                 "with it, by those files, and would run without its guard. Run the command from "
                 "a whole copy of the plugin -- install it again where it came from. Nothing is "
                 "prepared or launched.")


# THE PERSON'S YES TO THE WAY OUT OF CODEX (the plugin's 4.23.0). From Codex the launch runs on a
# request to leave Codex's sandbox that the person approves in its TUI (gate G-8): that approval
# is the person's yes to a code session that runs outside the sandbox of the session that
# launches it. Codex 0.179.0 can hand its approvals to an automatic reviewer instead, by
# `approvals_reviewer` in its `config.toml`, and an automatic reviewer's yes is never the
# person's (decision 3 of 20/12). So from Codex `code` prepares, launches and resumes only where
# the key is not there -- Codex 0.179.0 then asked the person (gate G-8) -- or names the person.
# Its values, in the strings of Codex 0.179.0's binary, which says of a wrong one "Expected
# `user` or `auto_review`": `user`, the person, the one value let through; `auto_review`, the
# reviewer, and anything else -- the older name of it the same binary holds, a value a later
# Codex adds, one that is no string -- is refused. Read where Codex reads it, `config.toml` in
# `CODEX_HOME`, in `~/.codex` without it, at its top level, with `tomllib` (Python 3.11 and
# later). The file not there passes, as the key not there; a file there that does not read, or
# no `tomllib` to read it, refuses, since the key could then say anything. Not read: a key set by
# a profile of Codex's or by `-c` on its command line (a known issue), nor what the Codex running
# read at its start, where the file changed after it.
CODEX_CONFIG = "config.toml"
CODEX_REVIEWER = "approvals_reviewer"
CODEX_PERSON = "user"


def codex_config(env) -> Path:
    """The configuration file of the Codex whose command has `env`."""
    home = (env.get("CODEX_HOME") or "").strip()
    return (Path(home) if home else Path.home() / ".codex") / CODEX_CONFIG


def refuse_where_codex_reviews(env) -> None:
    """From Codex, refuse before anything is read or prepared where Codex's configuration hands
    the approval of the way out of its sandbox to anybody but the person, or cannot be read."""
    path = codex_config(env)
    nothing = "Nothing is prepared or launched."
    why = ("`code` launches from Codex only on the person's own yes to the way out of Codex's "
           "sandbox, and reads who gives it, the key `approvals_reviewer`, in Codex's "
           f"configuration, {path}")
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return
    except OSError as e:
        v.refuse(f"{why}: the file does not read ({e.strerror or e}). Make it readable, then run "
                 f"this again. {nothing}")
    try:
        import tomllib
    except ImportError:
        v.refuse(f"{why}: this Python, {sys.version.split()[0]}, has no `tomllib` to read it, "
                 "which Python 3.11 brings. Run the command with Python 3.11 or later. "
                 f"{nothing}")
    try:
        config = tomllib.loads(data.decode("utf-8"))
    except (ValueError, RecursionError) as e:
        v.refuse(f"{why}: the file does not read as TOML ({str(e)[:160]}). Correct it, then run "
                 f"this again. {nothing}")
    if CODEX_REVIEWER not in config or config[CODEX_REVIEWER] == CODEX_PERSON:
        return
    value = config[CODEX_REVIEWER]
    shown = json.dumps(value[:60]) if isinstance(value, str) else f"a {type(value).__name__}"
    v.refuse(f"{why}: it sets `{CODEX_REVIEWER} = {shown}`, which hands that approval to an "
             "automatic reviewer, and its yes is not the person's. Set `"
             f"{CODEX_REVIEWER} = \"{CODEX_PERSON}\"` there, or take the key out, start Codex "
             f"again, and run this again from it. {nothing}")


def spelled(commands: dict, rules: list[str] = ()) -> list[tuple[str, str]]:
    """The tests of a brief's *Commands*, and the commands of the Bash rules given, written with
    what the shell expands before they run -- `$'...'`, `$"..."`, brace expansion --, each with
    the first such spelling: the guard would ask the code session to write them again, and a
    test so granted could not run (4.16.0)."""
    expanded = _guard().spelled
    found = [(c, expanded(c)) for c in commands.get("test", []) if c]
    for rule in rules:
        m = re.fullmatch(r"Bash\((.*)\)", rule, re.S)
        if m:
            found.append((m.group(1), expanded(m.group(1))))
    return [(c, s) for c, s in found if s]


def refuse_spelled(found: list[tuple[str, str]], what: str) -> None:
    if found:
        v.refuse("\n".join(
            [f"these commands are written with what the shell expands before they run, which "
             "the code session's guard does not read and asks to be written again: a test so "
             "granted could not run (4.16.0)."]
            + [f"  `{c}`: `{s}`" for c, s in found]
            + [f"  A test of the brief: the documentation session writes it without `$'...'`, "
               "`$\"...\"` or brace expansion outside quotes -- each word in full --, has the "
               "brief reviewed again and gives it with `--brief`, and makes the first call again. "
               "A rule of `--allow` so written is not given: the guard would stop the command all "
               f"the same. {what}"]))


def forbidden(framework: Path, validators: list[str] = ()) -> list[str]:
    """What the rules above would let through and must not: the option of a read that writes a
    file (point 8 of the review of 4.14.0). git's `--output` -- `log`, `diff` and `show` take it,
    whole, since git refuses a prefix of it, which `--output-indicator-*` makes ambiguous --, and
    the validator's `--emit-index`, which writes the generated registers under the `--root` it is
    given and follows a link there, under every prefix argparse takes for it, `--e` the shortest,
    `=` and a value after it included: as an option, a word of its own -- the first after the
    script, or one after a space (4.17.0) --, so that a `--root` whose folder holds `--e`, a
    worktree `<repo>--e...`, is not denied with it. Passed as rules that deny, which Claude Code
    holds above every rule that allows: a second layer, behind the write guard that stops them in
    the launched code session, quoted or tab-separated too (`hooks/guard.py`); that these rules
    alone hold such a command was not tried."""
    return [*(f"Bash(git {c} *--output*)" for c in ("log", "diff", "show")),
            *(rule for p in (framework / VALIDATOR, *validators)
              for rule in (f"Bash(python3 {p} --e*)", f"Bash(python3 {p} * --e*)"))]


def _person_settings(config: Path | None = None) -> dict:
    """The person-level settings of the Claude Code the run starts, `config` after a stop
    `account`, else the person's: empty where the file is not there or does not read as an
    object."""
    config = config or Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    try:
        data = json.loads((config / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return {}
    return data if isinstance(data, dict) else {}


def _entries(value) -> list[str]:
    """The entries of a list that are strings with something in them, each other one left out
    alone; nothing where it is no list."""
    return [v for v in value if isinstance(v, str) and v.strip()] \
        if isinstance(value, list) else []


def carried_settings(config: Path | None = None) -> dict:
    """What the launch carries of the person's settings, which the code session no longer loads
    (the plugin's 4.22.2): their rules that deny or ask and the paths their sandbox denies
    reading, in the shape of a settings file, each entry a string."""
    data = _person_settings(config)
    rules = data.get("permissions") if isinstance(data.get("permissions"), dict) else {}
    out: dict = {}
    kept = {k: _entries(rules.get(k)) for k in CARRIED_RULES}
    if any(kept.values()):
        out["permissions"] = {k: v for k, v in kept.items() if v}
    box = data.get("sandbox") if isinstance(data.get("sandbox"), dict) else {}
    files = box.get("filesystem") if isinstance(box.get("filesystem"), dict) else {}
    unread = _entries(files.get("denyRead"))
    if unread:
        out["sandbox"] = {"filesystem": {"denyRead": unread}}
    return out


def person_model(config: Path | None = None) -> str | None:
    """The model the person's settings name, passed with `--model`, where it reads as the name
    of one -- never a word that would read as an option."""
    model = _person_settings(config).get("model")
    return model if isinstance(model, str) and MODEL_NAME.fullmatch(model) else None


def project_hosts(tree: Path | None) -> dict:
    """The `sandbox.network` hosts of the worktree's two settings files (`PROJECT_NETWORK`), each
    list the union of both in their order, each entry a string; nothing where they declare none
    or no worktree is given."""
    out: dict = {}
    for rel in HELD_SETTINGS if tree is not None else ():
        text, _ = read_held(tree, rel)
        try:
            data = json.loads(text) if text is not None else {}
        except (ValueError, RecursionError):
            data = {}
        box = data.get("sandbox") if isinstance(data, dict) else None
        net = box.get("network") if isinstance(box, dict) else None
        for key in PROJECT_NETWORK if isinstance(net, dict) else ():
            for host in _entries(net.get(key)):
                if host not in out.setdefault(key, []):
                    out[key].append(host)
    return out


def launch_settings(config: Path | None = None, tree: Path | None = None) -> dict:
    """The settings the launch passes the code session (`--settings`): its sandbox, with the
    hosts of the worktree's settings (`project_hosts`) and the person's paths denied reading;
    the witness and the person's rules that deny or ask, the mode that answers every question
    yes refused; the refusal of what other sessions send, the claude.ai connectors and the auto
    memory off. Nothing carried changes what the launch sets."""
    carried = carried_settings(config)
    rules = carried.get("permissions", {})
    sandbox = dict(LAUNCH_SANDBOX)
    hosts = project_hosts(tree)
    if hosts:
        sandbox["network"] = hosts
    if "sandbox" in carried:
        sandbox["filesystem"] = carried["sandbox"]["filesystem"]
    permissions = {"deny": [SETTINGS_WITNESS, *rules.get("deny", [])],
                   **({"ask": rules["ask"]} if rules.get("ask") else {}),
                   "disableBypassPermissionsMode": "disable"}
    return {"permissions": permissions, "sandbox": sandbox, **LAUNCH_SETTINGS}


def launch_command(claude: str, prompt: str, sid: str, resume: bool, folder: Path,
                   denied: list[str], rules: list[str], config: Path | None = None,
                   tree: Path | None = None) -> list[str]:
    """The command line of one run of the code session, a launch or a resume alike: under
    `dontAsk`, on the worktree's settings and the launch's alone, with no MCP server, this
    command's plugin and the person's model (4.22.2), the hosts the settings of `tree`, the
    worktree, declare (20/12), the delivery folder added, its first event read; the rules that
    deny -- `denied`, those of the messages between sessions, those that reach outside and those
    of the web --, then those that grant, last, which `--allowedTools` takes to the end."""
    model = person_model(config)
    return [claude, "-p", prompt, *(["--resume", sid] if resume else ["--session-id", sid]),
            "--permission-mode", "dontAsk", *(["--model", model] if model else []),
            "--setting-sources", SETTING_SOURCES, *MCP_ISOLATION,
            "--plugin-dir", str(v.FRAMEWORK),
            "--add-dir", str(folder), "--settings", json.dumps(launch_settings(config, tree)),
            "--output-format", "stream-json", "--verbose",
            "--disallowedTools", *denied, *CROSS_SESSION_TOOLS, *OUTSIDE_TOOLS, *WEB_TOOLS,
            "--allowedTools", *rules]


def launch_env(environ, mark: str, tree: Path, folder: Path, dirs: list[str],
               config: Path | None = None) -> dict:
    """The environment of one run of the code session: the launch's, but for what is never
    passed (`DROPPED_ENV`, `DROPPED_PREFIXES`), from the plugin's 4.22.2 every `CLAUDE_*` but
    those of `CLAUDE_KEPT`, and from its 4.23.0 the signs and variables of the harness the
    launch runs in (`HARNESS_ENV`, `HARNESS_PREFIXES`); the mark of the run and the folders its
    guard reads; the claude.ai connectors and the auto memory off; and, after a stop `account`,
    the folder of the other Claude Code's settings (4.17.0)."""
    env = {k: val for k, val in environ.items()
           if k not in DROPPED_ENV and not k.startswith(DROPPED_PREFIXES)
           and (not k.startswith(CLAUDE_PREFIX) or k in CLAUDE_KEPT)
           and k not in HARNESS_ENV and not k.startswith(HARNESS_PREFIXES)}
    env[MARK_VAR] = mark
    env[TREE_VAR] = os.path.realpath(tree)
    env[FOLDER_VAR] = os.path.realpath(folder)
    env[DIRS_VAR] = json.dumps(dirs)
    env.update(LAUNCH_ENV)
    if config is not None:
        env["CLAUDE_CONFIG_DIR"] = str(config)
    return env


def sandbox_programs_missing() -> list[str]:
    """The packages Claude Code's Bash sandbox needs that this machine lacks, on Linux and WSL2;
    none elsewhere."""
    if not sys.platform.startswith("linux"):
        return []
    return [package for program, package in SANDBOX_PROGRAMS if shutil.which(program) is None]


def _command_line(pid: int) -> str | None:
    """The command line of a process: `/proc` where there is one, `ps` elsewhere; empty for a
    process that is gone or ended unreaped, `None` where neither can be read."""
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(
            "utf-8", "replace")
    except FileNotFoundError:
        if Path("/proc/self").exists():
            return ""
    except OSError:
        pass
    try:
        r = subprocess.run(["ps", "-ww", "-o", "args=", "-p", str(pid)], capture_output=True,
                           text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else ""


def _word(value) -> bool:
    """A string a path or a name can be made of: not empty, no null byte."""
    return isinstance(value, str) and bool(value) and "\0" not in value


def changed_parts(before: str | None, after: str) -> list[dict]:
    """The parts of a brief changed since the brief the last launch ran on (4.17.0, D11): each run
    of lines new or changed, by its numbers in the brief, and each place where lines were taken
    away, with the part of the brief it falls in -- the name of the block, or the title of the
    heading, that opens the nearest line not indented above. None with no launch before."""
    if before is None or before == after:
        return []
    lines = after.splitlines()

    def part(n: int) -> str:
        for line in reversed(lines[:n + 1]):
            head = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
            if head:
                return head.group(1)[:60]
            if line.strip() and not line[:1].isspace():
                return re.split(r"\s{2,}", line.strip())[0][:60]
        return "its start"
    found = []
    for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, before.splitlines(), lines,
                                                      autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            first = next((n for n in range(j1, j2) if lines[n].strip()), j1)
            found.append({"righe": [j1 + 1, j2], "parte": part(first)})
        elif tag == "delete":
            found.append({"tolte_dopo": j1, "parte": part(j1 - 1) if j1 else "its start"})
    return found


def parts_said(parts) -> str:
    """The parts `changed_parts` found, as a line says them."""
    said = []
    for p in parts if isinstance(parts, list) else []:
        if not isinstance(p, dict):
            continue
        where = p.get("righe")
        if isinstance(where, list) and len(where) == 2:
            a, b = where
            said.append((f"lines {a}-{b}" if b > a else f"line {a}") + f" ({p.get('parte')})")
        elif isinstance(p.get("tolte_dopo"), int):
            said.append(f"lines taken away after line {p['tolte_dopo']} ({p.get('parte')})")
    return "; ".join(said)


def commands_print(commands: dict) -> str:
    """The print of a brief's *Commands*, which `--launch` keeps in the launch file and
    `--resume` compares: a sha-256, which holds no value of theirs."""
    return hashlib.sha256(json.dumps(commands, sort_keys=True).encode("utf-8")).hexdigest()


def _launch_shape(data, outputs: Path | None = None) -> str | None:
    """What, in a launch file, is not as this command writes it, or `None`. Anyone can write
    the file -- the code session too --, and its values reach `claude` and git as arguments:
    every reader takes it whole or not at all. Every key `prepare` and `run` write is there,
    with its type; a time has its offset; with `outputs`, the folder of the outputs of this
    environment, the output of a run not ended, the only one read, is there -- the listing,
    read from any environment, leaves that to `code`."""
    if not isinstance(data, dict):
        return "not an object"
    for key in ("elemento", "repository", "worktree", "ramo"):
        if not _word(data.get(key)):
            return f"`{key}`"
    launches = data.get("lanci")
    if not isinstance(launches, list) or not launches:
        return "`lanci`"

    def commit(value) -> bool:
        return isinstance(value, str) and bool(COMMIT_ID.fullmatch(value))

    def texts(values) -> bool:
        return all(isinstance(s, str) for s in values)

    def when(value, required: bool = False) -> bool:
        if value is None:
            return not required
        try:
            return isinstance(value, str) and datetime.fromisoformat(value).tzinfo is not None
        except ValueError:
            return False

    for n, launch in enumerate(launches, 1):
        where = f"launch {n}"
        if not isinstance(launch, dict):
            return where
        for key in ("estranei", "collegati", "concessi", "approvate", "tranche"):
            if not isinstance(launch.get(key), list):
                return f"{where}, `{key}`"
        session = launch.get("sessione")
        if session is not None and not (isinstance(session, str)
                                        and SESSION_ID.fullmatch(session)):
            return f"{where}, `sessione`"
        if not all(commit(s) for s in launch["estranei"]):
            return f"{where}, `estranei`"
        diverged = launch.get("divergente")
        if diverged is not None and not (isinstance(diverged, dict)
                                         and commit(diverged.get("remoto_sha"))
                                         and texts([diverged.get("locale", ""),
                                                    diverged.get("remoto", "")])):
            return f"{where}, `divergente`"
        for key in ("collegati", "concessi"):
            if not texts(launch[key]):
                return f"{where}, `{key}`"
        if not when(launch.get("inizio"), required=True):
            return f"{where}, `inizio`"
        if launch.get("base") is not None and not _word(launch.get("base")):
            return f"{where}, `base`"
        if launch.get("lease") is not None and not commit(launch.get("lease")):
            return f"{where}, `lease`"
        if launch.get("modo") not in (None, "merge", "rebase"):
            return f"{where}, `modo`"
        if launch.get("comandi") is not None and not (
                isinstance(launch.get("comandi"), str)
                and re.fullmatch(r"[0-9a-f]{64}", launch["comandi"])):
            return f"{where}, `comandi`"
        for m, run in enumerate(launch["tranche"], 1):
            at = f"{where}, run {m}"
            if not isinstance(run, dict):
                return at
            if not when(run.get("inizio"), required=True) or not when(run.get("fine")):
                return f"{at}, its times"
            # Where the output is, only for a run not ended, the one whose output is read: an
            # ended run's was deleted with its stop, under whatever folder it was.
            out = run.get("uscita")
            if not _word(out) or not OUTPUT_NAME.match(Path(out).name) \
                    or not Path(out).name.startswith(f"{data['elemento']}-") \
                    or (outputs is not None and not run.get("fine")
                        and Path(out).parent != outputs):
                return f"{at}, `uscita`"
            pid = run.get("processo")
            if pid is not None and (isinstance(pid, bool) or not isinstance(pid, int)):
                return f"{at}, `processo`"
            # Empty where the rebase said none: `_rebase_says` reads nothing.
            if run.get("onto") not in (None, "") and not commit(run.get("onto")):
                return f"{at}, `onto`"
            if not isinstance(run.get("proposte") or [], list) \
                    or not texts(run.get("proposte") or []):
                return f"{at}, `proposte`"
            if run.get("passo") is not None and not isinstance(run.get("passo"), list):
                return f"{at}, `passo`"
            if run.get("unione") is not None and not isinstance(run.get("unione"), bool):
                return f"{at}, `unione`"
            if run.get("sulla_base") is not None and not isinstance(run.get("sulla_base"), bool):
                return f"{at}, `sulla_base`"
            if run.get("fermata") is not None and not isinstance(run.get("fermata"), str):
                return f"{at}, `fermata`"
    return None


def _writes_to(pid: int, output) -> bool:
    """Whether the standard output of a process is the output file of a run, which this command
    opened for it and nothing else holds: read in `/proc` where there is one, with `lsof`
    elsewhere -- macOS has it --, and no where neither tells."""
    if not isinstance(output, str) or not output:
        return False
    try:
        want = os.path.realpath(output)
        if Path("/proc/self/fd").is_dir():
            return os.readlink(f"/proc/{pid}/fd/1") == want
        r = subprocess.run(["lsof", "-a", "-p", str(pid), "-d", "1", "-Fn"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, ValueError, subprocess.SubprocessError):
        return False
    return any(line[1:] == want for line in r.stdout.splitlines() if line.startswith("n"))


def _alive(pid, session: str | None = None, output: str | None = None) -> bool | None:
    """Whether the process of a run still runs: `None` on Windows outside WSL, where asking
    would end it. With the session, a number another process took after a restart is not the
    run: the code session carries its session on its command line, `--session-id` or
    `--resume`, as Claude Code 2.1.321 keeps it for the whole run, in `/proc` and in `ps`
    (trial of 9/11, on WSL2; macOS not tried). A command line a later version rewrote would
    hide it: then the run's output, the process's standard output, still tells it is the run,
    where `/proc` or `lsof` reads it."""
    if WINDOWS:
        return None
    if isinstance(pid, bool) or not isinstance(pid, int) or not 0 < pid < 2 ** 31:
        return False
    try:
        os.kill(pid, 0)
    except (ProcessLookupError, OverflowError):
        return False
    except PermissionError:
        pass                               # another user's: read below, never the code session
    # A child of this process: its number is not taken while it is, and one that ended and was
    # not reaped is no run in progress.
    try:
        done, _ = os.waitpid(pid, os.WNOHANG)
        return done == 0
    except ChildProcessError:
        pass
    if session and isinstance(session, str):   # anyone can write the launch file
        line = _command_line(pid)
        if line is not None and session not in line and not _writes_to(pid, output):
            return False
    return True


def _settings_files(tree: Path, config: Path | None = None) -> list[Path]:
    """The settings Claude Code reads for a session started in `tree`: the organisation's, the
    person's -- under `config`, where another Claude Code's folder is given (4.17.0) --, the
    project's and its local ones."""
    managed = Path("/Library/Application Support/ClaudeCode") if sys.platform == "darwin" \
        else Path("/etc/claude-code")
    config = config or Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    return [managed / "managed-settings.json", config / "settings.json",
            tree / ".claude" / "settings.json", tree / ".claude" / "settings.local.json"]


def off_subscription(tree: Path, config: Path | None = None) -> list[str]:
    """What, in those settings, would take the code session off the person's subscription:
    each said `<file>, line <n>: <key>`, never with its value. A file that opens and does not
    read is said too, since what it sets cannot be told; one the person cannot open is skipped,
    since the code session runs as the person and cannot open it either."""
    found: list[str] = []
    for path in _settings_files(tree, config):
        try:
            text = path.read_text(encoding="utf-8")
        except (FileNotFoundError, NotADirectoryError, PermissionError, IsADirectoryError):
            continue
        except (OSError, UnicodeDecodeError) as e:
            found.append(f"{path}: cannot be read ({getattr(e, 'strerror', None) or e}), and "
                         "what it sets cannot be told")
            continue
        try:
            data = json.loads(text)
        except ValueError:
            found.append(f"{path}: does not read as JSON, and what it sets cannot be told")
            continue
        if not isinstance(data, dict):
            continue
        env = data.get("env") if isinstance(data.get("env"), dict) else {}
        keys = [f"env.{n}" for n in PROVIDER_ENV
                if str(env.get(n) or "").strip().lower()
                not in (TURNED_OFF if n.startswith("CLAUDE_CODE_USE_") else ("",))]
        if str(data.get("apiKeyHelper") or "").strip():
            keys.append("apiKeyHelper")
        lines = text.splitlines()
        for key in keys:
            name = key.rsplit(".", 1)[-1]
            at = next((n for n, line in enumerate(lines, 1) if f'"{name}"' in line), None)
            found.append(f"{path}" + (f", line {at}" if at else "") + f": {key}")
    return found


def worktree_pointers(repo: Path, tree: Path) -> tuple[dict | None, str | None]:
    """What git reads to find the repository of the code session's worktree -- its `.git` file,
    and in the repository's `worktrees/` the folder that file names, with its `commondir`, its
    `gitdir` and its `config.worktree` --, as git writes them, with a print of them; or what is
    not so. The code session can write them without the recommended sandbox, and under it the
    folder of its worktree in `worktrees/`, where its index is -- the trial of 7/12 found its
    `.git` file, the other folders there and `git config --local` closed --; and git run here,
    outside the sandbox, would read them
    with the person's whole access: another repository's configuration, an fsmonitor, a hook
    (D-2)."""
    common = _out(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        return None, f"{repo} does not say its git folder"
    common = Path(common).resolve()
    dot = tree / ".git"
    try:
        if not stat.S_ISREG(os.lstat(dot).st_mode):
            return None, f"{dot} is not the file git writes in a worktree"
        pointer = dot.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None, f"{dot} does not read"
    m = re.fullmatch(r"gitdir: (.+?)\r?\n?", pointer)
    named = Path(m.group(1)) if m else None
    admin = None if named is None else named if named.is_absolute() else tree / named
    if admin is None or admin.parent.resolve() != common / "worktrees":
        return None, f"{dot} does not name a folder of {common / 'worktrees'}"
    for folder in (common / "worktrees", admin):
        try:
            if not stat.S_ISDIR(os.lstat(folder).st_mode):
                return None, f"{folder} is not a folder"
        except OSError:
            return None, f"{folder} is missing"
    parts: dict[str, str | None] = {}
    for name in ("commondir", "gitdir", "config.worktree"):
        try:
            if not stat.S_ISREG(os.lstat(admin / name).st_mode):
                return None, f"{admin / name} is not a file"
            parts[name] = (admin / name).read_text(encoding="utf-8", errors="replace")
        except FileNotFoundError:
            parts[name] = None
        except OSError:
            return None, f"{admin / name} does not read"
    # A `config.worktree` with nothing but the blanks git's configuration skips -- space, tab,
    # line breaks -- carries no key: Claude Code writes one empty at its start, and read as `""`
    # it made the print differ from the first call's, an alarm for nothing. Any other content,
    # a comment or a section with no key included, is kept and compared.
    if parts["config.worktree"] is not None and not parts["config.worktree"].strip(" \t\r\n"):
        parts["config.worktree"] = None
    said = (parts["commondir"] or "").strip()
    if not said or (Path(said) if Path(said).is_absolute() else admin / said).resolve() != common:
        return None, f"{admin / 'commondir'} does not name {common}"
    said = (parts["gitdir"] or "").strip()
    if not said or (Path(said) if Path(said).is_absolute() else admin / said).resolve() \
            != dot.resolve():
        return None, f"{admin / 'gitdir'} does not name {dot}"
    print_ = hashlib.sha256(json.dumps([str(admin), pointer, parts], sort_keys=True)
                            .encode("utf-8")).hexdigest()
    return {"cartella": str(admin), "impronta": print_}, None


@dataclass
class Rebase:
    step: int
    of: int
    commit: str
    subject: str
    conflicted: list[str]


def rebase_in(tree: Path) -> Rebase | None:
    """The rebase stopped in the code session's worktree, if one is: which step of how many,
    the local commit it re-applies, the files left in conflict."""
    for name in ("rebase-merge", "rebase-apply"):
        place = _out(tree, "rev-parse", "--path-format=absolute", "--git-path", name)
        if place and Path(place).is_dir():
            d = Path(place)

            def num(*names: str) -> int:
                for n in names:
                    try:
                        return int((d / n).read_text().strip())
                    except (OSError, ValueError):
                        continue
                return 0
            sha = _out(tree, "rev-parse", "--verify", "-q", "REBASE_HEAD")
            subject = _out(tree, "log", "-1", "--format=%s", sha) if sha else ""
            conflicted = _out(tree, "diff", *NO_DRIVERS, *NO_SUBMODULES, "--name-only",
                              "--diff-filter=U").splitlines()
            return Rebase(num("msgnum", "next"), num("end", "last"), sha[:12], subject,
                          conflicted)
    return None


def merge_in(tree: Path) -> list[str] | None:
    """The merge of the base stopped in the code session's worktree, if one is (V-5): the files
    still in conflict, none where all are resolved and its commit is left."""
    if not _out(tree, "rev-parse", "--verify", "-q", "MERGE_HEAD"):
        return None
    return _out(tree, "diff", *NO_DRIVERS, *NO_SUBMODULES, "--name-only",
                "--diff-filter=U").splitlines()


def _rebase_says(tree: Path, what: str) -> str:
    """A file of the rebase stopped in `tree`: `head-name`, the branch it re-applies; `onto`,
    the commit it re-applies on."""
    for name in ("rebase-merge", "rebase-apply"):
        place = _out(tree, "rev-parse", "--path-format=absolute", "--git-path", f"{name}/{what}")
        try:
            said = Path(place).read_text(encoding="utf-8").strip() if place else ""
        except OSError:
            continue
        if said:
            return said
    return ""


def rebasing_branch(tree: Path) -> str:
    """The branch a rebase stopped in `tree` re-applies: meanwhile its `HEAD` is detached, and
    `git worktree list` names no branch for it."""
    head = _rebase_says(tree, "head-name")
    return head[len("refs/heads/"):] if head.startswith("refs/heads/") else ""


def _person_allowed_dirs(env=None) -> list[str]:
    """The value the person gave to the plugin's `allowed_dirs`, as their user settings hold it:
    a plugin loaded with `--plugin-dir` is another copy, `framework-data-ai@inline`, and does
    not receive the value given to the one installed (trial of 9/11, 3d and 3e). From the
    plugin's 4.23.0, launched from a harness that is not Claude Code -- Codex, by the profile of
    the command (`hooks/harness.py`) --, the folders of `FRAMEWORK_DATA_AI_ALLOWED_DIRS`, read as
    the guard reads them there (`hooks/guard.py`, `listed`); a profile that does not load grants
    none."""
    env = os.environ if env is None else env
    try:
        claude = _harness().detect(env).nome == "claude-code"
    except Exception:       # noqa: BLE001 -- not knowing the harness, nothing is granted
        return []
    if not claude:
        return _guard().listed(env.get("FRAMEWORK_DATA_AI_ALLOWED_DIRS"))
    config = Path(env.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    try:
        data = json.loads((config / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    for key, value in ((data.get("pluginConfigs") or {}) if isinstance(data, dict) else {}).items():
        if str(key).split("@", 1)[0] == "framework-data-ai" and isinstance(value, dict):
            dirs = (value.get("options") or {}).get("allowed_dirs")
            if isinstance(dirs, list):
                return [str(d) for d in dirs if str(d).strip()]
            if isinstance(dirs, str) and dirs.strip():
                return [dirs.strip()]
    return []


class Code:
    """One element's launch: its folder in the exchange, the documentation it is launched from,
    and the launch file, which only this command writes and reads."""

    def __init__(self, root: Path, path: Path, shown: str, ident: str):
        if not X.ELEMENT.match(ident):
            v.refuse(f"{ident!r} is not an element's identifier, as `CHG-021`.")
        self.root, self.exchange, self.shown, self.ident = root, path, shown, ident
        self.folder = path / X.INCOMING / ident
        self.file = self.folder / X.LAUNCH
        self.data: dict = {}
        # A launch file not as this command writes it, found by the first call: what is wrong,
        # and the branch and repository it named.
        self.broken: str | None = None
        self.kept: dict = {}
        self.kept_run: dict = {}
        # The closed launch's file in `integrati/`, not of its shape: its history is not taken.
        self.closed_broken: str | None = None
        # The copy of the brief and the state that decides, out of the code session's reach
        # (W-10): `None` where this delivery folder has none -- a launch made before them, or
        # their folder removed --, and then the launch is read as 4.13.0 read it.
        self.place = copies_folder() / copy_key(self.folder)
        self.state: dict | None = self._read_state()
        # When the brief the first call takes was kept, said with it.
        self.reviewed_on = ""
        # The code repositories git is held to (4.16.0): the state's, never one the launch file
        # names; at the first call the one given too (`hold`). Those git confirmed the git
        # folder of, in this command and since the code session last ran; and whether the first
        # call takes the main checkout's `config.worktree` as it is, after an alarm (D1).
        self.held: list[Path] = []
        self.confirmed: set[Path] = set()
        self.config_taken = False
        self.config_before = None
        # The keys of the push the launch file differs from the state in, at the first call.
        self.push_differs: list[str] = []
        # The validators of other copies of the framework the brief names, granted (4.17.0).
        self.validators: list[str] = []
        if self.state and _word(self.state.get("repository")):
            self.hold(Path(self.state["repository"]))
        _HELD[:] = [self]

    # The copy and the state ──────────────────────────────────────────────────

    def _read_state(self) -> dict | None:
        try:
            data = json.loads((self.place / STATE).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError, RecursionError) as e:
            v.refuse(f"{self.place / STATE} does not read ({e}): it is the state of the launch of "
                     f"{self.ident}, which only this command writes. Nothing is done on its word; "
                     f"remove the folder {self.place}, then make a new launch, the first call, "
                     f"`code {self.ident} --repo <code repository> --brief <file>`, with the "
                     "brief reviewed.")
        if not isinstance(data, dict) or data.get("elemento") != self.ident:
            v.refuse(f"{self.place / STATE} is not the state of {self.ident}'s launch: nothing "
                     f"is done on its word. Remove the folder {self.place}, then make a new "
                     f"launch, the first call, `code {self.ident} --repo <code repository> "
                     "--brief <file>`, with the brief reviewed.")
        return data

    def save_state(self) -> None:
        if self.state is None:
            return
        _private(self.place)
        _write_whole(self.place / STATE, json.dumps(self.state, indent=2, ensure_ascii=False)
                     + "\n")

    @property
    def decides(self) -> bool:
        """Whether the state beside the copy decides this launch: it does from the first call of
        a launch made with it, whatever its launch file says."""
        return bool(self.state and isinstance(self.state.get("lancio"), dict))

    @property
    def lan(self) -> dict:
        return self.state["lancio"]

    def copy_text(self, name: str = COPY) -> str | None:
        try:
            return (self.place / name).read_text(encoding="utf-8")
        except FileNotFoundError:
            return None

    def _new_state(self) -> dict:
        return {"versione": 1, "elemento": self.ident, "cartella": str(self.folder),
                "lancio": None, "allarme": None, "rimessi": [], "tolta": None}

    def keep_reviewed(self, text: str) -> Path:
        """The brief reviewed and not launched yet, kept until the first call takes it (D-4)."""
        _private(self.place)
        _write_whole(self.place / REVIEWED, text)
        _write_whole(self.place / FOLDER_NAME, f"{self.folder}\n")
        if self.state is None:
            self.state = self._new_state()
        self.state["rivisto"] = {"quando": _now(),
                                 "brief": hashlib.sha256(text.encode("utf-8")).hexdigest()}
        self.save_state()
        return self.place / REVIEWED

    def keep_draft(self, name: str, text: str) -> Path:
        """A draft of the documentation session's, kept under `bozze/` beside the brief reviewed,
        with the state that names its element, so that `sweep_copies` finds it (4.20.0)."""
        _private(self.place)
        _private(self.place / DRAFTS)
        _write_whole(self.place / DRAFTS / name, text)
        _write_whole(self.place / FOLDER_NAME, f"{self.folder}\n")
        if self.state is None:
            self.state = self._new_state()
        self.save_state()
        return self.place / DRAFTS / name

    def drafts(self) -> list[Path]:
        """The drafts kept for this element, by name; none where there is no folder."""
        try:
            return sorted(f for f in (self.place / DRAFTS).iterdir()
                          if f.is_file() and not f.is_symlink() and DRAFT_NAME.fullmatch(f.name))
        except OSError:
            return []

    def alarm(self, what: str) -> None:
        """Something the code session could write was found written during a launch -- its launch
        file, its git files, its delivery folder, what Claude Code loads from its worktree --: the
        launch stops there, and a new one starts
        from the copy (punto 10). Kept in the state, which the code session cannot write."""
        if self.state is None:
            return
        held = self.state.get("allarme") or {"quando": _now(), "cosa": []}
        if what not in held["cosa"]:
            held["cosa"].append(what)
        self.state["allarme"] = held

    def alarm_lines(self) -> list[str]:
        held = (self.state or {}).get("allarme")
        if not held:
            return []
        return ([f"  ALARM, since {held.get('quando')}: during this launch, what the code session "
                 "could write was found written --"]
                + [f"    {what}" for what in held.get("cosa") or []]
                + ["  Nothing is resumed or launched on its word: a new launch, the first call, "
                   "which starts again from the copy of the brief. It is a fact to tell the "
                   "person, not a question."])

    def granted_dirs(self, base: Path, repo: Path | None = None) -> tuple[list[str], list[str]]:
        """The person's `allowed_dirs` the launch gives the code session (4.16.0): resolved,
        relative ones against `base`, and none that is, holds or is inside a place the code
        session never writes -- the main checkout of the code repository, where it is known, the
        documentation and each of its worktrees, the exchange, whose folder of the element it has
        anyway, Claude Code's folder, Codex's -- `CODEX_HOME`, `~/.codex` without it, from the
        plugin's 4.23.0 --, the framework's state folder, the plugin's checkout --,
        compared without regard to case, on the side of what is taken away. What was left out,
        each with why."""
        def folded(path: Path) -> str:
            return os.path.normcase(str(path)).casefold().rstrip(os.sep)

        def overlaps(a: Path, b: Path) -> bool:
            fa, fb = folded(a), folded(b)
            return fa == fb or fa.startswith(fb + os.sep) or fb.startswith(fa + os.sep)

        common = _out(self.root, "rev-parse", "--path-format=absolute", "--git-common-dir")
        listed = _out(self.root, "worktree", "list", "--porcelain")
        docs = [Path(common).parent if common else self.root, self.root,
                *(Path(line[len("worktree "):]) for line in listed.splitlines()
                  if line.startswith("worktree "))]
        closed = ([(repo, "the main checkout of the code repository")] if repo is not None
                  else []) + [(d, "the documentation") for d in docs] + [
            (self.exchange, "the exchange: the code session has its folder in it anyway, and "
                            "the folder stays allowed to the sessions the person opens"),
            (Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"),
             "Claude Code's folder"),
            # Codex's folder, its configuration, its rules and the copies of its plugins, which
            # the code session's file tools would otherwise reach by a name other than `.codex`
            # (4.23.0).
            (codex_config(os.environ).parent, "Codex's folder"),
            (state_folder(), "the framework's state folder"),
            (v.FRAMEWORK, "the plugin's checkout")]
        closed = [(Path(os.path.realpath(c)), why) for c, why in closed]
        kept, left = [], []
        for raw in _person_allowed_dirs():
            given = Path(os.path.expanduser(raw))
            path = Path(os.path.realpath(given if given.is_absolute() else base / given))
            why = next((w for c, w in closed if overlaps(path, c)), None)
            if why is None:
                kept.append(str(path))
            else:
                left.append(f"{raw} ({why})")
        return list(dict.fromkeys(kept)), left

    def check_brief_file(self, given: Path, flag: str = "--brief", read: bool = True) -> str:
        """The brief the documentation session gives (`--brief`): a file of its own session, never
        one where the code session writes -- the exchange, the person's `allowed_dirs` the launch
        grants it, a repository of code beside the documentation or one of its worktrees --, nor a
        text found different from a copy, since what it holds becomes the copy. From 4.20.0 the
        drafts too, `flag` the option said, and without `read` the place alone is held -- a file
        `draft --restore` is about to write, which may not be there yet."""
        path = Path(os.path.realpath(given.expanduser()))
        exchange = Path(os.path.realpath(self.exchange))
        if path == exchange or exchange in path.parents:
            v.refuse(f"{flag} {given}: it is in the exchange, which the code session writes. The "
                     "brief is written and reviewed in a file of the documentation session, "
                     "its scratchpad, and given from there.")
        if FOUND in path.parts and copies_folder().resolve() in path.parents:
            v.refuse(f"{flag} {given}: it is a text of a brief found different from its copy, "
                     "not a brief reviewed. Nothing is kept.")
        docs = self.docs_folder()
        # The person's `allowed_dirs` the launch gives the code session, in a variable its guard
        # reads (4.16.0): relative ones against the folder that holds the repositories, and none
        # of the places it never writes.
        for raw in self.granted_dirs(docs)[0]:
            opened = Path(raw)
            if path == opened or opened in path.parents:
                v.refuse(f"{flag} {given}: it is in {opened}, one of the person's `allowed_dirs`, "
                         "which the code session may write. The brief is written and reviewed in "
                         "a file of the documentation session, its scratchpad, and given from "
                         "there.")
        here = next((f for f in path.parents if (f / ".git").exists()), None)
        if here is not None and (here == docs or docs in here.parents):
            mine = Path(_out(self.root, "rev-parse", "--path-format=absolute",
                             "--git-common-dir") or self.root).resolve()
            theirs = Path(_out(here, "rev-parse", "--path-format=absolute",
                               "--git-common-dir") or here).resolve()
            if theirs != mine:
                v.refuse(f"{flag} {given}: it is in {here}, a repository beside the "
                         "documentation, which a code session may write. The brief is written "
                         "and reviewed in a file of the documentation session, and given from "
                         "there.")
        if not read:
            return ""
        try:
            st = os.stat(path)
            if not stat.S_ISREG(st.st_mode):
                raise IsADirectoryError(f"{path} is not a file")
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            v.refuse(f"{flag} {given}: {e}")

    # The delivery folder, never through a link ───────────────────────────────

    def folder_fd(self, create: bool = False) -> int:
        """The delivery folder, opened from the exchange one name at a time, never following a
        link: the code session can write the exchange, under the recommended sandbox, and put a
        link in place of `in-arrivo/<ID>`. With `create`, the names missing are created, and a
        link in place of `<ID>` is removed -- the link alone, its target left as it was -- and the
        folder made again. Raises `Unsafe`, saying what stands there."""
        try:
            if create:
                self.exchange.mkdir(parents=True, exist_ok=True)
            top = os.open(self.exchange, os.O_RDONLY | os.O_DIRECTORY)
        except OSError as e:
            raise Unsafe(f"the exchange {self.exchange} does not open: "
                         f"{e.strerror or e}") from e
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        for name, shown in ((X.INCOMING, self.exchange / X.INCOMING), (self.ident, self.folder)):
            try:
                try:
                    fd = os.open(name, flags, dir_fd=top)
                except FileNotFoundError:
                    if not create:
                        raise
                    os.mkdir(name, 0o755, dir_fd=top)
                    fd = os.open(name, flags, dir_fd=top)
                except OSError:
                    st = os.stat(name, dir_fd=top, follow_symlinks=False)
                    if not stat.S_ISLNK(st.st_mode):
                        raise Unsafe(f"{shown} is not a folder")
                    if not (create and name == self.ident):
                        raise Unsafe(f"{shown} is a link, to {os.readlink(name, dir_fd=top)}: "
                                     "not a folder inside the exchange")
                    os.unlink(name, dir_fd=top)
                    os.mkdir(name, 0o755, dir_fd=top)
                    fd = os.open(name, flags, dir_fd=top)
            except Unsafe:
                os.close(top)
                raise
            except OSError as e:
                os.close(top)
                raise Unsafe(f"{shown} does not open as a folder: {e.strerror or e}") from e
            os.close(top)
            top = fd
        return top

    def folder_safe(self) -> str | None:
        """What is wrong with the delivery folder, or `None`."""
        try:
            os.close(self.folder_fd())
        except Unsafe as e:
            return str(e)
        return None

    def restore_brief(self, where: str, folder: int | None = None) -> list[str]:
        """The brief in the delivery folder held to the copy: a text found different -- or a
        link, or nothing, in its place -- is kept in `trovati/` as it was found, the copy put back
        in its place, and the lines said as they were and as they are, without saying who wrote
        them (risposta 1). Recorded in the state, and in the launch file's last run for the
        history. The lines to say, none where the brief is the copy. Where the folder is not a
        folder inside the exchange nothing is written, and it is an alarm."""
        text = self.copy_text()
        if text is None or self.state is None:
            return []
        own = folder is None
        try:
            fd = self.folder_fd() if own else folder
        except Unsafe as e:
            self.alarm(f"the delivery folder: {e}; nothing was written through it")
            return [f"  The brief was not compared nor put back ({where}): {e}. Nothing is "
                    "written through it."]
        try:
            found, kind = read_at(fd, X.BRIEF)
            if found == text:
                return []
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            kept = self.place / FOUND / f"{stamp}-{X.BRIEF}"
            _private(kept.parent)
            _write_whole(kept, found if found is not None else f"<{kind}>\n")
            try:
                write_at(fd, X.BRIEF, text)
            except (Unsafe, OSError) as e:
                self.alarm(f"the brief in the delivery folder could not be put back: {e}")
                return [f"  The brief in {self.folder} is not the copy ({where}), and could not "
                        f"be put back: {e}. The text found is kept in {kept}."]
        finally:
            if own:
                os.close(fd)
        self.state.setdefault("rimessi", []).append({"quando": _now(), "dove": where,
                                                     "trovato": str(kept)})
        if self.data.get("lanci") and (self.launch.get("tranche") or []):
            self.launch["tranche"][-1].setdefault("brief_rimesso", []).append(
                {"quando": _now(), "dove": where})
        return ([f"  The brief in {self.folder} was not the one the documentation session gave "
                 f"({where}): put back as it was, from its copy, and the text found kept in "
                 f"{kept}. Who wrote it is not known here. Its lines, as they were (-) and as "
                 "they were found (+):"] + _differences(text, found, kind))

    def commands(self) -> dict:
        """The brief's *Commands* as the launch was given them: from the copy, which the code
        session cannot write; from the brief in the delivery folder only for a launch with
        none. Read as 4.16.1 reads them, unless the launch was made with the reading before --
        the print it keeps is of that one, and not of this --: then with that one, at every
        resume and every stop of the launch, so that nothing it grants or prints changes under
        a code session already running (4.16.1). A new launch reads them as 4.16.1 does."""
        text = self.copy_text() if self.state is not None else None
        if text is None:
            try:
                text = (self.folder / X.BRIEF).read_text(encoding="utf-8")
            except OSError:
                return {k: [] for k in COMMAND_KINDS}
        read = brief_commands(text)
        held = self.launched_print()
        if held and commands_print(read) != held:
            before = _commands_before(text)
            if commands_print(before) == held:
                return before
        return read

    def launched_print(self) -> str | None:
        """The print of the *Commands* the launch was given, the state's where it decides, which
        the code session cannot write; `None` before `--launch`."""
        try:
            held = self.lan.get("comandi") if self.decides else \
                (self.data.get("lanci") or [{}])[-1].get("comandi")
        except (AttributeError, KeyError, TypeError):
            return None
        return held if isinstance(held, str) else None

    # The launch file ─────────────────────────────────────────────────────────

    def load(self, required: bool = True) -> dict:
        unsafe = self.folder_safe() if self.folder.exists() or self.folder.is_symlink() \
            else None
        if unsafe is not None:
            # The folder is not one this command writes: its launch file is not read on its word.
            if required:
                v.refuse(f"{unsafe}. Nothing is read or launched through it: the first call, "
                         f"`code {self.ident} --repo <code repository>`, makes the folder again "
                         "and writes a new launch file, without the history.")
            self.broken = unsafe
            self.kept = {k: self.state[k] for k in ("repository", "ramo")
                         if self.state and _word(self.state.get(k))}
            self.data = {}
            return self.data
        if not self.file.is_file():
            # The first call does not need one: after a launch closed it prepares the new one,
            # with the history of the closed one (`_closed_launch`).
            if required and (self.exchange / X.INTEGRATED / self.ident / X.LAUNCH).is_file():
                v.refuse(f"the launch of {self.ident} is closed: its folder is in "
                         f"`{X.INTEGRATED}/`. A change asked for after is a new launch, the first "
                         "call: its brief reviewed and given with `--brief` -- below "
                         f"{BRIEF_SINCE} pinned, put back in `{X.INCOMING}/{self.ident}/` with "
                         "what to change at its end --, or, to bring the code up to its base, "
                         "the copy of the launch's brief, which the first call takes by itself.")
            if required:
                v.refuse(f"{self.file}: no launch of {self.ident}. The first call, `code "
                         f"{self.ident} --repo <code repository>`, prepares it.")
            return {}
        # Read from the folder, never through a link put in the file's place.
        try:
            fd = self.folder_fd()
        except Unsafe as e:
            text, kind = None, str(e)
        else:
            try:
                text, kind = read_at(fd, X.LAUNCH)
            finally:
                os.close(fd)
        try:
            if text is None:
                raise ValueError(f"it is {kind}")
            data = json.loads(text)
        except (ValueError, RecursionError) as e:
            data, bad = None, f"it does not read as JSON: {e}"
        else:
            bad = _launch_shape(data, outputs_folder())
        if bad is None:
            self.data = data
            return self.data
        # Where the state decides, the repository and the branch are its own, not the file's.
        named = self.state if self.decides else data
        if required:
            where = named.get("repository") if isinstance(named, dict) \
                and _word(named.get("repository")) else "<code repository>"
            v.refuse(f"{self.file} is not a launch file as this command writes it ({bad}): "
                     "nothing is launched, and nothing is passed on its word. The first call, "
                     f"`code {self.ident} --repo {where}`, writes a new one in its place, "
                     "without the history this one held, once no code session it names runs.")
        # The first call is the way out: it keeps only the branch and the repository -- the
        # state's where it decides, else those the file names, when they read --, so that the
        # branch an earlier launch made is still its own;
        # and the process of its last run, if it has not ended, which may be the code session
        # still running.
        self.broken = bad
        self.kept = {k: named[k] for k in ("repository", "ramo")
                     if isinstance(named, dict) and _word(named.get(k))}
        try:
            launch = data["lanci"][-1]
            run = launch["tranche"][-1]
            if isinstance(run, dict) and not run.get("fine"):
                session = launch.get("sessione")
                self.kept_run = {"processo": run.get("processo"),
                                 "sessione": session if isinstance(session, str) else None,
                                 "uscita": run.get("uscita")}
        except (KeyError, IndexError, TypeError, AttributeError):
            pass
        self.data = {}
        return self.data

    def save(self, folder: int | None = None) -> bool:
        """The launch file written whole, from the folder and never through a link (`write_at`):
        this command writes it outside the sandbox, with the person's whole access. Where the
        folder is not one this command writes, nothing is written, and it is an alarm."""
        text = json.dumps(self.data, indent=2, ensure_ascii=False) + "\n"
        try:
            fd = self.folder_fd() if folder is None else folder
        except Unsafe as e:
            self.alarm(f"the delivery folder: {e}; nothing was written through it")
            return False
        try:
            write_at(fd, X.LAUNCH, text)
        except Unsafe as e:
            self.alarm(f"the launch file: {e}; nothing was written in its place")
            return False
        finally:
            if folder is None:
                os.close(fd)
        return True

    @property
    def launch(self) -> dict:
        return self.data["lanci"][-1]

    @property
    def tree(self) -> Path:
        return Path(self.data["worktree"])

    @property
    def repo(self) -> Path:
        return Path(self.data["repository"])

    def runs(self) -> list[dict]:
        """The runs of this launch as `code` decides from them: the state's, which the code
        session cannot write; the launch file's for a launch with none."""
        if self.decides:
            return self.lan.setdefault("tranche", [])
        return (self.launch.get("tranche") or []) if self.data.get("lanci") else []

    @property
    def session(self) -> str | None:
        if self.decides:
            return self.lan.get("sessione")
        return self.launch.get("sessione") if self.data.get("lanci") else None

    def running(self) -> dict | None:
        """The run in progress, if any: one with no end whose process is alive."""
        runs = self.runs()
        last = runs[-1] if runs else None
        if last and not last.get("fine") \
                and _alive(last.get("processo"), self.session, last.get("uscita")):
            return last
        return None

    def moved(self, whole: dict) -> list[str]:
        """The code repository and the branch a launch file names where they are not the state's:
        nothing is run, nor printed to run, on them."""
        if not self.decides:
            return []
        return [f"`{key}`, {shown}" for key, shown in (("repository", "the code repository"),
                                                         ("ramo", "the branch"))
                if key in self.state and whole.get(key) != self.state.get(key)]

    def alarm_if_moved(self) -> bool:
        """Before the launch file's repository and branch are used -- checked, run on, printed --:
        where they are not the state's, the alarm, kept in the state, and the state's two in
        their place, so that whatever reads the launch after -- a stop recovered, `--status` --
        runs and prints on those. Whether it was raised."""
        found = self.moved(self.data)
        if found:
            self.alarm("the launch file: " + "; ".join(found)
                       + " -- not as the state beside the copy keeps them")
            self.save_state()
            for key in ("repository", "ramo"):
                if key in self.state:
                    self.data[key] = self.state[key]
        return bool(found)

    def mismatch(self, launch: dict | None, whole: dict | None = None) -> list[str]:
        """What the launch file says that the state does not (punto 10): the repository and the
        branch, the session, the print of the brief's *Commands*, the runs, whether each ended
        and what its stop proposed. The code session can write the file, and not the state:
        where they differ, the file was written during the launch. `whole` is the file the entry
        `launch` comes from, `self.data` where not given."""
        if launch is None:
            return ["the launch file does not read as this command writes it"]
        lan = self.lan
        found = self.moved(self.data if whole is None else whole)
        for key, shown in (("sessione", "the session"),
                           ("comandi", "the print of the brief's *Commands*")):
            if launch.get(key) != lan.get(key):
                found.append(f"`{key}`, {shown}")
        runs, kept = launch.get("tranche") or [], lan.get("tranche") or []
        if len(runs) != len(kept):
            found.append(f"`tranche`, {len(runs)} run(s) where the launch made {len(kept)}")
            return found
        for n, (a, b) in enumerate(zip(runs, kept), 1):
            if bool(a.get("fine")) != bool(b.get("fine")):
                found.append(f"run {n}, `fine`, whether it ended")
            if list(a.get("proposte") or []) != list(b.get("proposte") or []):
                found.append(f"run {n}, `proposte`, the rules its stop proposed")
        return found

    def disk_launch(self) -> tuple[dict | None, dict | None]:
        """The last launch as the file on disk holds it now, read again from the folder, and the
        whole file it is in: `None`, `None` where it does not read as this command writes it."""
        try:
            fd = self.folder_fd()
        except Unsafe:
            return None, None
        try:
            text, _ = read_at(fd, X.LAUNCH)
        finally:
            os.close(fd)
        try:
            data = json.loads(text) if text is not None else None
        except (ValueError, RecursionError):
            return None, None
        if _launch_shape(data, outputs_folder()) is not None:
            return None, None
        return data["lanci"][-1], data

    def hold_settings(self, tree: Path, start: str) -> list[str]:
        """At every first call, the settings files of the worktree, which the code session can
        write, held to the version of the base the branch stands on -- its merge base with the
        base, the base itself once joined --: one whose text is not the base's (4.16.0; before,
        one that weakened the sandbox against it), or a link, is put back whole to it, or set
        aside where the base has none, by this command, which runs outside the sandbox; what was
        found kept in `trovati/`, beside the copy, and said as a fact naming the file and the
        keys. The call goes on: nothing for the person to do. A file as the base has it is the
        project's, and only the notice says it weaker; a change of the project's settings is made
        on the base, never in the worktree. A `.claude` that is a link, or no folder, is set
        aside first, and what the branch has under it checked out again. Nothing is read or
        written through a link. One that cannot be put back is said, and kept in `held_failed`
        and `held_base` at the base's version, so that `--launch` and `--resume` stop on it, an
        alarm, until a first call can. While a merge or a rebase is in progress nothing is held:
        git has not finished with the files, and the base the branch will stand on is not its
        yet."""
        notes: list[str] = []
        self.held_failed = {}
        self.held_base: dict[str, str | None] = {}
        if rebase_in(tree) is not None or merge_in(tree) is not None:
            return [f"A merge or a rebase is in progress in {tree}: its settings files are not "
                    "held to the base until it concludes, and `--launch` and `--resume` hold them "
                    "to what they say now."]
        fork = _out(tree, "merge-base", "HEAD", start) or start
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

        def keep(name: str, found: str | None, kind: str) -> Path:
            kept = self.place / FOUND / f"{stamp}-{name}"
            _private(kept.parent)
            _write_whole(kept, found if found is not None else f"<{kind}>\n")
            return kept

        try:
            top = os.open(tree, os.O_RDONLY | os.O_DIRECTORY)
        except OSError as e:
            return [f"The settings files of {tree} were not read: {e.strerror or e}."]
        try:
            try:
                st = os.stat(".claude", dir_fd=top, follow_symlinks=False)
            except FileNotFoundError:
                st = None
            if st is not None and not stat.S_ISDIR(st.st_mode):
                found, kind = read_at(top, ".claude")
                kept = keep(".claude", found, kind)
                shown = "a file" if found is not None else kind
                try:
                    os.unlink(".claude", dir_fd=top)
                except OSError as e:
                    notes.append(f"{tree / '.claude'} is {shown}, not the folder of the settings, "
                                 f"and could not be set aside: {e.strerror or e}. It is kept in "
                                 f"{kept}.")
                else:
                    _git_in(tree, "checkout", "HEAD", "--", ".claude")
                    notes.append(f"{tree / '.claude'} was {shown}, not the folder of the "
                                 f"settings: set aside, kept in {kept}, and what the branch has "
                                 "under it checked out again.")
            for rel in HELD_SETTINGS:
                name, path = rel.split("/")[1], tree / rel
                base = base_version(tree, fork, rel)
                found, kind = read_held(tree, rel)
                if not held_link(kind):
                    if _same_text(base, found if kind == "file" else None):
                        continue
                    weakened = held_weakened(settings_box(base), settings_box(found))
                    keys = held_keys(base, found if kind == "file" else None)
                    why = ", ".join(weakened) if weakened else \
                        (f"the keys {', '.join(keys)}" if keys else "its keys the same")
                else:
                    weakened, why = [kind], f"{kind}, never read through"
                # One that weakens nothing differs all the same: the base's text is the one held.
                verb = ("weakened the sandbox against", "weakens the sandbox against") \
                    if weakened else ("differed from", "differs from")
                kept = keep(rel.replace("/", "-"), found, kind) if kind != "missing" else None
                try:
                    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
                    try:
                        cfd = os.open(".claude", flags, dir_fd=top)
                    except FileNotFoundError:
                        os.mkdir(".claude", 0o755, dir_fd=top)
                        cfd = os.open(".claude", flags, dir_fd=top)
                    try:
                        if base is not None:
                            write_at(cfd, name, base)
                        else:
                            os.unlink(name, dir_fd=cfd)
                    finally:
                        os.close(cfd)
                except (Unsafe, OSError) as e:
                    self.held_failed[rel] = settings_box(base)
                    self.held_base[rel] = base
                    notes.append(f"{path} {verb[1]} the version of the base the "
                                 f"branch stands on, {fork[:12]} ({why}), and could not be put "
                                 f"back: {e}." + (f" What was found is kept in {kept}."
                                                  if kept else "")
                                 + " `--launch` and `--resume` stop on it, an alarm, until a first "
                                 "call can put it back: what stands in its way is the person's to "
                                 "clear.")
                    continue
                notes.append(f"{path} {verb[0]} the version of the base the "
                             f"branch stands on, {fork[:12]} ({why}): "
                             + ("put back to that version, in the worktree and not committed"
                                if base is not None else "set aside, the base having none")
                             + (f", what was found kept in {kept}" if kept else "")
                             + ". A code session may have written it; who did is not known here.")
        finally:
            os.close(top)
        return notes

    def inventory_moved(self, tree: Path) -> list[str] | None:
        """The worktree's configuration against the inventory the last command of the launch
        left in the state (4.16.0): what changed since, which no command of the launch wrote, and
        the inventory taken again, kept by the next save of the state; `None` where the state
        keeps none -- a launch prepared before 4.16.0, or none at all."""
        kept = self.lan.get("inventario") if self.decides else None
        if not isinstance(kept, dict):
            return None
        now = take_inventory(tree)
        changed = inventory_changes(kept, now, tree)
        if not changed:
            self.lan["inventario"] = now
        return changed

    def inventory_alarm(self, changed: list[str]) -> None:
        """The alarm of the worktree's configuration changed between two commands of the launch,
        with its way out (D1, 4.16.0)."""
        shown = changed[:20] + ([f"and {len(changed) - 20} more"] if len(changed) > 20 else [])
        self.alarm("the configuration Claude Code, Codex or pi load from the code session's "
                   "worktree changed "
                   "after the last command of the launch -- a code session may have written it, "
                   "who did is not known here: " + "; ".join(shown) + ". Look at each file named "
                   "and remove it, or put it back, before the first call: the new launch takes the "
                   "worktree as it finds it, but for its two settings files, put back whole to the "
                   "version of the base. A change of the code repository's `.claude/` is made on "
                   "the base of the branch, never in the worktree between two runs")

    def check_sandbox(self, what: str) -> None:
        """The configuration of the worktree and the sandbox the settings the code session reads
        declare, read again before each run. Against the inventory the last command of the
        launch left (4.16.0, `take_inventory`): a file Claude Code loads from the worktree --
        under `.claude`, a `CLAUDE.md`, a `.mcp.json`, a file the settings or a `.mcp.json` name
        -- written, removed or changed since, or a settings file whose keys changed, or a link
        now, never read through, is an alarm naming the files and the keys, and a new launch,
        whose first call puts the two settings files back whole to the base and takes the rest as
        it finds it; the inventory is taken again once compared. The guard stops the code
        session's Write and Edit there, not its shell, which the sandbox lets write there. A
        launch prepared before 4.16.0, with no inventory, compares as before what the two
        settings files say of the sandbox's three keys against the first call, and says so. A
        settings file that sets the framework's variables in its `env` is refused always. Never
        as recommended -- from the plugin's 4.22.2, which passes the three itself after the
        worktree's settings, only where the organisation's say otherwise --, the notice of the
        first call said again, as a fact."""
        # The sandbox the code session runs under, from the plugin's 4.22.2, needs two programs
        # on Linux and WSL2: without them it would not start, and nothing is started.
        missing = sandbox_programs_missing()
        if missing:
            v.refuse(f"{self.ident}: nothing is {what}: the code session runs only under the Bash "
                     "sandbox the launch passes, which on Linux and WSL2 needs bubblewrap and "
                     f"socat, and this machine lacks {' and '.join(missing)}. Install bubblewrap "
                     "and socat (`references/workstation.md`), then run this again.")
        recorded = (self.state or {}).get("impostazioni")
        changed = []
        if isinstance(recorded, dict):
            for rel in HELD_SETTINGS:
                found, kind = read_held(self.tree, rel)
                was = recorded.get(rel)
                # A link, there or in place of `.claude`, never read through; anything else
                # that is no file says nothing, as a file missing (`held_link`).
                if not held_link(kind):
                    weakened = held_weakened(was if isinstance(was, dict) else {},
                                             settings_box(found))
                    if weakened:
                        changed.append(f"{self.tree / rel}: " + ", ".join(weakened))
                elif was != kind:
                    changed.append(f"{self.tree / rel}: {kind}, not read through it")
        if changed:
            self.alarm("a settings file of the code session's worktree weakens the sandbox "
                       "against what it said at the first call -- a code session may have "
                       "switched it off, who did is not known here: " + "; ".join(changed))
        moved = self.inventory_moved(self.tree)
        if moved:
            self.inventory_alarm(moved)
        if changed or moved:
            self.save_state()
            v.refuse("\n".join([f"{self.ident}: nothing is {what}.", *self.alarm_lines()]))
        if moved is None and self.decides:
            print(f"  {self.ident} was prepared before the plugin's 4.16.0: of the configuration "
                  "Claude Code loads from the worktree, what the two settings files say of the "
                  "sandbox's three keys is compared, as before, and nothing else. A first call "
                  "made again takes the whole of it.")
        framework = held_env(self.tree)
        if framework:
            said = ("a settings file of the code session's worktree sets the framework's "
                    "variables in its `env`, which the launch gives the code session and its "
                    "guard alone: " + "; ".join(framework))
            self.alarm(said)
            self.save_state()
            # Said whole even where no state keeps the alarm.
            v.refuse("\n".join([f"{self.ident}: nothing is {what}: {said}.",
                                 *self.alarm_lines()]))
        now = sandbox_missing(self.tree, self.claude_config())
        if now and self.notice_due(now):
            print(f"  {sandbox_notice(now)}")

    def refuse_without_copy(self, what: str) -> None:
        """`--launch` and `--resume` on a launch whose copy is gone or never was."""
        removed = (self.state or {}).get("tolta")
        if removed:
            v.refuse(f"the copy of {self.ident}'s brief was removed on {removed}, its change "
                     "closed on the documentation's main line and its delivery folder gone from "
                     f"the exchange then: {what} is not made on a brief nobody "
                     "can compare. A new launch, the first call, with the brief reviewed and given "
                     "with `--brief`.")

    def refuse_without_state(self, what: str) -> None:
        """`--launch` and `--resume` on a launch with no state beside the copy of its brief --
        prepared by a plugin before 4.14.0, or its state folder removed since --, refused before
        any git: only the state names the code repository git may run in, never the launch file,
        which the code session can write (4.16.0, D4)."""
        self.refuse_without_copy(what)
        if not self.decides:
            v.refuse(f"{self.ident} was prepared with no copy of its brief kept and no state of "
                     "its launch -- by a plugin before 4.14.0, or its state folder removed since "
                     f"--: {what} is not made, and git is not run in the code repository its "
                     "launch file names, which the code session can write. Make the first call "
                     f"again, `code {self.ident} --repo <code repository>`, which checks the "
                     "repository given and keeps both.")

    # The code repository's own git folder (4.16.0) ───────────────────────────

    def hold(self, repo: Path) -> None:
        """A code repository git is held to: the state's, and at the first call the one given."""
        repo = Path(os.path.realpath(os.path.expanduser(str(repo))))
        if repo not in self.held:
            self.held.append(repo)

    def first_call(self, repo_arg: Path) -> None:
        """The first call holds git to the repository given too, and after an alarm takes the
        main checkout's `config.worktree` as it is, as the alarm named it (D1)."""
        self.hold(repo_arg)
        self.config_taken = bool((self.state or {}).get("allarme"))
        self.config_before = self.lan.get("config_principale") if self.decides else None

    def tree_of(self, repo: Path) -> Path:
        """The code session's worktree, as this command names it for the repository."""
        return repo.parent / f"{repo.name}-{self.ident.lower()}"

    def kept_repo(self) -> Path | None:
        """The code repository the state names, held: `None` with no state that names one."""
        if not (self.state and _word(self.state.get("repository"))):
            return None
        return Path(os.path.realpath(self.state["repository"]))

    def main_problem(self, repo: Path) -> str | None:
        """Whether git may be run in the code repository and in the code session's worktree,
        read from files alone, git never run before (F-4-1): the repository's `.git` a folder,
        not a link, with no `commondir` (`main_git`) -- no file or link sending git to another
        repository's configuration, hooks and objects --; its `config.worktree`, which git reads
        for the main checkout and the sandbox lets the code session write, by its keys as the
        first call of this launch found it, where the state keeps them and the first call does
        not take it as it is (D1); then, once in this command and after each run, git's own word
        that its git folder is that `.git`. Not so, what is wrong."""
        git = repo / ".git"
        if main_git(repo) is None:
            if not os.path.lexists(git):
                return f"{repo} has no `.git`: it is not the top of a git repository"
            kind = ("a link" if git.is_symlink() else
                    "a file -- as in a worktree, the checkout of a bare repository or a "
                    "submodule --" if git.is_file() else
                    "a folder with a `commondir`" if (git / "commondir").exists() else
                    "not a folder")
            return (f"{git} is {kind}: the code repository's `.git` is its own folder, and git "
                    "would read through it another repository's configuration and hooks")
        keys, bad = config_keys(git / "config.worktree")
        if bad is not None:
            return f"{bad}: git reads it for the main checkout of {repo}"
        held = self.lan.get("config_principale") if self.decides and not self.config_taken \
            and repo == self.kept_repo() else None
        if isinstance(held, list) and keys != held:
            changed = sorted({_config_key_name(k) for k in set(keys) ^ set(held)}) or \
                ["the order of its keys"]
            return (f"{git / 'config.worktree'}, which git reads for the main checkout, is not as "
                    "the first call of this launch found it: " + ", ".join(changed))
        if repo not in self.confirmed:
            r = _run_git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
            said = r.stdout.strip() if r.returncode == 0 else ""
            if not said or Path(said).resolve() != git.resolve():
                return (f"git does not say {git} is the git folder of {repo}"
                        + (f": it says {said}" if said else ""))
            self.confirmed.add(repo)
        return None

    def main_way_out(self, repo: Path) -> str:
        if self.decides and repo == self.kept_repo():
            return (f"The person looks at what is named and puts back the repository's own "
                    "`.git` -- or removes the file written --; then the first call, `code "
                    f"{self.ident} --repo {repo}`, makes a new launch, its branch and repository "
                    "from the state.")
        return ("`--repo` is the code repository, beside the documentation: a main checkout of "
                "its own, whose `.git` is its own folder. Nothing is prepared.")

    def refuse_main(self, repo: Path, problem: str, what: str = "nothing is done") -> None:
        """git not run: an alarm, kept in the state, where the repository is the launch's."""
        if self.decides and repo == self.kept_repo():
            self.alarm(f"the code repository's git folder: {problem}")
            self.save_state()
        v.refuse("\n".join([f"{problem}. git is not run in {repo} nor in the code session's "
                            f"worktree, and {what}.", *self.alarm_lines(),
                            self.main_way_out(repo)]))

    def held_git(self, cwd: Path) -> None:
        """Before git runs in `cwd` (`_git_in`): where it is a code repository git is held to, or
        the code session's worktree of it, or a folder in either, the repository checked
        (`main_problem`), and not as it should be git is not run and the command stops. Every
        command checks before its first git, and says so; this is the floor under them."""
        place = Path(os.path.realpath(cwd))
        for repo in self.held:
            if not any(place == f or f in place.parents for f in (repo, self.tree_of(repo))):
                continue
            problem = self.main_problem(repo)
            if problem is not None:
                self.refuse_main(repo, problem)

    def main_checked(self) -> tuple[Path | None, str | None]:
        """The code repositories git is held to, checked before the first git of a command: the
        first that is not as it should be, and what is wrong -- an alarm, kept in the state,
        where it is the launch's."""
        for repo in self.held:
            problem = self.main_problem(repo)
            if problem is not None:
                if self.decides and repo == self.kept_repo():
                    self.alarm(f"the code repository's git folder: {problem}")
                    self.save_state()
                return repo, problem
        return None, None

    def check_main(self, what: str) -> None:
        """At `--launch`, `--resume` and the first call, before any git."""
        repo, problem = self.main_checked()
        if problem is not None:
            self.refuse_main(repo, problem, what)

    def check_subscription(self) -> None:
        """Before every run: the settings Claude Code reads that would take the code session off
        the person's subscription, refused with their file and line (T-2)."""
        found = off_subscription(self.tree, self.claude_config())
        if found:
            v.refuse("the code session would not run on the person's subscription, which is the "
                     "only account it runs on. Claude Code's settings set: " + "; ".join(found)
                     + ". Remove it there, or keep it to the sessions that need it; a managed "
                     "file is the organisation's, for its administrator. Nothing is launched.")

    # What the launch grants and runs with (4.17.0, D10) ───────────────────────

    def notice_due(self, missing: list[str]) -> bool:
        """Whether the notice on the sandbox is said: once per launch for the same keys missing,
        kept in the state -- the first call says it, and `--launch` and `--resume` again only
        where the keys missing changed since. Every time for a launch with no state."""
        if not self.decides:
            return True
        said = self.lan.get("avviso_sandbox")
        self.lan["avviso_sandbox"] = list(missing)
        return list(missing) != said

    def kept_rules(self) -> list[str]:
        """The rules the person approved during this launch, each whole as `--allow` gave it:
        granted again at every run after, until a new launch (D10). Kept in the state, which the
        code session cannot write, never read from the launch file, which it can, and which
        keeps them withheld as history."""
        if not self.decides:
            return []
        return [r for r in self.lan.get("concesse") or [] if isinstance(r, str)]

    def launch_rules(self, commands: dict, say: bool | list = False) -> list[str]:
        """What the launch grants at every run: the brief's tests, from the copy, and, with the
        worktree resolved as the code session's shell names it, the commit, the reads and the
        validators the brief names (`granted`). Those named and left out are said with `say`,
        printed, or added to the list it is -- the notes of the first call (4.16.1)."""
        text = self.copy_text() if self.state is not None else None
        tree = Path(os.path.realpath(self.tree))
        pinned = v.load_project(self.root).get("framework_version")
        self.validators, left = brief_validators(text or "", str(pinned) if pinned else None,
                                                 self.closed_places())
        if left and isinstance(say, list):
            say.append("Validators the brief names and the launch does not grant: "
                       + "; ".join(left) + ".")
        elif say and left:
            print(f"{self.ident}: validators the brief names and the launch does not grant: "
                  + "; ".join(left) + ".", flush=True)
        return granted(v.FRAMEWORK, commands, tree, self.validators,
                       Path(os.path.realpath(self.folder)))

    def closed_places(self) -> list[Path]:
        """Where the code session writes, or may (4.17.0): its worktree, the whole exchange, the
        code repository with the folders of its worktrees under `.git/worktrees/`, the folders
        the launch grants, and the system's temporary folders, one of which its sandbox lets it
        write. Nothing it runs from outside its sandbox is taken from there -- a validator the
        brief names, another Claude Code or the folder of its settings."""
        repo = Path(os.path.realpath(self.repo))
        return [Path(os.path.realpath(self.tree)), Path(os.path.realpath(self.exchange)),
                self.folder, repo, repo / ".git" / "worktrees",
                *map(Path, self.granted_dirs(self.repo.parent, self.repo)[0]),
                *temporary_folders()]

    def refuse_lines(self, rule: str) -> None:
        """A rule over several lines, which Claude Code reads as several commands, and would match
        nothing (D10): refused, with the form that commits in one line."""
        v.refuse(f"--allow: {rule!r} spans several lines, and Claude Code reads a new line in a "
                 "command as the end of it: the rule would grant nothing. Nothing is resumed: "
                 "resume with `--reply`, asking the code session to write the command on one "
                 f"line -- a commit message in {COMMIT_MESSAGE} of its folder, with Write, and "
                 f"the commit `git commit -F <its folder>/{COMMIT_MESSAGE}`, which the launch "
                 "grants.")

    def claude_exe(self) -> str | None:
        """The Claude Code the runs of this launch start: another one a resume took after a stop
        `account` (`take_claude`), else the one `claude_binary` names."""
        held = self.lan.get("claude") if self.decides else None
        return held.get("eseguibile") if isinstance(held, dict) and _word(held.get(
            "eseguibile")) else claude_binary()

    def claude_config(self) -> Path | None:
        """The folder of that other Claude Code's settings, its `CLAUDE_CONFIG_DIR`; `None` for
        the person's, which the environment names."""
        held = self.lan.get("claude") if self.decides else None
        return Path(held["impostazioni"]) if isinstance(held, dict) and _word(held.get(
            "impostazioni")) else None

    def take_claude(self, exe: Path, config: Path) -> None:
        """Another Claude Code -- another account -- for the runs after a stop `account` (D10):
        its executable and the folder of its settings, which the launch gives it as its
        `CLAUDE_CONFIG_DIR`. Taken only after that stop, read from the state; only where neither
        lies where the code session writes, or may (`closed_places`), which would choose what
        runs outside its sandbox; and only where the launch's checks pass on its settings too:
        they differ from the settings the launch checked on none of `SECURITY_KEYS`, and none
        takes the code session off the subscription, which `check_subscription` reads next on
        them. Kept in the state for the runs after, until a new launch."""
        last = (self.runs() or [{}])[-1] if self.decides else {}
        if last.get("fermata") != "account":
            v.refuse(f"--claude: the last run of {self.ident} did not stop on `account`: another "
                     "Claude Code is taken only after a limit or a credential of the account. "
                     "Nothing is resumed.")
        named = str(exe)
        found = shutil.which(named) if os.sep not in named else (
            named if os.path.isfile(named) and os.access(named, os.X_OK) else None)
        if found is None:
            v.refuse(f"--claude {exe}: no executable of that name. Nothing is resumed.")
        conf = Path(os.path.realpath(os.path.expanduser(str(config))))
        if not conf.is_dir():
            v.refuse(f"--claude-config {config}: no such folder. Nothing is resumed.")
        closed = self.closed_places()
        for what, path in (("--claude", Path(found)), ("--claude-config", conf)):
            if _within(path, closed):
                v.refuse(f"{what} {path} lies where the code session writes, or may -- its "
                         "worktree, the exchange, the code repository and its worktrees' "
                         "folders, a folder the launch grants, a temporary folder of the "
                         "system --, and it would choose what runs outside its sandbox. Nothing "
                         "is resumed.")
        # The subscription is checked on its settings by `check_subscription`, which the resume
        # runs next with them: nothing is kept before it passes.
        checked = Path(os.path.realpath(self.claude_config() or os.environ.get(
            "CLAUDE_CONFIG_DIR") or Path.home() / ".claude"))
        theirs, ours = security_settings(conf), security_settings(checked)
        if theirs is None or ours is None:
            v.refuse(f"--claude-config: the settings.json of {conf if theirs is None else checked} "
                     "does not read, and what it sets cannot be told. Nothing is resumed.")
        differ = [k for k in SECURITY_KEYS if theirs.get(k) != ours.get(k)]
        if differ:
            v.refuse(f"that Claude Code's settings differ from those the launch checked, in "
                     f"{checked}, on " + ", ".join(f"`{k}`" for k in differ) + ": what the code "
                     "session may do, or what runs beside it, would not be what the launch "
                     "checked. Nothing is resumed.")
        self.lan["claude"] = {"eseguibile": os.path.abspath(found), "impostazioni": str(conf)}

    def carry_session(self) -> list[str]:
        """The session's transcript, where this run's Claude Code keeps its sessions in another
        folder than the run before's (D10): Claude Code keeps them under `projects/` of its
        `CLAUDE_CONFIG_DIR`, and `--resume` finds only those. Copied from the folder of the run
        before, where it is newer there; the folder of this run kept in the state. What was
        copied, said."""
        if not self.decides:
            return []
        now = Path(os.path.realpath(self.claude_config() or os.environ.get("CLAUDE_CONFIG_DIR")
                                    or Path.home() / ".claude"))
        before = self.lan.get("config_corsa")
        self.lan["config_corsa"] = str(now)
        if not (_word(before) and self.session and SESSION_ID.fullmatch(self.session)) \
                or Path(before) == now:
            return []
        found = sorted(Path(before, "projects").glob(f"*/{self.session}.jsonl"))
        if not found:
            return []
        source = found[0]
        target = now / "projects" / source.parent.name / source.name
        # Never through a link (4.17.0): on either side, a link would take the copy, run outside
        # the sandbox, from or to where it points.
        linked = [p for p in (Path(before, "projects"), source.parent, source, now / "projects",
                              target.parent, target) if p.is_symlink()]
        if linked:
            return [f"{self.ident}: the session's transcript was not copied from {source} to "
                    f"{target}: {linked[0]} is a link, which the copy does not follow. The resume "
                    "may not find the session."]
        try:
            if target.is_file() and target.stat().st_mtime >= source.stat().st_mtime:
                return []
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target, follow_symlinks=False)
        except OSError as e:
            return [f"{self.ident}: the session's transcript could not be copied from {source} to "
                    f"{target} ({e}): the resume may not find the session."]
        return [f"{self.ident}: the session's transcript copied from {source} to {target}, where "
                "this Claude Code reads its sessions."]

    # What every call checks again ────────────────────────────────────────────

    def docs_folder(self) -> Path:
        """The folder that holds the main checkout of the documentation, and so the exchange and
        the code repositories beside it."""
        common = _out(self.root, "rev-parse", "--path-format=absolute", "--git-common-dir")
        return (Path(common).parent if common else self.root).parent.resolve()

    def check_repo(self, repo: Path) -> Path:
        """The code repository: a git repository of its own, beside the documentation, where the
        guard holds a code session the person opens (`hooks/guard.py`): anywhere else it lets
        every write through. The one this command launches it holds wherever it is, from what
        the launch gives it (4.16.0)."""
        repo = repo.expanduser().resolve()
        top = _out(repo, "rev-parse", "--show-toplevel") if repo.is_dir() else ""
        if not top or Path(top).resolve() != repo:
            v.refuse(f"{repo} is not the top of a git repository. `--repo` is the code "
                     "repository, beside the documentation.")
        docs_common = Path(_out(self.root, "rev-parse", "--path-format=absolute",
                                "--git-common-dir") or self.root).resolve()
        repo_common = Path(_out(repo, "rev-parse", "--path-format=absolute",
                                "--git-common-dir") or repo).resolve()
        if repo_common == docs_common:
            v.refuse(f"{repo} is the documentation, or one of its worktrees: the code session "
                     "works in the code repository.")
        if repo == self.exchange or self.exchange in repo.parents:
            v.refuse(f"{repo} is inside the exchange, which belongs outside every repository.")
        if repo.parent != self.docs_folder():
            v.refuse(f"{repo} is not beside the documentation, in {self.docs_folder()}. The "
                     "framework's write guard holds a code session the person opens only in a "
                     "repository beside one with `.framework/`; anywhere else it would write "
                     "unguarded.")
        return repo

    def pointers_problem(self, repo: Path, tree: Path) -> str | None:
        """Whether git may be run in the worktree: its git files as git writes them and, for a
        launch with a state, as its first call left them (D-2). Not so, it is an alarm."""
        record, problem = worktree_pointers(repo, tree)
        held = (self.lan.get("git") or {}) if self.decides else {}
        if problem is None and held and held != record:
            problem = (f"the git files of {tree} -- its `.git`, or {held.get('cartella')} with its "
                       "`commondir`, `gitdir` and `config.worktree` -- are not as the first call "
                       "of this launch left them")
        if problem is not None:
            self.alarm(f"the worktree's git files: {problem}")
        return problem

    def pointers_way_out(self, repo: Path, tree: Path) -> str:
        return (f"git is not run in {tree}: it would read what was written there with the "
                "person's whole access. The worktree is made again: remove it, as commands of "
                f"yours on the person's yes -- rm -rf {tree}, then {shown_git(repo)} worktree "
                "prune --, its commits stay on the branch and what it holds uncommitted is lost "
                "--, and "
                "the first call creates it again on its branch, a new launch")

    def check_tree(self, tolerate: bool = False) -> bool:
        """What a launch file says, read again before it is used: anyone can write the file.
        Whether git may be run in the worktree: with `tolerate`, a worktree whose git files are
        not as they should be is said, and not refused."""
        d = self.data
        if d.get("elemento") != self.ident or not isinstance(d.get("ramo"), str) \
                or not d.get("worktree") or not d.get("repository"):
            v.refuse(f"{self.file} does not say this launch's element, repository, worktree and "
                     "branch: nothing is launched.")
        # The state decides (answer 1): a repository or a branch other than its own was written
        # in the file during the launch, and nothing is checked, run or printed on it -- the
        # state's two take their place below; `--status` goes on with them, and says the alarm.
        if self.alarm_if_moved() and not tolerate:
            v.refuse("\n".join([f"{self.ident}: nothing is launched or resumed.",
                                *self.alarm_lines()]))
        # Its shape, and every value that reaches `claude` or git as an argument, `load` read.
        repo = self.check_repo(Path(d["repository"]))
        tree = Path(d["worktree"]).resolve()
        if tree != repo.parent / f"{repo.name}-{self.ident.lower()}":
            v.refuse(f"{tree} is not the worktree this command names for {self.ident}: nothing "
                     "is launched.")
        trees = self._trees(repo)
        if tree not in trees:
            v.refuse(f"{tree} is not a worktree of {repo}: the first call creates it.")
        problem = self.pointers_problem(repo, tree)
        if problem is not None:
            self.save_state()
            if tolerate:
                return False
            v.refuse(f"{problem}: an alarm, and nothing is launched or resumed. "
                     + self.pointers_way_out(repo, tree) + ".")
        on = trees[tree] or rebasing_branch(tree)
        if on != d["ramo"]:
            v.refuse(f"{tree} is on {on or 'a detached HEAD'}, not on {d['ramo']}, the branch of "
                     f"this launch: check it out there again (`{shown_git(tree)} switch "
                     f"{d['ramo']}`), and nothing is launched until then.")
        return True

    def check_output(self, name) -> Path | None:
        if not isinstance(name, str):
            return None
        path = Path(name)
        if path.parent != outputs_folder() or not OUTPUT_NAME.match(path.name) \
                or not path.name.startswith(f"{self.ident}-"):
            v.refuse(f"{self.file} names {name} as a run's output, which is not where this "
                     f"command writes them ({outputs_folder()}): nothing is read or deleted.")
        return path

    # The documentation's side ────────────────────────────────────────────────

    def change(self) -> tuple[dict | None, str | None]:
        """The change as the checkout of `--root` holds it: front matter and path."""
        registry = v.read_yaml_file(v.REGISTRY)
        project = v.load_project(self.root)
        config, _ = v.load_config(project)
        for a in v.discover(self.root, v.load_scan(registry, project), registry,
                            v.Report(config)):
            if a.type == "change-contract" and a.id == self.ident:
                return a.meta, a.rel.replace("\\", "/")
        return None, None

    def check_mandate(self, no_chg: str | None) -> dict:
        """The refusals that read the documentation: what is launched, and from where."""
        project = v.load_project(self.root)
        if not v.rules_hold(project, CODE_SINCE):
            v.refuse(f"{self.root} pins {project.get('framework_version')}: the launch of a code "
                     f"session is a {CODE_SINCE} command. Below it the code session is opened "
                     "by hand, as before.")
        meta, rel = self.change()
        hotfix = bool(no_chg)
        if no_chg:
            if not re.fullmatch(r"hotfix\s+\S.*", no_chg.strip()):
                v.refuse(f"`--no-chg {no_chg!r}`: write it `--no-chg \"hotfix <reference>\"`, "
                         "the reference of the incident the hotfix answers.")
            if meta is not None:
                v.refuse(f"{self.ident} is written already in {self.root} "
                         f"({meta.get('status')}): `--no-chg` launches a hotfix whose change is "
                         "not written yet, and has no mandate to check. Launch the change "
                         "without it, once approved.")
        else:
            if meta is None:
                v.refuse(f"{self.ident} is not a change the documentation in {self.root} "
                         "declares. A hotfix whose change is not written yet is launched with "
                         "`--no-chg \"hotfix <reference>\"`.")
            if meta.get("status") != "approved":
                v.refuse(f"{self.ident} is {meta.get('status')} in {self.root}: a code session "
                         "executes an approved change.")
            hotfix = meta.get("hotfix") is True
        try:
            work = v.load_work(self.root, v.Report(v.load_config(project)[0])) or {}
        except SystemExit as e:
            v.refuse(f"{e.code} Nothing is launched.")
        additive = work.get("mode") == "additive"
        prefix = str(work.get("branch_prefix") or "work/")
        branch = _out(self.root, "rev-parse", "--abbrev-ref", "HEAD")
        name = self.ident.lower()
        if additive and hotfix:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import todo as T  # noqa: E402  (the slug the to-do and `work.py` compute)
            if no_chg:
                short = "hotfix-" + T.slug(no_chg.strip().split(None, 1)[1])
            else:
                # As the to-do names a mandate's home: its product, or `radice`, under
                # `platform/` too.
                home = T.product_of_path(rel or "") or "radice"
                short = "hotfix-" + T.slug(f"{home}-{T.bare(self.ident)}")
            name = f"{prefix}{v._branches.PARKING}{short}"
            if branch != name:
                v.refuse(f"{self.ident} is a hotfix: every launch of a hotfix starts from its "
                         f"parking branch, {name}, which is its claim. Open it with `work.py "
                         f"open --branch {short}` and launch from that worktree; `--root` is on "
                         f"{branch or 'no branch'}.")
        elif additive:
            held = _out(self.root, "for-each-ref", "--format=%(refname)%00%(contents)%00%00",
                        v._branches.CLAIM_REF.rstrip("/"))
            holds = False
            for record in held.split("\x00\x00"):
                ref, _, body = record.strip("\n").partition("\x00")
                if ref.rsplit("/", 1)[-1] == self.ident \
                        and v._branches.message_fields(body).get("branch") == branch:
                    holds = True
            if not holds:
                where = branch or "no branch"
                v.refuse(f"{self.ident} is not held by the thread of {self.root} ({where}), as "
                         "its claims stood at the last fetch. Whoever implements a "
                         "change holds its thread, and launches from that worktree: `contribute` "
                         "takes it.")
            name = branch
        # `merge_method` is read only in the additive mode, as `WK002` says of it outside.
        return {"additive": additive, "branch": name, "hotfix": hotfix, "rel": rel,
                "merge_method": work.get("merge_method") if additive else None}

    def brief_for_launch(self, given: str | None) -> tuple[str, str]:
        """The brief of the launch the first call prepares, and where it comes from: given
        (`--brief`); the one reviewed and kept (D-4); from 4.14.0 pinned, or no version that
        reads, the copy of the launch before -- a new launch after a resume refused, an alarm, a
        push refused, or to bring the code up to its base; below it, the brief in the delivery
        folder first, as 4.13.0 took it, then that copy."""
        if given is not None:
            return given, "given"
        reviewed = self.copy_text(REVIEWED)
        if reviewed is not None:
            self.reviewed_on = str(((self.state or {}).get("rivisto") or {}).get("quando") or "")
            return reviewed, "reviewed"
        pinned = v.rules_hold(v.load_project(self.root), BRIEF_SINCE)
        if not pinned:
            try:
                fd = self.folder_fd()
            except Unsafe:
                found = None
            else:
                try:
                    found, _ = read_at(fd, X.BRIEF)
                finally:
                    os.close(fd)
            if found is not None:
                return found, "exchange"
        copy = self.copy_text()
        if copy is not None:
            return copy, "copy"
        removed = (self.state or {}).get("tolta")
        if pinned:
            v.refuse(f"no brief for {self.ident}: from {BRIEF_SINCE} pinned the brief reaches the "
                     "exchange only from the documentation session, written and reviewed in a "
                     "file of its own and given to this call, `--brief <file>`, which writes it "
                     "into the delivery folder and keeps its copy"
                     + (f"; the copy of the launch before was removed on {removed}, its change "
                        "closed on the main line and its folder gone from the exchange"
                        if removed else "")
                     + ". Nothing is prepared.")
        v.refuse(f"{self.folder / X.BRIEF}: no brief. The code session executes a brief, which "
                 "`cycle` writes for an approved change.")

    # The first call ──────────────────────────────────────────────────────────

    def prepare(self, repo_arg: Path, base: str | None, no_chg: str | None,
                join_base: str | None = None, given: str | None = None) -> int:
        mandate = self.check_mandate(no_chg)
        text, source = self.brief_for_launch(given)
        refuse_empty_commands(text, "Nothing is done.")
        refuse_spelled(spelled(brief_commands(text)), "Nothing is done.")
        # Before any git in a code repository (4.16.0): the one given and, made again, the
        # launch's, which the state names, each checked reading files alone -- before the run
        # whose end was never written is read in it.
        self.first_call(repo_arg)
        self.check_main("nothing is prepared")
        repo = self.check_repo(repo_arg)
        if claude_binary() is None:
            v.refuse("`claude` is not on the PATH: the launch runs the code session with the "
                     "Claude Code command line, which the desktop app or an editor extension "
                     "alone do not install. `work.py doctor` says how to add it.")
        incoming = self.exchange / X.INCOMING
        if os.path.lexists(incoming) and (incoming.is_symlink() or not incoming.is_dir()):
            v.refuse(f"{incoming} is not a folder of the exchange -- a link, or a file --: nothing "
                     "is written through it. Put the folder back in its place; nothing is "
                     "prepared.")
        self.load(required=False)
        if (self.data or self.decides) and self.running():
            v.refuse(f"a code session of {self.ident} is running: `code {self.ident} --status` "
                     "says where it is.")
        if self.data:
            # A repository or a branch in the file other than the state's: an alarm, and the
            # state's two in their place before anything runs or prints on them.
            self.alarm_if_moved()
            # A run whose end was never written is read before a new launch takes its place.
            self.recover()
        alarmed = (self.state or {}).get("allarme")
        if alarmed and self.data:
            # A new launch after an alarm: the launch file was found written, or could have
            # been, and nothing in it is taken -- the branch and repository from the state.
            self.broken = "an alarm of the launch before: " + "; ".join(alarmed.get("cosa") or [])
            self.kept = {k: self.state[k] for k in ("repository", "ramo")
                         if _word(self.state.get(k))}
            self.data = {}
        unread = None
        if self.broken and self.kept_run:
            run = self.kept_run
            if _alive(run["processo"], run["sessione"], run["uscita"]) is not False:
                v.refuse(f"a code session of {self.ident} may be running, process "
                         f"{run['processo']}, named by a launch file not as this command writes "
                         f"it ({self.broken}): nothing is prepared until it has ended, and then "
                         "the first call writes a new launch file.")
            # Ended, and its stop never read: nothing will read its output once the file is
            # replaced, and an output waits only until its stop is written. Removed, where it is
            # one this command names and the process is one that can be told ended: with no
            # number, a code session may still write it.
            out = run["uscita"]
            pid = run["processo"]
            if isinstance(pid, int) and not isinstance(pid, bool) and _word(out) \
                    and Path(out).parent == outputs_folder() \
                    and OUTPUT_NAME.match(Path(out).name) \
                    and Path(out).name.startswith(f"{self.ident}-"):
                unread = Path(out)
        if not self.data and self.decides:
            # A run the state says not ended, whose launch file is not taken: its process gone,
            # its processes are stopped and its output removed, as no file will read it now.
            runs = self.lan.get("tranche") or []
            if runs and not runs[-1].get("fine"):
                last = runs[-1]
                if _alive(last.get("processo"), self.lan.get("sessione"),
                          last.get("uscita")) is not False:
                    v.refuse(f"a code session of {self.ident} may be running, process "
                             f"{last.get('processo')}: nothing is prepared until it has ended.")
                stop_run(last.get("gruppo"), last.get("segno"), fresh=False)
                last["fine"] = _now()
                out = last.get("uscita")
                if _word(out) and Path(out).parent == outputs_folder() \
                        and OUTPUT_NAME.match(Path(out).name) \
                        and Path(out).name.startswith(f"{self.ident}-"):
                    unread = Path(out)
        # The closed launch's history before the branch and repository a broken file kept:
        # it is whole in `integrati/`. Not after an alarm, whose launch files are not taken.
        previous = self.data or (None if alarmed else self._closed_launch()) or self.kept
        # The keys of the push as the state keeps them, in the place of the launch file's -- or
        # of the closed launch's in `integrati/`, which the code session can write too (4.16.0).
        self.push_differs = self.held_push(previous) if previous else []
        pushed_from = self.file if previous is self.data else \
            self.exchange / X.INTEGRATED / self.ident / X.LAUNCH
        if previous and previous.get("ramo") not in (None, mandate["branch"]):
            v.refuse(f"{self.ident} was launched before on the branch {previous.get('ramo')}, "
                     f"and would be on {mandate['branch']} now: a change is one branch.")
        if previous and previous.get("repository") not in (None, str(repo)):
            v.refuse(f"{self.ident} was launched before in {previous.get('repository')}, and "
                     f"would be in {repo} now: a change changes one repository (R-8), and "
                     "another one is a change of its own.")
        survivors: list[int] = []
        if self.decides and (self.lan.get("tranche") or [{}])[-1].get("fine"):
            # The processes of the last run, if some outlived it. Those that cannot be stopped
            # are said, and the launch goes on: its brief and copy are written from the text
            # this call takes, never from one found, and every stop puts the brief back.
            last = self.lan["tranche"][-1]
            survivors = stop_run(last.get("gruppo"), last.get("segno"), fresh=False)
        if not _out(repo, "remote", "get-url", "origin"):
            v.refuse(f"{repo} has no remote `origin`: the branch of the code session is pushed "
                     "there, and its merge request opened on it.")
        notes: list[str] = []
        if survivors:
            notes.append("Processes of the last run of the code session still run, and could not "
                         "be stopped: " + "; ".join(
                             f"{pid} `{(_command_line(pid) or '?').strip()[:120]}`"
                             for pid in survivors)
                         + ". The brief and its copy are written from the brief of this launch, "
                         "and every stop puts the brief back; stop them, or let them end.")
        if self.broken:
            notes.append(f"{self.file} was not as this command writes it ({self.broken}): a new "
                         "one takes its place, without the history it held.")
        if self.push_differs:
            notes.append(f"{pushed_from} does not hold the keys of the push as the state beside "
                         "the copy keeps them, which the code session cannot write: "
                         + "; ".join(self.push_differs) + ". The state's are used, and no forced "
                         "push is proposed in this call: the person looks at what wrote the file, "
                         "and the first call made again proposes it, from the state.")
        if self.closed_broken:
            notes.append(f"The closed launch's file in `{X.INTEGRATED}/` is not as this command "
                         f"writes it ({self.closed_broken}): its history is not carried over.")
        branch = mandate["branch"]
        tree = repo.parent / f"{repo.name}-{self.ident.lower()}"
        trees = self._trees(repo)
        fetched = _git_in(repo, "fetch", "--prune", "origin")
        if fetched.returncode:
            head = Path(_out(repo, "rev-parse", "--path-format=absolute", "--git-path",
                             "FETCH_HEAD") or "/nonexistent")
            stamp = datetime.fromtimestamp(head.stat().st_mtime) if head.exists() else None
            age = (f"the last one is from {stamp:%Y-%m-%d %H:%M}" if stamp is not None
                   else "there was none")
            notes.append(f"The fetch of {repo} failed ({(fetched.stderr or '').strip()[:200]}): "
                         f"what follows is as the last fetch left it, and {age}.")
        # The base of a branch an earlier launch made is the start it recorded, unless `--base`
        # names another: the one it is said behind and joined from (V-5). The remote's default
        # branch only for a new one, or where the recorded start is gone, said.
        # Read from a file anyone can write: only as a ref that exists, never as an option.
        recorded = (previous or {}).get("partenza")
        if not base and _word(recorded) and not recorded.startswith("-") and any(
                _out(repo, "rev-parse", "--verify", "-q", f"refs/{kind}/{recorded}")
                for kind in ("remotes", "heads")):
            start = recorded
        else:
            start = self._base(repo, base)
            if not base and _word(recorded) and recorded != start:
                notes.append(f"The start an earlier launch of {self.ident} recorded, {recorded}, "
                             f"is not in {repo}: the base is {start}, the remote's default "
                             "branch, unless `--base` names another.")
        remote = f"origin/{branch}"
        has_remote = bool(_out(repo, "rev-parse", "--verify", "-q", f"refs/remotes/{remote}"))
        local = _out(repo, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")
        known = bool(previous) and previous.get("ramo") == branch
        from_remote: list[str] = []
        if tree.exists():
            # A rebase stopped in the worktree leaves its `HEAD` detached, and `git worktree
            # list` names no branch: the one it re-applies is read from the rebase (R-22).
            on = trees.get(tree)
            if on is None:
                v.refuse(f"{tree} exists and is not the worktree of {branch}: remove it or move "
                         "it, and nothing is created.")
            # Before git runs in it: its git files as git writes them, and as the first call of
            # the launch before left them (D-2).
            problem = self.pointers_problem(repo, tree)
            if problem is not None:
                self.save_state()
                v.refuse(f"{problem}: nothing is prepared. " + self.pointers_way_out(repo, tree)
                         + ".")
            if on == "":
                on = rebasing_branch(tree)
            if on != branch:
                v.refuse(f"{tree} is the code session's worktree, on {on or 'a detached HEAD'} "
                         f"and not on {branch}: check it out there again (`{shown_git(tree)} "
                         f"switch {branch}`), and nothing is created until then.")
            # A first call made again, before it writes in the worktree (D2, 4.16.0): what Claude
            # Code loads from it changed since the last command of the launch is an alarm, and
            # the next first call a new launch, which takes the worktree as it finds it (D1).
            if not alarmed and not (self.state or {}).get("tolta"):
                moved = self.inventory_moved(tree)
                if moved:
                    self.inventory_alarm(moved)
                    self.save_state()
                    v.refuse("\n".join([f"{self.ident}: nothing is prepared.",
                                         *self.alarm_lines()]))
            elif alarmed and self.decides and isinstance(self.lan.get("inventario"), dict):
                # After an alarm -- of the inventory or of anything else -- the new launch takes
                # the worktree's configuration as it finds it (D1): what changed since the last
                # command of the launch is named, so that nobody takes it unseen.
                moved = inventory_changes(self.lan["inventario"], take_inventory(tree), tree)
                if moved:
                    shown = moved[:20] + ([f"and {len(moved) - 20} more"]
                                          if len(moved) > 20 else [])
                    notes.append("After the alarm this first call takes the configuration Claude "
                                 "Code loads from the worktree as it finds it, but for its two "
                                 "settings files, put back to the base: changed since the last "
                                 "command of the launch, and taken -- " + "; ".join(shown)
                                 + ". Look at each before `--launch`, and remove what is not "
                                 "yours.")
        elif local:
            where = next((t for t, b in trees.items() if b == branch), None)
            if where is not None:
                v.refuse(f"{branch} is checked out in {where}: a code session works in its own "
                         "worktree. Remove that worktree, or rename the branch, first.")
            if not known:
                v.refuse(f"{repo} has a branch {branch} that no launch of {self.ident} made, "
                         "with commits that are not the code session's: remove it or rename it, "
                         "and nothing is created.")
            self._git_or_refuse(repo, "worktree", "add", str(tree), branch)
            notes.append(f"Worktree {tree} created on the branch {branch} of an earlier launch.")
        elif has_remote:
            self._git_or_refuse(repo, "worktree", "add", "--track", "-b", branch, str(tree),
                                remote)
            # No local branch -- a thread taken again on the branch of whoever held it, or a
            # worktree and branch the person removed --: the commits of the remote's branch
            # above the start are not the code session's.
            from_remote = _out(repo, "rev-list", "--reverse", f"{start}..{remote}").split()
            notes.append(f"Worktree {tree} created on {remote}, which the remote already had"
                         + (f", with {len(from_remote)} commit(s) the code session did not make."
                            if from_remote else "."))
        else:
            self._git_or_refuse(repo, "worktree", "add", "--no-track", "-b", branch, str(tree),
                                start)
            notes.append(f"Worktree {tree} created, branch {branch} from {start}.")
        strangers: list[str] = from_remote
        diverged = None
        rebase = rebase_in(tree)
        # A merge of the base stopped in the worktree (V-5) goes to the code session first, as a
        # rebase does: nothing is brought forward or joined in the middle of it.
        merging = merge_in(tree) if rebase is None else None
        joined = None
        local = _out(repo, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")
        theirs = _out(repo, "rev-parse", "--verify", "-q", f"refs/remotes/{remote}")
        push = not theirs
        # The last launch's join of the base (V-5..V-7): the base it joined, and, re-applied by
        # a rebase, the remote's commit that rebase rewrote, the lease of its forced push.
        # The latest launch that joined it, whatever launches came after: a first call made
        # again appends one with none. Its lease counts while the join is still to push: the
        # remote holds the commit the rebase rewrote, and the branch here does not.
        last = next((entry for entry in reversed((previous or {}).get("lanci") or [])
                     if entry.get("base")), {})
        lease = last.get("lease")
        lease = lease if lease and theirs and local and _git_in(
            repo, "merge-base", "--is-ancestor", lease, theirs).returncode == 0 and _git_in(
            repo, "merge-base", "--is-ancestor", lease, local).returncode != 0 else None
        forced = None
        # How the base was joined, `merge` or `rebase`, kept with it: the texts of a rebase and
        # the joins printed again read it, as `lease` is only where the branch was on a remote.
        joined_by = None
        # The base joined here and not pushed, where the remote moved meanwhile (V-6): how it
        # was joined, to join it again the same way.
        over_base = None
        if merging is not None:
            joined = (previous or {}).get("lanci", [{}])[-1].get("base")
            joined_by = "merge"
            if not joined:
                v.refuse(f"a merge is in progress in {tree} that no `--join-base` made: it is the "
                         f"person's to conclude or abort (`{shown_git(tree)} merge --abort`), and "
                         "nothing is prepared until then.")
            notes.append(f"A merge of the base is in progress in {tree}"
                         + (f", in conflict in {', '.join(merging)}" if merging else
                            ", its conflicts resolved")
                         + ": it is not made again, the launch gives the code session what is "
                         "left of it first, and the commit that concludes it is yours, on the "
                         "person's yes.")
            strangers = list((previous or {}).get("lanci", [{}])[-1].get("estranei") or [])
            if theirs and local and _git_in(repo, "merge-base", "--is-ancestor", theirs,
                                            local).returncode != 0:
                notes.append(f"{remote} has commits {branch} has not: the push after the merge "
                             "will be refused (R-28), unless the merge is aborted "
                             f"(`{shown_git(tree)} merge --abort`, in view, on the person's yes) "
                             "and the first call made again.")
        elif rebase is not None:
            notes.append(f"A rebase is in progress in {tree}, stopped at step {rebase.step} of "
                         f"{rebase.of}: it is not applied again, and the launch gives the code "
                         "session the stopped step first.")
            strangers = list((previous or {}).get("lanci", [{}])[-1].get("estranei") or [])
            onto = _rebase_says(tree, "onto")
            if last.get("modo") == "rebase" and not (
                    theirs and onto and _git_in(repo, "merge-base", "--is-ancestor", onto,
                                                theirs).returncode == 0):
                # A rebase on the base (V-7): its push is forced, at the lease, where the branch
                # was on the remote; with none, a push.
                # Mid-rebase the branch still points at its old commit: the lease is read whole.
                lease = last.get("lease")
                joined, forced, joined_by = last.get("base"), lease, "rebase"
                if lease and theirs and theirs != lease:
                    notes.append(f"{remote} has moved since the rebase on the base began: its "
                                 "forced push will be refused, and then the remote is kept and "
                                 "the base joined again, the first call with `--join-base "
                                 "rebase` (V-6).")
            elif theirs and onto and _git_in(repo, "merge-base", "--is-ancestor", theirs,
                                             onto).returncode != 0:
                notes.append(f"{remote} has moved past {onto[:12]}, the commit the rebase "
                             "re-applies on: the push after it will be refused (R-28), unless the "
                             f"rebase is aborted (`{shown_git(tree)} rebase --abort`, in view, on "
                             "the person's yes) and the first call made again.")
        elif theirs and local and theirs != local:
            if _git_in(repo, "merge-base", "--is-ancestor", local, theirs).returncode == 0:
                strangers = _out(repo, "rev-list", "--reverse", f"{local}..{theirs}").split()
                r = _git_in(tree, *merge_options(tree), "merge", "--ff-only", "-q", theirs)
                if r.returncode:
                    v.refuse(f"{remote} is ahead of {branch}, and bringing {tree} to it failed: "
                             f"{(r.stderr or '').strip()[:300]}. Nothing else is changed.")
                notes.append(f"{remote} was ahead: {branch} brought to it, {len(strangers)} "
                             "commit(s) the code session did not make.")
            elif _git_in(repo, "merge-base", "--is-ancestor", theirs, local).returncode == 0:
                push = True
            elif lease and theirs == lease and _git_in(repo, "merge-base", "--is-ancestor",
                                                       lease, local).returncode != 0:
                # Re-applied on the base and not pushed yet (V-7): not diverged, its forced
                # push is next.
                joined, forced, joined_by = last.get("base"), lease, "rebase"
                strangers = list(last.get("estranei") or [])
                notes.append(f"{branch} was re-applied on {joined} and not pushed: its push is "
                             "forced, with lease, on the person's yes (V-7).")
            else:
                diverged = {"locale": _out(repo, "log", "--format=%h %s", f"{theirs}..{local}"),
                            "remoto": _out(repo, "log", "--format=%h %s", f"{local}..{theirs}"),
                            "remoto_sha": theirs}
                strangers = _out(repo, "rev-list", "--reverse", f"{local}..{theirs}").split()
                # Re-applied on the base and not pushed: the remote still holds the commit the
                # rebase rewrote, and the branch does not. Once its forced push was made the
                # remote no longer holds it: the join was pushed, and R-26's way holds.
                if lease and _git_in(repo, "merge-base", "--is-ancestor", lease,
                                     theirs).returncode == 0 \
                        and _git_in(repo, "merge-base", "--is-ancestor", lease,
                                    local).returncode != 0:
                    over_base = "rebase"
                elif _out(repo, "rev-list", "--merges", f"{theirs}..{local}"):
                    over_base = "merge"
        # The base (V-5): how far the branch is behind it, said; joined on the person's yes,
        # `--join-base`, where the forge wants the branch up to date with it or its merge
        # request conflicts with it.
        head = _out(tree, "rev-parse", "--verify", "-q", "HEAD")
        behind = _out(repo, "rev-list", "--reverse", f"{head}..{start}").split() \
            if head and rebase is None and merging is None and not diverged else []
        brought: list[str] = []
        if join_base:
            if rebase is not None or merging is not None or diverged:
                v.refuse(f"`--join-base`: {branch} has "
                         + ("a rebase in progress" if rebase is not None else
                            "a merge in progress" if merging is not None else
                            "diverged from its remote")
                         + ", which comes first. Nothing is joined; the launch file is as it "
                         "was.")
            # Where the code is merged by a rebase, the branch's commits are re-applied on the
            # base (V-7): a merge of it would come undone on the forge, its conflicts with it.
            way = (join_base if join_base in ("merge", "rebase") else
                   "rebase" if mandate.get("merge_method") == "rebase" else "merge")
            if not behind:
                notes.append(f"{branch} holds {start} already: there is nothing to join.")
            elif way == "rebase":
                r = _git_in(tree, "-c", "rerere.enabled=false", "rebase", start)
                rebase = rebase_in(tree)
                if r.returncode and rebase is None:
                    _git_in(tree, "rebase", "--abort")
                    v.refuse(f"the rebase of {branch} on {start} failed: "
                             f"{(r.stderr or r.stdout or '').strip()[:300]}. Nothing else is "
                             "changed.")
                strangers = behind + [s for s in strangers if s not in set(behind)]
                brought = behind
                joined, joined_by = start, "rebase"
                forced = theirs or None
                notes.append(f"{branch} re-applied on {start}, on the person's yes, as the code "
                             "is merged by a rebase: "
                             f"{len(behind)} commit(s) of the base the code session did not make"
                             + (f"; the rebase stopped at step {rebase.step} of {rebase.of}, which "
                                "the launch gives the code session first" if rebase is not None
                                else "")
                             + (". The push after it is forced, with lease, on the person's yes "
                                "(V-7)." if theirs else "."))
                behind = []
            else:
                # Without the person's `rerere`, as the join of the remote's (T-5).
                r = _git_in(tree, "-c", "rerere.enabled=false", *merge_options(tree), "merge",
                            "--no-ff", "-m", f"Merge {start} into {branch}", start)
                if r.returncode and not _out(tree, "ls-files", "-u"):
                    _git_in(tree, "merge", "--abort")
                    v.refuse(f"the join of {start} into {branch} failed: "
                             f"{(r.stderr or r.stdout or '').strip()[:300]}. Nothing else is "
                             "changed.")
                # The base's first: the code session is shown the last thirty, and those made
                # on this branch are the ones to read before all (`_strangers`).
                strangers = behind + strangers
                brought = behind
                joined, joined_by = start, "merge"
                merging = merge_in(tree)
                push = merging is None or push
                notes.append(f"{start} joined into {branch}, on the person's yes: "
                             f"{len(behind)} commit(s) of the base the code session did not make"
                             + (f"; the merge stopped on conflicts in {', '.join(merging)}, which "
                                "the launch gives the code session first" if merging else "")
                             + ".")
                behind = []
        if behind:
            notes.append(f"{branch} is {len(behind)} commit(s) behind {start}. Where the forge "
                         "wants the branch up to date with its base, or its merge request "
                         "conflicts with it -- `work.py join` says so at its first step --, the "
                         "base is joined into it on the person's yes: this call again with "
                         "`--join-base`.")
        commands, _, not_read = read_commands(text)
        # The settings files of the worktree, which the code session can write, held to the base
        # and put back here, as the brief is: said as a fact, and the call goes on. Before the
        # brief's links are made and the settings read for the subscription, so that neither
        # goes through a `.claude`, or a settings file, the code session made a link.
        # The framework's variables in a settings file's `env`, refused always (4.16.0), before
        # the files are put back to the base: whoever set them is said to, not covered.
        framework = held_env(tree)
        if framework:
            v.refuse("the framework's variables, which the launch gives the code session and its "
                     "guard alone, are set in the `env` of a settings file of the worktree: "
                     + "; ".join(framework) + ". Remove them there -- on the base too, and then "
                     "the base joined, `--join-base`, where it has them. Nothing is prepared.")
        notes += self.hold_settings(tree, start)
        links = self._links(repo, tree, notes, commands)
        blocked = off_subscription(tree)
        if blocked:
            notes.append("`--launch` will refuse while Claude Code's settings would take the "
                         "code session off the person's subscription: " + "; ".join(blocked)
                         + ".")
        # Said as a fact (risposta 4), and again at `--launch` and `--resume` while the settings
        # do not declare it whole (`check_sandbox`): what the copy is out of reach by.
        missing = sandbox_missing(tree)
        if missing:
            notes.append(sandbox_notice(missing))
        lacking = sandbox_programs_missing()
        if lacking:
            notes.append(f"`--launch` will refuse while this machine lacks "
                         f"{' and '.join(lacking)}: from the plugin's 4.22.2 the code session runs only under the Bash "
                         "sandbox, which on Linux and WSL2 needs them. Install bubblewrap and "
                         "socat.")
        record, _ = worktree_pointers(repo, tree)
        try:
            fd = self.folder_fd(create=True)
        except Unsafe as e:
            v.refuse(f"{e}: nothing is written through it, and nothing is prepared. Put the "
                     "folder back in its place, and make the call again.")
        try:
            # The brief and its copy, from the same text: the brief here, which the code session
            # reads, and the copy below, once the launch file holds the new launch.
            found, kept = self.write_brief(fd, text, source)
            self._resources(repo, tree, branch, links, fd)
            self._launch_entry(repo, tree, branch, start, no_chg, previous, diverged, strangers,
                               links, joined, forced, joined_by, brought, rebase, lease)
            if not self.save(fd):
                held = "; ".join(self.state["allarme"]["cosa"])
                v.refuse(f"{self.file} could not be written ({held}): nothing is prepared.")
        finally:
            os.close(fd)
        if self.state is None:
            self.state = self._new_state()
        _private(self.place)
        _write_whole(self.place / COPY, text)
        _write_whole(self.place / FOLDER_NAME, f"{self.folder}\n")
        (self.place / REVIEWED).unlink(missing_ok=True)
        self.state.pop("rivisto", None)
        if kept is not None:
            self.state.setdefault("rimessi", []).append({"quando": _now(), "dove": "at the first "
                                                         "call", "trovato": str(kept)})
        self.state.update({"repository": str(repo), "ramo": branch, "allarme": None,
                           "tolta": None,
                           "lancio": {"inizio": self.launch["inizio"],
                                      "brief": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                                      "sessione": None, "comandi": None, "tranche": [],
                                      "git": record}})
        # Out of the code session's reach (4.16.0): the keys of the main checkout's
        # `config.worktree`, compared before every git of the launch, and those of the push the
        # next first call reads -- the lease, the base and how it was joined, of the latest
        # launch that joined it, the start, the commits the code session did not make.
        self.lan["config_principale"] = config_keys(repo / ".git" / "config.worktree")[0]
        # The notice on the sandbox, said in the notes below: once per launch (4.17.0).
        self.lan["avviso_sandbox"] = missing
        # The parts of the brief changed since the brief the last launch ran on (4.17.0, D11):
        # said here, for the review to read them alone, and named first by the first prompt.
        self.lan["cambiate"] = changed_parts(self.copy_text(LAUNCHED), text)
        if self.lan["cambiate"]:
            notes.append("The brief of this launch differs from the one the last launch ran on, "
                         f"in: {parts_said(self.lan['cambiate'])}. "
                         + (f"From {v.CHANGED_BRIEF_SINCE} pinned its review reads these parts "
                            "alone, each line as it was and as it is"
                            if v.rules_hold(v.load_project(self.root), v.CHANGED_BRIEF_SINCE)
                            else f"Below {v.CHANGED_BRIEF_SINCE} pinned it is reviewed again "
                                 "whole")
                         + "; the first prompt of the launch names them first.")
        if self.config_taken and isinstance(self.config_before, list) \
                and self.lan["config_principale"] != self.config_before:
            notes.append(f"{repo / '.git' / 'config.worktree'}, which git reads for the main "
                         "checkout, is taken as it is after the alarm, and kept for this launch: "
                         + (", ".join(_config_key_name(k) for k in self.lan["config_principale"])
                            or "no key") + ".")
        joined_last = next((e for e in reversed(self.data["lanci"]) if e.get("base")), {})
        self.lan["spinta"] = {"lease": joined_last.get("lease"), "base": joined_last.get("base"),
                              "modo": joined_last.get("modo"),
                              "partenza": self.data.get("partenza"),
                              "estranei": list(self.launch.get("estranei") or [])}
        # What the worktree's settings files say once held, for `--launch` and `--resume`.
        self.state["impostazioni"] = {**held_now(tree), **self.held_failed}
        # What Claude Code loads from the worktree once this call has written there (D2,
        # 4.16.0), which the next command of the launch compares before it writes: a settings
        # file that could not be put back kept at the base's version, so that it stops on it.
        inventory = take_inventory(tree)
        for rel, base in self.held_base.items():
            inventory["testi"][rel] = base
            inventory["file"].pop(rel, None)
            if base is not None:
                inventory["file"][rel] = "sha256:" + hashlib.sha256(
                    base.encode("utf-8")).hexdigest()
        self.state["lancio"]["inventario"] = inventory
        self.save_state()
        # Said as a fact (4.16.1): what the launch will grant, a test of the brief's or none --
        # from the plugin's 4.17.0 the commit, the reads and the validators the brief names
        # among it --, once the launch file and the copy name the worktree and the brief.
        notes += granted_said(self.launch_rules(commands, say=notes), commands, not_read)
        notes += found
        taken = {"given": "the one given to this call with `--brief`",
                 "reviewed": "the one kept at the end of its review"
                 + (f", on {self.reviewed_on[:10]}" if self.reviewed_on else ""),
                 "copy": "the copy of the launch before",
                 "exchange": "the one found in the delivery folder, as 4.13.0 took it -- below "
                 f"{BRIEF_SINCE} pinned, with none given nor kept"}[source]
        notes.append(f"The brief of this launch is {taken}: written in {self.folder / X.BRIEF}, "
                     f"and its copy kept in {self.place / COPY}. What the launch grants, and the "
                     "lines its stops print to run, come from the copy, and a brief found "
                     "different from it at a stop, a resume or the launch is put back.")
        self._prepared(mandate, repo, tree, branch, remote, diverged, over_base, forced, push,
                       merging, rebase, commands, notes, unread, no_chg)
        return 0

    def held_push(self, data: dict) -> list[str]:
        """The keys of the push the launch file `data` holds -- this launch's, or the closed
        launch's in `integrati/` -- the lease, the base and how it was joined, of the latest
        launch that joined it; the start; the commits of the last launch the code session did not
        make -- compared with those the state keeps, which the code session cannot write
        (F-4-4): each that differs, said with its two values, and the state's put in the file's
        place, so that what the first call reads, runs and proposes, the forced push first, is
        the state's. Nothing where the state keeps none, a launch prepared before 4.16.0, which
        reads the file as before."""
        held = self.lan.get("spinta") if self.decides else None
        lanci = data.get("lanci") or []
        if not isinstance(held, dict) or not lanci:
            return []
        at = next((n for n in range(len(lanci) - 1, -1, -1) if lanci[n].get("base")), None)
        last = lanci[at] if at is not None else {}
        found = {"lease": last.get("lease"), "base": last.get("base"), "modo": last.get("modo"),
                 "partenza": data.get("partenza"),
                 "estranei": list(lanci[-1].get("estranei") or [])}
        held = {k: (list(held.get(k) or []) if k == "estranei" else held.get(k)) for k in found}
        differs = [f"`{k}`, {found[k]!r} in the launch file and {held[k]!r} in the state"
                   for k in found if found[k] != held[k]]
        if differs:
            data["partenza"] = held["partenza"]
            lanci[-1]["estranei"] = held["estranei"]
            for entry in lanci:
                if entry.get("base"):
                    entry.update({"base": None, "modo": None, "lease": None})
            if held["base"]:
                lanci[at if at is not None else -1].update(
                    {k: held[k] for k in ("base", "modo", "lease")})
        return differs

    def write_brief(self, fd: int, text: str, source: str) -> tuple[list[str], Path | None]:
        """The first call's brief, written into the delivery folder from the text its copy is
        kept from. A brief found there that is neither that text nor the copy of the launch
        before -- written since, by whoever -- is kept in `trovati/`, and its lines said, as at
        a stop; below 4.14.0 pinned, without `--brief`, the brief found is the launch's, as
        4.13.0 took it."""
        found, kind = read_at(fd, X.BRIEF)
        before = self.copy_text()
        lines, kept = [], None
        if found != text and kind != "missing" and found != before and source != "exchange":
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            kept = self.place / FOUND / f"{stamp}-{X.BRIEF}"
            _private(kept.parent)
            _write_whole(kept, found if found is not None else f"<{kind}>\n")
            lines = [f"The brief found in {self.folder} was neither the one of this launch nor "
                     f"the copy of the launch before: kept in {kept}, and the brief of this launch "
                     "written in its place. Who wrote it is not known here. Its lines, as "
                     + ("the copy has them" if before is not None else "this launch has them")
                     + " (-) and as they were found (+):"] \
                + [line.strip() and line[2:] for line in
                   _differences(before if before is not None else text, found, kind)]
        if found != text:
            try:
                write_at(fd, X.BRIEF, text)
            except Unsafe as e:
                v.refuse(f"{self.folder / X.BRIEF}: {e}. Nothing is prepared.")
        return lines, kept

    def _launch_entry(self, repo, tree, branch, start, no_chg, previous, diverged, strangers,
                      links, joined, forced, joined_by, brought, rebase, lease) -> None:
        if previous and not self.data:            # a closed launch: its history comes along
            self.data = dict(previous)
            self.data.pop("chiuso", None)
        self.data.update({"versione": 1, "elemento": self.ident, "repository": str(repo),
                          "worktree": str(tree), "ramo": branch, "partenza": start,
                          "no_chg": no_chg, "stato": "preparato"})
        lanci = self.data.setdefault("lanci", [])
        # The subjects of the commits are said whole, and kept withheld, as every value.
        kept = None if diverged is None else {**diverged,
                                              "locale": _withhold(diverged["locale"]),
                                              "remoto": _withhold(diverged["remoto"])}
        entry = {"inizio": _now(), "sessione": None, "estranei": strangers,
                 "divergente": kept, "collegati": links, "concessi": [], "approvate": [],
                 "tranche": [], "base": joined, "lease": forced,
                 "modo": joined_by if joined else None}
        if lanci and not lanci[-1].get("tranche"):
            # Prepared again, never launched: what the call before found not the code session's
            # -- brought forward, or kept from the remote -- stays so, where the branch holds it.
            head = _out(repo, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")
            entry["estranei"] = [s for s in lanci[-1].get("estranei") or []
                                 if s not in strangers and head and
                                 _git_in(repo, "merge-base", "--is-ancestor", s,
                                         head).returncode == 0] + strangers
            if brought:
                # The base's first, as above.
                entry["estranei"] = brought + [s for s in entry["estranei"]
                                               if s not in set(brought)]
            # And the base it joined, which the launch tells the code session (V-5), where the
            # branch still holds commits of it: not after its merge was aborted.
            kept_base = lanci[-1].get("base")
            held = set(entry["estranei"])
            if kept_base and not joined and not any(
                    s in held and _git_in(repo, "merge-base", "--is-ancestor", s,
                                          start).returncode == 0
                    for s in lanci[-1].get("estranei") or []):
                kept_base = None
            if rebase is not None and joined_by != "rebase":
                # R-26's rebase on the remote's, begun since: the join of the base was pushed.
                kept_base = None
            entry["base"] = joined or kept_base
            if not joined and entry["base"]:
                # Kept from the call before, with how it was joined and, re-applied, its lease
                # while the remote still holds it: once the forced push was made, none.
                entry["modo"] = lanci[-1].get("modo")
                entry["lease"] = lease
            lanci[-1] = entry
        else:
            lanci.append(entry)

    def _prepared(self, mandate, repo, tree, branch, remote, diverged, over_base, forced, push,
                  merging, rebase, commands, notes, unread, no_chg) -> None:
        """What the first call says: its notes, and the commands that come next."""
        if unread is not None:
            try:
                unread.unlink()
                notes.append(f"Its last run ended without its stop read: its output, {unread}, "
                             "is removed, as no file names it now; the session keeps what it "
                             "said.")
            except FileNotFoundError:
                pass
            except OSError as e:
                notes.append(f"Its last run ended without its stop read, and its output, "
                             f"{unread}, could not be removed ({e.strerror or e}): remove it by "
                             "hand, as no file names it now.")
        print(f"{self.ident}: prepared in {tree}, on the branch {branch}.")
        for n in notes:
            print(f"  {n}")
        if mandate["hotfix"] and not mandate["additive"] and no_chg:
            print("  Outside the additive mode the delivery of a hotfix without a change waits "
                  "for the change to be written, then is integrated as always.")
        if self.exchange.name != "_scambio" or self.exchange.parent != repo.parent:
            print(f"  The exchange is {self.exchange}, not `_scambio` beside {repo.name}: the "
                  "code session this command launches writes its folder there all the same, "
                  "which the launch gives its guard; a code session the person opens in the "
                  "repository reaches it only where the person's `allowed_dirs` names it "
                  "(`EXC008`).")
        if diverged:
            print(f"\nDIVERGED: {branch} here and {remote} each have commits the other has not.")
            print("  here, not on the remote:\n    " + (diverged["locale"].replace("\n", "\n    ")
                                                       or "none"))
            print("  on the remote, not here:\n    " + (diverged["remoto"].replace("\n", "\n    ")
                                                       or "none"))
            if over_base:
                # The base joined here and not pushed (V-6): a rebase would undo its merge and
                # copy the base's commits into the branch, or re-apply rewritten commits on their
                # old selves. The remote is kept, and the base joined again.
                print("  Here the base was joined, and not pushed: joining the two would undo "
                      "that join. Keep the remote, dropping the commits here, and join the base "
                      "again -- the code session resolves its conflicts again --, as commands of "
                      "yours, in view, on the person's yes:")
                print(f"    keep remote: {shown_git(tree)} reset --keep "
                      f"{diverged['remoto_sha'][:12]}")
                # The same way: a branch re-applied on the base is re-applied again (V-7).
                print(f"    then this call again with `--join-base {over_base}`")
            else:
                print("  Ask the person: join them -- the commits here re-applied on the "
                      "remote's, rewritten, approved again only where a step stops on a "
                      "conflict -- or keep the remote and drop the commits here. Then, as a "
                      "command of yours, in view:")
                # Without the person's `rerere`, which would put back a resolution recorded in
                # another rebase, one nobody chose in this one: every conflict reaches the code
                # session with its markers (the owner's choice, 9/11). For this command only.
                print(f"    join:        {shown_git(tree)} -c rerere.enabled=false rebase "
                      f"{diverged['remoto_sha'][:12]}")
                print(f"    keep remote: {shown_git(tree)} reset --keep "
                      f"{diverged['remoto_sha'][:12]}")
            print("  `--launch` refuses while they diverge with no rebase in progress.")
        print("\nNext, each as a command of yours, in view:")
        if forced and rebase is None and not diverged and self.push_differs:
            print("  the forced push, not in this call: the launch file does not hold its keys as "
                  "the state does, said above.")
        elif forced and rebase is None and not diverged:
            print(f"  on the person's yes, forced with lease (V-7): {shown_git(tree)} push "
                  f"--force-with-lease=refs/heads/{branch}:{forced} origin {branch}")
        elif push and not diverged and merging is None and rebase is None:
            print(f"  {shown_git(tree)} push -u origin {branch}")
        if merging is not None:
            print("  The merge of the base first, by the code session; its commit, yours on the "
                  "person's yes, when the code session stops on it; then the push.")
        for c in commands["prepare"]:
            print(f"  (in {tree}) {c}")
        if rebase is not None and commands["prepare"]:
            print("  A rebase is in progress: a preparation that fails on the conflict does not "
                  "stop the launch, and runs again on the final tree.")
        elif merging is not None and commands["prepare"]:
            print("  A merge of the base is in progress: a preparation that fails on the conflict "
                  "does not stop the launch, and runs again on the merged tree.")
        for f, how in commands["generated"]:
            print(f"  generated, never written by the code session: {f}"
                  + (f", by `{how}`" if how else ""))
        print(f"Then: python3 {Path(__file__).resolve()} --root {self.root} code {self.ident} "
              "--launch")

    def _closed_launch(self) -> dict:
        old = self.exchange / X.INTEGRATED / self.ident / X.LAUNCH
        try:
            data = json.loads(old.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError, RecursionError) as e:
            self.closed_broken = f"it does not read: {e}"
            return {}
        # Its history comes along only whole, as every reader takes the file (`_launch_shape`).
        self.closed_broken = _launch_shape(data)
        return data if self.closed_broken is None else {}

    def _base(self, repo: Path, base: str | None) -> str:
        if base:
            for ref in (f"refs/remotes/origin/{base}", f"refs/heads/{base}"):
                if _out(repo, "rev-parse", "--verify", "-q", ref):
                    return ref.split("/", 2)[-1]
            v.refuse(f"`--base {base}`: neither origin/{base} nor {base} exists in {repo}.")
        head = _out(repo, "symbolic-ref", "-q", "refs/remotes/origin/HEAD")
        if not head:
            v.refuse(f"{repo} does not say the default branch of its remote "
                     f"(refs/remotes/origin/HEAD). Name the start with `--base <branch>`, or "
                     f"set it: {shown_git(repo)} remote set-head origin --auto")
        return head[len("refs/remotes/"):]

    @staticmethod
    def _trees(repo: Path) -> dict[Path, str]:
        out, current = {}, None
        for line in _out(repo, "worktree", "list", "--porcelain").splitlines():
            if line.startswith("worktree "):
                current = Path(line[9:]).resolve()
                out[current] = ""
            elif line.startswith("branch refs/heads/") and current is not None:
                out[current] = line[len("branch refs/heads/"):]
        return out

    @staticmethod
    def _git_or_refuse(repo: Path, *args: str) -> None:
        r = _git_in(repo, *args)
        if r.returncode:
            v.refuse(f"git {' '.join(args)} failed in {repo}: {(r.stderr or '').strip()[:400]}")

    def _links(self, repo: Path, tree: Path, notes: list[str], commands: dict) -> list[str]:
        """The files the brief names that git ignores, linked from the main checkout, never
        copied: no credential is copied under the folder of the repositories."""
        made = []
        for name in commands["link"]:
            rel = PurePosixPath(name)
            if rel.is_absolute() or ".." in rel.parts:
                notes.append(f"`{name}` is not a path inside the repository: not linked.")
                continue
            if rel.parts[:1] == (".claude",):
                notes.append(f"`{name}` is under `.claude`, whose settings the launch holds to the "
                             "base: not linked.")
                continue
            source, target = repo / rel, tree / rel
            if not source.exists():
                notes.append(f"{source} does not exist: not linked.")
                continue
            if _git_in(repo, "check-ignore", "-q", str(rel)).returncode != 0:
                notes.append(f"{rel} is not ignored by git in {repo}: not linked, the worktree "
                             "has its own.")
                continue
            if target.is_symlink() or target.exists():
                made.append(str(rel))
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(source)
            made.append(str(rel))
            notes.append(f"{target} linked to {source}: read, never written.")
        return made

    def _resources(self, repo: Path, tree: Path, branch: str, links: list[str],
                   fd: int) -> None:
        """The worktree, its branch and the links in it in `risorse.md`, the moment they exist
        (D-12, R-9): a link goes with the worktree, and its row says so. Read and written from
        the folder, never through a link put in the file's place."""
        found, _ = read_at(fd, X.RESOURCES)
        text = found if found is not None else \
            "| Tipo | Percorso o nome | Comando che la toglie |\n|---|---|---|\n"
        rows = [f"| worktree | {tree} | {shown_git(repo)} worktree remove {tree} |",
                f"| ramo locale | {branch} in {repo} | {shown_git(repo)} branch -D {branch} |"]
        rows += [f"| altro | link {tree / rel} to {repo / rel}, gone with the worktree | "
                 f"rm {tree / rel} |" for rel in links if (tree / rel).is_symlink()]
        added = [r for r in rows if r.split("|")[2].strip() not in text]
        if added or found is None:
            write_at(fd, X.RESOURCES, text.rstrip("\n") + "\n" + "\n".join(added) + "\n")

    # The launch and the resume ───────────────────────────────────────────────

    def start(self) -> int:
        self.load()
        # Before any git: a launch with no state, whose code repository only its launch file
        # names, is prepared again (D4); the state's repository checked from its files (4.16.0).
        self.refuse_without_state("a launch")
        self.check_main("nothing is launched")
        self.check_tree()
        if self.running():
            v.refuse(f"a code session of {self.ident} is running: `--status` says where it is.")
        if self.data.get("stato") == "chiuso":
            v.refuse(f"the launch of {self.ident} is closed: a change asked for after is a new "
                     "launch, prepared by the first call.")
        launch = self.launch
        if launch.get("sessione") or self.session:
            v.refuse(f"{self.ident} was launched already, session "
                     f"{self.session or launch['sessione']}: resume it with `--resume`, or "
                     "prepare a new launch with the first call.")
        # The copy, from which the launch takes its brief: one prepared without it -- by a
        # plugin before 4.14.0, or its state folder removed since -- is prepared again.
        if self.copy_text() is None:
            v.refuse(f"{self.ident} was prepared with no copy of its brief kept -- by a plugin "
                     "before 4.14.0, or its copy removed since --: make the first call again, "
                     "which keeps it. Nothing is launched.")
        if self.state.get("allarme"):
            v.refuse("\n".join([f"{self.ident}: nothing is launched.", *self.alarm_lines()]))
        found = self.mismatch(launch)
        if found:
            self.alarm("the launch file: " + "; ".join(found)
                       + " -- not as the state beside the copy keeps them")
            self.save_state()
            v.refuse("\n".join([f"{self.ident}: nothing is launched.", *self.alarm_lines()]))
        self.check_sandbox("launched")
        rebase = rebase_in(self.tree)
        if rebase is None and merge_in(self.tree) is not None and not launch.get("base"):
            v.refuse(f"a merge is in progress in {self.tree} that no `--join-base` made: it is "
                     f"the person's to conclude or abort (`{shown_git(self.tree)} merge --abort`), "
                     "and nothing is launched until then.")
        diverged = launch.get("divergente")
        if diverged and rebase is None:
            here = _out(self.tree, "rev-parse", "HEAD")
            if _git_in(self.tree, "merge-base", "--is-ancestor", diverged["remoto_sha"],
                       here).returncode != 0 and here != diverged["remoto_sha"]:
                v.refuse(f"{self.data['ramo']} and its remote diverge, and nothing was chosen: "
                         "the first call printed the commands -- join or keep the remote, or, "
                         "over a join of the base not pushed, keep the remote and join the base "
                         "again (V-6).")
        if self.claude_exe() is None:
            v.refuse("`claude` is not on the PATH: the launch needs the command line.")
        self.check_subscription()
        # The brief launched is the copy, the one the person confirmed at "launch?": a brief
        # found different since the first call is put back, and said.
        for line in self.restore_brief("at --launch"):
            print(line)
        commands = self.commands()
        # A launch prepared by a plugin before 4.16.0 may grant a test its guard now asks to be
        # written again; one prepared before 4.16.1, a block that gives nothing.
        refuse_spelled(spelled(commands), "Nothing is launched.")
        refuse_empty_commands(self.copy_text(), "Nothing is launched.")
        launch["sessione"] = self.lan["sessione"] = str(uuid.uuid4())
        # The brief this launch runs on, which the next first call compares with (D11).
        _write_whole(self.place / LAUNCHED, self.copy_text())
        rules = self.launch_rules(commands, say=True)
        for line in granted_said(rules, commands, read_commands(self.copy_text() or "")[2]):
            print(f"{self.ident}: {line}", flush=True)
        # History, and withheld as every value: a test the brief names may carry one.
        launch["concessi"] = [_withhold(r) for r in rules]
        launch["comandi"] = self.lan["comandi"] = commands_print(commands)
        return self.run(self.first_prompt(commands, rebase, rules), rules, resume=False)

    def resume(self, allow: list[Path], reply: Path | None,
               claude: tuple[Path, Path] | None = None) -> int:
        self.load()
        # Before any git, as at the launch (4.16.0, D4).
        self.refuse_without_state("a resume")
        self.check_main("nothing is resumed")
        self.check_tree()
        if self.data.get("stato") == "chiuso":
            v.refuse(f"the launch of {self.ident} is closed: a change asked for after is a new "
                     "launch, prepared by the first call.")
        launch = self.launch
        if self.copy_text() is None:
            v.refuse(f"the copy of {self.ident}'s brief is missing from {self.place}: nothing is "
                     "resumed on a brief nobody can compare. A new launch, the first call, with "
                     "the brief reviewed and given with `--brief`.")
        if self.decides and self.state.get("allarme"):
            v.refuse("\n".join([f"{self.ident}: nothing is resumed.", *self.alarm_lines()]))
        if not self.session:
            v.refuse(f"{self.ident} is prepared and not launched: `--launch` first.")
        if self.running():
            v.refuse(f"a code session of {self.ident} is running: `--status` says where it is.")
        if self.decides and (self.runs() or [{}])[-1].get("fine"):
            # The processes of the last run that outlived it -- a documentation session closed
            # while it went on stops none --, stopped before anything is resumed (D-3).
            last = self.runs()[-1]
            left = stop_run(last.get("gruppo"), last.get("segno"), fresh=False)
            if left:
                v.refuse(f"processes of the last run of {self.ident}'s code session still run "
                         f"({', '.join(map(str, left))}), and could not be stopped: nothing is "
                         "resumed. Resume again; refused again, a new launch, the first call.")
        if self.recover():
            # A stop nobody had said: said now, above, and the person answers it before any
            # resume (§4). Nothing is launched.
            print("Nothing is resumed: this stop is the person's to answer first, then resume "
                  "with what it asks for.")
            return 0
        if self.decides:
            found = self.mismatch(launch)
            if found:
                self.alarm("the launch file: " + "; ".join(found)
                           + " -- not as the state beside the copy keeps them")
                self.save_state()
                v.refuse("\n".join([f"{self.ident}: nothing is resumed.",
                                     *self.alarm_lines()]))
            # The whole brief held to the copy (R-2): a brief changed since the stop is put
            # back, said, and resumes nothing in this call (W-9); the resume after finds the
            # brief of the launch, and goes on.
            put_back = self.restore_brief("at --resume")
            if put_back:
                self.save()
                self.save_state()
                v.refuse("\n".join([f"{self.ident}: the brief changed after the launch, and "
                                     "nothing is resumed in this call: a brief changed after "
                                     "the launch is a new launch's, from the documentation "
                                     "session, its brief reviewed. Resumed again, the launch "
                                     "goes on with the brief put back.", *put_back]))
        if claude is not None:
            self.take_claude(*claude)
        self.check_sandbox("resumed")
        if self.claude_exe() is None:
            v.refuse("`claude` is not on the PATH: the resume needs the command line.")
        self.check_subscription()
        last = (launch.get("tranche") or [{}])[-1]
        # Only what the last stop proposed, each written whole (S-5): never a prefix, a pattern
        # or a rule for a push. One rule per line; from the plugin's 4.17.0 a rule over several
        # lines, which a stop of before proposed, is refused, with the form that commits in one
        # (D10). Read from the state, which the code session cannot write, where there is one.
        proposed = set(((self.runs() or [{}])[-1] if self.decides else last).get("proposte")
                       or [])
        rules: list[str] = []
        for f in allow:
            try:
                text = f.read_text(encoding="utf-8").strip()
            except OSError as e:
                v.refuse(f"--allow {f}: {e}")
            if "\n" in text and _withhold(text) in proposed:
                self.refuse_lines(text)
            rules += [line.strip() for line in text.splitlines() if line.strip()]
        for rule in rules:
            if _withhold(rule) not in proposed:
                v.refuse(f"--allow: {rule!r} is not a rule the last stop proposed. A yes grants "
                         "the action denied, written whole as the stop said it, for the rest of "
                         "this launch: nothing is resumed.")
            bash = re.fullmatch(r"Bash\((.*)\)", rule, re.S)
            if bash and PATTERN.search(bash.group(1)):
                # Proposed by a stop of a plugin before 4.16.0, which still made one.
                v.refuse(f"--allow: {rule!r} holds `*`, `?` or `[`: `*` is a pattern in a rule "
                         "for Claude Code, and would grant other commands than the one denied, "
                         "`?` and `[` are held alike. Nothing is resumed: resume with `--reply` "
                         "asking the code session to write the command again without them, and "
                         "the stop after proposes it written in full.")
        answer = None
        if reply is not None:
            try:
                answer = reply.read_text(encoding="utf-8").strip()
            except OSError as e:
                v.refuse(f"--reply {reply}: {e}")
        commands = self.commands()
        # The *Commands* are held to the launch's: the brief sits in the delivery folder, which
        # the code session writes, and a command changed since is a new launch's (W-9). With a
        # copy, they are the copy's, whose print the state keeps.
        if launch.get("comandi") is None:
            v.refuse(f"the launch file of {self.ident} keeps no print of the *Commands* the "
                     "brief had at its launch -- a launch made before this check, or a file rewritten --: "
                     "a new launch, the first call again, its brief reviewed whole. Nothing is "
                     "resumed.")
        if commands_print(commands) != launch["comandi"]:
            # From the plugin's 4.17.0 the brief a launch ran on is kept (`LAUNCHED`, D11), and
            # the review of a brief changed after its launch reads the parts changed alone.
            v.refuse(f"the *Commands* of the brief of {self.ident} are not the ones it had at "
                     "its launch: a command changed after the launch is a new launch's -- the "
                     "first call again --, its brief reviewed again: from "
                     f"{v.CHANGED_BRIEF_SINCE} pinned, or no version that reads, the parts "
                     "changed since the launch alone, with the pass of its *Commands*, below "
                     "it whole. Nothing is resumed.")
        if commands_print(brief_commands(self.copy_text() or "")) != launch["comandi"]:
            # Launched with the reading before 4.16.1, which the launch keeps.
            print(f"{self.ident}: its brief's *Commands* read today otherwise than at its "
                  "launch, made with the reading before 4.16.1: the launch keeps that one, and "
                  "grants what it granted; a new launch, the first call again, reads them as "
                  "they read today.", flush=True)
        base = self.launch_rules(commands)
        refuse_spelled(spelled(commands, rules), "Nothing is resumed.")
        # What comes after, with a rebase in progress, is its step, not the brief.
        rebase = rebase_in(self.tree)
        merging = merge_in(self.tree)
        then = (self._rebase_lines(rebase, commands) if rebase is not None else
                self._merge_lines(merging, commands) if merging is not None else
                "Go on with the brief.")
        # A rule approved stays granted for the rest of the launch (4.17.0, D10), kept whole in
        # the state; and a resume carries the rules approved and the answer together.
        kept = self.kept_rules()
        if rules:
            launch.setdefault("approvate", []).append({"quando": _now(),
                                                       "regole": [_withhold(r) for r in rules]})
            if self.decides:
                self.lan["concesse"] = kept = list(dict.fromkeys([*kept, *rules]))
            prompt = ("Your person approved what you asked: " + "; ".join(rules) + ". Run it as "
                      "you wrote it -- it is granted for the rest of this launch. "
                      + ("The answer to your question, from the documentation session:\n\n"
                         f"{answer}\n\n" if answer is not None else "") + then)
        elif answer is not None:
            prompt = ("The answer to your question, from the documentation session:\n\n"
                      f"{answer}\n\n{then}")
        elif last.get("continua"):
            prompt = self.after_continue(commands)
        else:
            # After a stop with nothing to approve or answer: an account that lets it go on
            # again, or a block of the guard or of a hook, which no rule approves.
            prompt = ("The documentation session resumes you where you stopped: nothing new is "
                      "approved, and there is no answer to give. " + then)
        return self.run(prompt, list(dict.fromkeys([*base, *kept, *rules])), resume=True)

    def first_prompt(self, commands: dict, rebase: Rebase | None, rules: list[str] = ()) -> str:
        brief = self.folder / X.BRIEF
        merging = merge_in(self.tree)
        # With a rebase in progress its stopped step comes before everything else (R-22), and
        # so does a merge of the base (V-5).
        first = ("read it, and execute it once the step of the rebase below is done"
                 if rebase is not None else
                 "read it, and execute it once the merge below is concluded"
                 if merging is not None else "read it first and execute it")
        lines = [f"You are the code session of {self.ident}, launched by the documentation "
                 f"session of its project. Your brief is {brief}: {first}. "
                 f"You work in {self.tree}, on the branch {self.data['ramo']}, checked out "
                 f"already; you deliver into {self.folder}, under the fixed names the brief "
                 "lists.",
                 *self._work_lines(),
                 "If an action is denied to you, do not look for another way to do it: stop, "
                 "and say in your final answer what you need and why. The documentation "
                 "session asks your person and resumes you.",
                 "Pushing and opening the merge request are not yours: the session that "
                 "launched you does them.",
                 *self._grants_lines(rules),
                 f"A question for your person: ask it, write it also in {self.folder / X.QUESTIONS}"
                 ", one entry per question with the day, and stop.",
                 "One command per Bash call; change files with Edit or Write, not with the "
                 "shell; add files to the index by name, never with `git add -A` or `git add .`.",
                 self._places_line(),
                 "Write shell commands without `$'...'`, `$\"...\"` or brace expansion (`{a,b}`, "
                 "`{1..3}`) outside quotes: the guard refuses them before reading what they do. "
                 "Such a refusal is not a denied action: write the same command without them and "
                 "go on."]
        changed = parts_said(self.lan.get("cambiate")) if self.decides else ""
        if changed:
            # Named first, after the step of a rebase or a merge alone (D11).
            lines.insert(1, "Your brief changed since the launch before on this branch: read "
                            f"first the parts changed -- {changed} --; the rest is as it was then, "
                            "and the branch holds the work done on it.")
        links = self.launch.get("collegati") or []
        if links:
            lines.append("Linked from the main checkout, read and never written: "
                         + ", ".join(links) + ".")
        lines += self._strangers()
        if rebase is not None:
            lines.insert(1, self._rebase_lines(rebase, commands))
        elif merging is not None:
            lines.insert(1, self._merge_lines(merging, commands))
        elif self.launch.get("base"):
            lines.insert(1, self._joined_lines())
        return "\n\n".join(lines)

    def _work_lines(self) -> list[str]:
        """How the code session works inside `claude -p` (4.17.0): what to ask, how to wait, the
        diff for its reviser, the choices it takes in the documentation's name (4.22.0), the
        validator on its delivery, the forms of what it delivers."""
        validator = v.FRAMEWORK / VALIDATOR
        return [("Ask your person only what neither the brief nor the change it names says: read "
                 "them first. A question they answer costs a stop, and a whole resume."),
                ("Run a long test, and the reviser, in the foreground, and wait for them in the "
                 "same turn: never in the background at the end of a turn -- this session runs "
                 "under `claude -p`, which ends with your answer, and what runs in the background "
                 "ends with it, unread."),
                ("The reviser runs no command, and reads the diff from a file: add the files you "
                 "changed by name, new ones included, then run, from your worktree and as "
                 f"written, `python3 {v.FRAMEWORK / REVIEW_DIFF_SCRIPT}` -- a command the launch "
                 "grants, with no argument: it writes what `git diff --cached` says in "
                 f"{self.folder / REVIEW_DIFF}, a file of your folder which is no delivery --, "
                 "and give the reviser that path. Never write the diff with a redirection of "
                 "the shell."),
                (f"A choice you take that the documentation would have to say -- what the brief "
                 "and the change leave open and the code cannot -- goes in "
                 f"{self.folder / CODE_CHOICES}, one entry each: the choice, why, and what it "
                 "costs if it is wrong. With none, write no file. The documentation session puts "
                 "each to your person before it writes what your delivery brings."),
                (f"Check what you deliver with `python3 {validator} --root {self.root} "
                 f"--delivery {self.folder} --all`: it says the findings on your folder alone, "
                 "each on its line. The "
                 f"forms of verifica.md, mr.md, risorse.md, sessioni/ and {CODE_CHOICES} are in "
                 f"{v.FRAMEWORK / 'references' / 'contributions.md'}, *The delivery, file by "
                 "file*.")]

    def _grants_lines(self, rules: list[str]) -> list[str]:
        """What the launch grants, said to the code session with how to write a command so that
        a rule matches it (4.17.0, D10)."""
        if not rules:
            return []
        message = Path(os.path.realpath(self.folder)) / COMMIT_MESSAGE
        return [("Granted for the whole launch, without asking: " + "; ".join(rules) + ". What "
                 "your person approves at a stop is granted for the rest of the launch too. "
                 "A rule matches the command as written: run git from your worktree, never with "
                 "`git -C <folder>`, `--git-dir` or `--work-tree`, which no rule grants -- that "
                 "form is the documentation session's, reading your worktree from outside."),
                (f"Commit with `git commit -F {message}`, as written: write the message first, "
                 f"with Write, in {message}, a file of your folder which is no delivery. The "
                 "rule grants that command alone: another option, a command over several lines "
                 "-- a message given with `-m` among them -- matches no rule, and is denied. "
                 "While a merge or a rebase is in progress in your worktree, its commit is not "
                 "yours: the guard stops it, and you stop.")]

    def _places_line(self) -> str:
        """Where the code session writes with Write, Edit and NotebookEdit, as its guard reads it
        from the launch (4.16.0)."""
        dirs = self.granted_dirs(self.repo.parent, self.repo)[0]
        # The guard lets the folders the person allows through; whether Claude Code lets a
        # write reach them, outside its working folders, is not tried: not promised.
        allowed = (f" The guard lets you write in {', '.join(dirs)} too, the folders your person "
                   "allows, where Claude Code lets you: a write refused there, say it in your "
                   "final answer." if dirs else "")
        return (f"With Write, Edit and NotebookEdit you write in {self.tree}, in {self.folder} "
                f"and in your scratchpad, and nowhere else -- not in Claude Code's memory: "
                f"what you would keep goes in {self.folder / 'evidenze'}.{allowed}")

    def _merge_lines(self, conflicted: list[str], commands: dict) -> str:
        generated = [f for f, _ in commands.get("generated", [])]
        text = (f"The documentation session joined {self.launch.get('base') or 'the base'} into "
                "your branch on your person's yes, and the merge stopped on conflicts"
                + (f" in {', '.join(conflicted)}" if conflicted else ", resolved already")
                + ". Before anything else: resolve them, keeping what both sides meant -- the "
                "base's changes and yours --; add the files you resolved with git add, by "
                "name; then try `git commit` and stop: the documentation session concludes the "
                "merge on your person's yes.")
        if generated:
            text += (" Do not write the generated files (" + ", ".join(generated) + "), nor add "
                     "them: the documentation session regenerates them.")
        return text

    def _rebased(self) -> bool:
        """Whether this launch's join of the base re-applied the branch on it (V-7) -- and, with
        a rebase in progress, whether that rebase is it, and not R-26's on the remote's."""
        if not (self.launch.get("base") and self.launch.get("modo") == "rebase"):
            return False
        if rebase_in(self.tree) is None:
            return True
        onto = _rebase_says(self.tree, "onto")
        theirs = _out(self.tree, "rev-parse", "--verify", "-q",
                      f"refs/remotes/origin/{self.data.get('ramo')}")
        return not (onto and theirs and _git_in(self.tree, "merge-base", "--is-ancestor", onto,
                                                theirs).returncode == 0)

    def _joined_lines(self) -> str:
        done = (f"re-applied your branch's commits on {self.launch.get('base')}, as the code is "
                "merged by a rebase," if self._rebased() else
                f"joined {self.launch.get('base')} into your branch")
        return (f"The documentation session {done} on your person's yes: the base's commits are "
                "listed below as not yours. The brief's work may be done already: verify again "
                "as the brief says, on the branch as it is now, and deliver the verification "
                "again.")

    def _strangers(self, on_base: bool | None = None) -> list[str]:
        """The commits the code session did not make. `on_base`, once a rebase is over, says
        whether it was the one on the base, which the branch no longer tells (`sulla_base`)."""
        shas = self.launch.get("estranei") or []
        if not shas:
            return []
        # The base joined may bring many (V-5): the last thirty, and how many more. The base's
        # stand first in the list, so that those made on this branch are among the thirty.
        shown = [_out(self.tree, "log", "-1", "--format=%h %s", s) or s[:12] for s in shas[-30:]]
        more = f", and {len(shas) - 30} before them" if len(shas) > 30 else ""
        # Re-applied on the base (V-7), those that were on the branch before have new ids.
        moved = (" Re-applied on the base, those of them that were on this branch before have "
                 "new ids now, with the same subjects."
                 if (self._rebased() if on_base is None else on_base) else "")
        return ["Commits on this branch that are not yours, made elsewhere or on the forge: "
                + "; ".join(shown) + more + "." + moved + " Read them before you change what "
                "they touched."]

    def _rebase_lines(self, rebase: Rebase, commands: dict) -> str:
        generated = [f for f, _ in commands.get("generated", [])]
        # On the base, where the code is merged by a rebase (V-7), or on the remote's (R-26).
        on = (f"your commits are being re-applied on the base, {self.launch.get('base')}, as "
              "the code is merged by a rebase" if self._rebased() else
              "your local commits are being re-applied on the remote's")
        text = (f"A rebase is in progress in your worktree: {on}, and it stopped at step "
                f"{rebase.step} of "
                f"{rebase.of}, re-applying {rebase.commit} \"{rebase.subject}\". Before anything "
                f"else: resolve the conflicts of this step"
                + (f" ({', '.join(rebase.conflicted)})" if rebase.conflicted else "")
                + ", keeping what both sides meant; add the files you resolved with git add, "
                "by name; then try `git rebase --continue` and stop.")
        if generated:
            text += (" Do not write the generated files (" + ", ".join(generated) + "), nor add "
                     "them: the documentation session regenerates them.")
        return text

    def after_continue(self, commands: dict) -> str:
        if (self.launch.get("tranche") or [{}])[-1].get("unione"):
            # The commit that concludes the merge of the base (V-5).
            if merge_in(self.tree) is not None:
                v.refuse(f"the merge of the base in {self.tree} is not concluded: the commit did "
                         "not conclude it. Read what git said, and ask the person; nothing is "
                         "resumed.")
            # Gone and not in the branch: aborted, which leaves the branch without the base.
            onto = (self.launch.get("tranche") or [{}])[-1].get("onto")
            here = _out(self.tree, "rev-parse", "HEAD")
            if onto and _git_in(self.tree, "merge-base", "--is-ancestor", onto, here).returncode:
                v.refuse(f"the merge of the base in {self.tree} was aborted: the branch does not "
                         f"hold {self.launch.get('base') or 'the base'}. The first call joins it "
                         "again with `--join-base merge`, on the person's yes, and a new launch "
                         "gives "
                         "the code session what stops; nothing is resumed.")
            return " ".join([f"The documentation session concluded the merge of "
                             f"{self.launch.get('base') or 'the base'} into your branch, on your "
                             "person's yes.", *self._strangers(False), "Verify again as the brief "
                             "says, on the branch as it is now, and deliver the verification "
                             "again."])
        rebase = rebase_in(self.tree)
        stopped = (self.launch.get("tranche") or [{}])[-1].get("passo")
        if rebase is not None and stopped == [rebase.step, rebase.commit]:
            # A `--continue` that did not move the rebase -- a step left with nothing to commit,
            # a file still in conflict -- is not one the code session can be told of.
            v.refuse(f"the rebase in {self.tree} is still at step {rebase.step} of {rebase.of}, "
                     f"re-applying {rebase.commit}, where the code session stopped: the `git "
                     "rebase --continue` did not move it. Read what git said, and ask the person; "
                     "nothing is resumed. A rebase aborted and joined again, which stops on the "
                     "same step, is a new launch: the first call prepares it, and `--launch` "
                     "gives the code session that step.")
        if rebase is not None:
            return ("The documentation session ran `git rebase --continue` on your person's yes. "
                    + self._rebase_lines(rebase, commands))
        # Gone: finished, by a `--continue` or a `--skip` the person chose; aborted, which
        # leaves the branch without the commit it re-applied on, diverging as before; or
        # aborted and the remote kept, `reset --keep`, which leaves the remote's commits alone
        # and none of the code session's. The text says what to read, not which of the two.
        onto = (self.launch.get("tranche") or [{}])[-1].get("onto")
        here = _out(self.tree, "rev-parse", "HEAD")
        on_base = bool((self.launch.get("tranche") or [{}])[-1].get("sulla_base"))
        if onto and _git_in(self.tree, "merge-base", "--is-ancestor", onto, here).returncode:
            v.refuse(f"the rebase in {self.tree} was aborted: the branch holds its own commits "
                     "again, without " + ("the base. The first call re-applies them on it again "
                                          "with `--join-base rebase`, on the person's yes (V-7)"
                                          if on_base else
                                          "the remote's. The first call proposes again to join "
                                          "them or keep the remote (R-19)")
                     + "; nothing is resumed.")
        if on_base:
            return " ".join([f"The documentation session finished re-applying your commits on "
                             f"{self.launch.get('base')}, on your person's yes.",
                             *self._strangers(True), "Verify again as the brief says, on the "
                             "branch as it is now, and deliver the verification again."])
        return " ".join(["The rebase is over, by what the documentation session ran with your "
                         "person: finished, or given up to keep the remote's commits alone.",
                         *self._strangers(False), "Read with git log which of your commits the "
                         "branch holds, and go on with the brief from there."])

    def run(self, prompt: str, rules: list[str], resume: bool) -> int:
        """One run of the code session, from a launch or a resume to its stop."""
        claude = self.claude_exe()
        launch = self.launch
        runs = launch.setdefault("tranche", [])
        sid = self.session
        outputs = outputs_folder()
        outputs.mkdir(parents=True, exist_ok=True)
        try:
            outputs.chmod(0o700)               # the person's alone: an output holds what B read
        except OSError:
            pass
        number = len(self.runs()) + 1
        out = outputs / f"{self.ident}-{sid[:8]}-{number}.jsonl"
        # The person's `allowed_dirs` go to the guard in a variable of the launch, filtered, not
        # as the plugin's option, which Claude Code might take from the worktree's settings too
        # (4.16.0).
        dirs, left = self.granted_dirs(self.repo.parent, self.repo)
        # Another Claude Code, after a stop `account`, on the folder of its settings (4.17.0).
        config = self.claude_config()
        cmd = launch_command(claude, prompt, sid, resume, self.folder,
                             forbidden(v.FRAMEWORK, self.validators), rules, config,
                             self.tree)
        # The mark every process of this run carries, by which those that outlive it are found.
        mark = f"{sid[:8]}-{number}-{secrets.token_hex(8)}"
        env = launch_env(os.environ, mark, self.tree, self.folder, dirs, config)
        for line in self.carry_session():
            print(line, flush=True)
        if left:
            print(f"{self.ident}: of the person's `allowed_dirs`, not given to the code session: "
                  + "; ".join(left) + ".", flush=True)
        held = [_withhold(r) for r in rules]
        run = {"come": "ripresa" if resume else "lancio", "inizio": _now(), "fine": None,
               "fermata": None, "uscita": str(out),
               "regole": [r for r in held if r not in launch["concessi"]]}
        runs.append(run)
        kept = None
        if self.decides:
            kept = {"inizio": run["inizio"], "fine": None, "uscita": str(out), "proposte": []}
            self.lan["tranche"].append(kept)
        written = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with open(written, "w", encoding="utf-8") as fo, open(os.devnull) as fi:
            try:
                proc = subprocess.Popen(cmd, cwd=self.tree, stdin=fi, stdout=fo,
                                        stderr=subprocess.STDOUT, env=env,
                                        start_new_session=True)
            except OSError as e:
                runs.pop()
                if kept is not None:
                    self.lan["tranche"].pop()
                if not resume:                 # a session never started is no session
                    launch["sessione"] = None
                    if self.decides:
                        self.lan["sessione"] = None
                        self.lan["comandi"] = None
                        launch["comandi"] = None
                self.save()
                self.save_state()
                out.unlink(missing_ok=True)
                v.refuse(f"{claude} could not be started: {e}. Nothing is launched.")
        run["processo"] = proc.pid
        if kept is not None:
            # Its process group, out of the code session's reach: the processes still alive
            # when it ends are stopped from it (D-3).
            kept.update({"processo": proc.pid, "gruppo": proc.pid, "segno": mark})
        self.data["stato"] = "in corso"
        self.save()
        self.save_state()
        print(f"{self.ident}: the code session runs (session {sid}, run {len(runs)}, process "
              f"{proc.pid}); its output goes to {out}.", flush=True)
        source = None
        # The launch's settings and its sandbox, read back from the first event (4.22.2): the
        # witness of the settings still listed, or the sandbox off where only the organisation's
        # settings could switch it off and do not, and the run is stopped at its start as for a
        # credential.
        expected = sandbox_settings(self.tree, config).get("enabled", (None,))[0] is True
        unlaunched = None
        while proc.poll() is None:
            if source is None:
                source = self._source(out)
                unlaunched = self._not_as_launched(out, expected) if source is not None else None
                if source not in (None, "none") or unlaunched:
                    for sig in (signal.SIGTERM, signal.SIGKILL):
                        try:
                            os.killpg(proc.pid, sig)
                        except ProcessLookupError:      # it ended meanwhile
                            break
                        try:
                            proc.wait(timeout=30)
                            break
                        except subprocess.TimeoutExpired:
                            continue
                    proc.wait()
                    break
            time.sleep(0.2)
        # Every process of the run still alive is stopped before its stop is read: what the
        # code session left running would write the brief, or its launch file, after the stop
        # compared them (risposta 1).
        left = stop_run(proc.pid, mark, fresh=True)
        # The code repository is checked again from its files, and git's word asked again, after
        # the run: the code session ran meanwhile (4.16.0).
        self.confirmed.clear()
        # The first event is read again from the output by `finish`: a run that ended between
        # two looks, or is read back later, passes the same check (T-2).
        return self.finish(run, credential=source if source not in (None, "none") else None,
                           left=left, unlaunched=unlaunched)

    @staticmethod
    def _source(out: Path) -> str | None:
        """Where the code session's credential comes from, as its first event says: `none` is
        the person's subscription. A first event that does not say is not the subscription
        either (T-2): the empty string, which the stop says as such."""
        try:
            with open(out, encoding="utf-8", errors="replace") as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(e, dict) and e.get("type") == "system" \
                            and e.get("subtype") == "init":
                        source = e.get("apiKeySource")
                        return str(source) if source else ""
        except OSError:
            return None
        return None

    @staticmethod
    def _not_as_launched(out: Path, expected: bool) -> str | None:
        """What the first event says the launch did not get (4.22.2): `settings`, where its tools
        still list the witness the launch's settings deny, or it lists no tools -- nothing then
        says Claude Code took them, and it started without them, where its 2.1.353 refuses to
        start --; `sandbox`, where it says the Bash sandbox off and
        `expected` says the launch expects it on; `None` otherwise -- a first event without
        `sandbox_enabled`, which a Claude Code before 2.1.353 may not write, says nothing of the
        sandbox."""
        try:
            with open(out, encoding="utf-8", errors="replace") as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(e, dict) and e.get("type") == "system" \
                            and e.get("subtype") == "init":
                        tools = e.get("tools")
                        if not isinstance(tools, list) or not tools \
                                or SETTINGS_WITNESS in tools:
                            return "settings"
                        if expected and e.get("sandbox_enabled") is False:
                            return "sandbox"
                        return None
        except OSError:
            return None
        return None

    def recover(self) -> bool:
        """A run whose end was never written -- the command that waited for it was closed --
        is closed now from its output, if its process has ended, and its stop said. Whether one
        was. Which run, and whether it ended, the state says, where there is one: a `fine` the
        code session wrote in the launch file does not skip its stop (punto 10)."""
        runs = self.runs()
        if not (runs and not runs[-1].get("fine")
                and _alive(runs[-1].get("processo"), self.session,
                           runs[-1].get("uscita")) is False):
            return False
        left = []
        if self.decides:
            left = stop_run(runs[-1].get("gruppo"), runs[-1].get("segno"), fresh=False)
            history = self.launch.setdefault("tranche", [])
            index = len(runs) - 1
            if index >= len(history):
                history.extend({"inizio": runs[-1].get("inizio"), "uscita": runs[-1].get("uscita")}
                               for _ in range(index + 1 - len(history)))
            run = history[index]
        else:
            run = runs[-1]
        self.finish(run, credential=None, quiet=False, recovered=True, left=left)
        return True

    def finish(self, run: dict, credential: str | None, quiet: bool = False,
               recovered: bool = False, left: list[int] | None = None,
               unlaunched: str | None = None) -> int:
        kept = self.runs()[-1] if self.decides and self.runs() else None
        # Where the output is, and when the run began, from the state where there is one.
        out = self.check_output((kept or run).get("uscita"))
        if credential is None and out is not None and out.is_file():
            source = self._source(out)
            if source not in (None, "none"):
                credential = source
        if not unlaunched and out is not None and out.is_file():
            unlaunched = self._not_as_launched(out, sandbox_settings(
                self.tree, self.claude_config()).get("enabled", (None,))[0] is True)
        events, other = [], []
        if out is not None and out.is_file():
            for line in out.read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    e = json.loads(line)
                except ValueError:
                    e = None
                if isinstance(e, dict):
                    events.append(e)
                elif line.strip():
                    other.append(line)
        tree_ok = True
        if self.decides:
            # The launch file as it is on disk now: in a stop read by `run`, what is in memory
            # was read before the run, and a rewrite of the code session's would be replaced
            # unseen. Then it is written again from memory, as before.
            found = self.mismatch(self.launch) if recovered \
                else self.mismatch(*self.disk_launch())
            if found:
                self.alarm("the launch file: " + "; ".join(found)
                           + " -- not as the state beside the copy keeps them")
        # git is run in the worktree below only where it is the worktree of a code repository git
        # is held to -- the state's, or at the first call the one given, never one the launch
        # file names --, that repository's `.git` as it should be, read again after the run
        # (4.16.0), and, with a state, the worktree's git files as they were (D-2).
        place = Path(os.path.realpath(self.tree))
        repo = next((r for r in self.held if place == self.tree_of(r)), None)
        problem = None if repo is None else self.main_problem(repo)
        if problem is not None and self.decides and repo == self.kept_repo():
            self.alarm(f"the code repository's git folder: {problem}")
        tree_ok = repo is not None and problem is None and not (
            self.decides and self.pointers_problem(repo, self.tree) is not None)
        stop, said = self.classify(events, kept or run, credential, tree_ok, other,
                                   unlaunched)
        result = next((e for e in reversed(events) if e.get("type") == "result"), {})
        # The counts of subagents this stop read, for the stop after (4.16.1): in the state where
        # there is one, which the code session cannot write.
        counts = self._subagent_counts(result)
        if counts is not None:
            (kept if kept is not None else run)["sotto_agenti"] = counts
        # With no answer, what the command line wrote outside its events -- an option it
        # refused, an error at its start -- is the only word of the run, and the output that
        # holds it is deleted below.
        answer = str(result.get("result") or "") or "\n".join(other[-20:])
        step = bool(said.get("continue")) and said.get("rebase") is not None
        joining = bool(said.get("continue")) and said.get("rebase") is None \
            and said.get("merge") is not None
        run.update({"fine": _now(), "fermata": stop,
                    "negate": [_withhold(d) for d in said.get("denied_raw", [])],
                    "risposta": _withhold(answer)[:2000],
                    # The rules the stop proposes, the only ones `--allow` takes (S-5).
                    "proposte": [_withhold(r) for _, _, r in said.get("denied", []) if r],
                    # Whether it stopped on the commit of a step of a rebase, which step, and the
                    # commit the rebase re-applies on: the resume after says what became of it
                    # (R-27).
                    "continua": step or joining,
                    # Or on the commit that concludes the merge of the base (V-5), with the
                    # commit it joins: the resume after tells concluded from aborted.
                    "unione": joining,
                    # And, a step of a rebase, whether it is the one on the base (V-7), told
                    # while it runs: once it is over, nothing in git tells it from R-26's.
                    "sulla_base": self._rebased() if step else None,
                    "passo": [said["rebase"].step, said["rebase"].commit] if step else None,
                    "onto": _rebase_says(self.tree, "onto") if step else
                    _out(self.tree, "rev-parse", "--verify", "-q", "MERGE_HEAD") if joining
                    else None})
        run.pop("processo", None)
        if kept is not None:
            kept.update({"fine": run["fine"], "fermata": stop, "proposte": run["proposte"]})
        self.data["stato"] = "fermo"
        # The brief held to the copy at every stop, also with an alarm (risposta 1).
        put_back = self.restore_brief("at the stop" + (", read again from its output"
                                                       if recovered else ""))
        self.save()
        self.save_state()
        if out is not None and out.is_file():
            out.unlink()
        if not quiet:
            self.say(stop, said, answer, recovered)
            for line in put_back:
                print(line)
            if left:
                print(f"  processes of this run still run after it, and could not be stopped: "
                      f"{', '.join(map(str, left))}. The resume waits for them.")
            for line in self.alarm_lines():
                print(line)
        return 0

    def classify(self, events: list[dict], run: dict, credential: str | None,
                 tree_ok: bool = True, other: list[str] = (),
                 unlaunched: str | None = None):
        """The stop, of the five, and what to say of it. Without `tree_ok`, git is not run in
        the worktree, whose git files are not as they were: no rebase or merge is read there."""
        said: dict = {"denied": [], "guard": [], "hook": [], "not_b": [], "continue": [],
                      "denied_raw": [], "writes": [], "grafie": [], "lost": [], "patterns": []}
        if credential is not None:
            where = (f"its credential came from `{credential}`" if credential else
                     "its first event did not say where its credential comes from")
            said["account"] = (f"the code session was not on the person's subscription: {where}, "
                               "and it was stopped at its start. It runs on the subscription "
                               "alone: remove that credential for it, then resume it "
                               "(`--resume`); where the resume does not start, a new launch "
                               "from the first call.")
            return "account", said
        if unlaunched == "settings":
            said["fine"] = (f"the code session's first event lists `{SETTINGS_WITNESS}`, which the "
                            "settings the launch passes deny, or no tools at all: nothing says "
                            "Claude Code took them -- it drops them whole where it refuses a value "
                            "in them, and this one started all the same, without the sandbox and "
                            "the refusal of other sessions' messages they hold --. It was stopped "
                            "at its start. Of the person's "
                            "settings the launch carries only the rules that deny or ask and the "
                            "paths their sandbox denies reading: one there Claude Code refuses is "
                            "to be corrected, then resume it (`--resume`) -- where the resume does "
                            "not start, a new launch from the first call.")
            return "fine", said
        if unlaunched == "sandbox":
            missing = sandbox_programs_missing()
            said["fine"] = ("the code session's first event says its Bash sandbox is off, and it "
                            "runs only under it: it was stopped at its start. " + (
                                f"This machine lacks {' and '.join(missing)}, which the sandbox "
                                "needs on Linux and WSL2: install bubblewrap and socat, then "
                                "resume it (`--resume`)" if missing else
                                "The launch passes it on and the organisation's settings, as this "
                                "command reads them, do not switch it off: it could not start "
                                "here. `/sandbox`, in a session of the person's, says what it "
                                "lacks; then resume it (`--resume`)")
                            + " -- where the resume does not start, a new launch from the first "
                            "call.")
            return "fine", said
        result = next((e for e in reversed(events) if e.get("type") == "result"), None)
        # A hook that stopped the prompt, before a limit of the account is read in an error
        # (4.16.1): nothing ran, and nothing is delivered by this run.
        blocked = self._hook_blocked(events, result, other)
        if blocked is not None:
            said["fine"] = (f"a hook of the person's stopped the run before the code session "
                            f"read its prompt, at `{blocked[0]}`: {blocked[1] or 'no reason given'}"
                            ". Nothing ran, and nothing is delivered by this run: the person "
                            "looks at the hook, then the code session is resumed (`--resume`).")
            said["bloccata"] = blocked
            return "fine", said
        if result is None:
            said["fine"] = ("the code session ended without an answer; what the command line "
                            "wrote, if anything, is its answer below")
            return "fine", said
        # An error of the account -- a limit of the subscription, a credential refused -- comes
        # with `is_error` and the subtype `success` (trial of 9/11); a subtype `error_...` is an
        # error of the run, said at `fine` unless actions were denied.
        failed = str(result.get("subtype", ""))
        if result.get("is_error") and not failed.startswith("error"):
            said["account"] = str(result.get("result") or "an error of the account")
            return "account", said
        texts: dict[str, str] = {}
        for e in events:
            m = e.get("message")
            content = m.get("content") if isinstance(m, dict) else None
            for c in content if isinstance(content, list) else []:
                if isinstance(c, dict) and c.get("type") == "tool_result":
                    body = c.get("content")
                    texts[str(c.get("tool_use_id"))] = body if isinstance(body, str) else \
                        json.dumps(body, ensure_ascii=False)
        rebase = rebase_in(self.tree) if tree_ok else None
        said["rebase"] = rebase
        said["merge"] = merge_in(self.tree) if tree_ok else None
        # With a rebase in progress a commit is the commit of its step, which is the
        # documentation session's (R-27); with a merge of the base in progress, the commit that
        # concludes it (V-5).
        stepping = rebase is not None or said["merge"] is not None
        steps = (CONTINUE, COMMIT) if stepping else (CONTINUE,)
        for d in result.get("permission_denials") or []:
            if not isinstance(d, dict):
                continue
            tool = str(d.get("tool_name"))
            given = d.get("tool_input") or {}
            what = str(given.get("command") or given.get("file_path") or
                       given.get("notebook_path") or json.dumps(given, ensure_ascii=False))
            text = texts.get(str(d.get("tool_use_id")), "")
            said["denied_raw"].append(f"{tool}: {what}")
            if tool == "Bash" and GUARD_ASKS_A_REWRITE in text and _guard().spelled(what):
                # Asked to be written again, without what the shell expands (4.16.0): not a
                # denied action, and no stop on its own -- said with the run. The command holds
                # such a spelling, as the guard reads it: a text that only repeats the words is
                # not taken for it.
                said["grafie"].append(what)
            elif tool == "Bash" and (GUARD_STOPS_A_READ in text or WRITES_A_FILE.search(what)):
                # A read that writes a file, never granted (point 8), whether the guard -- by
                # its words, which read the line as the shell does -- or a rule that denies
                # stopped it: no rule, said apart.
                said["writes"].append(what)
            elif tool == "Bash" and GUARD_STOPS_A_FORM in text:
                # A git command in a form the launch does not grant (4.17.0): a stop with no
                # rule, a merge or a rebase in progress or not -- the guard says the step of one
                # apart -- and a push or a merge request said as before, never the code
                # session's.
                parts = [p for p in SEPARATORS.split(what) if p.strip()] or [what]
                if all(NOT_B.search(p) for p in parts):
                    said["not_b"].append(what)
                else:
                    said.setdefault("forma", []).append(what)
            elif tool == "Bash" and GUARD_STOPS_A_COMMIT in text:
                # A commit the guard stopped with a merge or a rebase in progress (4.17.0, D10):
                # the commit of its step, the documentation session's, only where git is the
                # first word of the command -- the guard reads a quoted word again as a command,
                # `grep "git commit" f` --; one it stopped where it could not tell, said apart.
                words = (_guard()._commands(what) or [[]])[0]
                if stepping and words and words[0].rsplit("/", 1)[-1] == "git":
                    said["continue"].append(what)
                elif stepping:
                    said.setdefault("passo_testo", []).append(what)
                else:
                    said.setdefault("commit", []).append(what)
            elif tool == "Bash" and GUARD_STOPS_A_REDIRECT in text:
                said.setdefault("redirect", []).append(what)
            elif GUARD_LOST in text:
                # The guard did not find the folders the launch gave, or one was no longer the
                # folder it named -- a plugin updated during the run does that too (4.16.0): a
                # stop of its own, with no rule to propose.
                said["lost"].append((tool, what))
            elif GUARD_SAYS in text:
                said["guard"].append((tool, what))
            elif "hook error" in text:
                said["hook"].append((tool, what, text[:300]))
            elif tool == "Bash":
                parts = [p for p in SEPARATORS.split(what) if p.strip()] or [what]
                if all(NOT_B.search(p) for p in parts):
                    said["not_b"].append(what)
                elif all(any(s.search(p) for s in steps) for p in parts):
                    said["continue"].append(what)
                elif NOT_B_ANYWHERE.search(what) or (stepping
                                                     and COMMIT_ANYWHERE.search(what)):
                    # A push, a merge request or the commit of a step among other commands, or
                    # inside another shell: no rule for the line, which would grant it too.
                    said["denied"].append((tool, what, None))
                elif "\n" in what.strip():
                    # Several lines, which Claude Code reads as several commands: a rule would
                    # match nothing (4.17.0, D10). None proposed, and the stop says the form.
                    said.setdefault("lines", []).append(what)
                elif _guard().names_git(what):
                    # git, as the guard reads the line (4.17.0): no rule beyond those the launch
                    # grants, which would let git through in a form the guard reads no more.
                    said.setdefault("git", []).append(what)
                elif PATTERN.search(what):
                    # A rule would read it as a pattern, and grant other commands too
                    # (4.16.0): no rule, and the stop asks for it written again without.
                    said["patterns"].append(what)
                else:
                    said["denied"].append((tool, what, f"Bash({what})"))
            elif tool in LAUNCH_DENIED or (tool in ("Agent", "Task") and isinstance(given, dict)
                                           and given.get("subagent_type") in LAUNCH_AGENTS):
                # A tool, or an agent, the launch denies to every code session (4.22.2): the
                # web, or what reaches outside the worktree. No rule would grant it -- the launch
                # denies it after -- and none is proposed.
                said.setdefault("launch", []).append((tool, what))
            else:
                # The narrowest rule Claude Code writes for the tool: a domain for a fetch.
                url = given.get("url") if tool == "WebFetch" else None
                host = re.match(r"^[A-Za-z][\w+.-]*://([^/:?#@]+)", url) \
                    if isinstance(url, str) else None
                said["denied"].append((tool, what,
                                       f"WebFetch(domain:{host.group(1)})" if host else tool))
        began = _when(run.get("inizio"))
        questions = self.folder / X.QUESTIONS
        if questions.is_file() and began and \
                datetime.fromtimestamp(questions.stat().st_mtime).astimezone() >= began:
            # Said with any stop of this run: the next run reads only its own.
            said["domanda"] = self._last_question(questions)
        if said["denied"] or said["guard"] or said["hook"] or said["continue"] \
                or said["writes"] or said["lost"] or said["patterns"] or said.get("lines") \
                or said.get("commit") or said.get("redirect") or said.get("forma") \
                or said.get("git") or said.get("passo_testo") or said.get("launch"):
            return "negata", said
        if failed.startswith("error"):
            said["fine"] = (f"the run ended on an error of its own, `{failed}`, not of the "
                            "account" + (f": {result.get('result')}" if result.get("result")
                                         else ""))
            return "fine", said
        if said.get("domanda"):
            return "domanda", said
        # A subagent the code session started and did not see end -- still running when the run
        # stopped, or stopped by Claude Code with it --: its work is not done, and the stop is no
        # delivery (4.16.1).
        unfinished, stats = self._subagents_unfinished(result, self._stats_before())
        if unfinished:
            said["vivi"] = unfinished
            said["fine"] = (f"the code session stopped while {unfinished} subagent(s) it started "
                            f"had not finished -- still running, or stopped with the run "
                            f"(Claude Code's `{SUBAGENT_STATS}`: {stats}) --: its work is not "
                            "finished, and nothing is taken as delivered. Resume it "
                            "(`--resume`): it goes on from there, and delivers when it is done.")
            return "fine", said
        delivered = []
        since = self._delivery_since()
        for name, kind in X.DELIVERED.items():
            p = self.folder / name
            if not p.exists():
                continue
            files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file()]
            newest = max((f.stat().st_mtime for f in files), default=None)
            if newest is not None and (since is None or
                                       datetime.fromtimestamp(newest).astimezone() >= since):
                delivered.append(name + ("/" if kind == "dir" else ""))
        if delivered and not stepping:
            said["consegna"] = delivered
            return "consegna", said
        return "fine", said

    def _delivery_since(self) -> datetime | None:
        """Since when a file of the delivery is this stop's (4.16.1): from the start of the first
        run after the last one that stopped on `consegna` -- the run being read, where the one
        before delivered --, from the launch's start where none did. Not from the launch's start
        alone, which read again, at every stop after a delivery, the delivery already said: a
        resume that did nothing was a delivery. Nor from this run's alone, which would lose the
        delivery written in a run that stopped on a question, or on an action denied, and closed
        by a resume that writes nothing. The runs as the state keeps them, which the code
        session cannot write."""
        runs = self.runs()
        last = next((n for n in range(len(runs) - 2, -1, -1)
                     if runs[n].get("fermata") == "consegna"), None)
        if last is None:
            return _when(self.launch.get("inizio"))
        return _when(runs[last + 1].get("inizio")) or _when(self.launch.get("inizio"))

    @staticmethod
    def _hook_blocked(events: list[dict], result: dict | None,
                      other: list[str]) -> tuple[str, str] | None:
        """The hook event and its reason, where Claude Code says a hook stopped the run's
        prompt: in the run's answer, or in what the command line wrote outside its events. Only
        in a run where the code session said nothing, which one so stopped is: an answer of its
        that quotes the words is not taken for it."""
        if any(e.get("type") == "assistant" for e in events):
            return None
        texts = [str(result.get("result") or "")] if result else []
        texts += other
        for e in events:
            if e.get("type") == "system" and isinstance(e.get("message"), str):
                texts.append(e["message"])
        for text in texts:
            m = HOOK_BLOCKED.search(text)
            if m:
                why = m.group(2).split("\n\nOriginal prompt:")[0].strip()
                return m.group(1), why[:500]
        return None

    @staticmethod
    def _subagent_counts(result: dict | None) -> dict | None:
        """The result's `subagent_stats` as whole numbers, the ones the stop reads: `None` where
        the result has none."""
        stats = (result or {}).get(SUBAGENT_STATS)
        if not isinstance(stats, dict):
            return None

        def n(value) -> int:
            return value if isinstance(value, int) and not isinstance(value, bool) \
                and value > 0 else 0

        killed = stats.get("killed") if isinstance(stats.get("killed"), dict) else {}
        return {**{k: n(stats.get(k)) for k in SUBAGENT_COUNTS},
                "killed": {k: n(killed.get(k)) for k in SUBAGENT_KILLED}}

    def _stats_before(self) -> dict | None:
        """The counts the stop before this one read, as the state keeps them, which the code
        session cannot write; `None` for the first run, or a stop that read none."""
        runs = self.runs()
        before = runs[-2].get("sotto_agenti") if len(runs) >= 2 else None
        return self._subagent_counts({SUBAGENT_STATS: before}) if isinstance(before, dict) \
            else None

    @classmethod
    def _subagents_unfinished(cls, result: dict | None,
                              before: dict | None = None) -> tuple[int, str]:
        """How many subagents of this run it did not see end, and the counts as said: those open
        when the result was written -- spawned, less those completed, failed or stopped, by the
        code session, the person or Claude Code -- and those Claude Code stopped since the stop
        before. Where one of the counts is lower than at the stop before, they are the run's, and
        the stop before counts as none; counts of a run that are none of them lower are read as
        the session's, and a subagent Claude Code stopped in such a run goes uncounted. A
        foreground subagent ends before the result, and is not counted; nor is a background one
        the code session waited for."""
        now = cls._subagent_counts(result)
        if now is None:
            return 0, ""
        zero = {**{k: 0 for k in SUBAGENT_COUNTS}, "killed": {k: 0 for k in SUBAGENT_KILLED}}
        before = before or zero
        if any(now[k] < before[k] for k in SUBAGENT_COUNTS) \
                or any(now["killed"][k] < before["killed"][k] for k in SUBAGENT_KILLED):
            before = zero               # counted for the run alone
        killed = now["killed"]
        still = now["spawned"] - now["completed"] - now["failed"] - sum(killed.values())
        stopped = killed["system"] - before["killed"]["system"]
        said = (f"spawned {now['spawned']}, completed {now['completed']}, failed "
                f"{now['failed']}, stopped by the code session {killed['parent']}, by the person "
                f"{killed['user']}, by Claude Code {killed['system']}")
        return max(0, still) + max(0, stopped), said

    @staticmethod
    def _last_question(path: Path) -> str:
        text = path.read_text(encoding="utf-8", errors="replace").strip()
        blocks = re.split(r"(?m)^(?=#{1,6}\s|-\s+\d{4}-\d\d-\d\d|\d{4}-\d\d-\d\d)", text)
        return (blocks[-1] if blocks else text).strip()[:1500]

    def _say_merge(self, asked: list[str], conflicted: list[str]) -> None:
        """The commit that concludes the merge of the base, which the code session asked for and
        the documentation session makes on the person's yes (V-5), in the order of a step of a
        rebase: the generated files it touches regenerated, the question, the commit, the
        preparation, the resume."""
        commands = self.commands()
        t = self.tree
        for what in asked:
            print(f"  denied: Bash `{what}`, the commit that concludes the merge of the base: "
                  "never a rule of the code session's (V-5).")
        print(f"  The merge of {self.launch.get('base') or 'the base'} into "
              f"{self.data.get('ramo')}" + (f"; still in conflict: {', '.join(conflicted)}"
                                           if conflicted else "") + ".")
        # In conflict still, or changed by the base the merge joins: one already added with its
        # markers is no longer in conflict, and would enter the merge's commit (as R-25).
        touched = set(conflicted) | set(_out(t, "diff", *NO_DRIVERS, "--name-only",
                                             "HEAD...MERGE_HEAD").splitlines())
        held = [(f, how) for f, how in commands["generated"] if f in touched]
        if held:
            print("  Before the question, each shown and run on the person's yes, the generated "
                  "files of the merge, as the copy of the brief names them:")
            for f, how in held:
                print(f"    (in {t}) {how or '<the command the brief names for it>'}, then "
                      f"{shown_git(t)} add {f}")
        print("  The question to the person, with what the merge would commit, read by you:")
        diff = f"{shown_git(t)} diff {' '.join(NO_DRIVERS)}"
        print(f"    {shown_git(t)} status --short {' '.join(NO_SUBMODULES)}; {diff} --cached "
              "--stat; each file against the "
              f"branch, {diff} --cached HEAD -- <file>, and against the base, {diff} --cached "
              "MERGE_HEAD -- <file>")
        print("  On the yes, in view:")
        print(f"    GIT_EDITOR=true {shown_git(t)} -c rerere.enabled=false commit --no-edit")
        if commands["prepare"]:
            print("    the preparation on the merged tree: "
                  + "; ".join(f"(in {t}) {c}" for c in commands["prepare"]))
        # Pushed at once, before the code session goes on (V-6): kept here until the delivery,
        # a commit pushed meanwhile on the merge request would make the two diverge, and the
        # merge cannot be joined to it by a rebase.
        branch = self.data.get("ramo")
        print(f"    the push of the merge, at once: {shown_git(t)} push origin {branch}; refused, "
              f"the remote moved meanwhile: keep the remote, {shown_git(t)} reset --keep "
              f"origin/{branch}, and join the base again the same way, the first call with "
              "`--join-base merge` (V-6)")
        print("    then resume with neither --allow nor --reply.")

    def _say_step(self, asked: list[str], rebase: Rebase | None) -> None:
        """The commit of a step of the rebase, which the code session asked for and the
        documentation session makes, in its order (§4, R-25, R-27): the generated files the step
        holds in conflict regenerated, the question with what the step would commit, the
        `--continue` on the yes, the preparation once the rebase is finished, the resume."""
        commands = self.commands()
        t = self.tree
        for what in asked:
            print(f"  denied: Bash `{what}`, the commit of the step of the rebase: never a rule "
                  "of the code session's (R-27).")
        if rebase is None:
            print("  No rebase is in progress: there is no step to commit.")
            return
        print(f"  The step: {rebase.step} of {rebase.of}, re-applying {rebase.commit} "
              f"\"{rebase.subject}\"" + (f"; still in conflict: {', '.join(rebase.conflicted)}"
                                         if rebase.conflicted else "") + ".")
        # In conflict still, or changed by the commit the step re-applies: one already added
        # with its markers is no longer in conflict, and would enter the step's commit.
        touched = set(rebase.conflicted) | set(_out(t, "diff", *NO_DRIVERS, "--name-only",
                                                    "REBASE_HEAD~1", "REBASE_HEAD").splitlines())
        held = [(f, how) for f, how in commands["generated"] if f in touched]
        if held:
            print("  Before the question, each shown and run on the person's yes, the generated "
                  "files of the step, as the copy of the brief names them:")
            for f, how in held:
                print(f"    (in {t}) {how or '<the command the brief names for it>'}, then "
                      f"{shown_git(t)} add {f}")
        print("  The question to the person, with what the step would commit, read by you:")
        diff = f"{shown_git(t)} diff {' '.join(NO_DRIVERS)}"
        print(f"    {shown_git(t)} status --short {' '.join(NO_SUBMODULES)}; {diff} --cached "
              "--stat")
        print(f"    the files of the step: {diff} --name-only REBASE_HEAD~1 REBASE_HEAD; each "
              f"against the remote's side, {diff} --cached HEAD -- <file>, and against the local "
              f"commit, {diff} --cached REBASE_HEAD -- <file>")
        print("  On the yes, in view:")
        # The next steps are applied by this command: without `rerere` too, as the join.
        print(f"    GIT_EDITOR=true {shown_git(t)} {' '.join(NO_STATUS_IN_MESSAGE)} "
              "-c rerere.enabled=false rebase --continue")
        if commands["prepare"]:
            print("    if that finished the rebase, the preparation on the final tree: "
                  + "; ".join(f"(in {t}) {c}" for c in commands["prepare"]))
        # The lease the state keeps, which the code session cannot write; where the launch file
        # says another, no forced push is printed (4.16.0).
        held = (self.lan.get("spinta") if self.decides else None) or {}
        lease = (held["lease"] if "lease" in held else self.launch.get("lease")) \
            if self._rebased() else None
        if lease and lease != self.launch.get("lease"):
            print(f"    the forced push, not now: the launch file says the lease "
                  f"{self.launch.get('lease')!r}, the state beside the copy {lease!r}, which the "
                  "code session cannot write; the person looks at what wrote the file, and the "
                  "first call made again proposes the push, from the state")
            lease = None
        elif self._rebased() and not lease:
            print(f"    if that finished the rebase on the base, the push: {shown_git(t)} push -u "
                  f"origin {self.data.get('ramo')}")
        if lease:
            # Re-applied on the base (V-7): the branch's commits are rewritten, and the push of
            # them is forced, at the remote's commit the rebase began from.
            branch = self.data.get("ramo")
            print(f"    if that finished the rebase on the base, the push, forced with lease, on "
                  f"the person's yes: {shown_git(t)} push --force-with-lease=refs/heads/"
                  f"{branch}:{lease} origin {branch}; refused, the remote moved meanwhile: keep "
                  f"the remote, {shown_git(t)} reset --keep origin/{branch}, and join the base "
                  "again, the first call with `--join-base rebase` (V-6)")
        print("    then resume with neither --allow nor --reply.")

    def say(self, stop: str, said: dict, answer: str, recovered: bool = False) -> None:
        runs = self.launch.get("tranche") or []
        print(f"{self.ident}: stopped on `{stop}`" + (" (read again from its output)"
                                                      if recovered else "")
              + f", run {len(runs)} of this launch, session {self.launch.get('sessione')}.")
        for tool, what, rule in said.get("denied", []):
            if rule is None:
                print(f"  denied: {tool} `{what}`\n    it names a push, a merge request or, "
                      "with a rebase or a merge of the base in progress, the commit of its "
                      "step -- among other "
                      "commands, inside another shell, or in the text of a message --, and no "
                      "rule is proposed for it: on the person's yes to the rest, resume with "
                      "`--reply` asking it to run what it needs without them, one command per "
                      "call, with a message that does not name them.")
            else:
                print(f"  denied: {tool} `{what}`\n    on the person's yes, resume with the "
                      f"rule: {rule}")
        for tool, what in said.get("launch", []):
            print(f"  denied: {tool} `{what}`\n    the launch denies it to every code session -- "
                  "the web, or a tool that reaches outside the worktree or outlives the run "
                  "(4.22.2) --, and no rule grants it: on the person's yes to the rest, resume "
                  "with `--reply` saying how to go on without it. A host the code's tests need "
                  "goes in the code repository's settings, `sandbox.network.allowedDomains` on "
                  "the base; what else needs the web, in the brief's `prepare:`, which the "
                  "documentation session runs.")
        for what in said.get("patterns", []):
            print(f"  denied: Bash `{what}`\n    it holds `*`, `?` or `[` -- `*` is a pattern in a "
                  "rule for Claude Code, and the rule would grant other commands than this one; "
                  "`?` and `[` are held alike --, and no rule is proposed for it: on the person's "
                  "yes, resume with `--reply` asking the code session to write it again without "
                  "them, each file or folder named in full, and the stop after proposes the "
                  "command so written.")
        for what in said.get("lines", []):
            print(f"  denied: Bash `{what}`\n    it spans several lines, which Claude Code reads "
                  "as several commands: a rule would grant nothing, and none is proposed. On the "
                  "person's yes, resume with `--reply` asking the code session to write it on one "
                  f"line -- a commit with its message in {COMMIT_MESSAGE} of its folder, written with "
                  "Write, and `git commit -F <that file>`, which the launch grants.")
        for what in said.get("redirect", []):
            print(f"  denied: Bash `{what}`\n    a command with its output redirected to a file, "
                  "which the guard stops for every command but to `/dev/null` or a descriptor: "
                  "no rule is proposed. On the person's yes to the rest, resume with `--reply` "
                  "asking the code session to run it without the redirection, and to write a "
                  "file it needs with Write.")
        for what in said.get("forma", []):
            print(f"  stopped by the framework's guard: Bash `{what}`, a git command in a form "
                  "the launch does not grant -- a git command not granted or an alias, an option "
                  "of git's before its command, a `GIT_...=`, `--continue` with no step in "
                  "progress, a commit with `--amend`, `--no-verify` or `-n`, or a file git reads "
                  "outside the worktree and the folder in the exchange --: no rule is proposed. "
                  "On the person's yes to the rest, resume with `--reply` asking the code session "
                  f"to do without it, and to commit with `git commit -F <its folder>/"
                  f"{COMMIT_MESSAGE}`, a fix in a commit of its own.")
        for what in said.get("git", []):
            print(f"  denied: Bash `{what}`\n    it runs git beyond what the launch grants -- "
                  "`git status`, `diff`, `log`, `show`, `add` and the commit --: no rule is "
                  "proposed for git. On the person's yes to the rest, resume with `--reply` "
                  "asking the code session to do without it, or to say what it needs in its "
                  "final answer.")
        for what in said.get("passo_testo", []):
            print(f"  stopped by the framework's guard: Bash `{what}`, read as a commit while a "
                  "merge or a rebase is in progress in the worktree -- the guard reads a quoted "
                  "word as a command --, but git is not its first word: not the commit of the "
                  "step, and no rule. On the person's yes, resume with `--reply` asking the code "
                  "session to write it without that text.")
        for what in said.get("commit", []):
            print(f"  stopped by the framework's guard: Bash `{what}`, a commit, while the guard "
                  "found a merge or a rebase in progress in the worktree, or could not read its "
                  "git folder; none is in progress now. No rule approves it: resume, and the "
                  "code session commits again.")
        if said.get("continue") and said.get("rebase") is None \
                and said.get("merge") is not None:
            self._say_merge(said["continue"], said["merge"])
        elif said.get("continue"):
            self._say_step(said["continue"], said.get("rebase"))
        for tool, what in said.get("guard", []):
            print(f"  stopped by the framework's write guard: {tool} {what}. No rule approves "
                  "it: the code session proposes what the documentation should say in "
                  "`documentazione.md`, and writes nothing outside its places.")
        for tool, what in said.get("lost", []):
            print(f"  stopped by the framework's write guard: {tool} {what}. The guard did not "
                  "find the folders the launch gave the code session, or one was no longer the "
                  "folder it named -- a plugin updated during the run does that too --: no rule "
                  "to approve. The guard told the code session to stop, and that the "
                  "documentation session resumes it.")
        for tool, what, text in said.get("hook", []):
            print(f"  stopped by a hook of the person's, not the framework's: {tool} {what}: "
                  f"{text}")
        for what in said.get("not_b", []):
            print(f"  not the code session's, and no question: `{what}`. The documentation "
                  "session pushes and opens the merge request, on the person's yes.")
        for what in said.get("writes", []):
            print(f"  denied: Bash `{what}`\n    it writes a file through an option of a command "
                  "that reads -- git's `--output`, the validator's `--emit-index` --, which the "
                  "launch never grants, and no rule is proposed for it: on the person's yes to "
                  "the rest, resume with `--reply` asking it to run the command without that "
                  "option.")
        for what in said.get("grafie", []):
            print(f"  written again: Bash `{what}`\n    the guard asked the code session to "
                  "write it without `$'...'`, `$\"...\"` or brace expansion: not a denied action, "
                  "and nothing to approve.")
        if stop == "account":
            print(f"  {said.get('account')}")
        if stop == "fine" and said.get("fine"):
            print(f"  {said['fine']}")
        if said.get("domanda"):
            print(f"  the question, from {X.QUESTIONS}"
                  + ("" if stop == "domanda" else ", asked in this run too") + ":\n    "
                  + said["domanda"].replace("\n", "\n    "))
        if stop == "consegna":
            print(f"  delivered in {self.folder}: {', '.join(said['consegna'])}")
        rebase = said.get("rebase")
        if rebase is not None:
            print(f"  a rebase is in progress in {self.tree}, at step {rebase.step} of "
                  f"{rebase.of} ({rebase.commit} \"{rebase.subject}\"): no delivery until it is "
                  "finished or aborted.")
        elif said.get("merge") is not None:
            print(f"  a merge of the base is in progress in {self.tree}: no delivery until it is "
                  "concluded.")
        if answer:
            print("  the code session's answer:\n    " + answer[:1500].replace("\n", "\n    "))

    def status(self, reads_only: bool = False) -> int:
        """`--status`. With `reads_only` -- in Codex, where the guard has left no mark of the
        session in the last five minutes (4.23.0) -- it writes nothing outside the person's state
        folder: a run whose process has ended is not closed from its output, a brief that is not
        the copy is not put back, the launch file in the exchange is not written, and what waits
        is said. An alarm it finds is kept in the state, as everywhere: the state is in the
        person's state folder, which the guard's mark does not hold (decision 1 of 20/12)."""
        self.load()
        if not self.decides:
            return self.status_without_state()
        # Before any git, the state's code repository checked from its files (4.16.0): not as it
        # should be, said with the alarm, and git run nowhere in it.
        repo, problem = self.main_checked()
        if problem is not None:
            runs = self.runs()
            print(f"{self.ident}: {self.data.get('stato')}, on {self.state.get('ramo')} in "
                  f"{repo}, session {self.session or 'not launched'}, {len(runs)} run(s).")
            print(f"  git is not run in {repo} nor in the code session's worktree: {problem}. "
                  + self.main_way_out(repo))
            for line in self.alarm_lines():
                print(line)
            return 0
        tree_ok = self.check_tree(tolerate=True)
        if not reads_only:
            self.recover()
        launch = self.launch
        runs = launch.get("tranche") or []
        live = self.running()
        put_back, waiting, unclosed = [], [], False
        if reads_only:
            # What a call that writes would do here, said and left (4.23.0).
            held = self.runs()
            unclosed = bool(held and not held[-1].get("fine") and _alive(
                held[-1].get("processo"), self.session, held[-1].get("uscita")) is False)
            if unclosed:
                waiting.append("closing the last run, whose process has ended, from its output")
            if self.decides and not live:
                differs = self.brief_differs()
                if differs:
                    waiting.append(f"putting back the brief in {self.folder}, which is not the "
                                   f"copy of the launch ({differs})")
        elif self.decides and not live:
            # Where the code session does not run, the brief is held to the copy here too.
            put_back = self.restore_brief("at --status")
            if put_back:
                self.save()
                self.save_state()
        print(f"{self.ident}: {self.data.get('stato')}, worktree {self.tree} on "
              f"{self.data.get('ramo')}, launch {len(self.data['lanci'])}, session "
              f"{self.session or 'not launched'}, {len(runs)} run(s).")
        if live:
            print(f"  running since {live.get('inizio')}, process {live.get('processo')}.")
        elif runs and not unclosed:
            last = runs[-1]
            print(f"  last stop: `{last.get('fermata')}` at {last.get('fine')}.")
        if tree_ok:
            rebase = rebase_in(self.tree)
            if rebase is not None:
                print(f"  a rebase is in progress, at step {rebase.step} of {rebase.of}.")
            elif merge_in(self.tree) is not None:
                print("  a merge of the base is in progress.")
        if self.decides:
            print(f"  the copy of its brief: {self.place / COPY}.")
        else:
            print("  no copy of its brief is kept for this launch, made before 4.14.0: it is "
                  "read as 4.13.0 read it.")
        for line in put_back:
            print(line)
        if waiting:
            print("  waiting for the framework's guard (`work.py doctor` says why it has not "
                  "run), since in Codex this call does none of it without its mark: "
                  + "; ".join(waiting) + ".")
        for line in self.alarm_lines():
            print(line)
        return 0

    def brief_differs(self) -> str | None:
        """Read alone, for `--status` that writes nothing (4.23.0): where the brief in the
        delivery folder is not the copy, what stands there; `None` where it is the copy, or there
        is no copy to hold it to."""
        text = self.copy_text()
        if text is None or self.state is None:
            return None
        try:
            fd = self.folder_fd()
        except Unsafe as e:
            return f"the delivery folder: {e}"
        try:
            found, kind = read_at(fd, X.BRIEF)
        finally:
            os.close(fd)
        if found == text:
            return None
        return "another text" if found is not None else kind

    def status_without_state(self) -> int:
        """`--status` of a launch with no state beside the copy of its brief (D4): what its
        launch file says, read and never run on -- no git in the code repository it names, which
        the code session can write, and no stop read from an output --, and the first call."""
        lanci = self.data.get("lanci") or []
        runs = (lanci[-1].get("tranche") or []) if lanci else []
        print(f"{self.ident}: {self.data.get('stato')}, as its launch file says, on "
              f"{self.data.get('ramo')}, launch {len(lanci)}, {len(runs)} run(s).")
        if runs and not runs[-1].get("fine"):
            alive = _alive(runs[-1].get("processo"), lanci[-1].get("sessione"),
                           runs[-1].get("uscita"))
            print("  its last run has not ended: " + (
                "its process runs." if alive else "whether its process runs is not told."
                if alive is None else
                "its process is gone, and its stop is read by the first call."))
        elif runs:
            print(f"  last stop: `{runs[-1].get('fermata')}` at {runs[-1].get('fine')}.")
        print(f"  no state of this launch is kept beside a copy of its brief -- prepared by a "
              "plugin before 4.14.0, or its state folder removed since --: git is not run in the "
              "code repository its launch file names, which the code session can write, and it is "
              f"not launched nor resumed. The first call, `code {self.ident} --repo <code "
              "repository>`, checks the repository given and prepares a new launch, which keeps "
              "both.")
        return 0


def state_of(folder: Path) -> dict | None:
    """The state beside the copy of the brief of the delivery folder `folder`, where it decides
    the launch -- it has one --, read without refusing: `None` where none does; `ValueError`
    where it does not read, or is not the element's."""
    try:
        data = json.loads((copies_folder() / copy_key(folder) / STATE).read_text(
            encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, RecursionError) as e:
        raise ValueError(str(e)) from e
    if not isinstance(data, dict) or data.get("elemento") != folder.name:
        raise ValueError("not the state of this element's launch")
    return data if isinstance(data.get("lancio"), dict) else None


def run_standing(state: dict | None, launched) -> tuple[str, dict]:
    """How the last run of a launch stands, as `integrate` and the listing read it (4.16.0):
    `none`, no run; `running`; `untold`, whether its process runs not told -- Windows outside
    WSL --; `unread`, its process gone and its end not written by this command; `ended`. With
    `state`, the one that decides the launch, its runs, whose end only this command writes,
    once their process has gone; without, the launch file's last run, whose process alone
    decides, since anyone can write a `fine` there. With the last run, `{}` where none."""
    if state is not None:
        runs, session = state["lancio"].get("tranche"), state["lancio"].get("sessione")
    else:
        lanci = launched.get("lanci") if isinstance(launched, dict) else None
        launch = lanci[-1] if isinstance(lanci, list) and lanci \
            and isinstance(lanci[-1], dict) else {}
        runs, session = launch.get("tranche"), launch.get("sessione")
    last = runs[-1] if isinstance(runs, list) and runs and isinstance(runs[-1], dict) else {}
    if not last:
        return "none", {}
    alive = _alive(last.get("processo"), session if isinstance(session, str) else None,
                   last.get("uscita"))
    if alive is None:
        return "untold", last
    if alive:
        return "running", last
    if state is not None and not last.get("fine"):
        return "unread", last
    return "ended", last


def launch_state(folder: Path, today: date) -> str | None:
    """How the listing says an element's launch stands: running, or stopped on what since when.
    Read as `integrate` reads it (`run_standing`): from the state beside the copy of the brief
    where there is one, from the process alone where there is none."""
    try:
        data = json.loads((folder / X.LAUNCH).read_text(encoding="utf-8"))
    except OSError:
        return None
    except (ValueError, RecursionError):
        data = None
    if _launch_shape(data) is not None:
        return "launch file not as `code` writes it: its first call writes a new one"
    try:
        state = state_of(folder)
    except ValueError:
        return f"the state of its launch does not read: `code {folder.name} --status` says it"
    standing, last = run_standing(state, data)
    if standing == "none":
        return "launch prepared"
    if standing == "untold":
        return "a run of the code session, whether it runs not told here"
    if standing == "running":
        return "code session running"
    if not last.get("fine"):
        return "code session ended, its stop not read yet (--status)"
    when = _when(last.get("fine"))
    return f"stopped on {last.get('fermata')}" + (f" {ago(when.date(), today)}" if when else "")


def closed_on_main(root: Path, idents: set[str]) -> set[str]:
    """The changes among `idents` the documentation's main line says closed -- `implemented`,
    `verified`, `rolled-back`, `withdrawn` --, read from `--root`: in the additive mode
    `origin/main`, or `main` where there is none, as the to-do reads it; outside it the checkout
    of `--root`. A change the main line does not hold, or that does not read, is not closed."""
    if not idents:
        return set()
    try:
        project = v.load_project(root)
        work = v.load_work(root, v.Report(v.load_config(project)[0])) or {}
    except SystemExit:
        work = {}
    refs = ("origin/main", "main") if work.get("mode") == "additive" else ("HEAD",)
    ref = next((r for r in refs if _out(root, "rev-parse", "--verify", "-q", f"{r}^{{commit}}")),
               None)
    if ref is None:
        return set()
    # `-z`: a name git would otherwise quote -- a slug with an accent -- is listed as it is.
    names = [n for n in _out(root, "ls-tree", "-r", "-z", "--name-only", ref).split("\0") if n]
    closed = set()
    for ident in idents:
        for path in names:
            name = path.rsplit("/", 1)[-1]
            if not (name.endswith(".md") and re.match(rf"{re.escape(ident)}[-.]", name)):
                continue
            meta, _, _ = v.parse_front_matter(_out(root, "show", f"{ref}:{path}") + "\n")
            if isinstance(meta, dict) and meta.get("id") == ident \
                    and meta.get("artifact_type") == "change-contract" \
                    and meta.get("status") in X.CLOSED_CHANGE:
                closed.add(ident)
    return closed


def sweep_copies(exchange: Path, root: Path) -> list[str]:
    """The copies of the briefs of this exchange that nothing will read again, removed by the
    next call of `code`, which runs outside the sandbox. A copy, with the texts found beside it,
    goes only once its change is closed on the documentation's main line (`closed_on_main`),
    its delivery folder is in neither `in-arrivo/` nor `integrati/`, the run the state says last
    has ended and no alarm stands: a folder missing alone is not enough, since a code session
    can move the folder of another element under the recommended sandbox, and a launch after
    the close -- to bring the code up to its base -- starts from the copy while the folder is in
    `integrati/`. The state stays, with the day: a resume or a launch on it is refused, not read
    as 4.13.0 would. A brief kept at the end of its review and never taken goes when its change
    is closed, or, once a launch was made, when its folder is in neither place (D-4). What was
    removed, said."""
    said = []
    try:
        places = sorted(copies_folder().iterdir())
    except OSError:
        return said
    found = []
    for place in places:
        try:
            state = json.loads((place / STATE).read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            continue
        if not isinstance(state, dict):
            continue
        ident, folder = state.get("elemento"), Path(str(state.get("cartella") or ""))
        if not isinstance(ident, str) or not X.ELEMENT.match(ident) \
                or folder != exchange / X.INCOMING / ident or place.name != copy_key(folder):
            continue
        found.append((place, state, ident))

    def gone(ident: str) -> bool:
        return not os.path.lexists(exchange / X.INCOMING / ident) \
            and not os.path.lexists(exchange / X.INTEGRATED / ident)

    def copy_may_go(state: dict, ident: str) -> bool:
        runs = (state.get("lancio") or {}).get("tranche") or []
        return isinstance(state.get("lancio"), dict) and not state.get("tolta") \
            and not state.get("allarme") and not (runs and not runs[-1].get("fine")) \
            and gone(ident)
    asked = {ident for place, state, ident in found
             if (place / REVIEWED).exists() or (place / DRAFTS).is_dir()
             or copy_may_go(state, ident)}
    closed = closed_on_main(root, asked)
    for place, state, ident in found:
        changed = False
        if (place / REVIEWED).exists() and (ident in closed or (
                isinstance(state.get("lancio"), dict) and gone(ident))):
            (place / REVIEWED).unlink(missing_ok=True)
            state.pop("rivisto", None)
            changed = True
            said.append(f"The brief of {ident} kept at the end of its review, and never launched, "
                        "is removed: " + ("its change is closed on the main line."
                                          if ident in closed else
                                          f"its delivery folder is in neither `{X.INCOMING}/` "
                                          f"nor `{X.INTEGRATED}/`."))
        # The drafts kept by `draft` (4.20.0), by the rule of the brief kept: its change closed
        # on the main line, or, once a launch was made, its folder in neither place.
        if (place / DRAFTS).is_dir() and not (place / DRAFTS).is_symlink() and (
                ident in closed or (isinstance(state.get("lancio"), dict) and gone(ident))):
            shutil.rmtree(place / DRAFTS, ignore_errors=True)
            said.append(f"The drafts of {ident} kept in the person's state folder are removed: "
                        + ("its change is closed on the main line." if ident in closed else
                           f"its delivery folder is in neither `{X.INCOMING}/` nor "
                           f"`{X.INTEGRATED}/`."))
        if copy_may_go(state, ident) and ident in closed:
            for name in (COPY, FOLDER_NAME, LAUNCHED):
                (place / name).unlink(missing_ok=True)
            shutil.rmtree(place / FOUND, ignore_errors=True)
            state["tolta"] = date.today().isoformat()
            changed = True
            said.append(f"The copy of the brief of {ident} is removed, with the texts found "
                        f"beside it: its change is closed on the main line, and its delivery "
                        f"folder is in neither `{X.INCOMING}/` nor `{X.INTEGRATED}/`. {place} "
                        "keeps its state alone, with the day.")
        if changed:
            _write_whole(place / STATE, json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    return said


# The exchange as `integrate` reads and writes it, never through a link (4.16.0): the code
# session can write the exchange under the recommended sandbox, and a link there would carry a
# write of `integrate`, which runs with the person's whole access, into the documentation --
# the questions appended to its `CLAUDE.local.md`, the evidence moved into its `.claude/`, its
# `framework.yaml` written. Path by path, with `lstat`, so that it holds on Windows too, where
# `integrate` runs and `O_NOFOLLOW` is not.

def _links_under(top: Path) -> list[Path]:
    """Every link at `top` or under it, at any depth, none followed."""
    try:
        if stat.S_ISLNK(os.lstat(top).st_mode):
            return [top]
    except FileNotFoundError:
        return []
    found, folders = [], [top]
    while folders:
        at = folders.pop()
        try:
            with os.scandir(at) as listed:
                entries = list(listed)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as e:
            # A folder not read could hold a link: nothing is moved on what was not looked at.
            v.refuse(f"{_shown(at)} does not read ({e.strerror or e}): `integrate` looks at every "
                     "name in the exchange before it moves one. Nothing is moved.")
        for e in entries:
            if e.is_symlink():
                found.append(Path(e.path))
            elif e.is_dir(follow_symlinks=False):
                folders.append(Path(e.path))
    return sorted(found)


def _link_said(path: Path) -> str:
    try:
        return f"{_shown(path)} is a link, to {_shown(os.readlink(path))}"
    except OSError:
        return f"{_shown(path)} is a link"


def _links_said(links: list[Path]) -> str:
    return ("; ".join(_link_said(p) for p in links) + ". `integrate` follows no link in the "
            "exchange, which the code session can write: through one it would write or move a "
            "file outside the exchange. Look at each, remove it -- the link alone, its target as "
            "it was --, and integrate again. Nothing is moved.")


def _unlinked(path: Path) -> int | None:
    """The mode of `path` as it stands, `None` where nothing is there; `Unsafe` on a link."""
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(mode):
        raise Unsafe(_link_said(path))
    return mode


def _read_unfollowed(path: Path) -> str | None:
    """A file of the exchange, opened without following a link and without blocking on a fifo:
    its text, `None` where it is missing or no file; `Unsafe` on a link."""
    mode = _unlinked(path)
    if mode is None or not stat.S_ISREG(mode):
        return None
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
                     | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        _unlinked(path)
        return None
    with open(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None
        return f.read().decode("utf-8", errors="replace")


def _write_unfollowed(path: Path, text: str) -> None:
    """A file of the exchange written whole, never through a link: `Unsafe` on one, or on
    anything else standing there that is no file."""
    mode = _unlinked(path)
    if mode is not None and not stat.S_ISREG(mode):
        raise Unsafe(f"{path} is not a file")
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC
                     | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0), 0o644)
    except OSError:
        _unlinked(path)                    # a link put there meanwhile
        raise
    with open(fd, "w", encoding="utf-8") as f:
        f.write(text)


def _folders_to(top: Path, folder: Path) -> None:
    """`folder`, under `top`, made one name at a time, none a link: `Unsafe` on one."""
    at = top
    for name in folder.relative_to(top).parts:
        at = at / name
        mode = _unlinked(at)
        if mode is None:
            at.mkdir()
        elif not stat.S_ISDIR(mode):
            raise Unsafe(f"{_shown(at)} is not a folder")


def _join_into(folder: Path, target: Path, block: int) -> None:
    """A second integration into the folder of the first: a part delivered again takes the
    place of the one with its name -- the one before stays reachable from the commit of the
    block before, which says where it went --, and `evidenze/` and `sessioni/` add up, a file
    whose name is taken getting the number of its block. What the sessions wrote about the work
    no commit keeps, so it adds up too: the rows of `risorse.md` the first launch listed, the
    entries of `domande.md`. The brief and the launch file of the new launch already carry what
    came before them. Every name is looked at as it stands before it is read, written or moved,
    and a link -- one put there after `integrate` looked for them -- raises `Unsafe` (4.16.0)."""
    for name in sorted(os.listdir(folder)):
        entry, dest = folder / name, target / name
        mode, there = _unlinked(entry), _unlinked(dest)
        if mode is None:
            continue
        if name in (X.RESOURCES, X.QUESTIONS) and stat.S_ISREG(mode) \
                and there is not None and stat.S_ISREG(there):
            old, new = _read_unfollowed(dest) or "", _read_unfollowed(entry) or ""
            if name == X.RESOURCES:
                known = {line.strip() for line in old.splitlines()}
                added = [line for line in new.splitlines() if line.strip().startswith("|")
                         and line.strip() not in known]
                text = old.rstrip("\n") + ("\n" + "\n".join(added) if added else "") + "\n"
            else:
                text = old.rstrip("\n") + "\n\n" + new.lstrip("\n")
            _write_unfollowed(dest, text)
            os.unlink(entry)
            continue
        if stat.S_ISDIR(mode) and there is not None and stat.S_ISDIR(there):
            files = []
            for at, dirs, names in os.walk(entry):
                for d in dirs:
                    _unlinked(Path(at) / d)
                files += [Path(at) / n for n in names]
            for f in sorted(files):
                if not stat.S_ISREG(_unlinked(f) or 0):
                    continue
                to = dest / f.relative_to(entry)
                _folders_to(dest, to.parent)
                if _unlinked(to) is not None:
                    to = to.with_name(f"{to.stem}.{block}{to.suffix}")
                    _unlinked(to)
                shutil.move(str(f), str(to))
            shutil.rmtree(entry)
            continue
        if there is not None:
            if stat.S_ISDIR(there):
                shutil.rmtree(dest)
            else:
                os.unlink(dest)
        _unlinked(entry)
        shutil.move(str(entry), str(dest))
    folder.rmdir()


def _plain(value: str) -> str:
    """A key or a place of the first block of `INTEGRATO`, as written where YAML reads it back
    the same, quoted otherwise. Read back by the Python reader alone (4.22.1), not `v.read_yaml`:
    how a value is written turns on this reading, and it stays the reading it was."""
    try:
        if v.yaml.safe_load(f"x: {value}") == {"x": value}:
            return value
    except v.yaml.YAMLError:
        pass
    return json.dumps(value, ensure_ascii=False)


def _blocks_text(blocks: list[dict]) -> str:
    """`INTEGRATO` as a list of blocks, one per integration, every string quoted: a commit of
    digits and one `e` would read as a number, and a place with `: ` in it as a mapping."""
    def q(value) -> str:
        return json.dumps(value.isoformat() if isinstance(value, date) else str(value),
                          ensure_ascii=False)
    out = []
    for b in blocks:
        out.append(f"- commit: {q(b.get('commit'))}")
        out.append(f"  date: {b.get('date').isoformat() if isinstance(b.get('date'), date) else b.get('date')}")
        parts = b.get("parts") or {}
        out.append("  parts:" + ("" if parts else " {}"))
        out += [f"    {q(k)}: {q(where)}" for k, where in parts.items()]
    return "\n".join(out) + "\n"


def _close_launch(target: Path) -> None:
    """The launch file goes with the folder, and says the launch closed (R-2). Read and written
    never through a link: `Unsafe` on one (4.16.0)."""
    path = target / X.LAUNCH
    try:
        data = json.loads(_read_unfollowed(path) or "null")
    except (OSError, ValueError, RecursionError):
        return
    if isinstance(data, dict):
        data.update(stato="chiuso", chiuso=_now())
        _write_unfollowed(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def draft(root: Path, path: Path, shown: str, args) -> int:
    """`draft <ID>`, from 4.20.0: the drafts of the documentation session kept out of its
    scratchpad, which a restart empties -- a brief before the end of its review, the person's
    answers to it --, in the person's state folder, beside the brief reviewed (`DRAFTS`). `--save
    <file>` copies a file of the session there, under its name, held as `--brief` is held: never
    one in the exchange, in an `allowed_dirs` the launch grants, in a code repository beside the
    documentation, nor a text found different from a copy. `--list` says them. `--restore <file>`
    writes one back -- `--name`, or the file's name -- to a file of the session that is not there,
    or holds the same text, inside the temporary folder, where a session's scratchpad is: never in
    the exchange, which the code session writes, nor in the state folder or in a repository, nor
    anywhere outside the temporary folder -- this command is run through the shell, where no
    guard of the plugin reads the path, so it confines itself. Written by this command, never by
    the model; nothing is written anywhere else."""
    code = Code(root, path, shown, args.ident)
    if args.list:
        kept = code.drafts()
        if args.json:
            print(json.dumps({"element": args.ident, "folder": str(code.place / DRAFTS),
                              "drafts": [{"name": f.name, "bytes": f.stat().st_size,
                                          "saved": datetime.fromtimestamp(
                                              f.stat().st_mtime).astimezone().isoformat(
                                              timespec="seconds")} for f in kept]},
                             indent=2, ensure_ascii=False))
            return 0
        if not kept:
            print(f"{args.ident}: no draft kept in the person's state folder.")
            return 0
        print(f"{args.ident}: {len(kept)} draft(s) kept in {code.place / DRAFTS}:")
        for f in kept:
            when = datetime.fromtimestamp(f.stat().st_mtime).astimezone().strftime(
                "%Y-%m-%d %H:%M")
            print(f"  {f.name}  {f.stat().st_size} bytes, saved {when}")
        return 0
    if args.save is not None:
        name = args.save.name
        if not DRAFT_NAME.fullmatch(name):
            v.refuse(f"--save {args.save}: its name, {name!r}, is not one a draft is kept under -- "
                     "letters, digits, `.`, `_` and `-`, starting with a letter or a digit. "
                     "Nothing was kept.")
        text = code.check_brief_file(args.save, "--save")
        kept = code.keep_draft(name, text)
        print(f"{args.ident}: the draft {name} is kept in {kept}, in the person's state folder, "
              "out of the scratchpad a restart empties: `draft "
              f"{args.ident} --restore <file>` writes it back. Nothing else was written.")
        return 0
    name = args.name or args.restore.name
    if not DRAFT_NAME.fullmatch(name):
        v.refuse(f"--restore: {name!r} is not the name of a draft. `draft {args.ident} --list` "
                 "says those kept. Nothing was written.")
    source = code.place / DRAFTS / name
    if source not in code.drafts():
        v.refuse(f"--restore: no draft {name} is kept for {args.ident}. `draft {args.ident} "
                 "--list` says those kept; `--name` names one whose name is not the file's. "
                 "Nothing was written.")
    code.check_brief_file(args.restore, "--restore", read=False)
    target = Path(os.path.realpath(args.restore.expanduser()))
    state = Path(os.path.realpath(state_folder()))
    if target == state or state in target.parents:
        v.refuse(f"--restore {args.restore}: it is in the person's state folder, which this "
                 "command writes. A draft goes back to a file of the documentation session, its "
                 "scratchpad. Nothing was written.")
    temp = Path(os.path.realpath(tempfile.gettempdir()))
    if temp not in target.parents:
        v.refuse(f"--restore {args.restore}: it is outside the temporary folder, {temp}, where a "
                 "session's scratchpad is. A draft goes back there and nowhere else. Nothing was "
                 "written.")
    repo = next((f for f in target.parents if (f / ".git").exists()), None)
    if repo is not None:
        v.refuse(f"--restore {args.restore}: it is in {repo}, a repository. A draft goes back to a "
                 "file of the documentation session, its scratchpad, outside every repository. "
                 "Nothing was written.")
    if not target.parent.is_dir():
        v.refuse(f"--restore {args.restore}: {target.parent} is not a folder here. Nothing was "
                 "written.")
    text = source.read_text(encoding="utf-8")
    if os.path.lexists(target):
        try:
            same = not target.is_symlink() and target.is_file() \
                and target.read_text(encoding="utf-8") == text
        except (OSError, UnicodeDecodeError):
            same = False
        if not same:
            v.refuse(f"--restore {args.restore}: a file is there, not the draft: nothing is "
                     "written over it. Give a path that is free. Nothing was written.")
        print(f"{args.ident}: {target} holds the draft {name} already. Nothing was written.")
        return 0
    _write_whole(target, text)
    print(f"{args.ident}: the draft {name} is written back to {target}, from {source}.")
    return 0


def main() -> int:
    _HELD.clear()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    # What it does, writes and leaves next, in `--help` (4.20.0): at most ten lines.
    ap = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter,
                                 description="""\
With no command: what waits in the exchange between sessions, and for how long; it moves nothing.
integrate <ID>: closes an element the documentation integrated and committed, its folder moved
from in-arrivo/ to integrati/. code <ID>: the code session of a change, one form a call -- --brief
alone keeps the reviewed brief, --repo prepares, then --launch, --resume, --status. draft <ID>:
keeps a draft of the session out of its scratchpad: --save <file>, --list, --restore <file>.
Writes: integrate, integrati/<ID>/ with its INTEGRATO; code --repo, the code's worktree on its
branch, the brief and the launch file in the delivery folder; --launch, the session's run; draft
--save, bozze/ in the person's state folder; --restore, the file of the session it names.
Then: commit what integrate moved; after --repo, --launch on the person's yes; at a stop, answer
and --resume; at the delivery, bring it in, then integrate; after a restart, draft --restore.""")
    ap.add_argument("--root", default=".", type=Path,
                    help="the documentation repository, whose .framework/sessions.yaml declares "
                         "the exchange")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("command", nargs="?", choices=["integrate", "code", "draft"],
                    help="integrate: move one element to integrati/ and write its INTEGRATO; "
                         "code: prepare, launch, resume or say the code session of a change; "
                         "draft, from 4.20.0: keep a draft of the session out of its scratchpad, "
                         "in the person's state folder, list them, or write one back")
    ap.add_argument("ident", nargs="?", help="the element, as CHG-021")
    ap.add_argument("--commit", help="with integrate: the commit that integrated it, when it "
                                     "is not HEAD of --root")
    ap.add_argument("--repo", type=Path, help="with code, the first call: the code repository, "
                                              "beside the documentation")
    ap.add_argument("--base", help="with code, the first call: the start of a new branch, and "
                                   "the base it is compared with and joined from, when it is "
                                   "not the start an earlier launch recorded or, for a new "
                                   "branch, the remote's default branch")
    ap.add_argument("--no-chg", dest="no_chg", help='with code, the first call: "hotfix '
                    '<reference>", for a hotfix whose change is not written yet')
    ap.add_argument("--join-base", dest="join_base", nargs="?", const="auto",
                    choices=("auto", "merge", "rebase"),
                    help="with code, the first call, on the person's yes: join the base into "
                         "the branch, where the forge wants it up to date or its merge request "
                         "conflicts with it -- a merge, or, where the code is merged by a "
                         "rebase (`merge_method: rebase` in the additive mode, or `rebase` "
                         "given), the branch re-applied on the base; alone, or `auto`, the way "
                         "`merge_method` says, `merge` or `rebase` the one named")
    ap.add_argument("--launch", action="store_true", help="with code: launch the code session "
                                                          "prepared by the first call")
    ap.add_argument("--resume", action="store_true", help="with code: resume it after a stop")
    ap.add_argument("--allow", type=Path, action="append", default=[],
                    help="with --resume: a file holding the rule approved now, as Claude Code "
                         "writes it, Bash(<the command>); one per line. Granted for the rest of "
                         "the launch")
    ap.add_argument("--reply", type=Path, help="with --resume: a file holding the answer to "
                                                "the code session's question; with --allow too")
    ap.add_argument("--claude", type=Path, help="with --resume, after a stop `account`: another "
                                                "Claude Code's executable -- another account --, "
                                                "with --claude-config, for the rest of the launch")
    ap.add_argument("--claude-config", dest="claude_config", type=Path,
                    help="with --claude: the folder of that Claude Code's settings, its "
                         "CLAUDE_CONFIG_DIR, on which the launch's checks run again")
    ap.add_argument("--status", action="store_true", help="with code: whether it runs, and "
                                                          "where it stopped")
    ap.add_argument("--brief", type=Path, help="with code: the brief, reviewed, in a file of the "
                                               "documentation session's; alone, it is kept until "
                                               "the first call, which with --repo writes it into "
                                               "the delivery folder and keeps its copy")
    ap.add_argument("--save", type=Path, help="with draft: a file of the documentation session, "
                                               "kept under its name")
    ap.add_argument("--restore", type=Path, help="with draft: the file of the session the draft "
                                                  "is written back to, which is not there")
    ap.add_argument("--list", action="store_true", help="with draft: the drafts kept")
    ap.add_argument("--name", help="with draft --restore: the draft's name, where it is not the "
                                   "file's")
    args = ap.parse_args()
    if args.command == "draft":
        if not args.ident:
            ap.error("draft takes the element's identifier")
        if sum([args.save is not None, args.restore is not None, args.list]) != 1:
            ap.error("draft takes one of --save <file>, --restore <file> or --list")
        if args.name and args.restore is None:
            ap.error("--name goes with draft --restore")
    elif args.save is not None or args.restore is not None or args.list or args.name:
        ap.error("--save, --restore, --list and --name go with draft")
    if args.command in ("integrate", "code") and not args.ident:
        ap.error(f"{args.command} takes the element's identifier")
    if args.command is None and (args.ident or args.commit):
        ap.error("an identifier and --commit go with integrate")
    if args.command == "draft" and (args.repo or args.base or args.no_chg or args.join_base
                                    or args.launch or args.resume or args.status or args.allow
                                    or args.reply or args.brief is not None or args.commit
                                    or args.claude is not None):
        ap.error("draft takes --save, --restore, --list and --name alone")
    forms = [bool(args.repo), args.launch, args.resume, args.status]
    keep = args.command == "code" and args.brief is not None and not any(forms)
    if args.command == "code" and sum(forms) != 1 and not keep:
        ap.error("code takes one of --repo (the first call), --launch, --resume, --status, or "
                 "--brief alone (the reviewed brief kept)")
    if args.command != "code" and (any(forms) or args.base or args.no_chg or args.allow
                                   or args.reply or args.join_base or args.brief):
        ap.error("--repo, --base, --no-chg, --join-base, --launch, --resume, --allow, --reply, "
                 "--status and --brief go with code")
    if args.brief is not None and (args.launch or args.resume or args.status):
        ap.error("--brief goes with the first call, --repo, or alone")
    if args.command == "code" and (args.allow or args.reply) and not args.resume:
        ap.error("--allow and --reply go with --resume")
    if args.command == "code" and (args.base or args.no_chg or args.join_base) \
            and not args.repo:
        ap.error("--base, --no-chg and --join-base go with the first call, --repo")
    if (args.claude is None) != (args.claude_config is None) \
            or (args.claude is not None and not (args.command == "code" and args.resume)):
        ap.error("--claude and --claude-config go together, with --resume")
    if args.command == "code" and WINDOWS:
        v.refuse("`code` launches and watches the code session with POSIX process calls, which "
                 "Windows outside WSL does not have: there, asking whether a process runs ends "
                 "it. Run it under WSL, Linux or macOS; nothing is launched.")
    if args.command == "code" and (args.repo or args.launch or args.resume):
        profile = refuse_where_no_launch(os.environ)
        refuse_incomplete_plugin()
        if profile.nome == "codex":
            refuse_where_codex_reviews(os.environ)
    # In Codex every form that writes wants the guard's mark of the session (the plugin's 4.23.0,
    # `hooks/harness.py`): `integrate`, `draft --save` and `--restore`, and every form of `code`
    # but `--status`, which reads -- the copies it would sweep, it leaves (below). The list of the
    # exchange and `draft --list` read.
    if args.command == "integrate" or (args.command == "draft" and not args.list) \
            or (args.command == "code" and not args.status):
        v.refuse_without_guard_mark(f"`exchange.py {args.command}`")

    root = args.root.resolve()
    if not root.is_dir():
        v.refuse(f"{root}: no such directory. `--root` is the documentation repository.")
    project = v.load_project(root)
    shown, path = v.load_exchange(root)  # stops on an `exchange` that is not a place
    if path is None:
        v.refuse(f"{root}: no `exchange` declared in {v.SESSIONS}. Without one, sessions hand "
                 "each other material the way they did before, and there is nothing here to "
                 "list. To declare one, write `exchange: ../_scambio` there, relative to the "
                 "root of the repository.")
    if args.command == "draft":
        return draft(root, path, shown, args)
    if args.command == "code":
        # `--status` in Codex without the guard's mark writes nothing outside the person's state
        # folder (4.23.0): not the removal of the copies, not a run closed from its output, not
        # the brief put back, not the launch file -- each waits for a call that may write, and the
        # status is said all the same. An alarm found is kept in the state, as before.
        reads_only = bool(args.status and v.guard_mark_refusal("`exchange.py code --status`"))
        if reads_only:
            print("In Codex the framework's guard has not run in this session in the last 5 "
                  "minutes (`work.py doctor` says why), and this call reads: a run whose process "
                  "has ended is not closed, a brief that is not its copy is not put back, the "
                  "launch file is not written, and the copies of the briefs nothing will read "
                  "again are not removed by this call. The next call of `code` that writes, once "
                  "the guard has run, does it.", file=sys.stderr)
        else:
            for line in sweep_copies(path, root):
                print(line)
        code = Code(root, path, shown, args.ident)
        if keep:
            if not v.rules_hold(project, CODE_SINCE):
                v.refuse(f"{root} pins {project.get('framework_version')}: the launch of a code "
                         f"session is a {CODE_SINCE} command, and its brief is not kept.")
            kept = code.keep_reviewed(code.check_brief_file(args.brief))
            print(f"{args.ident}: the brief reviewed is kept in {kept}, in the person's state "
                  f"folder, until the first call writes it into {code.folder} and keeps it as "
                  "the copy of the launch. Nothing is prepared or launched.")
            return 0
        if args.repo:
            # Held before any git, the reading of where the brief lies too (4.16.0).
            code.first_call(args.repo)
            given = code.check_brief_file(args.brief) if args.brief is not None else None
            return code.prepare(args.repo, args.base, args.no_chg, args.join_base, given)
        if args.launch:
            return code.start()
        if args.resume:
            return code.resume(args.allow, args.reply,
                               (args.claude, args.claude_config) if args.claude else None)
        return code.status(reads_only)
    if args.command == "integrate":
        registry = v.read_yaml_file(v.REGISTRY)
        config, _ = v.load_config(project)
        arts = v.discover(root, v.load_scan(registry, project), registry, v.Report(config))
        return integrate(root, path, shown, args.ident, args.commit, v.Report(config),
                         X.standing(arts), {a.id: a.rel for a in arts
                                            if a.type == "change-contract"
                                            and isinstance(a.id, str)})
    if not path.is_dir():
        if args.json:
            print(json.dumps({"exchange": str(path), "declared": shown, "present": False},
                             indent=2, ensure_ascii=False))
        else:
            print(f"Exchange: {path} (framework.yaml: {shown}) is not on this machine. Nothing "
                  "waits in it: the first brief written by `cycle` creates it.")
        return 0

    registry = v.read_yaml_file(v.REGISTRY)
    config, _ = v.load_config(project)
    arts = v.discover(root, v.load_scan(registry, project), registry, v.Report(config))
    references = v.ReferenceIndex(arts, registry)
    report = v.Report(config)
    repo = v.Repository.open(root)
    ex = X.read(path, shown, report)
    states = X.standing(arts)

    # As the validator reads it: in the additive mode an integration is committed on a thread's
    # branch, in no history of HEAD from the main checkout until the join, and the work branches
    # of this clone hold it.
    try:
        work = v.load_work(root, v.Report(config)) or {}
    except SystemExit as e:              # `load_work` stops on a file that does not read
        work = {}
        print(f"{e.code} The integrations committed on the work branches are not looked for: "
              "an element integrated on a thread may be listed as not integrated.",
              file=sys.stderr)
    prefix = str(work.get("branch_prefix") or "work/")

    def in_history(sha: str) -> bool:
        r = v._git(["merge-base", "--is-ancestor", sha, "HEAD"], root)
        if r is not None and r.returncode == 0:
            return True
        if work.get("mode") != "additive":
            return False
        held = v._git(["for-each-ref", "--contains", sha, "--format=%(refname)", "refs/heads/",
                       "refs/remotes/"], root)
        names = held.stdout.split() if held is not None and held.returncode == 0 else []
        return any(n.startswith(f"refs/heads/{prefix}")
                   or (n.startswith("refs/remotes/") and n.split("/", 3)[-1].startswith(prefix))
                   for n in names)

    X.check(ex, references.known, states, v.projects_folder(root),
            in_history if repo is not None and repo.has_head else None, report,
            joined=v.rules_hold(project, v.JOINED_SINCE))
    if repo is not None:
        repo.close()
    # The same join `validate.py` makes, on the same pair, for these codes only: the rest of
    # the file is about findings this command does not produce.
    annotations, _, _ = v.load_annotations(root)
    for row in annotations:
        for f in report.findings:
            if (f.code, f.path) == (row["code"], row["path"]):
                f.accepted = {"reason": row["reason"], "clears_when": row["clears_when"]}
    standing = [f for f in report.findings if f.accepted]
    findings = [f for f in report.findings if not f.accepted]

    today = date.today()
    incoming = [e for e in ex.elements if e.stage == X.INCOMING]
    closed = [e for e in incoming if X.closed(states, e.ident)]
    waiting = sorted((e for e in incoming if e not in closed and e.delivered),
                     key=lambda e: (e.oldest or today, e.ident))
    working = [e for e in incoming if e not in closed and not e.delivered]
    # The documentation's to propose only where `EXC004` still reports, below 4.12.0 pinned.
    resources = [] if report.level("EXC004") == v.RETIRED else [
        (e, r) for e in ex.elements if X.closed(states, e.ident)
        for r in e.resources if r.present]

    def row(e) -> dict:
        return {"id": e.ident, "state": X.state(states, e.ident), "delivered": e.delivered,
                "since": e.oldest.isoformat() if e.oldest else None,
                "brief": e.brief.isoformat() if e.brief else None, "path": str(e.path)}

    if args.json:
        print(json.dumps({
            "exchange": str(path), "declared": shown, "present": True,
            "done_in_incoming": [row(e) for e in closed],
            "waiting": [{**row(e), "launch": launch_state(e.path, today)} for e in waiting],
            "at_a_code_session": [{**row(e), "launch": launch_state(e.path, today)}
                                  for e in working],
            "resources_to_remove": [{"id": e.ident, "kind": r.kind, "where": r.shown,
                                     "command": r.shown_command} for e, r in resources],
            "declarations": [{"path": str(p), "since": d.isoformat()}
                             for p, d in ex.declarations],
            "findings": [f.as_json() for f in report.findings],
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"Exchange: {path} (framework.yaml: {shown})")

    def section(title: str, items: list) -> bool:
        if items:
            print(f"\n-- {title} ({len(items)}) " + "-" * 30)
        return bool(items)

    if section("DONE IN THE DOCUMENTS, STILL IN in-arrivo/", closed):
        print("   integrated and not moved, or waiting behind a state that says done")
        for e in closed:
            print(f"   {e.ident:<9} {X.state(states, e.ident):<12} "
                  f"{', '.join(e.delivered) or 'nothing delivered'}"
                  + (f", delivered {ago(e.oldest, today)}" if e.oldest else ""))
    if section("WAITING FOR INTEGRATION", waiting):
        for e in waiting:
            launched = launch_state(e.path, today)
            print(f"   {e.ident:<9} {X.state(states, e.ident):<12} {', '.join(e.delivered)}"
                  + (f", waiting {waited(e.oldest, today)}" if e.oldest else ", all empty")
                  + (f"; {launched}" if launched else ""))
    if section("AT A CODE SESSION: nothing delivered yet", working):
        for e in working:
            what = f"brief written {ago(e.brief, today)}" if e.brief else "no brief"
            launched = launch_state(e.path, today)
            print(f"   {e.ident:<9} {X.state(states, e.ident):<12} {what}"
                  + (f"; {launched}" if launched else ""))
    if section("RESOURCES OF ELEMENTS DONE, TO PROPOSE FOR REMOVAL", resources):
        print("   run each one only on the person's approval, then delete its row")
        for e, r in resources:
            print(f"   {e.ident:<9} {r.kind}: {r.shown}\n             {r.shown_command}")
    if section("CLOSING DECLARATIONS IN sessioni/", ex.declarations):
        print("   removed once what they declare not committed is committed")
        for p, d in ex.declarations:
            print(f"   {p.name}  written {ago(d, today)}")
    if section("FINDINGS", findings):
        for f in findings:
            print(f.line())
    if section("EXAMINED AND LEFT STANDING", standing):
        for f in standing:
            print(f.line())
    if not (closed or waiting or working or resources or ex.declarations or report.findings):
        print("\nNothing waits.")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
