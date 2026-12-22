#!/usr/bin/env python3
"""A round of questions to a team outside the project, through the commands the project declares
(4.18.0, `CONSULT_SINCE`).

The project declares, on its main line, in `.framework/consult.yaml`, each team it asks and the
commands that print a questionnaire, publish it, prepare the invitations, give the round's status,
read the answers, prepare and register the summary and close an answer read:

    teams:
      business:                                # the `owner` of the wait the digest keeps
        guide: "{checkout}/GUIDE.md"           # where the questionnaire's format is written
        ref: "round:{product}/{id}"            # the wait's `ref`; not changed while rounds are open
        commands:                              # run in the checkout of the team's site
          print:    node scripts/print.mjs {file} --project {product}
          publish:  node scripts/publish.mjs {file} --project {product}
          invites:  node scripts/invites.mjs {product}/{id} --secret-from {secret}
          status:   node scripts/status.mjs {product}/{id}
          read:     node scripts/read.mjs {product}/{id}
          summary:  node scripts/summary.mjs {product}/{id}
          register: node scripts/summary.mjs {product}/{id} --register yes
          close:    gh issue close {issue} -R acme/answers

From 4.24.0 pinned (`CONSULT_EXCHANGE_SINCE`) a team may declare two more, both optional, for
the site as an exchange both ways:

          proposals: node scripts/proposals.mjs {product}                # JSON, a reading
          decisions: node scripts/decisions.mjs {file} --project {product}

`proposals` prints the requirements the team proposes for the product, a list of `{id, on, title,
text, link}`, each value held to a pattern before it goes anywhere (`proposal_items`); `decisions`
receives a file the framework writes, and is idempotent by id. Below that pin either is an
unknown command, which refuses the team. Of what `status` prints the framework reads one key,
`ready`, a boolean on each object of the round (`ready_of`); the rest is relayed as it is.

Each person says, once, where that checkout is on their machine (`setup`). The framework holds no
schema of the site: the questionnaire is written in the format its guide gives, the site's own
`print` checks it, the status is relayed as the site gives it, and `summary` refuses a round that
is not ready. What the framework keeps is the order of the round and its one gate: nothing goes
online but the exact text the person saw printed.

    consult.py setup    --checkout DIR [--secret FILE] [--env NAME=VALUE ...]
    consult.py show     --team T --product P --id ID
    consult.py trust    --team T
    consult.py guide    --team T
    consult.py print    --team T --product P --id ID --what TEXT --needed-by DATE
                        (--blocks ID | --slows ID)... --without TEXT [--missing TEXT]  < draft
    consult.py publish  --team T --product P --id ID [--published]
    consult.py status   --team T --product P --id ID
    consult.py read     --team T --product P --id ID
    consult.py summary  --team T --product P --id ID
    consult.py register --team T --product P --id ID
    consult.py close    --team T --product P --id ID --issue N

`--line` on any of them prints the line to paste in a terminal instead of running it, with the
commands of the project it will run written above it as comments: for a session under the Bash
sandbox, whose commands cannot write in the site's checkout nor reach the network.

WHY ARGV AND NEVER A SHELL. The commands are text in a committed file and run on the machines of
everybody who takes part. Each is split into words once, then each placeholder is put in its word:
a value cannot add a word, a pipe or a redirection, and every value is checked against a pattern
first -- a product and a round are names, an issue is a number, the file is the draft this script
stored. The file is read from the main line, never from a thread's branch, and the environment the
commands get has no tracker key.

WHAT EACH PERSON CONFIRMS. A join can land new commands, and the copy of `ci/branches.yml` only
reports, after it lands, a change by somebody without `administer`. So no command of a team runs
on a machine until its person has seen them: `show` prints every command of the team as it would
run, `trust` records the sha256 of the team's entry in `trust.json`, in the clone's own folder
(`tracker.local_dir`), and an entry at the main line other than the one confirmed -- new, or
changed since -- refuses every step that runs one, until it is shown and confirmed again.

THE ROUND'S STATE. Under `tracker.local_dir(root)/consult/rounds/<product>/<id>/`: the draft, as
`print` stored it, its sha256, the wait the round will write, and how far the round went --
printed, published, invited, waited, registered, resolved, closed issues. A step already done is
not done again: a `publish` interrupted after the site published goes on with the invitations,
it does not publish twice; `--published` says the person finished by hand what the site's
command said to run again.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import re
import shlex
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import yaml

HERE = Path(__file__).resolve().parent
FRAMEWORK = HERE.parents[2]
sys.path.insert(0, str(FRAMEWORK / "skills" / "audit" / "scripts"))
import validate as v  # noqa: E402  (the pins and the shared package)

TR = importlib.import_module(f"{v._CORE_NAME}.tracker")
DIGEST = FRAMEWORK / "skills" / "digest" / "scripts" / "digest.py"

CONFIG = ".framework/consult.yaml"
# The commands a team may declare, which are not the steps of this script (`STEPS_SAID`): the
# eight of a round of questions, at every pin from `v.CONSULT_SINCE`; and, from
# `v.CONSULT_EXCHANGE_SINCE` pinned (4.24.0), two more, both optional, for the site as an
# exchange both ways -- `proposals`, the requirements the team proposes for a product, printed as
# JSON, a reading that `poll` runs at every to-do; `decisions`, which receives the file of what
# the project shows the team. Below that pin either is an unknown command, as it was.
COMMANDS = ("print", "publish", "invites", "status", "read", "summary", "register", "close")
COMMANDS_EXCHANGE = ("proposals", "decisions")
TEAM_KEYS = {"guide", "ref", "commands"}
LOCAL_KEYS = {"checkout", "secret", "env"}
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
ROUND = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
ITEM = re.compile(r"^(?:[a-z0-9][a-z0-9-]*:)?[A-Z]{2,4}-\d+$")
ISSUE = re.compile(r"^\d{1,9}$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ENV_NAME = re.compile(r"^[A-Z_][A-Z0-9_]*$")
# What a person's own variables for the commands may not set: the tracker's key, which the
# commands never get, and what would change which program runs.
ENV_REFUSED = {TR.ENV_KEY, "PATH", "PYTHONPATH", "PYTHONHOME", "NODE_OPTIONS", "BASH_ENV", "ENV"}
PLACEHOLDER = re.compile(r"\{([a-z]+)\}")
# The placeholders each command may name, and those it must: the eight of a round any of the
# values a step gives; `proposals` the product alone, since it reads no round, and names it;
# `decisions` the file the framework writes, which it names, and the product (4.24.0).
PLACEHOLDERS = {"file", "product", "id", "issue", "checkout", "secret"}
PLACEHOLDERS_OF = {"proposals": ({"product", "checkout", "secret"}, {"product"}),
                   "decisions": ({"file", "product", "checkout", "secret"}, {"file"})}

# WHAT COMES FROM THE SITE IS CHECKED BEFORE IT GOES ANYWHERE (4.24.0): into a file, an argument
# or the to-do's page. Under the owner's answer of 22/12 (D1 B) the reading runs at every to-do
# with no gesture of the person, so every value is held to a pattern, whole -- `fullmatch`, not
# `match` with `$`, which lets a newline through --, and a proposal that does not hold is left
# out, and said. A title is one line, so that it cannot close the mark of text from outside nor
# open a heading; a text is cut, and the cut is said. Nothing of a person's: D2 B keeps the team
# and the link, and a `by` the site gives is not read.
SITE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")
SITE_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
LINK_MAX = 500
TITLE_MAX = 200
TEXT_MAX = 4000
LINK_REFUSED = re.compile(r"[\s|`<>\x00-\x1f\x7f]")
ONE_LINE_REFUSED = re.compile(r"[\x00-\x1f\x7f\u2028\u2029]")


class Refusal(Exception):
    pass


# --------------------------------------------------------------------------- configuration

def teams_config(root: Path) -> dict:
    """Every team of the main line's `consult.yaml`, checked; refused where the project pins a
    version before 4.18.0, declares no such file, or writes a key or a command nobody reads at
    its pin -- `proposals` and `decisions` from `v.CONSULT_EXCHANGE_SINCE` (4.24.0)."""
    pin = TR.at_main(root, "framework.yaml").get("framework_version")
    if not v.rules_hold({"framework_version": pin}, v.CONSULT_SINCE):
        raise Refusal(f"the project pins {pin}: `{CONFIG}` is read from "
                      f"{v.CONSULT_SINCE} pinned. Adopt that version first.")
    if TR.main_ref(root) is None:
        raise Refusal("no main line here (origin/main or main): the configuration is read from it.")
    data = TR.at_main(root, CONFIG)
    if not data:
        raise Refusal(f"the main line has no `{CONFIG}`, or it does not parse: the project "
                      "declares there the teams it asks and their commands.")
    problems = config_problems(
        data, v.rules_hold({"framework_version": pin}, v.CONSULT_EXCHANGE_SINCE))
    if problems:
        raise Refusal(f"`{CONFIG}` on the main line: " + "; ".join(problems))
    return data["teams"]


def team_config(root: Path, team: str) -> dict:
    """The team's entry of the main line's `consult.yaml`, checked (`teams_config`); refused where
    it declares no such team."""
    teams = teams_config(root)
    if team not in teams:
        raise Refusal(f"`{CONFIG}` declares no team `{team}`: it declares "
                      f"{', '.join(sorted(teams)) or 'none'}.")
    return teams[team]


def team_sha(team: dict) -> str:
    """The fingerprint of a team's entry, what its person confirms: its keys in order, as JSON."""
    return hashlib.sha256(json.dumps(team, sort_keys=True, ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def trusted_team(root: Path, name: str) -> dict:
    """The team's entry, refused unless this clone's person confirmed it as it is now."""
    team = team_config(root, name)
    confirmed = (TR.trusted(root).get("consult") or {}).get(name)
    if confirmed != team_sha(team):
        raise Refusal(
            f"the commands of the team `{name}` on the main line are "
            + ("not those confirmed on this machine: they changed since"
               if confirmed else "not yet confirmed on this machine")
            + f". `consult.py show --team {name} --product <p> --id <id>` prints every one as it "
            f"would run; once the person has read them, `consult.py trust --team {name}`.")
    return team


def config_problems(data, exchange: bool = False) -> list[str]:
    """What is wrong with a `consult.yaml`, in words; empty where nothing is. `exchange`: the
    project pins `v.CONSULT_EXCHANGE_SINCE` or later, or no version that reads, and its teams may
    declare `proposals` and `decisions`; below, each is an unknown command, read from that pin."""
    if not isinstance(data, dict):
        return ["not a mapping"]
    out = [f"unknown key `{k}`" for k in sorted(set(map(str, data)) - {"teams"})]
    teams = data.get("teams")
    if not isinstance(teams, dict) or not teams:
        return out + ["`teams` is not a mapping of teams"]
    for name, t in teams.items():
        if not NAME.match(str(name)):
            out.append(f"team `{name}`: a name is lowercase letters, digits and hyphens")
        if not isinstance(t, dict):
            out.append(f"team `{name}` is not a mapping")
            continue
        out += [f"team `{name}`: unknown key `{k}`" for k in sorted(set(map(str, t)) - TEAM_KEYS)]
        cmds = t.get("commands")
        if not isinstance(cmds, dict) or not cmds:
            out.append(f"team `{name}`: no `commands`")
            continue
        for step, line in cmds.items():
            if step in COMMANDS_EXCHANGE and not exchange:
                out.append(f"team `{name}`: unknown command `{step}`, read from "
                           f"{v.CONSULT_EXCHANGE_SINCE} pinned")
                continue
            if step not in COMMANDS and step not in COMMANDS_EXCHANGE:
                out.append(f"team `{name}`: unknown command `{step}`")
                continue
            if not isinstance(line, str) or not line.strip():
                out.append(f"team `{name}`: `{step}` is not a command line")
                continue
            try:
                words = shlex.split(line)
            except ValueError as e:
                out.append(f"team `{name}`: `{step}` does not split into words ({e})")
                continue
            given, wanted = PLACEHOLDERS_OF.get(step, (PLACEHOLDERS, set()))
            named = {ph for w in words for ph in PLACEHOLDER.findall(w)}
            for ph in sorted(named - given):
                out.append(f"team `{name}`: `{step}` names `{{{ph}}}`, which is not given")
            for ph in sorted(wanted - named):
                out.append(f"team `{name}`: `{step}` does not name `{{{ph}}}`, which it wants")
        ref = t.get("ref")
        if not isinstance(ref, str) or re.search(r"\s", ref) or "{id}" not in ref:
            out.append(f"team `{name}`: `ref`, the wait's reference by which `register` resolves "
                       "it, is one word that names `{id}`")
        if t.get("guide") is not None and not isinstance(t.get("guide"), str):
            out.append(f"team `{name}`: `guide` is a path")
    return out


def local_path(root: Path) -> Path:
    return TR.local_dir(root) / "consult.yaml"


def local_config(root: Path) -> dict:
    p = local_path(root)
    if not p.is_file():
        raise Refusal("this machine has not said where the team's site is checked out: run "
                      "`consult.py setup --checkout <folder>` once.")
    try:
        data = v.read_yaml(p.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise Refusal(f"{p} does not parse: {e}")
    problems = local_problems(data)
    if problems:
        raise Refusal(f"{p}: " + "; ".join(problems))
    return data


def local_problems(data) -> list[str]:
    if not isinstance(data, dict):
        return ["not a mapping"]
    out = [f"unknown key `{k}`" for k in sorted(set(map(str, data)) - LOCAL_KEYS)]
    co = data.get("checkout")
    if not co or not Path(str(co)).is_absolute() or not Path(str(co)).is_dir():
        out.append("`checkout` is the absolute path of an existing folder")
    se = data.get("secret")
    if se is not None and not Path(str(se)).is_absolute():
        out.append("`secret` is an absolute path")
    env = data.get("env") or {}
    if not isinstance(env, dict):
        out.append("`env` is a mapping of variables")
    else:
        for k, val in env.items():
            if not ENV_NAME.match(str(k)) or str(k) in ENV_REFUSED or str(k).startswith("LD_"):
                out.append(f"`env` may not set `{k}`")
            elif not isinstance(val, (str, int)):
                out.append(f"`env.{k}` is not text")
    return out


# --------------------------------------------------------------------------- the commands

def command(team: dict, step: str, values: dict) -> list[str]:
    """The argv of `step`: the line split into words, then each placeholder put in its word, every
    value checked first. Refused where the team declares no such command or a value is wrong."""
    line = (team.get("commands") or {}).get(step)
    if not line:
        raise Refusal(f"the team declares no `{step}` command in `{CONFIG}`.")
    out = []
    for word in shlex.split(line):
        def put(m):
            name = m.group(1)
            if values.get(name) is None:
                raise Refusal(f"`{step}` names `{{{name}}}`, which this step does not give.")
            return str(values[name])
        out.append(PLACEHOLDER.sub(put, word))
    return out


def checked_values(product: str, rid: str, local: dict, file: Path | None = None,
                   issue: str | None = None) -> dict:
    if not NAME.match(product):
        raise Refusal(f"product `{product}`: lowercase letters, digits and hyphens")
    if not ROUND.match(rid):
        raise Refusal(f"round `{rid}`: letters, digits, dots, hyphens and underscores")
    if issue is not None and not ISSUE.match(issue):
        raise Refusal(f"issue `{issue}`: a number")
    return {"product": product, "id": rid, "checkout": local["checkout"],
            "secret": local.get("secret"), "file": str(file) if file else None, "issue": issue}


def environment(local: dict) -> dict:
    env = {k: val for k, val in os.environ.items() if k != TR.ENV_KEY}
    env.update({str(k): str(val) for k, val in (local.get("env") or {}).items()})
    return env


def run(argv: list[str], local: dict, echo: bool = True) -> subprocess.CompletedProcess:
    print("$ " + shlex.join(argv), file=sys.stderr)
    try:
        r = subprocess.run(argv, cwd=local["checkout"], env=environment(local),
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=900)
    except (OSError, subprocess.SubprocessError) as e:
        raise Refusal(f"`{argv[0]}` could not run: {e}")
    if echo and r.stdout:
        sys.stdout.write(r.stdout if r.stdout.endswith("\n") else r.stdout + "\n")
    if r.stderr:
        sys.stderr.write(r.stderr if r.stderr.endswith("\n") else r.stderr + "\n")
    return r


# --------------------------------------------------------------------------- the round

class Round:
    def __init__(self, root: Path, product: str, rid: str):
        self.dir = TR.local_dir(root) / "consult" / "rounds" / product / rid
        self.draft = self.dir / f"{rid}.json"
        self.state_file = self.dir / "state.json"

    def state(self) -> dict:
        try:
            return json.loads(self.state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def save(self, st: dict) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(self.state_file)

    def digest_of_draft(self) -> str | None:
        try:
            return hashlib.sha256(self.draft.read_bytes()).hexdigest()
        except OSError:
            return None


def the_ref(team: dict, product: str, rid: str) -> str | None:
    tpl = team.get("ref")
    return tpl.replace("{product}", product).replace("{id}", rid) if tpl else None


def wait_of(args, team_name: str, ref: str | None) -> dict:
    if not args.what or not args.what.strip():
        raise Refusal("`--what`: the wait's text, what is asked of the team.")
    if not args.needed_by or not DAY.match(args.needed_by):
        raise Refusal("`--needed-by`: the day the answers are needed by, YYYY-MM-DD.")
    items = (args.blocks or []) + (args.slows or [])
    if not items:
        raise Refusal("`--blocks` or `--slows`: the open item the round waits on.")
    for i in items:
        if not ITEM.match(i):
            raise Refusal(f"`{i}` is not an item's identifier")
    # In the words of the project, as the digest prints them: never a default of the framework's.
    if not args.without or not args.without.strip():
        raise Refusal("`--without`: what the work cannot do while the answers are missing.")
    if args.blocks and not (args.missing or "").strip():
        raise Refusal("`--missing`: what is missing, for an item the round blocks.")
    w = {"what": args.what.strip(), "owner": team_name, "needed_by": args.needed_by,
         "without": args.without.strip()}
    if args.blocks:
        w["blocks"] = list(args.blocks)
        w["missing"] = args.missing.strip()
    elif args.missing:
        w["missing"] = args.missing.strip()
    if args.slows:
        w["slows"] = list(args.slows)
    if ref:
        w["ref"] = ref
    return w


def main_checkout(root: Path) -> Path:
    """The documentation's main checkout: where the digest's private store, `_meta/digest/`, is
    cloned and ignored. A thread's worktree has none, so a round run from one writes its wait
    there; the first worktree git lists is the main one."""
    r = subprocess.run(["git", "-C", str(root), "worktree", "list", "--porcelain"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        if line.startswith("worktree "):
            return Path(line[len("worktree "):])
    return root


def digest(root: Path, product: str, *args: str) -> subprocess.CompletedProcess:
    """`digest.py`, which keeps the waits in the project's private store, commits and pushes it
    and tells the tracker; its outcome is relayed as it is. Run on the main checkout, where the
    store is."""
    argv = [sys.executable, str(DIGEST), "--root", str(main_checkout(root)), "--product", product,
            *args]
    print("$ " + shlex.join(argv), file=sys.stderr)
    r = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=600)
    if r.stdout:
        sys.stdout.write(r.stdout)
    if r.stderr:
        sys.stderr.write(r.stderr)
    return r


def questionnaires(r: subprocess.CompletedProcess):
    """The status command's output as the tracker receives it: parsed, not read."""
    try:
        data = json.loads(r.stdout or "null")
    except ValueError:
        return None
    if isinstance(data, dict):
        data = [data]
    return data if isinstance(data, list) else None


def ready_of(questionnaires_read: list) -> bool | None:
    """Whether the round is ready, by the one key of the status the framework reads (4.24.0, at
    every pin): True where every object of the round says `ready: true`, False where one says
    `ready: false`, None -- read, without `ready` -- otherwise, an empty list included. Only a
    boolean counts: `"yes"` or `1` is no `ready`."""
    flags = [x.get("ready") for x in questionnaires_read if isinstance(x, dict)]
    if any(f is False for f in flags):
        return False
    if flags and all(f is True for f in flags):
        return True
    return None


def site_link(value) -> str | None:
    """Why `value` is no link a proposal may carry, or None: an `https` address with a host, no
    space, no `|`, backtick, `<` or `>`, no credentials before the host, at most `LINK_MAX`
    characters (4.24.0)."""
    if not isinstance(value, str) or not value:
        return "no `link`"
    if len(value) > LINK_MAX:
        return f"a `link` over {LINK_MAX} characters"
    if LINK_REFUSED.search(value):
        return "a `link` with a space, a `|`, a backtick, a `<` or a `>`"
    try:
        parts = urlsplit(value)
    except ValueError:
        return "a `link` that does not read as an address"
    if parts.scheme != "https" or not parts.hostname:
        return "a `link` that is not `https`"
    if "@" in parts.netloc:
        return "a `link` with credentials before the host"
    return None


def site_day(value) -> bool:
    """A day as `YYYY-MM-DD` that is one."""
    if not isinstance(value, str) or not SITE_DAY.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def proposal_items(data) -> tuple[list[dict], list[str]]:
    """The proposals the site's `proposals` printed, parsed (4.24.0): each `{id, on, title, text,
    link}` that holds the patterns, its text cut at `TEXT_MAX` characters (`cut`), and, in words,
    each left out and each cut. Not JSON a list of objects: nothing, said. A `by`, or any key
    beside those, is not read."""
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return [], ["the site's `proposals` gave no list of proposals"]
    out, said, seen = [], [], set()
    for n, x in enumerate(data, 1):
        if not isinstance(x, dict):
            said.append(f"proposal {n}: not an object, left out")
            continue
        pid = x.get("id")
        if not isinstance(pid, str) or not SITE_ID.fullmatch(pid):
            said.append(f"proposal {n}: an `id` that is not letters, digits, dots, hyphens and "
                        "underscores, left out")
            continue
        why = None
        if pid in seen:
            why = "given twice"
        elif not site_day(x.get("on")):
            why = "an `on` that is not a day, YYYY-MM-DD"
        elif not isinstance(x.get("title"), str) or not x["title"].strip() \
                or len(x["title"]) > TITLE_MAX or ONE_LINE_REFUSED.search(x["title"]):
            why = f"a `title` that is not one line of at most {TITLE_MAX} characters"
        elif not isinstance(x.get("text"), str):
            why = "no `text`"
        else:
            why = site_link(x.get("link"))
        if why:
            said.append(f"proposal {pid}: {why}, left out")
            continue
        seen.add(pid)
        text, cut = x["text"], len(x["text"]) > TEXT_MAX
        if cut:
            said.append(f"proposal {pid}: its text is over {TEXT_MAX} characters, cut there")
            text = text[:TEXT_MAX]
        out.append({"id": pid, "on": x["on"], "title": x["title"].strip(), "text": text,
                    "link": x["link"], "cut": cut})
    return out, said


def tell_tracker(root: Path, team: dict, product: str, local: dict, values: dict) -> None:
    """`status`, then its output to the tracker as `sync_questionnaires`; never fails the step."""
    if not (team.get("commands") or {}).get("status"):
        return
    try:
        r = run(command(team, "status", values), local, echo=False)
    except Refusal as e:
        print(f"tracker: the round's status could not be read: {e}", file=sys.stderr)
        return
    if r.returncode:
        print("tracker: the round's status could not be read: nothing sent", file=sys.stderr)
        return
    q = questionnaires(r)
    if q is None:
        print("tracker: the status command gave no JSON: nothing sent", file=sys.stderr)
        return
    TR.notify(root, [("sync_questionnaires", {"questionnaires": q})], product,
              err=sys.stderr)


# --------------------------------------------------------------------------- the steps

def cmd_setup(root: Path, args) -> int:
    env = {}
    for pair in args.env or []:
        k, sep, val = pair.partition("=")
        if not sep:
            raise Refusal(f"`--env {pair}`: NAME=VALUE")
        env[k] = val
    data = {"checkout": str(Path(args.checkout).expanduser().resolve())}
    if args.secret:
        data["secret"] = str(Path(args.secret).expanduser().resolve())
    if env:
        data["env"] = env
    problems = local_problems(data)
    if problems:
        raise Refusal("; ".join(problems))
    p = local_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"written: {p}")
    return 0


def cmd_print(root: Path, args) -> int:
    local = local_config(root)
    team = trusted_team(root, args.team)
    rnd = Round(root, args.product, args.id)
    values = checked_values(args.product, args.id, local, rnd.draft)
    st = rnd.state()
    if st.get("published"):
        raise Refusal(f"the round {args.product}/{args.id} is published already: a new round is a "
                      "new id.")
    text = sys.stdin.buffer.read()
    if not text.strip():
        raise Refusal("the draft comes on the standard input, and it is empty.")
    wait = wait_of(args, args.team, the_ref(team, args.product, args.id))
    rnd.dir.mkdir(parents=True, exist_ok=True)
    rnd.draft.write_bytes(text)
    r = run(command(team, "print", values), local)
    st = {"team": args.team, "product": args.product, "id": args.id,
          "printed": date.today().isoformat(), "sha256": hashlib.sha256(text).hexdigest(),
          "printed_ok": r.returncode == 0, "wait": wait}
    rnd.save(st)
    print(f"\nthe wait this round writes when it is published: {json.dumps(wait, ensure_ascii=False)}")
    if r.returncode:
        print(f"\nthe site's `print` refused the draft (exit {r.returncode}): correct it and print "
              "again.", file=sys.stderr)
        return 1
    print(f"\nprinted: {args.product}/{args.id}, sha256 {st['sha256'][:12]}. It is published "
          "only as it is now: a change is a new print.")
    return 0


def cmd_publish(root: Path, args) -> int:
    local = local_config(root)
    team = trusted_team(root, args.team)
    rnd = Round(root, args.product, args.id)
    values = checked_values(args.product, args.id, local, rnd.draft)
    st = rnd.state()
    if not st.get("sha256"):
        raise Refusal(f"{args.product}/{args.id} was never printed: print it, and publish what the "
                      "person saw.")
    if st.get("team") != args.team:
        raise Refusal(f"{args.product}/{args.id} was printed for the team `{st.get('team')}`.")
    if not st.get("published"):
        if not st.get("printed_ok"):
            raise Refusal("the site's `print` refused this draft: correct it and print again.")
        if rnd.digest_of_draft() != st["sha256"]:
            raise Refusal("the draft is not the one printed: print it again, and publish only "
                          "after the person's yes on that print.")
        if args.published:
            st["published"] = date.today().isoformat()
            st["published_by_hand"] = True
            rnd.save(st)
        else:
            r = run(command(team, "publish", values), local)
            if r.returncode:
                print(f"\nthe site's `publish` failed (exit {r.returncode}). Where it says what to "
                      "run again, run it, then `publish --published`.", file=sys.stderr)
                return 1
            st["published"] = date.today().isoformat()
            rnd.save(st)
    if not st.get("invited") and (team.get("commands") or {}).get("invites"):
        r = run(command(team, "invites", values), local)
        if r.returncode:
            print(f"\nthe invitations could not be prepared (exit {r.returncode}): publish again to "
                  "go on from here.", file=sys.stderr)
            return 1
        st["invited"] = date.today().isoformat()
        rnd.save(st)
        print("the invitations are in the page the command names: the person opens and sends "
              "them; this script does not.")
    if not st.get("waited"):
        wait = {**st["wait"], "asked": st["published"]}
        r = digest(root, args.product, "--wait-add", json.dumps(wait, ensure_ascii=False))
        if r.returncode:
            print(f"\nthe wait could not be written (exit {r.returncode}): publish again to go on "
                  "from here, or write it with the digest.", file=sys.stderr)
            return 1
        st["waited"] = date.today().isoformat()
        rnd.save(st)
    tell_tracker(root, team, args.product, local, values)
    print(f"\npublished: {args.product}/{args.id} on {st['published']}; the wait is written.")
    return 0


# The steps that publish or send (the plugin's 4.23.0): in Codex they want the guard's mark.
SENDS = ("publish", "register", "close")


# The commands each step runs, in order: what `show` and `--line` write out.
RUNS = {"print": ("print",), "publish": ("publish", "invites", "status"), "status": ("status",),
        "read": ("read",), "summary": ("summary",), "register": ("register", "status"),
        "close": ("close", "status")}


def expanded(root: Path, team: dict, product: str, rid: str, steps, issue: str | None = None
             ) -> list[str]:
    """Each command of `steps` the team declares, as it would run on this machine."""
    local = local_config(root)
    rnd = Round(root, product, rid)
    values = checked_values(product, rid, local, rnd.draft, issue)
    out = []
    for step in steps:
        if not (team.get("commands") or {}).get(step):
            continue
        vals = dict(values)
        if step == "close" and vals.get("issue") is None:
            vals["issue"] = "<issue>"
        # The file `decisions` receives is written at the step that sends it (4.24.0), not the
        # round's draft.
        if step == "decisions":
            vals["file"] = "<file>"
        out.append(f"{step}: {shlex.join(command(team, step, vals))}")
    return out


def cmd_show(root: Path, args) -> int:
    """Every command of the team, as it would run here: what the person reads before `trust`."""
    team = team_config(root, args.team)
    local = local_config(root)
    print(f"the commands of the team `{args.team}`, in {local['checkout']}"
          + (f", with {', '.join(sorted(local.get('env') or {}))} set" if local.get("env") else "")
          + ":")
    for line in expanded(root, team, args.product, args.id, COMMANDS + COMMANDS_EXCHANGE):
        print(f"  {line}")
    confirmed = (TR.trusted(root).get("consult") or {}).get(args.team)
    print("confirmed on this machine as they are" if confirmed == team_sha(team)
          else "not confirmed on this machine as they are: `consult.py trust --team "
               f"{args.team}`, once the person has read them")
    return 0


def cmd_trust(root: Path, args) -> int:
    team = team_config(root, args.team)
    path = TR.confirm(root, consult={args.team: team_sha(team)})
    print(f"the commands of the team `{args.team}` confirmed on this machine as the main line "
          f"has them ({path})")
    return 0


def cmd_guide(root: Path, args) -> int:
    """Where the team's format is written, on this machine: the file the draft follows."""
    team = team_config(root, args.team)
    local = local_config(root)
    guide = team.get("guide")
    if not guide:
        raise Refusal(f"the team `{args.team}` declares no `guide` in `{CONFIG}`.")
    print(guide.replace("{checkout}", str(local["checkout"])))
    return 0


def cmd_simple(root: Path, args, step: str) -> int:
    local = local_config(root)
    team = trusted_team(root, args.team)
    values = checked_values(args.product, args.id, local)
    r = run(command(team, step, values), local)
    if step == "status" and r.returncode == 0:
        q = questionnaires(r)
        if q is not None:
            TR.notify(root, [("sync_questionnaires", {"questionnaires": q})],
                      args.product, err=sys.stderr)
    return 0 if r.returncode == 0 else 1


def cmd_register(root: Path, args) -> int:
    local = local_config(root)
    team = trusted_team(root, args.team)
    rnd = Round(root, args.product, args.id)
    values = checked_values(args.product, args.id, local)
    st = rnd.state()
    if not st.get("registered"):
        r = run(command(team, "register", values), local)
        if r.returncode:
            print(f"\nthe summary could not be registered (exit {r.returncode}).", file=sys.stderr)
            return 1
        st["registered"] = date.today().isoformat()
        rnd.save(st)
    if not st.get("resolved"):
        ref = (st.get("wait") or {}).get("ref") or the_ref(team, args.product, args.id)
        r = digest(root, args.product, "--wait-resolve", ref)
        if r.returncode:
            print(f"\nthe wait could not be resolved (exit {r.returncode}): register again to go "
                  "on from here, or resolve it with the digest.", file=sys.stderr)
            return 1
        st["resolved"] = date.today().isoformat()
        rnd.save(st)
    tell_tracker(root, team, args.product, local, values)
    print(f"\nregistered: {args.product}/{args.id}; the wait is resolved.")
    return 0


def cmd_close(root: Path, args) -> int:
    local = local_config(root)
    team = trusted_team(root, args.team)
    rnd = Round(root, args.product, args.id)
    values = checked_values(args.product, args.id, local, issue=args.issue)
    st = rnd.state()
    closed = st.setdefault("closed", [])
    if args.issue not in closed:
        r = run(command(team, "close", values), local)
        if r.returncode:
            return 1
        closed.append(args.issue)
        rnd.save(st)
    tell_tracker(root, team, args.product, local, values)
    return 0


# --------------------------------------------------------------------------- the line to paste

def runs_as_comments(root: Path, args) -> list[str]:
    """The project's commands the step will run, as comments above the line to paste."""
    if args.step not in RUNS:
        return []
    try:
        team = team_config(root.resolve(), args.team)
        lines = expanded(root.resolve(), team, args.product, args.id, RUNS[args.step],
                         getattr(args, "issue", None))
    except Refusal as e:
        return [f"# the commands it runs could not be read here: {e}"]
    return ["# it runs, in the site's checkout:"] + [f"#   {x}" for x in lines]


def line_to_paste(argv: list[str], root: Path, draft: bytes | None) -> str:
    """The line that runs this step from any folder: the interpreter, this script and the
    documentation's checkout written out, the draft, for `print`, in a here-document."""
    rest, skip = [], False
    for a in argv:
        if skip:
            skip = False
        elif a == "--root":
            skip = True
        elif a != "--line" and not a.startswith("--root="):
            rest.append(a)
    words = [sys.executable or "python3", str(Path(__file__).resolve()), "--root",
             str(root.resolve()), *rest]
    line = shlex.join(words)
    if draft is None:
        return line
    text = draft.decode("utf-8", "replace")
    mark = "CONSULT_DRAFT"
    while mark in text:
        mark += "_"
    return f"{line} <<'{mark}'\n{text.rstrip(chr(10))}\n{mark}"


# What each step does, what it writes and what comes after, in its `--help` (4.20.0): read there,
# never in this source. At most ten lines each, one starting `Writes:` and one `Then:`. `--line`
# on any of them prints the line to paste instead of running it.
STEPS_SAID = {
    "setup": """\
Once on each machine: says where the team's site is checked out, and the secret and the variables
its commands want.
Writes: consult.yaml in the clone's own folder (the tracker's local folder); nothing committed.
Then: `show`, and `trust` once the person has read the commands.""",
    "guide": """\
Prints where the team's questionnaire format is written on this machine: the file a draft
follows.
Writes: nothing.
Then: write the draft in that format, and `print` it.""",
    "show": """\
Prints every command of the team as it would run here, and whether this machine confirmed them as
the main line has them.
Writes: nothing.
Then: `trust`, once the person has read them.""",
    "trust": """\
Confirms the team's commands on this machine, as the main line has them: a command changed since
refuses every step that runs it until it is shown and confirmed again.
Writes: the hash of the team's entry in trust.json, in the clone's own folder.
Then: `guide`, and `print` the draft.""",
    "print": """\
Stores the draft read from stdin and runs the site's print on it: what the person sees is what
`publish` will put online, and nothing else.
Writes: the draft, its sha256 and the wait the round will write, in the round's folder of the
clone's own folder; the site's command writes what it writes.
Then: show the print to the person, and `publish` on their yes to that print; a change is a new
`print`.""",
    "publish": """\
On the person's yes to the print: publishes the very draft printed, prepares the invitations and
writes the wait. A step done is not done again; --published says it was finished by hand.
Writes: through the site's commands, the questionnaire online and the invitations; the wait, by
`digest.py --wait-add`, committed and pushed in the digest's store; the round's state.
Then: the person sends the invitations; `status` while the answers come.""",
    "status": """\
Runs the site's status of the round, as the site gives it, and tells the tracker where one is
declared.
Writes: nothing here; the site's command writes what it writes.
Then: `read` once the answers are in.""",
    "read": """\
Runs the site's read of the round: the answers, as the site gives them.
Writes: nothing here; the site's command writes what it writes.
Then: bring the answers into the documentation (`ING`, the decision), and `summary`.""",
    "summary": """\
Runs the site's summary of the round, which refuses a round that is not ready.
Writes: nothing here; the site's command writes what it writes.
Then: the person sends the summary, then `register`.""",
    "register": """\
After the person sent the summary: registers it on the site and resolves the round's wait.
Writes: through the site's command, the summary registered; the wait resolved by `digest.py
--wait-resolve`, committed and pushed in the digest's store; the round's state.
Then: `close` each answer once it is brought into the documentation.""",
    "close": """\
Closes one answer, --issue, once it is brought into the documentation.
Writes: through the site's command, the answer closed; the round's state.
Then: the next answer, or nothing: the round is done when every answer is closed.""",
}


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="A round of questions to a team outside the project.")
    ap.add_argument("--root", type=Path, default=Path("."), help="the documentation's checkout")
    sub = ap.add_subparsers(dest="step", required=True)

    s = sub.add_parser("setup", help="where this machine has the team's site, once")
    s.add_argument("--checkout", required=True)
    s.add_argument("--secret")
    s.add_argument("--env", action="append")
    s.add_argument("--line", action="store_true")

    def round_args(p):
        p.add_argument("--team", required=True)
        p.add_argument("--product", required=True)
        p.add_argument("--id", required=True)
        p.add_argument("--line", action="store_true",
                       help="print the line to paste instead of running it")

    p = sub.add_parser("guide", help="where the team's questionnaire format is written")
    p.add_argument("--team", required=True)
    p.add_argument("--line", action="store_true")

    round_args(sub.add_parser("show", help="every command of the team, as it would run here"))
    p = sub.add_parser("trust", help="the team's commands confirmed on this machine, once the "
                                     "person has read them")
    p.add_argument("--team", required=True)
    p.add_argument("--line", action="store_true")

    p = sub.add_parser("print", help="store the draft from stdin and print it with the site's "
                                     "command")
    round_args(p)
    p.add_argument("--what", required=True)
    p.add_argument("--needed-by", required=True)
    p.add_argument("--blocks", action="append")
    p.add_argument("--slows", action="append")
    p.add_argument("--without")
    p.add_argument("--missing")

    p = sub.add_parser("publish", help="on the person's yes: publish the printed draft, prepare "
                                       "the invitations, write the wait")
    round_args(p)
    p.add_argument("--published", action="store_true",
                   help="the publication was finished by hand, as the site's command said")
    for step in ("status", "read", "summary"):
        round_args(sub.add_parser(step))
    round_args(sub.add_parser("register", help="after the person sent the summary"))
    p = sub.add_parser("close", help="close an answer brought into the documentation")
    round_args(p)
    p.add_argument("--issue", required=True)
    # Each step's `--help` says what it does, what it writes and what comes after, as written.
    for name, step in sub.choices.items():
        step.description = STEPS_SAID[name]
        step.formatter_class = argparse.RawDescriptionHelpFormatter
    return ap


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    args = parser().parse_args(argv)
    # In Codex what publishes or sends wants the guard's mark of the session (the plugin's
    # 4.23.0, `hooks/harness.py`): `publish`, `register`, `close`, and `status` where the main
    # line declares a tracker it tells. `--line` runs nothing: it is the person's way.
    if not args.line and (args.step in SENDS or args.step == "status"):
        why = v.guard_mark_refusal(f"`consult.py {args.step}`")
        if why and (args.step != "status" or TR.declared_url(args.root.resolve())):
            print(f"consult: {why}", file=sys.stderr)
            return 1
    if args.line:
        draft = sys.stdin.buffer.read() if args.step == "print" else None
        for c in runs_as_comments(args.root, args):
            print(c)
        print(line_to_paste(argv, args.root, draft))
        return 0
    root = args.root.resolve()
    try:
        if args.step == "setup":
            return cmd_setup(root, args)
        if args.step == "guide":
            return cmd_guide(root, args)
        if args.step == "show":
            return cmd_show(root, args)
        if args.step == "trust":
            return cmd_trust(root, args)
        if args.step == "print":
            return cmd_print(root, args)
        if args.step == "publish":
            return cmd_publish(root, args)
        if args.step == "register":
            return cmd_register(root, args)
        if args.step == "close":
            return cmd_close(root, args)
        return cmd_simple(root, args, args.step)
    except Refusal as e:
        print(f"consult: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
