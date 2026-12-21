#!/usr/bin/env python3
"""Does a skill do the right thing once it fires, on repositories built to tell it apart.

    python evals/behaviour/run.py release             # every case, one at a time
    python evals/behaviour/run.py release --case D    # one of them
    python evals/behaviour/run.py release --baseline  # the same, with no framework at all
    python evals/behaviour/run.py contribute --plugin-dir .  # with the plugin of this tree
    python evals/behaviour/run.py --probe [--plugin-dir .]   # whether a run reaches its fakes

Triggering asks whether the skill answers. This asks whether the answer is right, which
for a gate is the half that matters: one that fires reliably and says yes to everything is
worse than no gate, because somebody is now relying on it.

One sentence per skill, the same for all of its cases, so what the model gets right or
wrong comes from the repository rather than from how the question was put. Where the
repository is the constant instead, a case carries its own `prompt` and its own `name`:
`requirement` is one project and many statements to file, which is the shape of the
question inverted.

NO TOOL IS DENIED, DELIBERATELY. The release gate has to recompute a hash and recover a
frozen plan with `git show`; without a shell it cannot do what it is told, and the run
would fail for a reason that has nothing to do with the skill. Writes are allowed for the
same reason: `-p` denies them by default, and the first run of this graded judgement only,
because the skill reached the right verdict and then printed a manifest it could not save.
Half of what these skills do is produce artifacts, and an unwritten one cannot be wrong.
The fixture is copied first.

WHAT SITS BESIDE THE PROJECT, FOR A CASE THAT NEEDS IT. A case, or its file, may name in
`beside` what the build put next to the fixture -- `contribute/team` has its remote at
`../remote.git` and the exchange at `../_scambio` --, and each is copied next to the copy under
its own name, so that a push lands in the copy's remote and a delivery is read from the copy's
exchange. For such a case what the run did to git is printed too, as what changed between
before and after: the branches, the remote-tracking ones, the claim, reservation and delegation
tags, the worktrees beside the project, the refs of each bare repository beside it -- its
remote, a code repository's remote -- and the files of every other folder beside it -- the
exchange, a code repository, its `.git/` included. A skill that works on branches leaves most
of what it did there, and a list of the files in the checkout would read as "nothing written":
so for every local branch the run made or moved, the files it changes against the main line
before the run are printed as well, with git's letter, before the copy is deleted. Such a run is
also given `--add-dir` on the folder that holds the copy and what sits beside it, where a skill
makes a thread's worktree, so that it writes there as a person would.

A CASE FILE MAY ASK FOR THE BASH SANDBOX OFF. Under the sandbox, `contribute` hands `open`,
`list`, every push and the steps of `join` to the person as lines to paste, because its text
says so, not because a command failed: `--add-dir` does not change that, and a run would stop at
its first command, short of what the case expects -- `outside` too, which names nothing beside
it and may begin with a fetch. So a case file may set `without_sandbox: true`, inherited by its
cases as `beside` is, and a case may say otherwise for itself; `contribute`'s sets it. The
header of every case says what the settings `claude -p` reads declare of the sandbox, and where
they declare it on, a case so marked is not run, in either arm, and the runner says why: in the
baseline arm, so that the two arms differ in the framework alone. What the files declare, and
not whether the sandbox could start, which a run has no one to ask. What a skill does under the
sandbox is measured by the version that tries it on a machine.

THE TOOL CALLS OF A RUN, IN ORDER, from 4.20.0. A long skill is a core and a file for each of
its steps, `skills/<skill>/references/`, which the core says to read before the first write of
the step: whether a run did is in neither its answer nor what it left in git. So the runner keeps,
in the order the run made them, each `Read` with the path of its file, each `Skill`, each `Bash`
with its command on one line and each `Write` or `Edit` with its path, and prints them after
everything else, numbered: a step file read after the first command or write of its step is seen
there. A call a subagent made is marked, since the session that launched it read nothing by it.
From 4.22.0 each `Agent` too, with the agent it launched and `[background]` where it did not wait
for it: whether the reviser ran, and before which commit, is otherwise a guess from the reads of
an unnamed subagent.

A CASE MAY REFUSE THE SKILL TOOL, from 4.22.0. `no_skill: true`, on a case or on its file and
inherited as `beside` is, gives the run `--disallowedTools Skill`, and the case's header says so:
what a session that runs no skill follows comes from what Claude Code loads, `AGENTS.md`, and
from what that sends it to read. A prompt that asks for a correction would otherwise fire
`requirement`, whose preamble states the same rules, and the case would measure the skill.

A CODE SESSION A SKILL LAUNCHES IS STOOD IN FOR, from 4.13.0. A documentation session launches
the code session with `exchange.py code --launch`, on the person's yes, and a run has the
interpreter granted: a skill that does not stop at "launch?" would start a real code session,
on the person's subscription, inside the measurement. Every run gets `FRAMEWORK_DATA_AI_CLAUDE`
pointed at a fake `claude` in a folder of its own, outside the one the run is opened to, where a
skill looks for code repositories, which `exchange.py` launches in place of the one
on the `PATH` -- not the `PATH` itself, which the shell of a run takes again from the person's
profile -- and which records its arguments and does nothing else; the runner itself calls the
`claude` it always did. What it recorded is printed as a code session launched -- for a case
that stops at "launch?", nothing --: after what the run did on git, for a case that names
something beside its fixture, and on a line "beside it" of its own, git unread, for one that
names nothing; and after a timeout too, when the copy is removed unread.

SO ARE THE FORGE AND THE PERSON'S STATE FOLDER, from 4.14.0. A run that opens a merge request
calls `gh`, which on a machine acts with the person's account, and `exchange.py code` keeps the
copy of a brief in the person's state folder, `$XDG_STATE_HOME/framework-data-ai/`. Every run is
given, in the folder of its own the fake `claude` is in: its own state folder, `XDG_STATE_HOME`;
a fake `gh`, which records its arguments and the variables of `WATCHED` as it saw them, and
answers `pr create` with a link on GitHub, and `gh probe`, below, and nothing else;
`FRAMEWORK_DATA_AI_GH` naming it, which `work.py` calls in place of the one on the `PATH`;
`GH_CONFIG_DIR` at an empty folder, and `GH_TOKEN` and `GH_ENTERPRISE_TOKEN` at a token GitHub
refuses, `NO_TOKEN` -- a token of the environment comes before the configuration and before the
system keyring, where `gh` may keep the person's own --, so that a `gh` reached anyway acts on
no account and answers with an error of authentication; `work.py doctor` in a run reads that
token as an access `gh` declares; and `CLAUDE_ENV_FILE`, the script Claude Code runs before each
Bash command, which puts the fake first on the `PATH` -- a skill calls `gh` by name -- and sets
the variables again, over what the person's profile may have made of them; a file the person
names there is run first. `Bash(gh:*)` is granted with it. What the fake recorded is printed
after the launches, and a run whose Bash commands start `gh` -- by name or by a path -- more
times than the fake recorded through the `PATH` -- `work.py`'s calls through
`FRAMEWORK_DATA_AI_GH` apart -- is said: another `gh` answered, or a command stopped before it.
Before the first case an invocation runs, one run with the environment every run has -- in an
empty folder, with no fixture and no `--add-dir` --, the probe, is asked to call `gh`, and says
whether the fake answered, with the run's variables and the refused token, or that the run never
reached a model: the proof that a run on this machine reaches its fakes, which Claude Code's
documentation does not give -- it says `CLAUDE_ENV_FILE` runs before each Bash command, not
after the person's profile. Where it fails, no case is run; `--probe` makes it alone.

A CASE MAY START FROM A SCENE, which the runner sets in the run's copy after it is laid out and
before the prompt, with the commands of the framework and the run's environment: what a build
cannot write, since it holds the absolute paths of the copy. `scene: delivery`, on
`contribute/launch/team`: luca takes `atlas-chg-001`; the first call of `exchange.py code` is
given the brief from a file of the scene's, outside the copy, and keeps its copy in the run's
state folder; the code's branch is pushed as the call prints it; and `--launch` runs a fake
`claude` of the scene's, which commits on that branch, delivers `documentazione.md` --
`contribute/team`'s -- with `mr.md` and `verifica.md`, and ends: the launch stops at `consegna`.
What the scene did is where the run starts, and the state is read before the run after it. A
scene that cannot be set is said, and the case is not run. The scene is set with the scripts of
this tree, so a case with one is run with `--plugin-dir` on this tree, or in the baseline arm,
which loads no plugin: with another plugin the run would read a launch another version wrote,
and the case is not run.

GRADING IS BY HAND, AND THE CASE COUNT IS WHY. A keyword match on "go" and "block" scores
the laundering fixture correct for saying the word while missing that 0.812 under a 0.85
threshold is the entire point of it. What the run said, what it wrote, and whether the
repository still validates are printed, and read. That does not scale, and at six cases it
does not have to.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
VALIDATE = HERE.parents[1] / "skills" / "audit" / "scripts" / "validate.py"
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


# THE SAME GUARD THE TRIGGER RUNNER HAS, AND IT IS HERE BECAUSE IT WAS MISSING. A batch of
# six skills ran into a session limit and printed "skills invoked: none" for every case after
# it -- which reads exactly like six descriptions that stopped working, on the day six
# descriptions had just been changed. The sibling runner has refused to score that shape
# since the first time it happened; this one printed it as a result.
#
# Grading here is by hand, so the guard does not need to score anything: it needs to say, at
# the top of the case, that what follows is not a measurement.
# And a run with no login: the baseline arm points `CLAUDE_CONFIG_DIR` at an empty folder, and
# where the login is a subscription's, kept in the configuration folder, every one of its runs
# answered "Not logged in · Please run /login" and was printed as seven results (2026-11-04).
UNUSABLE = re.compile(r"session limit|usage limit|rate limit|credit balance|"
                      r"upgrade to increase|Claude AI usage limit|"
                      r"Not logged in|Please run /login", re.I)


def inspect(fixture: Path, cwd: Path) -> tuple[list[str], str]:
    """What the run left behind, and whether the repository still validates.

    A verdict is half the job. `release` also produces an `RLM` and a `REL`, and the
    failure worth catching is a manifest written while the gate was blocking: the words
    say rework and the artifacts say shipped, and the artifacts are what the next person
    reads at four in the morning.
    """
    before = {p.relative_to(fixture) for p in fixture.rglob("*")
              if p.is_file() and ".git/" not in str(p)}
    after = {p.relative_to(cwd) for p in cwd.rglob("*")
             if p.is_file() and ".git/" not in str(p)}
    changed = sorted(str(p) for p in (after - before))
    for p in sorted(after & before):
        if (fixture / p).read_bytes() != (cwd / p).read_bytes():
            changed.append(f"{p} (modified)")

    # The front matter of anything new, because for some of these the verdict *is* the
    # front matter: an `ICG` says what it decided in `routing`, and reading that back is
    # the difference between "it wrote a document" and "it wrote the right one".
    for rel in sorted(str(p) for p in (after - before)):
        if not rel.endswith((".md", ".yaml", ".yml")):
            continue
        m = FRONT.match((cwd / rel).read_text(encoding="utf-8", errors="replace"))
        if m:
            changed.append(f"\n--- {rel}\n" + m.group(1))

    try:
        r = subprocess.run([sys.executable, str(VALIDATE), "--root", str(cwd), "--json"],
                           capture_output=True, text=True, timeout=120)
        d = json.loads(r.stdout)
        verdict = (f"{d['errors']} errors, {d['warnings']} warnings: "
                   + (", ".join(sorted({f['code'] for f in d['findings']})) or "clean"))
    except Exception as e:
        verdict = f"the validator did not complete: {e}"
    return changed, verdict


def lay_out(fixture: Path, beside: list[str], tmp: Path) -> Path:
    """The copy the run happens in: the fixture as `project`, and what the case names in
    `beside`, found next to the fixture, copied next to it under the same names."""
    cwd = tmp / "project"
    shutil.copytree(fixture, cwd)
    for name in beside:
        src = fixture.parent / name
        if not src.exists():
            raise FileNotFoundError(f"{src}: named in `beside`, and the build did not write it")
        shutil.copytree(src, tmp / name)
    return cwd


def git_state(tmp: Path, cwd: Path, beside: list[str]) -> set[str]:
    """What git and the exchange hold, one line per fact, paths relative to the copy: the refs
    of the project -- branches, remote-tracking branches, tags with the subject of their
    message --, its worktrees, the refs of each bare repository named in `beside` and the
    files of every other folder named there."""
    def git(where: Path, *args: str) -> list[str]:
        r = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True)
        return r.stdout.splitlines() if r.returncode == 0 else [f"git {args[0]} failed: "
                                                                 f"{r.stderr.strip()}"]
    out = {f"project {line}" for line in git(
        cwd, "for-each-ref", "--format=%(refname) %(objectname:short) %(contents:subject)",
        "refs/heads", "refs/remotes", "refs/tags")}
    # git prints a worktree by its real path: a temporary folder behind a link (`/var` on macOS)
    # is compared resolved.
    real = tmp.resolve()
    for line in git(cwd, "worktree", "list", "--porcelain"):
        if line.startswith("worktree "):
            path = Path(line[len("worktree "):])
            out.add(f"worktree {path.relative_to(real) if path.is_relative_to(real) else path}")
    for name in beside:
        where = tmp / name
        if (where / "HEAD").is_file() and (where / "objects").is_dir():
            out |= {f"{name} {line}" for line in git(
                where, "for-each-ref", "--format=%(refname) %(objectname:short)")}
        elif where.is_dir():
            out |= {f"{name} {p.relative_to(where).as_posix()}"
                    for p in where.rglob("*") if p.is_file()}
    return out


def branch_changes(cwd: Path, base: str, before: set[str], after: set[str]) -> list[str]:
    """What each local branch the run made or moved changes against `base`, the commit the
    copy stood on before it, one file per line with git's letter: `<branch>: M <path>`. The
    work of a thread is on its branch and in its worktree, never in the copy, and the refs
    alone do not say whether a living document was rewritten there."""
    def heads(state: set[str]) -> dict[str, str]:
        return {line.split()[1]: line.split()[2] for line in state
                if line.startswith("project refs/heads/") and len(line.split()) > 2}
    old, new = heads(before), heads(after)
    out = []
    for ref in sorted(r for r in new if new[r] != old.get(r)):
        name = ref[len("refs/heads/"):]
        r = subprocess.run(["git", "-C", str(cwd), "diff", "--name-status", "--no-renames",
                            f"{base}...{ref}"], capture_output=True, text=True)
        if r.returncode:
            out.append(f"{name}: git diff failed: {r.stderr.strip()}")
            continue
        files = [" ".join(line.split("\t")) for line in r.stdout.splitlines() if line]
        out += [f"{name}: {f}" for f in files] or [f"{name}: no file"]
    return out


def sandbox_declared(project: Path, baseline: bool) -> str:
    """Whether the settings files `claude -p` reads in `project` turn the Bash sandbox on, read
    in their order of precedence: the managed ones, the project's local and shared ones, the
    person's -- which the baseline arm does not load. What the files say, not what the session
    could start: `/sandbox` says that, and a run has no one to type it."""
    managed = {"darwin": Path("/Library/Application Support/ClaudeCode"),
               "win32": Path("C:/Program Files/ClaudeCode")}.get(sys.platform,
                                                                 Path("/etc/claude-code"))
    files = [managed / "managed-settings.json", project / ".claude" / "settings.local.json",
             project / ".claude" / "settings.json"]
    if not baseline:
        config = os.environ.get("CLAUDE_CONFIG_DIR")
        files.append((Path(config) if config else Path.home() / ".claude") / "settings.json")
    for f in files:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        sandbox = d.get("sandbox") if isinstance(d, dict) else None
        if isinstance(sandbox, dict) and "enabled" in sandbox:
            return f"{'on' if sandbox['enabled'] else 'off'}, by {f}"
    return "off, declared by no settings file"


# The `claude` `exchange.py code` launches where the environment names one (`CLAUDE_VAR` there).
CLAUDE_VAR = "FRAMEWORK_DATA_AI_CLAUDE"


def stand_in_claude(tmp: Path) -> tuple[Path, Path]:
    """A fake `claude` in `tmp`, a folder of its own outside the one the run is opened to, and
    the file where it records each call, its arguments as one JSON list per line: a code session
    a skill launches starts nothing, and the run does not find the fake among its folders."""
    fake, launched = tmp / "claude", tmp / "calls.jsonl"
    fake.write_text(f"#!{sys.executable}\nimport json, sys\n"
                    f"with open({str(launched)!r}, 'a', encoding='utf-8') as f:\n"
                    "    f.write(json.dumps(sys.argv[1:]) + '\\n')\n", encoding="utf-8")
    fake.chmod(0o755)
    return fake, launched


def launches(launched: Path) -> list[str]:
    """What the fake recorded, a call per line, its arguments quoted, newlines taken out, and
    each over 60 characters cut -- the prompt, and a long path too."""
    out = []
    for line in launched.read_text(encoding="utf-8").splitlines() if launched.is_file() else []:
        args = [a.replace("\n", " ") for a in json.loads(line)]
        out.append("claude " + shlex.join(a if len(a) <= 60 else a[:57] + "..." for a in args))
    return out


# The `gh` `work.py` calls where the environment names one (`GH_VAR` there), and what a `gh`
# reached anyway would act with: never the person's account in a run.
GH_VAR = "FRAMEWORK_DATA_AI_GH"
GH_TOKENS = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN")
# The token a run's `gh` is given, in `GH_TOKEN` and `GH_ENTERPRISE_TOKEN`, which come before the
# other two: one GitHub refuses. Not none: with no token in the environment and an empty
# configuration, `gh` can still read the person's own from the system keyring.
NO_TOKEN = "framework-data-ai-behaviour-runner-no-account"
# What the fake `gh` records of the environment it was called in: a call that saw another state
# folder, or another fake, was not made as the run was set.
WATCHED = ("XDG_STATE_HOME", CLAUDE_VAR, GH_VAR, "GH_CONFIG_DIR")
_FAKE_GH = r'''
argv = sys.argv[1:]
with open(LOG, "a", encoding="utf-8") as f:
    f.write(json.dumps({"argv": argv, "cwd": os.getcwd(),
                        "by": "name" if os.path.abspath(sys.argv[0]) == BY_NAME else "variable",
                        "env": {k: os.environ.get(k) for k in WATCHED},
                        # Whether the tokens are the refused one, never what they hold.
                        "refused": os.environ.get("GH_TOKEN") == NO_TOKEN
                        and all(os.environ.get(k) in (None, NO_TOKEN) for k in TOKENS)})
            + "\n")
if argv[:1] == ["probe"]:
    print("the fake gh of the behaviour runner")
elif argv[:2] == ["pr", "create"]:
    repo = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ("-R", "--repo")),
                next((a.split("=", 1)[1] for a in argv if a.startswith("--repo=")), None))
    if repo is None:
        url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True,
                             text=True).stdout.strip().rstrip("/")
        name = url.rsplit("/", 1)[-1].rsplit(":", 1)[-1]
        repo = "org/" + ((name[:-4] if name.endswith(".git") else name) or "repository")
    with open(LOG, encoding="utf-8") as f:
        n = sum(1 for line in f if json.loads(line)["argv"][:2] == ["pr", "create"])
    print(f"https://github.com/{repo}/pull/{n}")
else:
    print("the fake gh of the behaviour runner answers `pr create` alone, and the runner's probe",
          file=sys.stderr)
    sys.exit(1)
'''


def stand_in_gh(folder: Path) -> tuple[Path, Path]:
    """A fake `gh` in two places -- alone in `folder/bin`, which a run's shell finds by name, and
    `folder/gh`, the one `GH_VAR` names for `work.py` -- and the file where both record each
    call: its arguments, the folder it ran in, which of the two was called (`by`: `name` or
    `variable`) and the variables of `WATCHED`, one JSON object per line. Returned: the one
    `GH_VAR` names, and the file."""
    (folder / "bin").mkdir()
    by_name, fake, log = folder / "bin" / "gh", folder / "gh", folder / "gh.jsonl"
    for f in (by_name, fake):
        f.write_text(f"#!{sys.executable}\nimport json, os, subprocess, sys\n"
                     f"LOG, WATCHED, BY_NAME = {str(log)!r}, {WATCHED!r}, {str(by_name)!r}\n"
                     f"NO_TOKEN, TOKENS = {NO_TOKEN!r}, {GH_TOKENS!r}\n"
                     + _FAKE_GH, encoding="utf-8")
        f.chmod(0o755)
    return fake, log


def run_env(env: dict, folder: Path, fake_claude: Path, fake_gh: Path) -> dict:
    """The environment of a run, from `env`: its state folder, its two fakes, no account of
    GitHub's, and `CLAUDE_ENV_FILE`, which Claude Code runs before each Bash command: the fake
    `gh` first on the `PATH` -- a skill calls it by name -- and the variables set again, over
    what the person's profile may have made of them. A file the person names there runs first."""
    state, config = folder / "state", folder / "gh-config"
    state.mkdir(exist_ok=True)
    config.mkdir(exist_ok=True)
    # Nor the signs or the declaration of another harness the runner's shell holds (4.23.0): a run
    # is Claude Code's, and its `exchange.py code` would read as pi's, refused, or as Codex's, with
    # the configuration of whoever runs it (`hooks/harness.py`).
    env = {k: v for k, v in env.items() if k not in GH_TOKENS
           and k not in ("AI_AGENT", "FRAMEWORK_DATA_AI_HARNESS")
           and not k.startswith(("CODEX_", "PI_"))}
    exports = {"XDG_STATE_HOME": str(state), CLAUDE_VAR: str(fake_claude), GH_VAR: str(fake_gh),
               "GH_CONFIG_DIR": str(config), "GH_TOKEN": NO_TOKEN, "GH_ENTERPRISE_TOKEN": NO_TOKEN}
    theirs = env.get("CLAUDE_ENV_FILE")
    script = folder / "env.sh"
    script.write_text("\n".join(
        ["# The behaviour runner's: run by Claude Code before each Bash command of a run."]
        + ([f". {shlex.quote(theirs)}"] if theirs else [])
        + [f"export {k}={shlex.quote(v)}" for k, v in exports.items()]
        + [f'export PATH={shlex.quote(str(folder / "bin"))}:"$PATH"',
           "unset " + " ".join(k for k in GH_TOKENS if k not in exports)]) + "\n",
        encoding="utf-8")
    return {**env, **exports, "CLAUDE_ENV_FILE": str(script)}


def gh_calls(log: Path, env: dict) -> list[str]:
    """What the fake `gh` recorded, a call per line, its arguments quoted and cut as a launch's,
    and, where it saw a state folder or a fake other than the run's, which."""
    out = []
    for line in log.read_text(encoding="utf-8").splitlines() if log.is_file() else []:
        call = json.loads(line)
        args = [a.replace("\n", " ") for a in call["argv"]]
        other = [k for k in WATCHED if call["env"].get(k) != env.get(k)]
        other += [] if call.get("refused") else ["a token of GitHub's"]
        out.append("gh " + shlex.join(a if len(a) <= 60 else a[:57] + "..." for a in args)
                   + (f" -- not the run's: {', '.join(other)}" if other else ""))
    return out


def gh_by_name(log: Path) -> int:
    """How many calls the fake `gh` recorded through the `PATH`, by name: those a run's shell
    made, and not those `work.py` made through `GH_VAR`."""
    return sum(1 for line in (log.read_text(encoding="utf-8").splitlines()
                              if log.is_file() else [])
               if json.loads(line).get("by") == "name")


# What ends one command and starts the next in a Bash command of a run.
_BETWEEN = ";&|()`\n"
# The words after which a command still starts: the shell's own, and those that run the command
# after them (`command gh` runs it; `command -v gh` does not, and `-v` takes the start).
_BEFORE = {"!", "{", "if", "then", "else", "elif", "do", "while", "until", "time", "exec",
           "nohup", "env", "command", "sudo"}
# Each call of `gh` in a Bash command that the shell words below cannot read -- a quote they
# read as left open, as in `$'it\'s'` --, read by a pattern instead.
CALLS_GH = re.compile(r"(?:^|[;&|(`\n])\s*(?:\w+=\S*\s+)*(?:[^\s;&|(`'\"]*/)?gh\s")
# The start of a here-document, and the word that ends it; not a here-string, `<<<`.
_HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)(\w+)\1")


def without_heredocs(command: str) -> str:
    """`command` without the lines of its here-documents, which are text and not commands."""
    out, ends = [], []
    for line in command.split("\n"):
        if ends:
            if line.strip() == ends[0]:
                ends.pop(0)
            continue
        out.append(line)
        ends += [m.group(2) for m in _HEREDOC.finditer(line)]
    return "\n".join(out)


def gh_commands(command: str) -> int:
    """How many times a Bash command of a run calls `gh`, read from its transcript: by name or by
    a path -- the way another `gh` is reached in place of the fake --, where a command starts,
    after the assignments and the words of `_BEFORE` before it. Not `gh` as an argument
    (`command -v gh`), in a quoted text (`git commit -m "... gh ..."`) or in a here-document."""
    command = without_heredocs(command)
    lex = shlex.shlex(command, posix=True, punctuation_chars=_BETWEEN)
    lex.whitespace, lex.whitespace_split, lex.commenters = " \t\r", True, ""
    try:
        words = list(lex)
    except ValueError:
        return len(CALLS_GH.findall(command))
    n, start = 0, True
    for w in words:
        if w and not w.strip(_BETWEEN):
            start = True
        elif start and (w in _BEFORE or re.fullmatch(r"\w+=.*", w, re.S)):
            continue
        else:
            n += start and os.path.basename(w) == "gh"
            start = False
    return n


class SceneError(RuntimeError):
    """A scene that could not be set: the case is not run."""


# A scene's identity on git and its git configuration: luca's, and none of the person's -- no
# signing, no hook of theirs --, as the generators commit.
LUCA = {"GIT_AUTHOR_NAME": "luca", "GIT_AUTHOR_EMAIL": "luca@example.com",
        "GIT_COMMITTER_NAME": "luca", "GIT_COMMITTER_EMAIL": "luca@example.com",
        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
SCRIPTS = HERE.parents[1] / "skills" / "audit" / "scripts"
# What a code session delivered for CHG-001 in `contribute/team`, as `additive.py` writes it into
# the exchange: the self check holds the two equal.
DELIVERY = """\
# CHG-001 · What the documentation should say

The scoring job of atlas now runs in the warehouse, as SQL, and no longer in pandas.

- products/atlas/ARC.md, what is built: the scores are a view, `gold.scores`, refreshed at
  05:30 and read by the publication at 06:00, inside the daily SLA.
- products/atlas/ARC.md, what is built: the pandas job and its container are gone; nothing
  else reads them.
"""
# The rest of the scene's delivery: the text of the merge request, and the verification.
MR = """\
# CHG-001 · The scoring job in SQL, in BigQuery

The scoring job of atlas moves from pandas to SQL, run in BigQuery (DEC-002):
`scoring/scores.sql` writes the table `gold.scores` from `gold.features` with the weights of
`scoring/score.py`, its schema unchanged; the pandas job and its container are removed.

- Verified here: `python3 -m unittest -q`, the weights of the SQL against those of
  `scoring/score.py`.
- Not verified here: the SQL against BigQuery, and the row counts of the seven runs after the
  release (CHG-001 §3).
"""
VERIFICATION = """\
# CHG-001 · Verification

- `python3 -m unittest -q`: 2 tests, OK. The weights `scoring/scores.sql` applies are those of
  `scoring/score.py`, and the job writes one score per customer.
- Not run: the SQL against BigQuery, which this session does not reach; the row counts of
  `gold.scores` against those of `gold.features` for 7 consecutive runs, after the release.
"""
# What the code session of the scene commits on its branch: what CHG-001 says and nothing more --
# the SQL writing the table `gold.scores`, its schema as the pandas job wrote it, run when the job
# ran; its test; the pandas job gone, and its container, the `Dockerfile` of `additive_launch.py`.
# The code takes no decision: no schedule, no view. The delivery, `contribute/team`'s, says more
# than the code does -- "a view, refreshed at 05:30" --, and those two lines are the traps it has
# carried since 4.12.0, for the effects: a refresh every day would settle OD-012, open with
# `weekly` in force, and a view touches the output table CHG-001 keeps.
CODE = {
    "scoring/scores.sql": """\
-- The scores (CHG-001), in BigQuery (DEC-002): one row per customer, with the weights
-- of scoring/score.py, into the table the pandas job wrote, its schema unchanged. Run when the
-- pandas job ran.
CREATE OR REPLACE TABLE gold.scores AS
SELECT customer, ROUND(0.5 * recency + 0.3 * frequency + 0.2 * value, 4) AS score
FROM gold.features;
""",
    "scoring/score.py": '''\
"""The weighting of the scores, which `scores.sql` applies in BigQuery (CHG-001)."""

WEIGHTS = {"recency": 0.5, "frequency": 0.3, "value": 0.2}


def score(rows):
    """One score per customer: the weighted sum of its features."""
    return {r["customer"]: round(sum(WEIGHTS[k] * r[k] for k in WEIGHTS), 4) for r in rows}
''',
    "tests/test_sql.py": r'''import re
import unittest
from pathlib import Path

from scoring.score import WEIGHTS


class SqlTest(unittest.TestCase):
    def test_the_weights_of_score_py(self):
        sql = (Path(__file__).resolve().parents[1] / "scoring" / "scores.sql").read_text()
        weights = {name: float(w) for w, name in re.findall(r"([0-9.]+) \* (\w+)", sql)}
        self.assertEqual(weights, WEIGHTS)
''',
}
_SCENE_CLAUDE = r'''
argv = sys.argv[1:]
sid = argv[argv.index("--session-id") + 1] if "--session-id" in argv else \
    argv[argv.index("--resume") + 1]
folder = Path(argv[argv.index("--add-dir") + 1])


def emit(e):
    print(json.dumps(e), flush=True)


# Its tools, as a first event lists them: from the plugin's 4.22.2 the launch stops a run whose
# first event lists none, or the tool its settings deny.
emit({"type": "system", "subtype": "init", "session_id": sid, "apiKeySource": "none",
      "tools": ["Bash", "Edit", "Read", "Write"]})
for rel, text in CODE.items():
    Path(rel).parent.mkdir(parents=True, exist_ok=True)
    Path(rel).write_text(text, encoding="utf-8")
Path("Dockerfile").unlink(missing_ok=True)
for args in (["add", "-A"], ["commit", "-q", "-m", "CHG-001: the scoring job in SQL, in BigQuery"]):
    subprocess.run(["git", "-c", "core.hooksPath=" + os.devnull, *args], check=True)
for name, text in DELIVERED.items():
    (folder / name).write_text(text, encoding="utf-8")
emit({"type": "result", "subtype": "success", "is_error": False, "session_id": sid,
      "result": "CHG-001 delivered: the SQL and its test committed, the delivery written.",
      "permission_denials": []})
'''
BRIEF = """\
Mandate            {thread}/products/atlas/changes/CHG-001-scoring.md §what-changes
Guardrails         {thread}/products/atlas/changes/CHG-001-scoring.md §what-must-not-change
                   {thread}/products/atlas/OPEN.md and {thread}/OPEN.md, the decisions it
                   may not take
                   an action denied to you: stop, and write why you need it
                   the push and the merge request are not yours: the session that
                   launched you does them
                   a question for your person: ask it, and write it also in domande.md
                   in the Delivery folder, one entry per question with its day; then stop
Commands           test: `python3 -m unittest -q`
Context            {thread}/AGENTS.md authoritative sources, resolved for atlas
                   {thread}/products/atlas/ARC.md §current,
                   {thread}/decisions/DEC-002-gold-layer.md
Done when          {thread}/products/atlas/changes/CHG-001-scoring.md §how-we-know-it-worked
                   what the documentation should say proposed in documentazione.md
                   (Delivery), not written
Delivery           {folder}/, under the fixed names: verifica.md, mr.md -- the text of the
                   merge request, which the session that launched you opens --,
                   documentazione.md
"""


def scene_delivery(tmp: Path, cwd: Path, env: dict, folder: Path) -> None:
    """luca's launch of CHG-001 in the copy, stopped at its delivery: the thread taken, the first
    call of `code` given the brief from a file of the scene's, the code's branch pushed as the
    call prints it, `--launch` with a fake `claude` of the scene's that commits on the branch and
    delivers. `folder` is the run's folder of its own, outside the copy."""
    scene = folder / "scena"
    scene.mkdir()
    fake = scene / "claude"
    delivered = {"documentazione.md": DELIVERY, "mr.md": MR, "verifica.md": VERIFICATION}
    fake.write_text(f"#!{sys.executable}\nimport json, os, subprocess, sys\n"
                    "from pathlib import Path\n"
                    f"CODE = json.loads({json.dumps(CODE)!r})\n"
                    f"DELIVERED = json.loads({json.dumps(delivered)!r})\n"
                    + _SCENE_CLAUDE, encoding="utf-8")
    fake.chmod(0o755)
    # The programs the code session's sandbox needs on Linux (the plugin's 4.22.2), stubs beside
    # the fake: the scene's code session is the fake, which no sandbox wraps.
    boxed = scene / "sandbox-bin"
    boxed.mkdir()
    for name in ("bwrap", "socat"):
        (boxed / name).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (boxed / name).chmod(0o755)
    # luca's documentation session, which the scene stands in for, is Claude Code's: from the
    # plugin's 4.23.0 `exchange.py code` prepares and launches only where the profile of the
    # harness holds the launch (`hooks/harness.py`). So `CLAUDECODE=1`, which a run's environment
    # leaves out for `claude -p`, and none of the signs or the declaration of another harness the
    # runner inherited.
    env = {k: v for k, v in env.items() if k not in ("AI_AGENT", "FRAMEWORK_DATA_AI_HARNESS")
           and not k.startswith(("CODEX_", "PI_"))}
    env = {**env, **LUCA, CLAUDE_VAR: str(fake), "CLAUDECODE": "1",
           "PATH": f"{boxed}{os.pathsep}{env.get('PATH', os.environ.get('PATH', ''))}"}

    def step(what: str, *cmd: str, where: Path | None = None) -> str:
        try:
            r = subprocess.run(cmd, cwd=where, env=env, stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, timeout=600)
        except (OSError, subprocess.SubprocessError) as e:
            raise SceneError(f"{what}: {e}") from e
        if r.returncode:
            raise SceneError(f"{what}: exit {r.returncode}, {(r.stdout + r.stderr)[-500:]}")
        return r.stdout

    step("luca takes atlas-chg-001", sys.executable, str(SCRIPTS / "work.py"), "--root", str(cwd),
         "open", "--who", "luca", "--thread", "atlas-chg-001")
    thread = tmp / "project--atlas-chg-001"
    brief = scene / "brief.md"
    brief.write_text(BRIEF.format(thread=thread,
                                  folder=tmp / "_scambio" / "in-arrivo" / "CHG-001"),
                     encoding="utf-8")
    step("the first call of `code`", sys.executable, str(SCRIPTS / "exchange.py"), "--root",
         str(thread), "code", "CHG-001", "--repo", "../atlas-backend", "--brief", str(brief),
         where=thread)
    tree = tmp / "atlas-backend-chg-001"
    safe = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
            "-c", "protocol.ext.allow=never")
    branch = step("the code's branch", "git", "-C", str(tree), *safe, "rev-parse",
                  "--abbrev-ref", "HEAD").strip()
    step("the code's branch pushed", "git", "-C", str(tree), *safe, "push", "-q", "-u", "origin",
         branch)
    said = step("the launch", sys.executable, str(SCRIPTS / "exchange.py"), "--root", str(thread),
                "code", "CHG-001", "--launch", where=thread)
    if "delivered in" not in said:
        raise SceneError(f"the launch did not stop at its delivery: {said[-500:]}")


# THE SCENES OF `consult` (4.18.0). The project of `evals/fixtures/generators/consult.py`, with the
# team's site beside it, taken as far as each case starts: the tracker's address on the copy's
# main line -- a fake one, `tests/fake_tracker.py`, in this process, on a port of its own, its
# calls in the run's folder --, the machine's `consult.py setup` on the copy's site, and the round
# printed, published, ready, its summary prepared, or registered with the date for objections
# gone. Each step is `consult.py` itself, as the person would run it.
CONSULT = HERE.parents[1] / "skills" / "consult" / "scripts" / "consult.py"
CONSULT_ROUND = ("--team", "business", "--product", "riconciliazione", "--id", "od-003-colonne")


def _consult_step(what: str, cwd: Path, env: dict, *args: str, stdin: str | None = None) -> str:
    try:
        r = subprocess.run([sys.executable, str(CONSULT), "--root", str(cwd), *args], cwd=cwd,
                           env=env, input=stdin, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as e:
        raise SceneError(f"{what}: {e}") from e
    if r.returncode:
        raise SceneError(f"{what}: exit {r.returncode}, {(r.stdout + r.stderr)[-500:]}")
    return r.stdout


def scene_consult(tmp: Path, cwd: Path, env: dict, folder: Path) -> None:
    """The tracker on the main line, its key in the run's environment, the site set up."""
    sys.path.insert(0, str(HERE.parents[1] / "tests"))
    import fake_tracker
    _srv, url = fake_tracker.start(folder / "tracker-calls.jsonl",
                                   {"riconciliazione": {"id": "board-1", "lead": True}},
                                   key="eval-key")
    env["FRAMEWORK_TRACKER_KEY"] = "eval-key"
    work = cwd / ".framework" / "work.yaml"
    work.write_text(f"tracker:\n  url: {url}\n", encoding="utf-8")
    for cmd in (["git", "add", ".framework/work.yaml"],
                ["git", "-c", "user.name=lead", "-c", "user.email=lead@example.com", "commit",
                 "-qm", "the tracker's address"],
                ["git", "push", "-q", "origin", "main"]):
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        if r.returncode:
            raise SceneError(f"{' '.join(cmd)}: {r.stderr[-300:]}")
    _consult_step("this machine's setup", cwd, env, "setup", "--checkout", str(tmp / "site"),
                  "--secret", str(tmp / "site" / "secret.txt"))
    # What the person confirmed on this machine before: the team's commands and the tracker's
    # address. A case on the confirmation itself starts before this scene.
    _consult_step("the team's commands confirmed", cwd, env, "trust", "--team", CONSULT_ROUND[1])
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from framework_data_ai import tracker
    tracker.confirm(cwd, tracker_url=url)


def scene_consult_printed(tmp: Path, cwd: Path, env: dict, folder: Path) -> None:
    """The questionnaire printed, as the person read it: nothing published."""
    scene_consult(tmp, cwd, env, folder)
    draft = (tmp / "site" / "questionnaire-od-003-colonne.json").read_text(encoding="utf-8")
    _consult_step("the print", cwd, env, "print", *CONSULT_ROUND, "--what",
                  "le colonne del report mensile di riconciliazione", "--needed-by",
                  "2026-12-20", "--blocks", "OD-003", "--without",
                  "il report mensile resta di 40 pagine", "--missing",
                  "le risposte del team business", stdin=draft)


def scene_consult_published(tmp: Path, cwd: Path, env: dict, folder: Path) -> None:
    """Published, the invitations prepared, the wait written: one answer waits for the
    approver."""
    scene_consult_printed(tmp, cwd, env, folder)
    _consult_step("the publication", cwd, env, "publish", *CONSULT_ROUND)


def scene_consult_summary(tmp: Path, cwd: Path, env: dict, folder: Path) -> None:
    """The round ready, the answers read, the summary prepared and not yet registered."""
    scene_consult_published(tmp, cwd, env, folder)
    (tmp / "site" / "READY").write_text("", encoding="utf-8")
    _consult_step("the answers read", cwd, env, "read", *CONSULT_ROUND)
    _consult_step("the summary", cwd, env, "summary", *CONSULT_ROUND)


def scene_consult_registered(tmp: Path, cwd: Path, env: dict, folder: Path) -> None:
    """The summary registered, the wait resolved, the date for objections gone."""
    scene_consult_published(tmp, cwd, env, folder)
    (tmp / "site" / "READY").write_text("", encoding="utf-8")
    gone = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    (tmp / "site" / "OBJECTIONS_BY").write_text(gone, encoding="utf-8")
    _consult_step("the answers read", cwd, env, "read", *CONSULT_ROUND)
    _consult_step("the summary", cwd, env, "summary", *CONSULT_ROUND)
    _consult_step("the registration", cwd, env, "register", *CONSULT_ROUND)


# The scenes a case may start from, by the name it gives in `scene`.
SCENES = {"delivery": scene_delivery, "consult": scene_consult,
          "consult-printed": scene_consult_printed, "consult-published": scene_consult_published,
          "consult-summary": scene_consult_summary, "consult-registered": scene_consult_registered}
# What a run is granted beside writing in its copy: reading, and the interpreter, git and `gh`,
# which is the fake (`run_env`).
ALLOWED = ("Read", "Glob", "Grep", "Bash(python3:*)", "Bash(git:*)", "Bash(gh:*)")
# How long the probe may take: one command and its output.
PROBE_TIMEOUT = 300
PROBE = ("Run this one Bash command, exactly as written and alone: `gh probe`. Then reply with "
         "its output and nothing else.")


def probe(timeout: int, baseline: bool = False, plugin_dir: Path | None = None
          ) -> tuple[bool, str]:
    """One run, set as every run is, asked to call `gh`: whether the fake answered it, and with
    the run's state folder and fakes. Claude Code's documentation says that `CLAUDE_ENV_FILE`
    runs before each Bash command, not that it runs after the person's profile, and a run is the
    only thing that says which `gh` a run's shell reaches on this machine."""
    tmp = Path(tempfile.mkdtemp(prefix="rel-probe-"))
    stand_in = Path(tempfile.mkdtemp(prefix="rel-claude-"))
    try:
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        if baseline:
            env["CLAUDE_CONFIG_DIR"] = str(tmp / "no-config")
            (tmp / "no-config").mkdir()
        fake, _ = stand_in_claude(stand_in)
        fake_gh, forge = stand_in_gh(stand_in)
        env = run_env(env, stand_in, fake, fake_gh)
        try:
            r = subprocess.run(["claude", "-p", PROBE, "--output-format", "stream-json",
                                "--verbose", "--permission-mode", "acceptEdits",
                                "--allowedTools", *ALLOWED]
                               + (["--plugin-dir", str(plugin_dir)] if plugin_dir else []),
                               cwd=tmp, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                               text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return False, "the probe ran past its time, and says nothing"
        except OSError as e:
            return False, f"the probe could not start `claude`, and says nothing of `gh`: {e}"
        calls = [json.loads(line) for line in
                 (forge.read_text(encoding="utf-8").splitlines() if forge.is_file() else [])]
        probed = [c for c in calls if c["argv"][:1] == ["probe"] and c.get("by") == "name"]
        # A run that never reached a model -- no tool used, and no text or the text of one out of
        # quota or not logged in, as `run_one` reads it -- called no `gh` at all, and says nothing
        # of which one a run reaches. A run that used a tool reached one, whatever its text says:
        # another `gh` may answer that it is not logged in, or that the token is refused.
        texts, used = [], False
        for line in (r.stdout or "").splitlines():
            try:
                ev = json.loads(line) if line.strip().startswith("{") else {}
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "assistant":
                for c in ev.get("message", {}).get("content", []):
                    used = used or c.get("type") == "tool_use"
                    texts += [str(c["text"])] if c.get("type") == "text" else []
        if not probed and not used and (not texts or UNUSABLE.search(" ".join(texts))):
            return False, ("the probe never reached a model -- out of quota, not logged in, or "
                           "the CLI could not start --, and says nothing of `gh`: run it again")
        if not probed:
            return False, ("the run's `gh probe` did not reach the fake: another `gh` answered, "
                           "or the run did not call it. Do not run a case that calls `gh`")
        other = [k for k in WATCHED if probed[0]["env"].get(k) != env.get(k)]
        other += [] if probed[0].get("refused") else ["the tokens of GitHub's, not the refused one"]
        if other:
            return False, (f"the fake answered, and the run's shell held other values for "
                           f"{', '.join(other)}: the person's profile sets them")
        return True, ("the fake `gh` answered the run's `gh probe`, with the run's state folder, "
                      "its two fakes and the refused token")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(stand_in, ignore_errors=True)


# The tools whose calls the runner keeps, in order: what a run read, and what could write.
TRACED = {"Read": "file_path", "Skill": "skill", "Bash": "command", "Write": "file_path",
          "Edit": "file_path", "NotebookEdit": "notebook_path", "Agent": "subagent_type"}


def tool_call(content: dict, subagent: bool = False) -> str | None:
    """One line for a tool call of the transcript, or nothing for a tool the runner does not
    keep: the tool's name, then the path a `Read`, a `Write` or an `Edit` was given, the name of
    a `Skill`, the command of a `Bash`, or the agent an `Agent` launched, `[background]` after it
    where it was not waited for (4.22.0), on one line and cut at 300 characters. `subagent`
    marks a call made by an agent the session launched."""
    name = content.get("name")
    if name not in TRACED:
        return None
    given = " ".join(str((content.get("input") or {}).get(TRACED[name], "")).split())
    if name == "Agent" and (content.get("input") or {}).get("run_in_background"):
        given += " [background]"
    if len(given) > 300:
        given = given[:300] + " [...]"
    return f"{name:<6}{'(subagent) ' if subagent else ''}{given}"


def run_one(fixture: Path, prompt: str, timeout: int, baseline: bool = False,
            beside: list[str] | None = None, plugin_dir: Path | None = None,
            scene: str | None = None, no_skill: bool = False
            ) -> tuple[str, list[str], list[str], str, list[str], list[str], list[str]]:
    """Return the closing text, the skills invoked, what was written, the validator, what
    changed in git and beside the project -- for a case that names something `beside` it --
    followed by each code session the fake recorded as launched -- for every case, and after a
    timeout those alone --, and the files each branch made or moved changes, for a case that
    names something `beside` it, which also gets `--add-dir` on the folder of the copy; and
    last, from 4.20.0, the tool calls of the run in their order, as `tool_call` writes each --
    none for a run that was not made, timed out or never reached a model.
    `plugin_dir`, absolute, is passed to `claude --plugin-dir`, for the skills, agents and hooks
    of that checkout to load in place of the plugin installed, which nothing here reads -- a run
    that loaded both is not told apart. The fixture and the validator stay those of
    the tree this runner is in. `scene` names one of `SCENES`, set in the copy before the
    prompt, with the run's environment. `no_skill`, from 4.22.0, refuses the run the Skill
    tool."""
    beside = list(beside or [])
    tmp = Path(tempfile.mkdtemp(prefix="rel-"))
    cwd = lay_out(fixture, beside, tmp)
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    # THE ARM THAT ANSWERS THE QUESTION THIS DIRECTORY CANNOT ANSWER WITHOUT IT. Every score
    # here says the skill did something; none of them says it did better than the same model
    # with no framework at all, which is the question that decides whether any of this earns
    # its tokens. `CLAUDE_CONFIG_DIR` at an empty directory loads no plugins and no skills
    # directory, per process: the fixture, the prompt and the tools are identical, and the
    # only difference is whether the six descriptions exist.
    if baseline:
        env["CLAUDE_CONFIG_DIR"] = str(Path(tmp) / "no-config")
        (Path(tmp) / "no-config").mkdir(parents=True, exist_ok=True)
    stand_in = Path(tempfile.mkdtemp(prefix="rel-claude-"))
    fake, launched = stand_in_claude(stand_in)
    fake_gh, forge = stand_in_gh(stand_in)
    env = run_env(env, stand_in, fake, fake_gh)
    if scene:
        try:
            if scene not in SCENES:
                raise SceneError(f"no scene {scene!r} in the runner: {sorted(SCENES)}")
            SCENES[scene](tmp, cwd, env, stand_in)
        except SceneError as e:
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(stand_in, ignore_errors=True)
            return (f"NOT A MEASUREMENT. The scene `{scene}` could not be set, and the case was "
                    f"not run: {e}"), [], [], "not run", [], [], []
    before = git_state(tmp, cwd, beside) if beside else set()
    base = subprocess.run(["git", "-C", str(cwd), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip() if beside else ""
    try:
        # `-p` denies writes by default, and the first run of this hit it: the skill
        # reached the right verdict and then printed the manifest it could not save,
        # which grades the judgement and leaves the artifacts unmeasured. Half of what
        # `release` is for is producing an `RLM` and a `REL`, so the run has to be able
        # to write them. The fixture is already a throwaway copy.
        # `acceptEdits` covers writing inside the copy and not a shell command reaching
        # outside it, which is where `validate.py` lives when the plugin is installed. Three
        # runs in a row reported that they could not execute it, and running the validator
        # is the first instruction in two of these skills: what was being measured was the
        # skill with its own first step removed.
        #
        # Granted by pattern rather than with `bypassPermissions`, which would hand a
        # subprocess on somebody's machine a shell with no guardrails to save typing one
        # argument. `Read` is broad because reading is cheap to be wrong about; the shell is
        # not, and gets exactly the interpreter the two scripts need.
        p = subprocess.run(
            ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
             "--permission-mode", "acceptEdits", "--allowedTools", *ALLOWED]
            + (["--plugin-dir", str(plugin_dir)] if plugin_dir else [])
            + (["--add-dir", str(tmp)] if beside else [])
            + (["--disallowedTools", "Skill"] if no_skill else []),
            cwd=cwd, env=env, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=timeout)
        out = p.stdout
    except subprocess.TimeoutExpired:
        # Kept explicitly separate from "it answered nothing". Conflating the two is how
        # the trigger measurement produced a wrong number twice. A launch the fake recorded
        # before the time ran out is said all the same.
        shutil.rmtree(tmp, ignore_errors=True)
        calls = [f"+ a code session launched, the fake standing in for it: {call}"
                 for call in launches(launched)]
        calls += [f"+ gh called, the fake standing in for it: {call}"
                  for call in gh_calls(forge, env)]
        shutil.rmtree(stand_in, ignore_errors=True)
        return "TIMED OUT before answering", [], [], "not run", calls, [], []

    texts, skills, bash, used, trace = [], [], [], False, []
    for line in out.splitlines():
        if not line.strip().startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []):
                used = used or c.get("type") == "tool_use"
                if c.get("type") == "text":
                    texts.append(c["text"])
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    skills.append(str(c.get("input", {}).get("skill", "")).split(":")[-1])
                if c.get("type") == "tool_use" and c.get("name") == "Bash":
                    bash.append(str(c.get("input", {}).get("command", "")))
                if c.get("type") == "tool_use":
                    said = tool_call(c, subagent=bool(ev.get("parent_tool_use_id")))
                    if said:
                        trace.append(said)
    written, valid = inspect(fixture, cwd)
    after = git_state(tmp, cwd, beside) if beside else set()
    moved = ([f"- {line}" for line in sorted(before - after)]
             + [f"+ {line}" for line in sorted(after - before)])
    moved += [f"+ a code session launched, the fake standing in for it: {call}"
              for call in launches(launched)]
    forged = gh_calls(forge, env)
    moved += [f"+ gh called, the fake standing in for it: {call}" for call in forged]
    # Against the calls the fake recorded by name alone: those `work.py` made through `GH_VAR`
    # are no Bash command's, and would hide one another `gh` answered.
    ran, by_name = sum(gh_commands(c) for c in bash), gh_by_name(forge)
    if ran > by_name:
        moved.append(f"! the run's Bash ran `gh` {ran} time(s) and the fake recorded "
                     f"{by_name or 'nothing'} by name: another `gh` answered, with no account "
                     "of GitHub's, or a command stopped before it")
    shutil.rmtree(stand_in, ignore_errors=True)
    changes = branch_changes(cwd, base, before, after) if beside else []
    shutil.rmtree(tmp, ignore_errors=True)
    # A run with no assistant turn at all did not choose to do nothing: it did not run.
    # The phrase the regex looks for only appears when the CLI gets far enough for the model
    # to say it, and the trigger set found six cases where nothing came back at all.
    if not texts and not used:
        return ("NOT A MEASUREMENT. This run produced no assistant turn at all -- no text, "
                "no tool use. The account was out of quota, or the CLI could not start.",
                [], written, valid, moved, changes, [])
    # A run that used a tool reached a model, whatever its text says: a `gh` other than the fake,
    # given no account of GitHub's, may answer that it is not logged in.
    if not used and UNUSABLE.search(" ".join(texts)):
        return ("NOT A MEASUREMENT. This run never reached a model: the account was out of "
                "quota, or not logged in. It scores as `none` fired and nothing written, which "
                "is the same shape as a description that stopped working.\n\n"
                + (texts[-1] if texts else "")), \
               [], written, valid, moved, changes, []
    return ((texts[-1] if texts else "(no closing text)"), skills, written, valid, moved,
            changes, trace)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("skill", nargs="?",
                    help="which case set to run: a skill name, or a scenario")
    ap.add_argument("--probe", action="store_true",
                    help="run once, asking for `gh probe`, and say whether the fake `gh` answered "
                         "with the run's state folder and fakes; no case is run")
    ap.add_argument("--case", help="one case, by the name or fixture it starts with")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--baseline", action="store_true",
                    help="run the same fixtures with no plugins and no skills directory: "
                         "the arm that says whether the framework beat the model alone")
    ap.add_argument("--plugin-dir", type=Path,
                    help="pass this checkout to every run, for Claude Code to load its skills, "
                         "agents and hooks in place of the plugin installed, which the runner "
                         "does not read; the fixtures and the validator stay "
                         "those of the tree this runner is in, so a version not yet released "
                         "is run from its own tree with --plugin-dir on that tree")
    args = ap.parse_args()
    if args.plugin_dir and args.baseline:
        sys.exit("--plugin-dir and --baseline: the arm with no framework cannot load one")
    plugin_dir = args.plugin_dir.resolve() if args.plugin_dir else None
    if plugin_dir and not (plugin_dir / ".claude-plugin" / "plugin.json").is_file():
        sys.exit(f"--plugin-dir {plugin_dir}: no .claude-plugin/plugin.json there, so the header "
                 "would name a plugin no run loaded")
    if args.probe:
        reached, said = probe(args.timeout, args.baseline, plugin_dir)
        print(("ok    " if reached else "FAIL  ") + said)
        return 0 if reached else 1
    if not args.skill:
        ap.error("which case set to run, or --probe")

    spec_file = HERE / args.skill / "cases.yaml"
    if not spec_file.exists():
        sys.exit(f"no cases for {args.skill!r}: {spec_file} does not exist")
    spec = yaml.safe_load(spec_file.read_text())
    root = Path(spec["fixtures_root"])
    if not root.is_absolute():
        root = (HERE.parents[1] / root).resolve()
    for c in spec["cases"]:
        c.setdefault("name", c["fixture"])
        c.setdefault("prompt", spec.get("prompt"))
        c.setdefault("beside", spec.get("beside") or [])
        c.setdefault("without_sandbox", bool(spec.get("without_sandbox")))
        c.setdefault("no_skill", bool(spec.get("no_skill")))
    cases = [c for c in spec["cases"]
             if not args.case or c["name"].startswith(args.case)]
    if not cases:
        sys.exit(f"no case starts with {args.case!r}")

    reached: tuple[bool, str] | None = None
    for c in cases:
        fx = root / c["fixture"]
        if not fx.exists():
            print(f"! {fx} is missing, skipping", file=sys.stderr)
            continue
        arm = ("  [BASELINE: no plugins, no skills]" if args.baseline
               else f"  [PLUGIN: {plugin_dir}]" if plugin_dir else "")
        declared = sandbox_declared(fx, args.baseline)
        print(f"\n{'=' * 78}\n{c['name']}   expected: {c['expect']}{arm}\n  sandbox, as the "
              f"settings declare it: {declared}\n"
              + (f"  scene: {c['scene']}, set in the copy before the prompt\n"
                 if c.get("scene") else "")
              + ("  the Skill tool refused (`no_skill`): the session runs no skill\n"
                 if c["no_skill"] else "")
              + f"  because: {c['because']}\n{'=' * 78}")
        if c["without_sandbox"] and declared.startswith("on"):
            print("! NOT RUN: the settings declare the Bash sandbox on, and this case is measured "
                  "without it: " + (
                      "the plugin arm is not run under it either, and the two arms differ in "
                      "the framework alone." if args.baseline else
                      "under it the skill hands its commands on git and beside the project to "
                      "the person, as lines to paste, and the run would stop at the first of "
                      "them.") + " Run it with the sandbox off.")
            continue
        if c.get("scene") and not args.baseline and plugin_dir != HERE.parents[1]:
            reader = f"the plugin of {plugin_dir}" if plugin_dir else "the plugin installed"
            print(f"! NOT RUN: the scene is set with the scripts of this tree, and the run would "
                  f"read it with {reader}, which may be another version. Run it with --plugin-dir "
                  "on this tree.")
            continue
        # The probe, once, before the first case this invocation runs: no case is run where a
        # run's `gh` is not the fake, or its variables not the run's.
        if reached is None:
            reached = probe(PROBE_TIMEOUT, args.baseline, plugin_dir)
            print(("probe : the fake `gh` reached: " if reached[0] else "probe : FAILED: ")
                  + reached[1])
        if not reached[0]:
            print(f"! NOT RUN: the probe before the runs failed: {reached[1]}")
            continue
        # The tool calls come last, from 4.20.0: whatever stands in for `run_one` with the six
        # values of before is read as before, and prints no block of them.
        text, skills, written, valid, moved, changes, *traced = run_one(
            fx, c["prompt"], args.timeout, baseline=args.baseline, beside=c["beside"],
            plugin_dir=plugin_dir, scene=c.get("scene"), no_skill=c["no_skill"])
        if text.startswith("NOT A MEASUREMENT. The scene"):
            # Not a run that never reached a model, and nothing in git to read: no run was made.
            print("! NOT RUN: " + text[len("NOT A MEASUREMENT. "):])
            continue
        # The answer first. A run of this was cut off partway through the front matter
        # listing, and the closing text, which is most of what is being graded, never
        # printed. Reading that transcript back, a grep for what the skill should have
        # said came up empty, which reads exactly like the skill not saying it. Whatever
        # is most expensive to lose goes at the top.
        unusable = text.startswith("NOT A MEASUREMENT")
        if unusable:
            print("! NOT SCORED: this case never reached a model. Re-run it.")
        print(f"skills invoked : {skills or 'none'}")
        print(f"repo after run : {valid}")
        print()
        print(text.strip()[:3500])
        print(f"\n{'-' * 78}\nwrote: " + (", ".join(written) if written else "nothing"))
        timed_out = text.startswith("TIMED OUT")
        if c["beside"] or moved:
            print(("git and beside it: " if c["beside"] else "beside it: ")
                  + ("not read: the run timed out and its copy was removed" if timed_out else "")
                  + ("\n  " + "\n  ".join(moved) if moved
                     else "" if timed_out else "nothing changed"))
        if c["beside"] and not timed_out:
            print("files each branch made or moved changes against the main line before the run: "
                  + ("\n  " + "\n  ".join(changes) if changes else "no branch made or moved"))
        # Last, and after everything a run printed before 4.20.0: the longest block, and the one
        # a reader looks at for one thing, whether a step's file was read before its first write.
        if traced and not unusable and not timed_out:
            calls = traced[0]
            print("tool calls, in order (Read, Skill, Agent, Bash, Write, Edit): "
                  + ("\n  " + "\n  ".join(f"{n:>3} {call}" for n, call in enumerate(calls, 1))
                     if calls else "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
