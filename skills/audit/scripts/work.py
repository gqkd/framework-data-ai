#!/usr/bin/env python3
"""Documentation written on branches: claim an element, reserve a number, see who works on
what, release a claim, and bring a branch up to date with the main line.

    python3 work.py --root . open --who "Name" --branch od-042 OD-042 [OD-017 ...]
    python3 work.py --root . reserve DEC --who "Name" [--count 2]
    python3 work.py --root . reserve RSK --product atlas --who "Name"   # or platform, repository
    python3 work.py --root . renumber DEC-012 --who "Name"            # a number the branch made
    python3 work.py --root . list [--json]
    python3 work.py --root . check [--json]                            # offline: views, validator
    python3 work.py --root . release OD-042 --who "Name"
    python3 work.py --root . sync [--continue] [--no-push] [--who "Admin"]   # a join's: --who
    python3 work.py --root . delegate --to "Name" --who "Admin"
    python3 work.py --root . revoke --to "Name" --who "Admin"         # or the delegate, for their own
    python3 work.py --root . open --thread beta-od-042 --who "Name"   # the additive mode
    python3 work.py --root . join --who "Admin" [THREAD ...] [--no-threads]
                  [--merge-method squash] [--merged THREAD] [--merged-elsewhere THREAD]
                  [--out <scratchpad>]                             # from 4.13.0: the code
                  [--widen prodotto:atlas] [--join 2]              # from 4.16.0: by area
    python3 work.py --root . join --widen radice --join 2 --who "Admin"   # from 4.16.0
    python3 work.py --root . join --finish --who "Admin" --review full    # or one-pass
    python3 work.py --root . join --merge --who "Admin"               # or --close, --abandon
    python3 work.py --root . join --corrections --who "Admin"         # from 4.16.0: local
    python3 work.py --root . join --drop-act DEC-012 --who "Admin"    # from 4.16.0: local
    python3 work.py --root . join --from 3 --who "Admin" [--drop-act DEC-012]  # from 4.16.0
                  [--without THREAD]
    python3 work.py --root . join --drop THREAD --who "Admin" [--drop-act DEC-012]  # from 4.16.0
    python3 work.py --root . meetings [--out <scratchpad>]            # at a join, offline
    python3 work.py --root . doctor [--who "Name"]                    # read only: this machine
    python3 work.py --root . status [--session ID] [--json]           # from 4.20.0: read only
    python3 work.py --root . tracker pending --who "Name"             # from 4.18.0: a tracker
    python3 work.py --root . tracker reserved --thread beta-od-042 --ok [--board B]
    python3 work.py --root . tracker ready --thread beta-od-042
    python3 work.py --root . tracker join-review [--join 2] [--who "Admin"]

ONE PIECE OF WORK, ONE BRANCH, ONE PULL REQUEST, for everybody who writes the documentation,
the person who owns it included. A session that already ran beside two others on one working
tree and one main line, and coordinated with them by hand, is the shape this replaces. In the
additive mode the piece of work is a thread the to-do computes, taken whole with `open --thread`,
and the threads land on the main line together, at a join, by a local merge and no pull request.

WHAT IS CENTRAL IS A TAG. A claim is `claim/<ID>` and a reservation is `id/<ID>` --
`claim/<product>/<ID>` and `id/<product>/<ID>` for the families the catalog numbers per
product -- annotated, pushed to the remote. Git refuses to replace a tag without force, and two
pushes that create one tag at the same moment are decided by the remote, so whoever pushes
second is told who pushed first. What it does not stop is somebody forcing a push or deleting
a tag by hand: this is the protection of people who use it, and the checks are what see the
rest -- `BR003` a reservation gone for a number new on the branch it validates, and
`ci/refs.yml`, a workflow of 4.12.0 copied beside `ci/branches.yml`, a reservation deleted or
moved, a delegation moved, the saved tip of a join abandoned deleted or moved -- from 4.16.0,
`salvataggio/ricongiungimento-<n>`, which `join --abandon` pushes and `join --from` resumes --
and a work branch pushed with force, in an issue, after the fact.
The tag object is unique -- who, when, for which branch -- so after a push whose answer was lost,
the remote holding that object is the proof the push went through. The branch is created in
the same atomic push as the claims, with a lease that requires it not to exist yet -- but for a
thread taken again, whose branch exists and whose claims alone are pushed. Reservations
are never deleted, and a number reserved and not used stays burned, nor are the saved tips;
claims are removed by `release`, when a person says so, and by `join --close`, by role, for what
a join landed. At every pin `release` takes off, by its name -- `ricongiungimento`,
`ricongiungimento/prodotto/<folder>` --, a join's lock whose branch is not on the remote, and
refuses one whose branch is there: that lock goes with its join.

A DELEGATION IS A TAG TOO. `delega/<slug of the name>`, annotated with who gave it, to whom and
when: in the additive mode the person it names holds `write`, `implement`, `decide` and `join`,
as an admin does but for `administer`, until it is revoked. Only whoever holds `administer`
gives one, since the roles that stand in -- a deputy, from 4.14.0 any role with `join` -- are
declared beforehand for the day nobody else can act; whoever holds `administer`, or the
delegate, takes it back. A delegation is not a role in `work.yaml`, which only `administer`
changes, and so it needs no join to start.

WHO MAY DO WHAT is the main line's `.framework/work.yaml`: from 4.14.0 pinned there, or no
version that reads, its `roles`, each with the actions it can take; without them, or below,
`admins` and `deputies` read as the built-in roles `admin` and `product-owner`, and every other
person as `developer` (`branches.ACTIONS`). `open` wants `write` for a thread of work or a
parking branch, `implement` for a mandate's thread or a hotfix's parking branch, `decide` for a
thread with a decision; `join` and, from 4.14.0, `release --theirs` want `join`; `delegate` and
`revoke` want `administer`. Each refusal says the action that is missing and the roles that hold
it. From 4.14.0 too, `release` refuses to leave an open decision while an entry it is decided
with (`decide_with`) stays claimed on the same branch: the two are decided together, or left
together.

ROLES BY PRODUCT, from 4.16.0 pinned on the main line, or no version that reads
(`v.PRODUCT_ROLES_SINCE`): `product_roles` gives a role on one product's folder alone, and each
command checks it on the areas of what it acts on (`needs`, `branches.can`): `open --thread` on
the products of the thread's elements, `open --branch` of a hotfix on its change's file where
the name is that of a hotfix approved on the main line, `release --theirs` on its element's;
`join` on the forecast of its threads at the opening and when it adds threads, on the true diff
of a resume, at `--finish` and at `--merge` -- with each name of the signature, which `--finish`
signs again where one does not hold it --, at `--abandon` on the tip it keeps and on the
remote's, whose commits the push deletes, which whoever opened it abandons too where they write
nothing, and `sync` of a join's branch on its true diff (`_may_join`, `_join_areas`,
`_forecast`). A parking branch, a delegation and `administer` stay of the repository. The root,
the platform, everything, a code repository of no product -- one the manifests of the tree the
join left the main line at do not give a product, whatever its tip renames --, and no area at
all, want the role for the repository. From the same pin, whoever runs it, `--merge`
writes in the merge that lands a join the areas of what it lands, one `area:` line each
(`branches.AREA_LINE`), which the validator reads of who may land it.

THE DECISIONS A MANDATE'S CODE RESTS ON, from 4.14.0 pinned, or no version that reads: a
mandate's thread whose `_filoni/<slug>/decisioni.md` names a `DEC` another thread holds, not yet
accepted on the main line, comes into a join only with that thread, holding it accepted, or after
it landed -- only after, where its code lands before the join's review: on a forge `join` does
not call, or answered `--merged` or `--merged-elsewhere`; a thread no longer open, the decision
not accepted, is a decision to take again (`_tied`). `--finish` and `--merge` read the ties again
on the join's branch and stop on a decision it does not hold accepted -- one a correction left
`proposed` --, so that the code is not merged on a decision the join left out (`_untied`).

THE BRANCH IS BROUGHT UP TO DATE BY MERGING THE MAIN LINE INTO IT, never by a rebase: a rebase
needs a forced push and rewrites the commits the exchange and the history name. Commits pushed to
the same work branch from another clone come in first: by a fast-forward when this clone has
nothing of its own, and the main line in the same run; by a merge otherwise, and the main line on
the next run. `sync` does each
merge and resolves exactly three things: a file the generator writes whole, taken from the side
merged in and regenerated; a conflict that lies entirely inside an attestation block, which keeps this
branch's -- on a join's branch, from the plugin's 4.17.0, the main line's -- and is reread after;
and lines both sides only added at one place of a Markdown body,
all kept, this branch's first. In the additive mode, when the main line comes in, two more: keys
both sides added to one map of the front matter, all kept; and lines a thread only added to an
open register, put back over what the main line changed, where they stand by themselves -- see
`resolve`. Everything else stops it -- a conflict anywhere else, a file one
side deleted, a file that is not text, a conflict it cannot parse -- because it is content and is
a person's. Before merging it refuses a main line that created an identifier this branch created
too -- the main line, or the branch's own commits pushed from another clone: once both are in one
tree, YAML folds two rows of `entries:` into one without a word.

THE CODE A JOIN BRINGS IN, where the main line pins 4.13.0 or later, or no version that reads.
A thread with a change is ready once its change's verification carries the line of its merge
request, `Merge request: <link> @ <commit>` (`todo.py`), and the join merges that code before the
documentation lands; the parking branch of a hotfix, once a `consegne/<CHG>/mr-link.txt` of its
delivery carries the same line. At its first step, for each thread to merge and each parking
branch of a hotfix, `join` asks the forge with `gh`, on GitHub: a merge request of the branch with the
thread's name, at the delivery's commit, that the forge lets merge now, with the way of
`merge_method` in `work.yaml` where its repository admits it -- else the one it admits, or the one
whoever runs the join says once with `--merge-method`. Merged there already at that commit, it counts
as merged. Merged at another head, it comes in, with the commits after the delivery said and
their diff written in `--out`, for the review of the join. A hotfix's comes in only once merged:
its code goes to production by the project's way, never by a join. On another forge whoever
runs the join says, `--merged` or `--merged-elsewhere`; `--merged` too for a change written
`implemented` -- or closed otherwise, its state said -- on its thread's branch with no line --
before the adoption, or with no code --, which nothing else tells `join` is merged (V-1). One
merge request per code repository is merged by a join, and a thread kept out takes the turn of
none of its repositories: one merged first can leave the next behind a base that wants it up to
date, whose head, brought up to date, is no longer the delivery's commit (V-4). What waits --
no `gh`, no access, a head moved or behind its base, a merge request the forge does not let
merge, closed, not merged for a hotfix, or the second of a repository -- is said with its way
out, and nothing is opened or merged: `join` again without it, as for a number in conflict;
nothing is released or deleted by itself (V-3). A code branch behind its base, or in conflict
with it, is brought up to date by whoever holds the thread, its launch closed at the
integration: a first call, `exchange.py code --join-base`, which writes the brief again from the
copy of its launch -- one launched with a plugin before 4.14.0 has none, and its brief is given
to that call from a file of the documentation session, reviewed whole, `--brief <file>`, never
one in the exchange; below 4.14.0 pinned it goes back in `in-arrivo/` --, joins the base into the
branch on the person's yes -- or, where the code is merged by a rebase, the branch re-applied on
the base, `--join-base rebase`, and its push forced with lease (V-7) --, a new launch that
verifies it again, and its delivery integrated again (V-5). Each merge message carries a
`merge-request:` line -- the thread, the change, the link, the delivery's commit, how, and the
head it was merged at where `gh` read one merged at another --, which `--finish` signs only once
each change it names is `implemented` on the join's branch (V-2). `--merge`, after every refusal
of its own -- one more, a signature that lacks the lines its merges carry, a `--finish` made by a
plugin older than 4.13.0, which a `--finish` with this one signs again -- and before the
documentation, merges on the forge with `--match-head-commit`: refused there, or left by the forge
for later (a merge queue), the documentation does not land, and what was merged stays merged and
is said.

JOINS SIDE BY SIDE, where the main line pins 4.16.0 or later when a join opens, or no version
that reads (`v.AREA_LOCKS_SINCE`). A join holds the lock of each area it writes --
`claim/ricongiungimento/prodotto/<folder>`, `.../piattaforma`, `.../radice`,
`.../codice/<repository-id>` and, from 4.20.0 pinned (`v.CONFIG_AREA_SINCE`), `.../configurazione`,
what it writes under `.framework/` and `.github/` but `work.yaml`, the root's annotations and
the root's policy
(`branches.lock_name`) --, read on the forecast of its threads and
on what `--widen <area>` declares, taken in the atomic push that opens it with its branch and
its number; so a join of one product and a join of another are open together, and an opening
that wants an area another holds is refused whole by the remote, or before by `join`. One that
declares nothing, writes the configuration -- from 4.20.0 pinned, what every area reads alone:
`framework.yaml`, `work.yaml`, the root's policy, the framework's sections of `AGENTS.md` --, an
undeclared repository or an area with no name of ref holds every area, the single lock `claim/ricongiungimento` of before, which the remote never
holds beside a lock by area: it opens only where no other join is open, and one opened by an
older plugin is read so. Every step works on one join: `--join <n>`, else the join of the copy
`--root` is on, else the only one open; `join <threads>` goes on with the one join that holds
every area of its threads, and opens another otherwise; `join` with no names opens one with the
threads whose areas are free and says the rest. A join by area takes an area more before it
merges a thread, or with `join --widen <area>`, never every area; `--finish` and `--merge`
refuse a true diff outside the locks it holds (P3), and `--abandon` and `--close` take off its
locks, and a lock taken meanwhile. Below the pin, one join at a time, as before.

A JOIN'S REVIEW, ACT BY ACT, where the join's branch pins 4.16.0 or later, or no version that
reads (`v.PARTIAL_LANDING_SINCE`). `join --corrections` commits the review's corrections in the
join's copy, one commit for each act, thread or set of them whose lines a hunk replaces or stands
beside, the rest apart and the review's log last; `join --drop-act <ID>` takes an act off, its
cascade and its corrections reverted in one commit with a parking line under the `# §3` heading of
the register of the one product they write, `products/<p>/OPEN.md`, else of the root's `OPEN.md`,
where it has one, and settles no conflict.
Both are local -- no fetch, no push -- and go only forward: the join's branch is pushed, and is
never rewritten.

WHAT IT NEVER DOES. It never pushes the main line -- but for `join --merge`, which lands a join
on the yes of whoever holds `join`, the gesture, given with their name, and merges
the code it brings on the forge --, never
forces a push, never deletes a reservation, never decides which of two texts holds, and never
deduces who is working from `git config`: `--who` is the person's name, as they give it. Nor,
from the plugin's 4.17.0, does it leave here what `--merge`, `--close` and `--abandon` landed or
let go: after their push they remove the worktrees and the local branches of the join and of the
threads it landed, but a worktree a session may work in, one that holds a change, a file no
commit has, a repository nested in it, an environment file or what is under a `.claude` folder --
the files git ignores that are made again, a cache or a build's, go with it, and are said --, and
a branch whose commits nothing else holds, which they name with the line (`_tidy`).

Only in a project that declares `.framework/work.yaml`, but `doctor`, which since this script's
4.13.0 reads a machine in either mode, whatever version the project pins. Exit 0 when done, 1
when something is
for the person (claimed by somebody else, a conflict left, a collision), 2 when nothing was
done because the invocation or the repository does not allow it.
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import hashlib
import importlib
import importlib.metadata
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types
from collections import Counter, OrderedDict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as v  # noqa: E402  (the validator's helpers, not its main)
import todo as T  # noqa: E402  (the threads, computed as the to-do computes them)

B = v._branches
S = importlib.import_module(f"{v._CORE_NAME}.strict_yaml")
TR = importlib.import_module(f"{v._CORE_NAME}.tracker")
E = v._effects
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# Git's own words are read below -- a refusal, a lease that failed -- so git speaks one language:
# the environment of `branches.git`, written once.
ENV = B.ENV


class _Notes:
    """Findings `load_work` reports, printed: this command is not the validator."""

    def add(self, code: str, path: str, message: str) -> None:
        print(f"{code} {path}: {message}", file=sys.stderr)


def say(message: str) -> None:
    print(message)


def git(root: Path, *args: str, check: bool = True, plain: bool = False) -> subprocess.CompletedProcess:
    options, decoding = v.plain_git(plain)        # a call that reads names (`PLAIN_NAMES_SINCE`)
    r = subprocess.run(["git", "-C", str(root), *options, *args], capture_output=True, text=True,
                       env=ENV, **decoding)
    if check and r.returncode:
        v.refuse(f"git {' '.join(args)}: {(r.stderr or r.stdout).strip()}")
    return r


REJECTED = ("[rejected]", "already exists", "[remote rejected]", "non-fast-forward",
            "fetch first", "stale info", "would clobber")


def network(root: Path, retries: int, pause: float, *args: str) -> subprocess.CompletedProcess:
    """A fetch or a push, tried again when the answer is lost and not when it is no.

    A server that drops a share of its connections is the ordinary case for at least one
    project, and a refusal is not a dropped connection: a push of a tag that exists already
    is the answer that matters most here, and trying it again would only repeat it.
    """
    r = None
    for attempt in range(max(1, retries)):
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                           env=ENV)
        if r.returncode == 0 or rejected(r):
            return r
        if attempt + 1 < retries:
            time.sleep(pause)
    return r


def names_on(p: "Project") -> bool:
    """Whether git's names are read as they are, by the main line's pin (`PLAIN_NAMES_SINCE`)."""
    return v.rules_hold(B.project_at(p.root, p.base), v.PLAIN_NAMES_SINCE)


def rejected(r: subprocess.CompletedProcess) -> bool:
    out = (r.stderr or "") + (r.stdout or "")
    return r.returncode != 0 and any(s in out for s in REJECTED)


def stamp() -> str:
    now = datetime.now().astimezone().replace(second=0, microsecond=0)
    return f"{now:%Y-%m-%d %H:%M} {v._offset(now)}"


def message(who: str, branch: str, what: str) -> str:
    return f"{what}\n\nwho: {who}\nbranch: {branch}\nwhen: {stamp()}\n"


class Project:
    """The documentation, its remote and main line, and what it declares about branches."""

    def __init__(self, args, need_work: bool = True):
        self.root = args.root.resolve()
        if not self.root.is_dir():
            v.refuse(f"{self.root}: no such directory. `--root` is the documentation.")
        if git(self.root, "rev-parse", "--show-prefix", check=False).returncode:
            v.refuse(f"{self.root} is not inside a git repository.")
        try:
            self.work = v.load_work(self.root, _Notes())
        except SystemExit as e:              # `load_work` stops the validator with exit 1
            v.refuse(str(e.code))
        # `doctor` alone runs without it, since this script's 4.13.0 and whatever the pin: the
        # CLI of the code session, the exchange, the sandbox and `gh` are a machine's, in
        # either mode.
        self.declares_work = self.work is not None
        if self.work is None and not need_work:
            self.work = {}
        if self.work is None:
            v.refuse(f"{self.root}: no {B.WORK}. Branches, claims and reservations are for a "
                     "project that says it works that way; write the file -- an empty "
                     f"mapping, or `people:` with the names of who writes -- and commit it.")
        self.remote, self.main = args.remote, args.main
        self.base = f"{self.remote}/{self.main}"
        self.retries, self.pause = args.retries, args.pause
        self.registry = v.read_yaml_file(v.REGISTRY)
        self.scan = v.load_scan(self.registry, v.load_project(self.root))
        self.prefix = str(self.work.get("branch_prefix") or "work/")
        index = v.ReferenceIndex([], self.registry)
        self.id_form, self.local = index.id_re, index.local_prefixes
        self.owners: set[str] | None = None   # where per-product numbers can live, once read
        self._views: "OrderedDict[str, B.View]" = OrderedDict()   # by commit (`view`)

    def net(self, *args: str) -> subprocess.CompletedProcess:
        return network(self.root, self.retries, self.pause, *args)

    def fetch(self, so_far: str = "") -> None:
        """The main line, the work branches, the claims, the reservations, the delegations and,
        whatever the pin, the saved tips of the joins abandoned (`B.SAVED_REF`, from 4.16.0), as
        the remote has them now. The tags are fetched with force and pruned: a claim released
        and taken again is a tag that moved, which a plain fetch refuses to update, and a claim
        released, or a delegation revoked, is one this clone must not go on seeing."""
        r = self.net("fetch", "--prune", self.remote,
                     f"+refs/heads/*:refs/remotes/{self.remote}/*",
                     f"+{B.CLAIM_REF}*:{B.CLAIM_REF}*", f"+{B.RESERVED_REF}*:{B.RESERVED_REF}*",
                     f"+{B.DELEGATION_REF}*:{B.DELEGATION_REF}*",
                     f"+{B.SAVED_REF}*:{B.SAVED_REF}*")
        if r.returncode:
            v.refuse(f"could not fetch {self.remote} after {self.retries} attempts: "
                     f"{(r.stderr or '').strip()}. " + (so_far or "Nothing was done: a claim or a "
                     "number taken without seeing the remote is a guess."))
        if git(self.root, "rev-parse", "--verify", "-q", self.base, check=False).returncode:
            v.refuse(f"{self.base} does not exist after the fetch. `--remote` and `--main` "
                     "name the main line the branches land on.")

    def who(self, name: str | None) -> str:
        if not name or not name.strip():
            v.refuse("`--who` is required: the name of the person working, as they give it. "
                     "It is never read from git config.")
        people = self.work.get("people")
        names = set(map(str, people)) if isinstance(people, (dict, list)) else set()
        if names and name.strip() not in names:
            v.refuse(f"`--who {name}` is not among the people {B.WORK} names: "
                     f"{', '.join(sorted(names))}.")
        return name.strip()

    # A COMMIT IS READ ONCE A COMMAND (4.20.0, gate G-V). `list` read a thread's head and its
    # common base for each thread, the base the same commit forty times; a join reads the main
    # line, each head and each base again at every step -- the forecast, what each thread
    # brings, the collisions --: on the gate's project, two thousand documents each time. Kept
    # by the commit a ref names when it is read, never by the ref's name: a ref this command
    # moves -- a fetch, a merge on the join's branch, a commit -- names another commit, read
    # anew, and what a commit holds never changes. The working tree is never kept. The views are
    # shared by whoever asks again, as one was by the readers of one step, and nothing writes
    # into one. The last few kept, the oldest let go: a join reads a hundred commits, and the
    # ones it asks again are the main line's and the thread it is on.
    VIEWS_KEPT = 32

    def view(self, ref: str | None) -> "B.View":
        """The documentation at `ref`, or as the working tree holds it when `ref` is None; a
        commit read once (`VIEWS_KEPT`)."""
        if ref is None:
            arts = v.discover(self.root, self.scan, self.registry, B._Sink())
            return B.View.of(arts, self.registry)
        sha = git(self.root, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}",
                  check=False).stdout.strip()
        if sha in self._views:
            self._views.move_to_end(sha)
            return self._views[sha]
        # Through the views the process keeps (`B.view_at`, 4.22.1), which the validator this
        # process runs reads too: the main line's tip and the common bases, at every thread.
        try:
            view = B.view_at(self.root, sha, self.registry, self.scan) if sha else \
                B.View.of(B.snapshot(self.root, ref, self.registry, self.scan), self.registry)
        except B.BranchError as e:
            v.refuse(f"{ref}: {e}")
        if sha:
            self._views[sha] = view
            while len(self._views) > self.VIEWS_KEPT:
                self._views.popitem(last=False)
        return view

    def branch(self) -> str:
        return git(self.root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()

    def numbered(self, keys) -> set[tuple[str, str]]:
        return {k for k in keys if self.id_form.fullmatch(k[1])}

    def scope_of(self, owner: str) -> str:
        """`atlas`, `platform` or `repository` as the scope a tree files a number under. A
        product nobody declares is refused: a reservation under it is a number burned for
        nothing, and a claim under it can never match."""
        if self.owners is None:
            # The main line's products and this branch's: a product created on a branch has to
            # be able to reserve its first numbers, which `BR003` asks of it.
            self.owners = {"platform", "repository"}
            for view in (self.view(self.base), self.view(None)):
                self.owners |= set(v.ReferenceIndex(list(view.arts), self.registry).products)
        if owner not in self.owners:
            v.refuse(f"`{owner}` is not a product this repository declares, nor `platform` or "
                     f"`repository`: {', '.join(sorted(self.owners))}.")
        return owner if owner in ("platform", "repository") else f"product:{owner}"

    def element(self, written: str, known: bool = True) -> tuple[tuple[str, str], str]:
        """`OD-042` or `atlas:RSK-012` as the key a tree declares it under, and its tag name.
        `known=False` for a claim being released, whose product may since have gone."""
        owner, sep, ident = written.rpartition(":")
        if not self.id_form.fullmatch(ident):
            v.refuse(f"{written}: not an identifier of the framework.")
        if ident.split("-", 1)[0] in self.local:
            if not sep:
                v.refuse(f"{written} is numbered per product: write it `<product>:{ident}`, "
                         "or `platform:` / `repository:` where it is filed outside a product.")
            scope = self.scope_of(owner) if known else (
                owner if owner in ("platform", "repository") else f"product:{owner}")
            return (scope, ident), f"{owner}/{ident}"
        if sep:
            v.refuse(f"{written}: {ident} is one sequence across the repository; write it bare.")
        return ("*", ident), ident

    def tracking(self, ref: str) -> str:
        """Where a fetch puts the remote's `ref` in this clone."""
        if ref.startswith("refs/heads/"):
            return f"refs/remotes/{self.remote}/{ref[len('refs/heads/'):]}"
        return ref

    def push(self, refspecs: list[str], expect: dict[str, str | None],
             extra: tuple[str, ...] = ()) -> tuple[str, str]:
        """Push, and say what the remote holds afterwards, with git's last words: `ok`;
        `rejected`, refused and not there; `failed`, the remote asked and not holding all of it;
        `unknown`, the remote never answered and the push may have landed.

        `expect` is what the remote must hold for the push to have happened: each ref and the
        object it points at, or None for a ref deleted. After any failure the answer is asked
        of the remote, with `ls-remote`, rather than of the push -- and without fetching, which
        would prune the very tag this push is trying to deliver. A push that landed and whose
        answer was lost, tried again, is refused, and reading that refusal as "somebody else got
        there first" is what this exists to avoid; a push that never landed is tried again.
        """
        stderr, asked = "", False
        for attempt in range(max(1, self.retries)):
            r = subprocess.run(["git", "-C", str(self.root), "push", *extra, self.remote,
                                *refspecs], capture_output=True, text=True, env=ENV)
            stderr = (r.stderr or r.stdout or "").strip()
            if r.returncode == 0:
                return "ok", stderr
            ask = subprocess.run(["git", "-C", str(self.root), "ls-remote", self.remote, *expect],
                                 capture_output=True, text=True, env=ENV)
            asked = ask.returncode == 0
            if asked:
                held = {name: sha for sha, _, name in
                        (line.partition("\t") for line in ask.stdout.splitlines())
                        if not name.endswith("^{}")}
                if all(held.get(ref) == sha for ref, sha in expect.items()):
                    return "ok", stderr
                if rejected(r):
                    return "rejected", stderr
            if attempt + 1 < self.retries:
                time.sleep(self.pause)
        # `failed`: the remote was asked and does not hold all of it. `unknown`: it never
        # answered, and the push may have landed -- which is a different thing to tell a person.
        return ("failed" if asked else "unknown"), stderr


    def held(self, namespace: str) -> dict[str, dict]:
        """The tags of one namespace as the last fetch brought them, each with its message."""
        r = git(self.root, "for-each-ref", "--format=%(refname)%00%(objectname)%00%(contents)%00%00",
                namespace.rstrip("/"))
        out = {}
        for record in r.stdout.split("\x00\x00"):
            record = record.strip("\n")
            if not record:
                continue
            name, _, rest = record.partition("\x00")
            sha, _, body = rest.partition("\x00")
            out[name[len(namespace):]] = {"object": sha, **B.message_fields(body)}
        return out

    def worktree_for(self, slug: str) -> Path:
        """Beside the main checkout, so that every path the project writes relative to its
        root -- the exchange at `../_scambio`, the framework beside it -- means the same thing
        from the worktree. Never inside the repository."""
        common = git(self.root, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
        main_checkout = Path(common).parent
        return main_checkout.parent / f"{main_checkout.name}--{slug}"


def remote_work_branches(p: Project) -> dict[str, str]:
    """The work branches on the remote: remote-tracking ref -> branch name."""
    out = {}
    rows = git(p.root, "for-each-ref", "--format=%(refname)",
               f"refs/remotes/{p.remote}/{p.prefix.rstrip('/')}").stdout.split()
    for ref in rows:
        out[ref] = ref[len(f"refs/remotes/{p.remote}/"):]
    return out


# ─────────────────────────────────────────────────────────────────────────────

def _computed_thread(p: Project, name: str) -> dict:
    """The thread the to-do computes now, by its name, after the fetch: two clones that had not
    fetched would see different threads."""
    r = T.compute(p.root, p.remote, p.main, forecasts=False)
    found = next((t for t in r.get("threads", []) if t["name"] == name), None)
    if found is None:
        if f"{p.prefix}{name}" in r.get("open", {}):
            v.refuse(f"{name} is open already: {p.prefix}{name}. A thread open is fixed until "
                     "the join that lands it.")
        hotfix = next((n for n in r.get("hotfixes", [])
                       if T.slug(f"{n.home}-{T.bare(n.key)}") == name), None)
        if hotfix is not None and r.get("link_on"):
            v.refuse(f"{name} is the hotfix {T.bare(hotfix.key)}, which is no thread to take: "
                     "whoever launches its code opens its parking branch, `open --branch "
                     f"{T.hotfix_branch(hotfix)}`, which is its claim and where its delivery "
                     "goes, and launches from that worktree. Whoever runs the first join after "
                     "its code is merged -- from 4.16.0 pinned, the first on its areas -- writes "
                     "it `implemented`, with the known "
                     "issues it repairs; until then a mandate on the same code waits for it.")
        if hotfix is not None:
            v.refuse(f"{name} is the hotfix {T.bare(hotfix.key)}, which is no thread to take: its "
                     "brief was written by the lightning join that approved it, and its code is "
                     "under way. Whoever runs the first join after its code is merged -- from "
                     "4.16.0 pinned, the first on its areas -- writes it `implemented`, with the "
                     "known issues it repairs; until then a mandate "
                     "on the same code waits for it.")
        v.refuse(f"{name} is not a thread the to-do computes now. The threads to take: "
                 f"{', '.join(t['name'] for t in r.get('threads', [])) or 'none'}.")
    # The titles of its elements, for the tracker (`_tell_taken`).
    found["titles"] = {i: r["tree"].titles.get(i, "") for n in found["nodes"] for i in n.ids}
    return found


def _hotfix_areas(p: Project, name: str) -> frozenset:
    """The areas of the parking branch of a hotfix, from `v.PRODUCT_ROLES_SINCE`: those of the
    file of its change on the main line where `name`, `parcheggio-` taken off, is the name the
    to-do gives the parking branch of a hotfix approved there (`T.hotfix_branch`); everything for
    any other name -- a change that is no hotfix approved, a mandate closed, a hotfix of an
    emergency that has no change yet --, which wants `implement` for the repository: otherwise
    the name of any change of a product would open a parking branch free of the role it wants."""
    short = name[len(B.PARKING):] if name.startswith(B.PARKING) else name
    r = T.compute(p.root, p.remote, p.main, forecasts=False)
    for n in r.get("hotfixes", []):
        if T.hotfix_branch(n) == short:
            return T.element_areas(r["tree"], n.key,
                                   B.side_at(p.root, r["base"], r["tree"].view.arts))
    return frozenset({B.AREA_ALL})


def _main_areas(p: Project, ident: str) -> frozenset:
    """The areas of an element of the main line (`T.element_areas`), from
    `v.PRODUCT_ROLES_SINCE`: for `release --theirs`."""
    arts = p.view(p.base).arts
    tree = T.Tree(arts, p.registry)
    return T.element_areas(tree, ident, B.side_at(p.root, p.base, arts))


# ─────────────────────────────────────────────────────────────────────────────
# the tracker (4.18.0)
#
# Where the main line declares `tracker` and pins 4.18.0 or later, or no version that reads
# (`v.TRACKER_SINCE`, `src/framework_data_ai/tracker.py`), the commands that change what the
# tracker's board shows tell it, after their own work: `open --thread`, a thread taken; `join`, a
# join opened, `--merge` landed, `--abandon` abandoned. What `contribute` knows and no command
# does -- a reservation the tracker asked for, done or refused; a thread pushed and ready; a join
# whose review starts -- it tells with `work.py tracker`. Never a reason to stop: a tracker that
# does not answer, refuses or is not declared is a line on stderr, and the exit status is the
# command's own.


def _tracker_on(p: "Project") -> bool:
    """Whether the main line declares a tracker read at its pin: cheap, no network, so that a
    command reads what it would send only where something is sent."""
    try:
        return (TR.at_main(p.root, B.WORK, p.base).get("tracker") is not None
                and TR.holds(TR.at_main(p.root, "framework.yaml", p.base).get("framework_version")))
    except Exception:  # noqa: BLE001 -- never a reason to stop
        return False


def _connect(p: "Project", quiet: bool = False):
    """The tracker of this command's main line, `p.base`, named by `p.remote`."""
    return TR.connect(p.root, quiet=quiet, base=p.base, remote=p.remote)


def _tell(p: "Project", build, products) -> list[dict]:
    """Send what `build(repo)` gives -- a list of `(tool, arguments)` -- for each of `products`,
    or once for none; never raising, never on stdout."""
    try:
        t = _connect(p)
        if t is None:
            return []
        out: list[dict] = []
        for product in (sorted(products) if products else [None]):
            out += t.send(build(t.repo), product)
        return out
    except Exception as e:  # noqa: BLE001 -- the tracker never changes a command's outcome
        print(f"tracker: not sent ({type(e).__name__}: {e})", file=sys.stderr)
        return []


def _product_folders(p: "Project") -> list[str]:
    """The products of the main line, by their folders under `products/`."""
    r = git(p.root, "ls-tree", "-d", "--name-only", f"{p.base}:{B.prefix(p.root)}products",
            check=False)
    return sorted(x.strip() for x in r.stdout.splitlines() if x.strip()) if r.returncode == 0 \
        else []


def _thread_products(p: "Project", name: str, thread: dict | None = None) -> list[str]:
    """The products whose boards follow the thread `name`: the product its name starts with --
    a thread is named after its first element's home --; for a thread of the root or the
    platform, the products of its areas, else of its elements; else those `open` recorded in this
    clone when it took the thread."""
    folders = _product_folders(p)
    named = [f for f in folders if name.startswith(f + "-")]
    if named:
        return [max(named, key=len)]
    if thread is not None:
        found = {a[len(B.AREA_PRODUCT):] for a in thread.get("areas") or ()
                 if a.startswith(B.AREA_PRODUCT)}
        if not found:
            found = {str(x) for n in thread.get("nodes") or () for x in (n.products or ())}
        return sorted(f for f in found if f in folders)
    try:
        record = json.loads((TR.local_dir(p.root) / "tracker-threads.json").read_text())
        return [f for f in record.get(name, []) if f in folders]
    except (OSError, ValueError, AttributeError):
        return []


def _record_products(p: "Project", name: str, products: list[str]) -> None:
    """What `open` sent a thread to, kept in the clone for `tracker ready` and `reserved`."""
    try:
        path = TR.local_dir(p.root) / "tracker-threads.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError):
            record = {}
        record[name] = products
        path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    except OSError:
        pass


def _digest_state(p: "Project", product: str) -> dict | None:
    """The digest's state of `product` as this machine's store holds it (`_meta/digest/`, beside
    the main checkout or this one), or None where there is none that reads. Read as it is: the
    digest brings the store up to date, not this."""
    tops = [p.root]
    common = git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir", check=False)
    if common.returncode == 0 and common.stdout.strip():
        tops.append(Path(common.stdout.strip()).parent)
    for top in tops:
        f = top / B.prefix(p.root) / "_meta" / "digest" / f"state-{product}.yaml"
        try:
            data = v.read_yaml(f.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, v.yaml.YAMLError):
            continue
        if isinstance(data, dict):
            return data
    return None


def _titles_that_leave(p: "Project", thread: dict) -> set[str]:
    """The elements of `thread` whose title may go to the tracker: those of a product whose
    digest state this machine reads and does not keep them out (`excluded`). Where it reads none
    -- no store, a product without its state, an element of the root or the platform -- the
    element goes by its id alone: a title once on a board is not taken back."""
    folders = set(_product_folders(p))
    states: dict[str, dict | None] = {}
    out: set[str] = set()
    for n in thread["nodes"]:
        if n.home not in folders:
            continue
        if n.home not in states:
            states[n.home] = _digest_state(p, n.home)
        state = states[n.home]
        if state is None:
            continue
        items = state.get("items") if isinstance(state.get("items"), dict) else {}
        out |= {i for i in n.ids
                if not (isinstance(items.get(i), dict) and items[i].get("excluded"))}
    return out


def _tell_taken(p: "Project", name: str, thread: dict, who: str, branch: str,
                resume: bool) -> None:
    """`framework_thread_taken`, after `open --thread`: the thread, who, the branch, what taking
    it wanted and its elements -- by their id alone where `_titles_that_leave` does not let the
    title go."""
    if not _tracker_on(p):
        return
    products = _thread_products(p, name, thread)
    _record_products(p, name, products)
    leave = _titles_that_leave(p, thread)
    titles = thread.get("titles") or {}
    nodes = [{"id": i, **({"title": titles[i]} if titles.get(i) and i in leave else {})}
             for n in thread["nodes"] for i in n.ids]
    shown = next((x["title"] for x in nodes if x.get("title")), None)
    effects = 0
    if resume:
        try:
            effects = len(T.effects_on(p.root, f"refs/remotes/{p.remote}/{branch}"))
        except Exception:  # noqa: BLE001
            effects = 0
    _tell(p, lambda repo: [("framework_thread_taken", {
        "thread": name, "who": who, "branch": branch, "needs": T.needs(thread),
        "nodes": nodes, "effects": effects, **({"title": shown} if shown else {})})], products)


def _join_named(p: "Project", branch: str) -> tuple[str, list[str]]:
    """A join's name as the tracker knows it, and the threads its line merged, by their names:
    the parking branches left out, which are no threads."""
    name = branch[len(p.prefix):] if branch.startswith(p.prefix) else branch
    threads: dict[str, None] = {}
    # The local branch, where the join merged its threads before pushing, and the remote's.
    for ref in (f"refs/heads/{branch}", f"refs/remotes/{p.remote}/{branch}"):
        if git(p.root, "rev-parse", "--verify", "-q", ref, check=False).returncode == 0:
            try:
                for x, _ in _joined(p, ref):
                    threads[x[len(p.prefix):] if x.startswith(p.prefix) else x] = None
            except Exception:  # noqa: BLE001
                pass
    # A parking branch is no thread, and no board shows it.
    return name, [x for x in threads if not x.startswith(B.PARKING)]


def _join_before(p: "Project", which: int | None, who: str, step: str):
    """The join a step is about to land, close or abandon, read before it does -- after it, its
    branch may be gone --: its name, its threads and its branch. None where no tracker is
    declared or the step would refuse anyway."""
    if not _tracker_on(p):
        return None
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            branch = _the_join(p, which, step, who).branch
            tip = next((s for s in (git(p.root, "rev-parse", "--verify", "-q",
                                        f"{ref}^{{commit}}", check=False).stdout.strip()
                                    for ref in (f"refs/remotes/{p.remote}/{branch}",
                                                f"refs/heads/{branch}")) if s), "")
            return (*_join_named(p, branch), branch, tip)
    except (SystemExit, Exception):  # noqa: BLE001
        return None


def _tip_landed(p: "Project", tip: str) -> bool:
    """Whether the main line holds `tip`, the join's branch as it was before the step: landed,
    whatever the step said after -- a thread kept, a branch not deleted."""
    return bool(tip) and git(p.root, "merge-base", "--is-ancestor", tip, p.base,
                             check=False).returncode == 0


def _tell_join(p: "Project", told, state: str, who: str) -> None:
    if not told:
        return
    name, threads = told[0], told[1]
    _tell(p, lambda repo: [("framework_join", {"join": name, "repo": repo, "state": state,
                                               "threads": threads, "who": who})], None)


def _joins_opened(p: "Project", before: set, who: str) -> None:
    """`open` for each join that `who` opened since `before`, the joins open then."""
    for branch, j in sorted(_open_joins(p).items()):
        if branch not in before and j.who == who:
            _tell_join(p, _join_named(p, branch), "open", who)


def cmd_open(p: Project, args) -> int:
    who = p.who(args.who)
    args.thread = getattr(args, "thread", None)      # a caller that predates it passes none
    if args.thread and (args.branch or args.ids):
        v.refuse("`--thread` takes the thread whole, on a branch named after it: no `--branch`, "
                 "no elements.")
    args.branch = args.branch or args.thread
    if not args.branch:
        v.refuse("`--branch` names the branch: the name after the prefix, such as od-042.")
    if not SLUG.match(args.branch):
        v.refuse(f"`--branch {args.branch}`: lower case letters, digits and dashes.")
    if args.branch.startswith(B.JOIN):
        v.refuse(f"`--branch {args.branch}`: `{B.JOIN}` is the name of a join's branch, where "
                 "living documents are rewritten and the additive check does not read.")
    if args.ids and args.branch.startswith(B.PARKING):
        v.refuse(f"`--branch {args.branch}`: `{B.PARKING}` is the name of a parking branch, which "
                 "claims no element.")
    p.fetch()
    roles = main_roles(p)
    additive = roles.get("mode") == "additive"
    ids, resume = list(args.ids), False
    if args.thread and not additive:
        v.refuse("`--thread` is for a project in the additive mode, whose to-do computes the "
                 "threads; here, name the elements.")
    if additive and args.thread:
        thread = _computed_thread(p, args.thread)
        # What taking it wants (`T.needs`): `decide` for a thread with a decision, `implement`
        # for a mandate's, `write` for the others -- the roles of the main line.
        action = T.needs(thread)
        # From `v.PRODUCT_ROLES_SINCE`, on the products of its elements (`T.thread_areas`).
        needs(p, roles, who, action, f"{args.thread} " + {
            "decide": "holds a decision, which is taken on its branch",
            "implement": "is a mandate's, whose code a session is launched for",
            "write": "is a thread of work"}[action] + f": taking it wants `{action}`",
              frozenset(thread["areas"]) if "areas" in thread else None)
        ids = [i.replace("/", ":") for n in thread["nodes"] for i in n.ids]
    elif additive and ids:
        v.refuse("In the additive mode a thread is taken whole, as the to-do computes it: "
                 "`open --thread <name>`, or no element for a parking branch. "
                 "`todo.py` lists the threads to take.")
    elif additive:
        # A parking branch wants `write`, for the repository: nothing says, when it is opened,
        # what it will write. The parking branch of a hotfix, whose code a session is launched
        # for from it, `implement`: from `v.PRODUCT_ROLES_SINCE`, on the areas of its change's
        # file where its name is that of a hotfix approved on the main line, and for the
        # repository otherwise (`_hotfix_areas`).
        hotfix = args.branch.startswith("hotfix-") or args.branch.startswith(B.PARKING + "hotfix-")
        needs(p, roles, who, "implement" if hotfix else "write",
              f"{'the parking branch of a hotfix, where its code is delivered' if hotfix else 'a parking branch'}"
              f" wants `{'implement' if hotfix else 'write'}`",
              (lambda: _hotfix_areas(p, args.branch)) if hotfix else None)
    # In the additive mode a piece of work without an element is a parking branch, and it is
    # known by its name: no claims is also what a thread whose claims were released looks like.
    short = args.branch
    if not ids and additive and not short.startswith(B.PARKING):
        short = B.PARKING + short
    branch = p.prefix + short
    main = p.view(p.base)
    wanted = [p.element(w) for w in dict.fromkeys(ids)]
    for key, tag in wanted:
        if key not in main.ids():
            v.refuse(f"{tag} is not declared on {p.base}. A claim is on an element that "
                     "exists; a new number is reserved with `reserve`, not claimed.")
        ident = key[1]
        if ident in main.entries and main.closed(ident):
            closers = ", ".join(sorted(main.closers(ident))) or main.entries[ident].get("status")
            v.refuse(f"{ident} is already closed on {p.base} ({closers}). Reopening it is a new "
                     "entry, or a decision that `supersedes` the one that closed it.")
    if git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{branch}",
           check=False).returncode == 0:
        # A thread abandoned -- its claims all released -- is taken again on its own branch,
        # with the work half done; anything else under that name is somebody's.
        holders = [c for c in p.held(B.CLAIM_REF).values() if c.get("branch") == branch]
        if additive and args.thread and holders:
            v.refuse(f"{branch} is open, in the hands of "
                     f"{', '.join(sorted({c.get('who', '?') for c in holders}))}.")
        if not (additive and args.thread):
            v.refuse(f"{branch} exists on {p.remote} already. Choose another `--branch`.")
        resume = True
        # Checked before anything is pushed: a local branch that is not the remote's, or a
        # worktree left from before, would stop the work after the claims were taken.
        local = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False).stdout.strip()
        remote = git(p.root, "rev-parse", f"refs/remotes/{p.remote}/{branch}").stdout.strip()
        if local and local != remote:
            v.refuse(f"{branch} here is not {p.remote}'s: bring it to the remote's commit, or "
                     "remove it, before taking the thread again.")
        if not args.no_worktree and p.worktree_for(short).exists():
            v.refuse(f"{p.worktree_for(short)} exists: remove it before taking the thread again.")

    claims = p.held(B.CLAIM_REF)
    taken = [tag for _, tag in wanted if tag in claims]
    if taken:
        for tag in taken:
            c = claims[tag]
            say(f"{tag} is claimed by {c.get('who', '?')} on {c.get('branch', '?')} since "
                f"{c.get('when', '?')}.")
        say("Nothing was claimed. Work with them on their branch, wait for it to land, or "
            "release the claim with them if it is abandoned: `release`.")
        return 1

    # The entries decided in one sitting with these, and what another branch is already
    # changing without a claim. Told, not refused: the person decides what to do with it.
    idents = [k[1] for k, _ in wanted]
    # A thread the to-do computes is taken whole, and nothing can be added to it: an open
    # partner is in the same thread, so the one left out is closed, parked, or a known issue an
    # approved mandate repairs, and is only said. Elsewhere the note says where the partner
    # stands, and it is said before the claim this `open` goes on to make: one `open` refuses
    # an entry closed on the main line and stops on one somebody holds, and outside a thread
    # taken again nothing adds a claim to a branch that exists. To a partner nobody holds it
    # adds how two entries are taken together -- in the `open` that names both --, a rule for
    # the next time and not a road from here: this `open` has already taken its own. A partner
    # that is no entry at all is said first, in a thread too: "not in this thread" would send
    # the person looking for an entry that nothing declares.
    def how(other: str) -> str:
        if other not in main.entries:
            return (f"It is not an entry on {p.base}: the `decide_with` binds this to nothing, "
                    "and the register is where it is put right.")
        if additive and args.thread:
            return ("It is not in this thread -- closed, parked, or a known issue an approved "
                    "mandate repairs, which the to-do lists with its mandates --: decide with "
                    "it in mind.")
        if main.closed(other):
            return f"It is closed on {p.base}: decide with it in mind."
        holder = claims.get(other)
        if holder and holder.get("who") == who:
            return (f"You hold it on {holder.get('branch', '?')}: decide the two with each "
                    "other in mind.")
        if holder:
            return "Agree with whoever holds it: an element has one claim."
        return ("Nobody holds it: decide with it in mind. Taking the two together is done in "
                "one `open` that names both.")
    for ident in idents:
        for other in v.as_list(main.entries.get(ident, {}).get("decide_with")):
            if isinstance(other, str) and other not in idents:
                note = f", claimed by {claims[other].get('who')}" if other in claims else ""
                say(f"note: {ident} is decided together with {other}{note}. {how(other)}")
    for name, work_branch in remote_work_branches(p).items():
        if work_branch == branch or work_branch[len(p.prefix):].startswith(B.JOIN):
            continue
        changed = B.touched(p.view(name), p.view(B.merge_base(p.root, p.base, name)))
        for ident, what in changed.items():
            if ident in idents:
                say(f"note: {work_branch} changes {ident} ({'; '.join(what)}) without a claim.")

    mine = {}
    for key, tag in wanted:
        git(p.root, "tag", "-a", f"claim/{tag}", "-m", message(who, branch, f"claim {tag}"), p.base)
        mine[tag] = git(p.root, "rev-parse", f"{B.CLAIM_REF}{tag}").stdout.strip()
    start = f"refs/remotes/{p.remote}/{branch}" if resume else p.base
    if git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False).returncode:
        git(p.root, "branch", "--no-track", branch, start)
    elif not resume:
        for tag in mine:
            git(p.root, "tag", "-d", f"claim/{tag}", check=False)
        v.refuse(f"a branch {branch} is here already, not on {p.remote}: remove it"
                 + ("" if args.thread else ", or choose another name") + ". Nothing was claimed.")

    def undo() -> None:
        for tag in mine:
            git(p.root, "tag", "-d", f"claim/{tag}", check=False)
        if not resume:
            git(p.root, "branch", "-D", branch, check=False)

    # One atomic push: the branch, with a lease that says it must not exist yet -- two `open`s
    # naming one branch would otherwise both succeed, the second as "up to date" -- and every
    # claim, created without force. A thread taken again pushes its claims alone.
    refspecs = ([] if resume else [f"refs/heads/{branch}:refs/heads/{branch}"]) + \
               [f"{B.CLAIM_REF}{t}:{B.CLAIM_REF}{t}" for t in mine]
    head = git(p.root, "rev-parse", branch).stdout.strip()
    expect = {**({} if resume else {f"refs/heads/{branch}": head}),
              **{f"{B.CLAIM_REF}{t}": sha for t, sha in mine.items()}}
    outcome, said = p.push(refspecs, expect, ("--atomic",) if resume else
                           ("--atomic", f"--force-with-lease=refs/heads/{branch}:"))
    if outcome == "unknown" and resume:
        v.refuse(f"the push of the claims may or may not have landed: the remote did not answer "
                 f"({said}). Run `list` once it answers: it says whether {', '.join(mine)} are "
                 f"claimed on {branch}; if they are not, `open --thread` again.")
    if outcome == "unknown":
        path = p.worktree_for(short)
        there = (f"make the worktree: `git worktree add {path} {branch}` and "
                 f"`git -C {path} branch --set-upstream-to {p.remote}/{branch}`"
                 if not args.no_worktree else
                 f"set the upstream: `git branch --set-upstream-to {p.remote}/{branch} {branch}`")
        v.refuse(f"the push may or may not have landed: the remote did not answer ({said}). The "
                 f"local branch is kept. Once it answers, run `list`, which also drops the local "
                 f"claims the remote does not hold. If {branch} is on {p.remote}, {there}. If it "
                 f"is not, remove the local branch -- `git branch -D {branch}` -- and `open` again.")
    if outcome != "ok":
        undo()
        if outcome == "failed":
            v.refuse(f"the push did not go through ({said}), and the remote holds none of it: "
                     "nothing is claimed, and the local tags and branch were removed.")
        p.fetch()
        there = p.held(B.CLAIM_REF)
        taken = [t for t in mine if t in there]
        branch_taken = git(p.root, "rev-parse", "--verify", "-q",
                           f"refs/remotes/{p.remote}/{branch}", check=False).returncode == 0
        if not taken and not branch_taken:
            v.refuse(f"the remote refused the push and holds none of it: a hook, a protection or "
                     f"a permission, not somebody else's claim. Git said: {said}")
        say("Somebody pushed first, between the check and the push:")
        for tag in taken:
            c = there[tag]
            say(f"  {tag}: {c.get('who', '?')} on {c.get('branch', '?')} since {c.get('when', '?')}")
        if branch_taken and not resume:
            say(f"  {branch} exists on {p.remote}: choose another `--branch`.")
        return 1

    # Two mandates sharing a code prefix are two threads, and the to-do makes the second wait
    # for the first; two people opening both in the same minute both pass that check, on two
    # claims. Said by the `open` whose fetch, after its push, finds the other claim -- the one
    # whose push landed second, unless that fetch or the compute fails; the first is told only if
    # the other landed before its own fetch. Who goes first is theirs to agree.
    ours = [n for n in thread["nodes"] if n.kind == "mandate" and n.declared] \
        if additive and args.thread else []
    try:
        # A note, never a reason to stop: the claims are on the remote already, and the
        # worktree below is still to be made.
        if ours:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                p.fetch()
                r = T.compute(p.root, p.remote, p.main, forecasts=False)
    except (SystemExit, Exception):
        ours = []
    if ours:
        policy = T.policy_at(p.root, r["base"])
        for name, t in sorted(r.get("open", {}).items()):
            if name == branch:
                continue
            for ident, holder in t["claims"]:
                a = r["tree"].changes.get(ident)
                if a is None or a.meta.get("status") != "approved":
                    continue
                for n in ours:
                    shared = T.meet(n.anchors, T.code_prefixes(policy, a.rel.replace("\\", "/")))
                    if shared:
                        say(f"note: {ident}, which {holder} holds on {name}, shares "
                            f"{', '.join(shared)} with {n.key}, opened at the same time: two "
                            f"people on one code. Agree who goes first; `work.py release "
                            f"{' '.join(i for i in n.ids)} --who \"{who}\"` gives this one up.")
    path = p.worktree_for(short)
    if not args.no_worktree:
        if path.exists():
            v.refuse(f"{path} exists. The claim and the branch are on {p.remote}; make the "
                     f"worktree yourself: git worktree add <path> {branch}")
        git(p.root, "worktree", "add", str(path), branch)
        git(path, "branch", "--set-upstream-to", f"{p.remote}/{branch}", branch)
    where = B.prefix(p.root)
    say(f"Claimed: {', '.join(mine) or 'nothing (a piece of work without an element)'}.")
    say(f"Branch: {branch}, " + (f"taken again on {p.remote}, with what it already carries:"
                                  if resume else f"from {p.base}, on {p.remote}."))
    if resume:
        for line in git(p.root, "log", "--oneline", f"{p.base}..{branch}").stdout.splitlines():
            say(f"  {line}")
        for ident, what in B.touched(p.view(branch),
                                     p.view(B.merge_base(p.root, p.base, branch))).items():
            say(f"  {ident}: {'; '.join(what)}")
    if not args.no_worktree:
        say(f"Worktree: {path / where if where else path}. Open the session there: the main "
            "checkout stays on the main line, and nothing is written in it.")
    say("Reserve every new number from the branch before writing it: work.py reserve <PREFIX>")
    if additive and args.thread:
        _tell_taken(p, args.thread, thread, who, branch, resume)
    return 0


def cmd_reserve(p: Project, args) -> int:
    who = p.who(args.who)
    prefix = args.prefix
    if prefix not in p.registry["id_prefixes"]:
        v.refuse(f"{prefix} is not an identifier family of the framework: "
                 f"{', '.join(p.registry['id_prefixes'])}.")
    local = prefix in p.local
    if local and not args.product:
        v.refuse(f"{prefix} is numbered per product: say which, with `--product` -- a product, "
                 "or `platform` / `repository` where it is filed outside one.")
    if not local and args.product:
        v.refuse(f"{prefix} is one sequence across the repository: no `--product`.")
    if args.count < 1:
        v.refuse("`--count` is at least 1.")
    branch = p.branch()
    if not branch.startswith(p.prefix):
        v.refuse(f"on {branch}, not on a work branch. A number is reserved for the branch that "
                 "will write it, and the validator asks the reservation to name that branch.")
    p.fetch()
    if local:
        p.scope_of(args.product)
    got = _reserve_numbers(p, who, branch, prefix, args.product if local else None, args.count)
    say(f"Reserved: {', '.join(shown for _, shown in got)}. They are yours on {branch}; a "
        "number reserved and not used stays burned, and is never reserved again.")
    return 0


def _reserve_numbers(p: Project, who: str, branch: str, prefix: str, product: str | None,
                     count: int) -> list[tuple[str, str]]:
    """The next `count` numbers of `prefix` reserved for `branch`, after a fetch: each as the
    identifier and as it is said, `atlas:RSK-012` for a family numbered per product."""
    form = re.compile(rf"^(?:.*/)?{re.escape(prefix)}-(\d{{3,}})$")
    seen: list[str] = []
    # One number for the whole repository, even for a family numbered per product: unique
    # across products is unique within each, and serves a project that numbers it globally.
    for view in (p.view(p.base), p.view(None)):
        seen += [m.group(1) for m in (form.match(i) for _, i in p.numbered(view.ids())) if m]
    seen += [m.group(1) for m in (form.match(t) for t in p.held(B.RESERVED_REF)) if m]
    n = max((int(s) for s in seen), default=0) + 1
    width = max([3] + [len(s) for s in seen])
    got: list[tuple[str, str]] = []
    tries = 0
    while len(got) < count:
        tries += 1
        if tries > count + 50:
            v.refuse(f"fifty numbers of {prefix} in a row were taken while trying. Something "
                     "else is reserving in a loop; nothing more was reserved.")
        ident = f"{prefix}-{n:0{width}d}"
        tag = f"{product}/{ident}" if product else ident
        ref = f"{B.RESERVED_REF}{tag}"
        git(p.root, "tag", "-a", f"id/{tag}", "-m", message(who, branch, f"reserve {tag}"), p.base)
        mine = git(p.root, "rev-parse", ref).stdout.strip()
        outcome, said = p.push([f"{ref}:{ref}"], {ref: mine})
        so_far = f"Reserved so far: {', '.join(shown for _, shown in got) or 'none'}."
        if outcome == "unknown":
            v.refuse(f"the push of {tag} may or may not have landed: the remote did not answer "
                     f"({said}). The local tag is kept; `list` says whether it is there. {so_far}")
        if outcome == "failed":
            git(p.root, "tag", "-d", f"id/{tag}", check=False)
            v.refuse(f"the push of {tag} did not go through ({said}), and the remote does not "
                     f"hold it. {so_far}")
        if outcome == "rejected":
            git(p.root, "tag", "-d", f"id/{tag}", check=False)
            p.fetch(so_far)
            held = p.held(B.RESERVED_REF).get(tag)
            if held is None:
                v.refuse(f"the remote refused {ref} and does not hold it: a hook, a protection or "
                         f"a permission, not another reservation. {so_far}")
            n += 1                       # somebody took it a moment ago: the next one
            continue
        got.append((ident, f"{product}:{ident}" if product else ident))
        n += 1
    return got


# Files a renumbering does not rewrite, though the branch changed them: the review's log is
# appended to and never rewritten, and a delivered policy is for whoever runs a join to carry.
NOT_RENUMBERED = ("revisione.md", "contribution-policy.json")
# What a number a merged thread created calls for, found wrong at a join: `join` leaves out
# before merging a thread whose new number is taken or not its own, so this is what is left.
AT_JOIN = ("A number a thread this join merged created is never renumbered at the join: whoever "
           "decides abandons it (`join --abandon`) and opens it again without that thread, "
           "which waits for a later join while the skill of whoever holds it renumbers it on "
           "its branch.")


def _at_join(p: "Project", ref: str, thread: str | None = None) -> str:
    """`AT_JOIN` as the join's branch at `ref` reads it: from `v.PARTIAL_LANDING_SINCE` pinned
    there, the thread is left out by `join --drop`, which resumes the join without it."""
    if not v.rules_hold(B.project_at(p.root, ref), v.PARTIAL_LANDING_SINCE):
        return AT_JOIN
    short = thread[len(p.prefix):] if thread and thread.startswith(p.prefix) else thread
    return ("A number a thread this join merged created is never renumbered at the join: whoever "
            f"decides leaves that thread out, `join{_jflag(p, ref)} --drop {short or '<thread>'}`, "
            "which resumes "
            "the join without it, and the thread waits for a later join while the skill of "
            "whoever holds it renumbers it on its branch.")


def _leave_out(p: "Project", ref: str, threads, who: str) -> str:
    """The way to leave `threads` out of the open join, as its branch at `ref` reads it: from
    `v.PARTIAL_LANDING_SINCE` pinned there, `join --drop`, which resumes it without them; before,
    the join abandoned and opened again without them. From `v.AREA_LOCKS_SINCE`, with the join's
    `--join <n>`."""
    J = _jflag(p, ref)
    if not v.rules_hold(B.project_at(p.root, ref), v.PARTIAL_LANDING_SINCE):
        return f"`join{J} --abandon` and a join without it"
    names = sorted({t[len(p.prefix):] if t.startswith(p.prefix) else t for t in threads})
    return (f"`join{J} " + " ".join(f"--drop {t}" for t in names or ["<thread>"])
            + f" --who \"{who}\"`, which resumes the join without it")


def cmd_renumber(p: Project, args) -> int:
    """`renumber <ID>`, SINCE 4.12.0: an identifier this branch created, given the next number
    reserved for it. Run by the skill of whoever holds the branch, as soon as the validator
    with `--base` or `sync` sees the number taken -- created on the main line too, or written
    with no reservation --, and never for a thread at a join: `join` leaves out, before merging
    it, a thread that creates a number the join already created or one with no reservation of
    its own, and the thread goes back to whoever holds it; one found after the merge is for
    whoever runs the join (`AT_JOIN`). On a join's branch it renumbers only what the join itself
    created.

    It reserves the number first (the network), then renames the files whose name carries the
    old one and rewrites it in the files this branch changed since it parted from the main
    line -- the only ones that can name a number the branch created --, `_filoni/` included:
    `effetti.md`, `scelte.md`, `consegne/`. For a family numbered per product, a file of another
    product keeps a bare mention, which is that product's own number, and is named; a file the
    scan does not read belongs to the product its path says, as the validator reads it. It
    regenerates the views and commits, and pushes nothing but the reservation's tag: the branch
    goes by the steps of any push. What it cannot change it says: the review's log,
    `revisione.md`, which is appended to; a delivered `contribution-policy.json`; the messages
    of commits; other branches; a claim on the old number; the exchange, which is one machine's.

    It refuses, before reserving anything: a tree with changes or with files git does not
    track -- on a join's branch, from `v.PARTIAL_LANDING_SINCE` pinned there, the texts of the
    join until `join --corrections` commits them --; a number the branch shares with the main
    line; on a join's branch, a number a thread it merged created; commits pushed to the same
    branch from another clone that may name the number, which `sync` brings in first; and a
    number that is not taken -- the main line does not declare it, nor the same branch pushed
    from another clone, and its reservation, fetched now, is this branch's or, on a join's
    branch from `v.PARTIAL_LANDING_SINCE` pinned there, of a join abandoned and kept that this
    one resumes (`B.resumed_joins`), as `BR003` reads it."""
    who = p.who(args.who)
    branch = p.branch()
    if not branch.startswith(p.prefix):
        v.refuse(f"on {branch}, not on a work branch: a number is renumbered on the branch that "
                 "created it, and the main line is written only by `join --merge`.")
    if git(p.root, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse("the working tree has uncommitted changes. Commit them first: the renumbering "
                 "is a commit of its own.")
    # From `v.PARTIAL_LANDING_SINCE` pinned on a join's branch: its texts, its resumes.
    partial = branch[len(p.prefix):].startswith(B.JOIN) and \
        v.rules_hold(B.project_at(p.root, "HEAD"), v.PARTIAL_LANDING_SINCE)
    loose = [x for x in git(p.root, "ls-files", "--others", "--exclude-standard",
                            "-z").stdout.split("\0") if x]
    if loose:
        v.refuse(f"files git does not track are in the documentation ({', '.join(loose[:5])}"
                 + (", ..." if len(loose) > 5 else "") + "). Commit them or move them out "
                 "first: the renumbering reads the tree, and would neither rewrite them nor "
                 "commit what it computed from them."
                 + (f" On a join's branch the texts of the join, in `{E_THREADS}/"
                    f"{branch[len(p.prefix):]}/`, are among them until `join --corrections` "
                    "commits them: run it first." if partial else ""))
    key, _ = p.element(args.ident)
    scope, old = key
    prefix = old.split("-", 1)[0]
    p.fetch()
    head = p.view(None)
    if key not in head.ids():
        v.refuse(f"{args.ident} is not declared on {branch}: nothing to renumber.")
    try:
        start = B.shared(p.root, "HEAD", p.base, p.registry, p.scan)
    except B.BranchError as e:
        v.refuse(f"the common history of {branch} and {p.base} could not be read: {e}")
    if key in start:
        v.refuse(f"{args.ident} was not created on {branch}: the history it shares with "
                 f"{p.base} declares it. A number is renumbered on the branch that created it.")
    product = scope.removeprefix("product:") if prefix in p.local else None
    if branch[len(p.prefix):].startswith(B.JOIN):
        for name, sha in _joined(p, "HEAD"):
            if key in p.view(sha).ids():
                v.refuse(f"{args.ident} comes from {name}, which this join merged. "
                         f"{_at_join(p, 'HEAD', name)}")
    own = f"refs/remotes/{p.remote}/{branch}"
    on_own = False
    if git(p.root, "rev-parse", "--verify", "-q", own, check=False).returncode == 0 and \
            git(p.root, "merge-base", "--is-ancestor", own, "HEAD", check=False).returncode:
        try:
            with_own = B.shared(p.root, "HEAD", own, p.registry, p.scan)
        except B.BranchError as e:
            v.refuse(f"the common history of {branch} and {own} could not be read: {e}")
        if key in with_own:
            v.refuse(f"{p.remote}/{branch} has commits this clone does not, pushed from "
                     f"elsewhere, and {args.ident} was there before the two parted: they may "
                     f"name it, and would come in with the old number. `sync` brings them in "
                     "first; then renumber.")
        on_own = key in p.view(own).ids()
    tag_old = f"{product}/{old}" if product else old
    reserved = p.held(B.RESERVED_REF).get(tag_old)
    # A number reserved for a join abandoned and kept that this one resumes is this join's, as
    # `BR003` reads it: renumbered, it would be one `BR003` accepts.
    resumed = B.resumed_joins(p.root, "HEAD", p.base, p.prefix) if partial else set()
    held_by = (reserved or {}).get("branch")
    # A lightweight tag is no reservation, as `BR003` reads it: its message is a commit's.
    if not (key in p.view(p.base).ids() or on_own or reserved is None
            or (held_by != branch and held_by not in resumed)
            or git(p.root, "cat-file", "-t", reserved["object"],
                   check=False).stdout.strip() != "tag"):
        v.refuse(f"{args.ident} is not taken: {p.base} does not declare it, nor {p.remote}/"
                 f"{branch}, and its reservation, fetched now, is "
                 + (f"of {held_by}, the join abandoned that this one resumes (`join --from`), "
                    f"whose tip `{B.SAVED_REF[len('refs/tags/'):]}{held_by[len(p.prefix):]}` "
                    "keeps: the number is this join's" if held_by in resumed else
                    "this branch's")
                 + ". A `BR003` seen before this fetch read the reservations this clone had then: "
                 "run `check` again.")
    (new, shown), = _reserve_numbers(p, who, branch, prefix, product, 1)

    base = git(p.root, "merge-base", "HEAD", p.base).stdout.strip()
    listing = git(p.root, "diff", "--name-only", "-z", "--relative", "--no-renames", base,
                  "HEAD").stdout
    changed = [c for c in listing.split("\0") if c and (p.root / c).is_file()]
    index = v.ReferenceIndex(list(head.arts), p.registry)
    owner = {a.rel.replace("\\", "/"): index.owner(a) for a in head.arts}
    token = re.compile(rf"(?:\b([a-z0-9][a-z0-9-]*):)?\b{re.escape(old)}\b")

    def mine(rel: str) -> bool:
        # Whether a bare mention in `rel` names this number: for a family numbered per product,
        # only in a file of the same product, or in what a thread keeps beside the documents. A
        # file the scan does not read is placed by its path, as the validator places one.
        if product is None or rel.split("/", 1)[0] == E_THREADS:
            return True
        held = owner.get(rel) or index.owner(types.SimpleNamespace(rel=rel, type=None))
        return held == scope

    def swap(text: str, rel: str) -> str:
        def one(m: re.Match) -> str:
            named = m.group(1)
            if product is not None and (named != product if named else not mine(rel)):
                return m.group(0)
            return (f"{named}:" if named else "") + new
        return token.sub(one, text)

    def stopped(e: BaseException, finish: str = "") -> None:
        # The tree was clean when it began, so going back is one command; the number is burned.
        why = f" ({e})" if isinstance(e, OSError) else ""
        v.refuse(f"the renumbering stopped before its commit{why}: what it renamed and rewrote "
                 f"so far is in the tree, not committed, and {shown} is reserved, burned whether "
                 "used or not. The tree was clean when it began: `git reset --hard` brings it "
                 "back, and `renumber` run again takes a new number" + finish + ".")

    renamed, rewritten, left, elsewhere, unread = [], [], [], [], []
    try:
        for rel in changed:
            if PurePosixPath(rel).name in NOT_RENUMBERED:
                if token.search((p.root / rel).read_text(encoding="utf-8", errors="replace")):
                    left.append(rel)
                continue
            target = swap(rel, rel)
            if target != rel:
                (p.root / target).parent.mkdir(parents=True, exist_ok=True)
                git(p.root, "mv", "--", rel, target)
                renamed.append(f"{rel} -> {target}")
            path = p.root / target
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                unread.append(target)
                continue
            after = swap(text, rel)
            if after != text:
                path.write_text(after, encoding="utf-8")
                git(p.root, "add", "--", target)
                rewritten.append(target)
            if product is not None and not mine(rel) and \
                    any(m.group(1) is None for m in token.finditer(after)):
                elsewhere.append(target)
    except (SystemExit, OSError) as e:
        stopped(e)
    if not renamed and not rewritten:
        v.refuse(f"no file this branch changed names {args.ident}: nothing was renamed or "
                 f"rewritten, and {shown} stays reserved, unused.")
    try:
        views = _regenerate(p.root)
    except (SystemExit, OSError) as e:
        stopped(e, "; or, the cause gone, `check` regenerates the views, and `git add` and "
                   "`git commit` finish this one")
    try:
        git(p.root, "commit", "-q", "-m",
            message(who, branch, f"Renumber {args.ident} as {shown}"))
    except (SystemExit, OSError) as e:
        stopped(e, "; or, the cause gone, `git commit` finishes this one")
    say(f"{args.ident} is {shown} on {branch}, committed: {len(rewritten)} files rewritten"
        + (f", {len(renamed)} renamed" if renamed else "")
        + (f", the views regenerated ({', '.join(views)})" if views else "") + ".")
    for line in renamed:
        say(f"  renamed {line}")
    for rel in elsewhere:
        say(f"  {rel}: a bare {old} left, the number of its own product")
    claimed = p.held(B.CLAIM_REF).get(f"{product}/{old}" if product else old)
    not_changed = [f"{rel}, appended to or for whoever runs a join to carry" for rel in left]
    not_changed += [f"{rel}, not text it can read" for rel in unread]
    not_changed += ["the messages of commits that name it", "other branches",
                    f"the exchange, where a folder named {old} is one machine's"]
    if claimed:
        not_changed.append(f"the claim on {args.ident}, of {claimed.get('branch', '?')}")
    say(f"Not changed, naming {args.ident} still: " + "; ".join(not_changed) + ".")
    tag_new = f"{product}/{new}" if product else new
    say(f"The branch was not pushed -- only the reservation's tag, `id/{tag_new}`, was --: push "
        "it by the steps of any push.")
    return 0


def cmd_list(p: Project, args) -> int:
    p.fetch()
    data = _list_data(p, args.stale_days)
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    _say_list(p, data)
    return 0


def _list_data(p: Project, stale_days: int, only: str | None = None) -> dict:
    """What `list` shows, read from the references the last fetch left: no network. With
    `only`, that branch's row alone, which is what `check` prints, and nothing else is read.
    From `v.AREA_LOCKS_SINCE` pinned on the main line, the joins open (`joins`), each with its
    areas, its locks, who opened it and since when, whether its branch is on the remote and the threads it
    merged -- read on its local branch where this clone has one that holds the remote's --; their
    locks are no claims to release, and are not among `claims_without_branch`; and the locks each
    join by area with its branch on the remote holds and does not write (`unused_locks`)."""
    claims = p.held(B.CLAIM_REF)
    reserved = p.held(B.RESERVED_REF)
    now = datetime.now().astimezone()
    rows = []
    for ref, branch in sorted(remote_work_branches(p).items(), key=lambda kv: kv[1]):
        if only is not None and branch != only:
            continue
        last = git(p.root, "log", "-1", "--format=%an%x00%aI", ref).stdout.strip().split("\x00")
        behind, ahead = git(p.root, "rev-list", "--left-right", "--count",
                            f"{p.base}...{ref}").stdout.split()
        start = B.merge_base(p.root, p.base, ref)
        touched = B.touched(p.view(ref), p.view(start))
        when = datetime.fromisoformat(last[1]) if len(last) > 1 else None
        rows.append({
            "branch": branch, "last_author": last[0], "last_commit": last[1] if when else None,
            "stale": bool(when and now - when > timedelta(days=stale_days)),
            "ahead": int(ahead), "behind": int(behind),
            "claims": sorted(t for t, c in claims.items() if c.get("branch") == branch),
            "reserved": sorted(t for t, c in reserved.items() if c.get("branch") == branch),
            "touches": {k: w for k, w in sorted(touched.items())},
        })
    if only is not None:
        return {"base": p.base, "branches": rows}
    branches = {r["branch"] for r in rows}
    pinned = areas_locked(p)
    orphans = {t: c for t, c in sorted(claims.items()) if c.get("branch") not in branches
               and not (pinned and B.lock_area(t) is not None)}
    delegations = {c.get("to", t): c for t, c in sorted(p.held(B.DELEGATION_REF).items())}
    landed: dict[str, str] = {}
    unused: dict[str, list[str]] = {}
    joins: list[dict] = []
    if pinned:
        for branch, j in _open_joins(p).items():
            local = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}",
                        check=False).stdout.strip()
            there = f"refs/remotes/{p.remote}/{branch}"
            # One whose branch the remote no longer has merges nothing more: what a branch left
            # in this clone merged is not said, as the to-do does not.
            ref = ((branch if local and git(p.root, "merge-base", "--is-ancestor", there, local,
                                            check=False).returncode == 0 else there)
                   if j.remote else None)
            joins.append({"number": j.number, "branch": branch, "areas": sorted(j.areas),
                          "locks": sorted(j.locks), "who": j.who, "when": j.when,
                          "on_remote": j.remote,
                          "merged": sorted({n for n, _ in _joined(p, ref)}) if ref else []})
        # By number, as the to-do says them: the branches' order puts ricongiungimento-10 first.
        joins.sort(key=lambda x: (x["number"] is None, x["number"] or 0, x["branch"]))
    if main_roles(p).get("mode") == "additive":
        opened = _open_joins(p)
        joining = set(opened)
        # From `v.AREA_LOCKS_SINCE`: the locks each join by area holds and does not write, on its
        # true diff -- its branch here where this clone has one, the remote's otherwise --, which
        # `--finish` lets go.
        for j in opened.values() if pinned else ():
            if j.single or j.number is None or not j.remote:
                continue
            here = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{j.branch}",
                       check=False).returncode == 0
            spare = _unused_locks(j, _join_areas(
                p, j.branch if here else f"refs/remotes/{p.remote}/{j.branch}", False, raw=True))
            if spare:
                unused[j.branch] = [B.lock_area(n) for n in spare]
        for name in git(p.root, "for-each-ref", "--format=%(refname:short)", "refs/heads/").stdout.split():
            if not name.startswith(p.prefix):
                continue
            at = _landed_at(p, name)
            if at:
                landed[name] = _landed_note(p, name, at)
            elif name[len(p.prefix):].startswith(B.JOIN) and name not in joining:
                landed[name] = (f"{name} is the branch of a join closed or abandoned: remove it "
                                f"here: {_remove_hint(p, name, force=True)}.")
    return {"base": p.base, "branches": rows, "claims_without_branch": orphans,
            "delegations": delegations, "landed": landed, "unused_locks": unused,
            **({"joins": joins} if pinned else {})}


def _say_list(p: Project, data: dict) -> None:
    rows, orphans = data["branches"], data["claims_without_branch"]
    delegations, landed = data["delegations"], data["landed"]
    for name, c in delegations.items():
        say(f"delegation: {name} holds {', '.join(f'`{a}`' for a in B.DELEGATION)}, given by "
            f"{c.get('who', '?')} on {c.get('when', '?')}.")
    if not rows:
        say(f"No work branch on {p.remote} under {p.prefix}.")
    for r in rows:
        _say_row(p, r)
    # From `v.AREA_LOCKS_SINCE`: the joins open, each with its areas; one whose branch is not on
    # the remote, left by a join closed or abandoned while it took an area more, with the line
    # that lets its locks go. Below the pin a lock left so is a claim without a branch, as the
    # plugin of that version said.
    for j in data.get("joins", []):
        what = "every area" if B.AREA_ALL in j["areas"] else ", ".join(j["areas"]) or "nothing"
        say(f"join open: {j['branch']} by {j['who']} since {j['when']}, holding {what}"
            + (f"; merged: {', '.join(j['merged'])}" if j["merged"] else "") + "."
            + ("" if j["on_remote"] else
               f" It has no branch on {p.remote}: its locks keep its areas from everybody. "
               + (f"`join --abandon --join {j['number']} --who \"<name>\"` lets them go."
                  if j["number"] is not None else
                  "Its branch is no join's: `release " + " ".join(j["locks"])
                  + " --who \"<name>\" --theirs` lets them go once their person agrees.")))
    for tag, c in orphans.items():
        say(f"claim without a branch: {tag} by {c.get('who', '?')} for {c.get('branch', '?')} "
            f"since {c.get('when', '?')}. Landed or abandoned: `release` it once its person agrees.")
    for note in landed.values():
        say(note)
    for branch, areas in data.get("unused_locks", {}).items():
        number = branch[len(p.prefix) + len(B.JOIN):]
        say(f"{branch} holds and does not write, on its true diff, "
            + ", ".join(f"`{a}`" for a in areas)
            + f": `join --join {number} --finish` lets "
            + ("it" if len(areas) == 1 else "them") + " go, in the push that signs.")


def _say_row(p: Project, r: dict) -> None:
    flag = "  STALE" if r["stale"] else ""
    say(f"{r['branch']}: {r['ahead']} ahead, {r['behind']} behind {p.base}; last commit by "
        f"{r['last_author']} {r['last_commit'] or ''}{flag}")
    joining = r["branch"][len(p.prefix):].startswith(B.JOIN)
    locks = [B.lock_area(t) for t in r["claims"]]
    if r["claims"] and joining and None not in locks and areas_locked(p):
        # From `v.AREA_LOCKS_SINCE`: a join's claims are its locks, said by area; the JSON keeps
        # the names of the tags.
        say("  locks: " + ("every area" if B.AREA_ALL in locks else ", ".join(sorted(locks))))
    elif r["claims"]:
        say(f"  claims: {', '.join(r['claims'])}")
    if r["reserved"]:
        say(f"  reserved: {', '.join(r['reserved'])}")
    for ident, what in r["touches"].items():
        mark = "" if ident in r["claims"] or joining else "  (not claimed)"
        say(f"  changes {ident}: {'; '.join(what)}{mark}")


# Where a join is reviewed before anybody decides, and its acts of decision come after the
# review, as states and names: the order `join` says what is left in.
REVIEW_BEFORE_DECIDING_SINCE = "4.12.0"

# When the last fetch is old enough for `check` to say so: the main line of a documentation
# several people write moves in hours, and a branch compared with a main line of yesterday is
# compared with somebody else's past.
FETCH_OLD = timedelta(hours=12)


def last_fetch(root: Path) -> datetime | None:
    """The newest `FETCH_HEAD` of the repository and of its worktrees: every `git fetch`
    rewrites the one of the worktree it runs in, even when it brings nothing, so the newest
    of them is when this clone last asked the remote. None when there is none: a clone writes
    no `FETCH_HEAD`, so a clone never fetched since has a main line of unknown age, and is not
    said never to have asked the remote."""
    common = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir",
                 check=False).stdout.strip()
    if not common:
        return None
    base = Path(common)
    heads = [base / "FETCH_HEAD", *sorted((base / "worktrees").glob("*/FETCH_HEAD"))]
    times = [h.stat().st_mtime for h in heads if h.is_file()]
    return datetime.fromtimestamp(max(times)).astimezone() if times else None


def _ago(when: datetime, now: datetime) -> str:
    minutes = int((now - when).total_seconds() // 60)
    if minutes < 60:
        return "just now" if minutes < 2 else f"{minutes} minutes ago"
    hours = minutes // 60
    if hours >= 48:
        return f"{hours // 24} days ago"
    return f"{hours} hour{'s' if hours > 1 else ''} ago"


def _lend_exchange(root: Path, there: Path, inside: Path) -> None:
    """This machine's exchange, where the base's `sessions.yaml` looks for it from a temporary
    worktree: a symbolic link, made only inside that temporary folder, so that `EXC001`-`EXC007`
    read the same place on both sides and only what the branch changes about them is new -- but
    a copy of credentials under the folder that holds the repositories, which `EXC005` looks for
    from where each side is, and the base, in the temporary folder, does not see: that one is
    detailed each time. A link that cannot be made is said, on the error stream: every exchange
    finding then counts as new."""
    try:
        _, real = v.load_exchange(root)
        _, seen = v.load_exchange(there)
    except SystemExit:                   # an `exchange` that is not a place: the branch says it
        return
    if real is None or seen is None or not real.is_dir() or seen.exists():
        return
    try:
        seen.resolve().relative_to(inside.resolve())
        seen.parent.mkdir(parents=True, exist_ok=True)
        seen.symlink_to(real, target_is_directory=True)
    except (ValueError, OSError) as e:
        print(f"check: {real} could not be lent to the run on the main line ({e}), so every "
              "exchange finding counts as new.", file=sys.stderr)


def _git_said(r: subprocess.CompletedProcess) -> str:
    """The last line git wrote of why it failed, short."""
    lines = (r.stderr or r.stdout or "").strip().splitlines()
    return (lines[-1] if lines else f"exit {r.returncode}")[:200]


def _checkout_apart(p: Project, ref: str, tree: Path) -> str | None:
    """`ref` checked out at `tree` in a repository of its own, which writes nothing in this
    one's git folder: what `check` reads the base in where that folder is read only, as in
    Codex's sandbox (`workspace-write`), where `git worktree add` cannot make its entry under
    `.git/worktrees` (G-13, 4.23.0). The objects read through `objects/info/alternates`, every
    ref copied, the detached HEAD at `ref`'s commit and the shallow boundary as here; the
    configuration is the new repository's, not this one's. None when it is there, or why not."""
    sha = git(p.root, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}", check=False)
    common = git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir", check=False)
    refs = git(p.root, "for-each-ref", "--format=%(objectname) %(refname)", check=False)
    for r in (sha, common, refs):
        if r.returncode:
            return _git_said(r)
    form = git(p.root, "rev-parse", "--show-object-format", check=False).stdout.strip()
    made = git(tree.parent, "init", "-q",
               *(["--object-format", form] if form and form != "sha1" else []), str(tree),
               check=False)
    if made.returncode:
        return _git_said(made)
    own, there = tree / ".git", Path(common.stdout.strip())
    try:
        (own / "objects" / "info").mkdir(parents=True, exist_ok=True)
        (own / "objects" / "info" / "alternates").write_text(f"{there / 'objects'}\n",
                                                            encoding="utf-8")
        if (there / "shallow").is_file():
            shutil.copyfile(there / "shallow", own / "shallow")
    except OSError as e:
        return str(e)[:200]
    # Through `update-ref`, whatever refs backend `git init` chose here.
    lines = "".join(f"update {name} {obj}\n" for obj, _, name in
                    (line.partition(" ") for line in refs.stdout.splitlines()) if name)
    lines += f"option no-deref\nupdate HEAD {sha.stdout.strip()}\n"
    r = subprocess.run(["git", "-C", str(tree), "update-ref", "--stdin"], input=lines,
                       capture_output=True, text=True, env=ENV)
    if r.returncode:
        return _git_said(r)
    r = git(tree, "read-tree", "--reset", "-u", "HEAD", check=False)
    return _git_said(r) if r.returncode else None


def _findings_at(p: Project, ref: str) -> tuple[list[dict] | None, str]:
    """What the validator says of `ref` on its own, in a worktree detached there: the base the
    branch's findings are told apart from, and an empty reason; None and why when it cannot be
    read. Where the worktree cannot be added -- this repository's git folder read only, as in
    Codex's sandbox --, in a repository of its own (`_checkout_apart`), from 4.23.0: before,
    every finding counted as new there. Without `GITHUB_HEAD_REF`, which the validator reads
    for the branch where HEAD is detached: the base is no branch of the mode."""
    try:
        with tempfile.TemporaryDirectory(prefix=v._temporary.prefix("check")) as tmp:
            tree = Path(tmp) / "tree"
            added = git(p.root, "worktree", "add", "-q", "--detach", str(tree), ref, check=False)
            if added.returncode:
                apart = _checkout_apart(p, ref, tree)
                if apart is not None:
                    return None, (f"a worktree could not be added ({_git_said(added)}), nor a "
                                  f"repository of its own made in the temporary folder ({apart})")
            try:
                where = B.prefix(p.root)
                base_root = tree / where if where else tree
                _lend_exchange(p.root, base_root, Path(tmp))
                r = _validator("--root", str(base_root), "--json", env={"GITHUB_HEAD_REF": None})
                try:
                    return json.loads(r.stdout).get("findings", []), ""
                except ValueError:
                    return None, f"the validator gave no report on it (exit {r.returncode})"
            finally:
                if not added.returncode:
                    git(p.root, "worktree", "remove", "--force", str(tree), check=False)
    except OSError as e:
        return None, f"no temporary folder to read it in ({e})"


def cmd_check(p: Project, args) -> int:
    """The round the work repeats most: the views regenerated, the validator with `--base` on
    this branch, and this branch's row of `list` -- all offline. It fetches nothing: it says
    when the last fetch was, and asks for one when it is old. A few lines, and the detail only
    of what is new against the main line as the last fetch brought it. The row is the branch
    as the remote had it at the last fetch or push, as `list` reads it: what is committed and
    not pushed is not in it. Exit 1 when the validator finds an error or refuses to write a
    view a person maintains -- one without the generator's line, which it leaves as it is --,
    as the validator does. Outside a work branch -- the main checkout -- it writes no view:
    the main line's are written by whoever lands on it, so it says which are out of date. On the
    branch of a join by area (`v.AREA_LOCKS_SINCE`), the areas its true diff writes outside the
    locks the last fetch says it holds, which `--finish` refuses (P3), with the ways out --
    `outside_locks` in the JSON --, and the locks it holds and does not write, which `--finish`
    lets go -- `unused_locks` --; the exit stays the validator's. Where the main line cannot be
    read -- from 4.23.0 it is read where git's folder is read only, as in Codex's sandbox -- it
    says why, `not_compared` in the JSON, and how to read it outside the sandbox."""
    now = datetime.now().astimezone()
    fetched = last_fetch(p.root)
    has_base = not git(p.root, "rev-parse", "--verify", "-q", p.base, check=False).returncode
    branch = git(p.root, "symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.strip()
    working = branch.startswith(p.prefix)
    r = _validator("--root", str(p.root), "--emit-index", "--json",
                   *([] if working else ["--check"]), *(["--base", p.base] if has_base else []))
    try:
        report = json.loads(r.stdout)
    except ValueError:
        said, mine = (r.stderr or "").strip(), "framework-data-ai: "
        # The validator's own refusal, as `v.refuse` prints it -- a view it could not write, in
        # a folder a sandbox keeps read only (after the review of the final diff, 4.23.0) -- is
        # said whole, with the command to run outside it; anything else by its end.
        if r.returncode == 2 and said.startswith(mine) and "\n" not in said:
            v.refuse(f"check: {said[len(mine):]}"
                     + (f" The command: `work.py --root {p.root} check`."
                        if "could not be written" in said else ""))
        v.refuse(f"the validator gave no report (exit {r.returncode}): {said[-300:]}")
    found = report.get("findings", [])
    before, why = _findings_at(p, p.base) if has_base else (None, f"no {p.base} in this clone")
    seen = {(f.get("code"), f.get("path")) for f in before or []}
    new = [f for f in found if (f.get("code"), f.get("path")) not in seen]
    counts = {lvl: sum(1 for f in found if f.get("level") == lvl)
              for lvl in ("error", "warn", "info")}
    row = None
    if has_base and working:
        row = next(iter(_list_data(p, 7, only=branch)["branches"]), None)
    join, outside, spare = None, {}, []
    if has_base and working and branch[len(p.prefix):].startswith(B.JOIN):
        join = _open_joins(p).get(branch)
        if join is not None and not join.single:
            found = _join_areas(p, "HEAD", False, raw=True)
            outside = _outside_locks(join, found)
            spare = _unused_locks(join, found) if areas_locked(p) else []
    stale = fetched is None or now - fetched > FETCH_OLD
    refused = report.get("hand_maintained", [])
    failed = 1 if counts["error"] or refused else 0
    if args.json:
        print(json.dumps({"base": p.base, "last_fetch": fetched.isoformat() if fetched else None,
                          "fetch_old": stale, "generated": report.get("generated", []),
                          "out_of_date": report.get("out_of_date", []),
                          "hand_maintained": refused, "counts": counts, "new": new,
                          "compared": before is not None,
                          "not_compared": None if before is not None else why, "branch": row,
                          "outside_locks": {a: list(w) for a, w in outside.items()},
                          "unused_locks": [B.lock_area(n) for n in spare]}, indent=2,
                         ensure_ascii=False))
        return failed
    said = (f"as the last fetch left it (last fetch {_ago(fetched, now)})" if fetched
            else "as this clone has it (no fetch since the clone, or none recorded: its age is "
                 "unknown)")
    say(f"check: {branch or 'HEAD'} against {p.base} {said}."
        + ((" Fetch before pushing -- `work.py list`, or `sync --no-push` when the main line "
            "has moved: a main line " + ("this old" if fetched else "of unknown age")
            + " lets through what the real one would not.") if stale else ""))
    generated, behind = report.get("generated", []), report.get("out_of_date", [])
    if not working:
        say(f"views: none written, {branch or 'HEAD'} not being a work branch: the main line's "
            "are written by whoever lands on it"
            + (f"; out of date here: {', '.join(behind)}" if behind else "; as they derive"))
    else:
        say(f"views: {len(generated)} regenerated: {', '.join(generated)}" if generated
            else "views: as they derive")
    for rel in refused:
        say(f"  {rel}: not written -- it does not carry the generator's line, so a person "
            "maintains it: theirs to move elsewhere what it holds that front matter cannot "
            "express, or to delete it if it is derived")
    # Why the base was not read, and the way to read it where a sandbox keeps the folders it
    # needs read only (4.23.0): never every finding counted as new and nothing more said.
    base_note = ("" if before is not None else
                 f"; {p.base} could not be read ({why}), so every finding counts as new. Where a "
                 "sandbox keeps git's folder and the temporary one read only, it is read outside "
                 f"it: `work.py --root {p.root} check` in a terminal of the person's, or approved "
                 "to run outside the sandbox" if has_base
                 else f"; no {p.base} in this clone, so every finding counts as new")
    say(f"validator: {counts['error']} errors, {counts['warn']} warnings, {counts['info']} info; "
        f"{len(new)} not on {p.base}{base_note}.")
    order = {"error": 0, "warn": 1, "info": 2}
    for f in sorted(new, key=lambda f: (order.get(f.get("level"), 3), f.get("code", ""),
                                        f.get("path", "")))[:20]:
        say(f"  {f.get('level')} {f.get('code')} {f.get('path')}: {str(f.get('message'))[:200]}")
    if len(new) > 20:
        say(f"  and {len(new) - 20} more: `validate.py --root {p.root} --base {p.base} --all`")
    # The messages are cut above, and the way out of these two comes past the cut.
    if any(f.get("code") in ("BR001", "BR003") for f in new):
        at_join = working and branch[len(p.prefix):].startswith(B.JOIN)
        say("A `BR001` or `BR003` is a number this branch created, taken or not reserved for it: "
            "`work.py renumber <ID>` gives it the next one, reserved"
            + (f", when the join itself wrote it. {_at_join(p, 'HEAD')}" if at_join else "."))
    if row is not None:
        _say_row(p, row)
    if outside:
        say(_outside_said(p, join, outside, "<name>") + "\n`join --finish` refuses it.")
    if spare:
        say(_unused_said(join, spare))
    return failed


def cmd_release(p: Project, args) -> int:
    who = p.who(args.who)
    p.fetch()
    claims = p.held(B.CLAIM_REF)
    # A join's lock by its name (`B.lock_area`), at every pin: no identifier is one.
    tags = [w if B.lock_area(w) is not None else p.element(w, known=False)[1] for w in args.ids]
    roles = main_roles(p)
    # In the additive mode, from `v.ROLES_SINCE` pinned on the main line: somebody else's claim
    # is released by whoever holds `join`, for a thread abandoned; from `v.DECISIONS_SINCE`
    # (§3.1): an open decision is not left without the entries it is decided with
    # (`decide_with`), which its thread holds.
    additive = roles.get("mode") == "additive"
    gated = additive and roles_on(p)
    together = additive and v.rules_hold(B.project_at(p.root, p.base), v.DECISIONS_SINCE)
    for tag in tags:
        if tag not in claims:
            v.refuse(f"{tag} has no claim on {p.remote}.")
        if B.lock_area(tag) is not None:
            # At every pin: a join's lock whose branch is not on the remote -- left by a join
            # closed or abandoned while somebody took an area more, or naming a branch that is no
            # join's -- goes as a claim without a branch, the line `list` and the to-do give; while
            # that branch is there, the lock goes with its join.
            branch = str(claims[tag].get("branch", ""))
            if branch and git(p.root, "rev-parse", "--verify", "-q",
                              f"refs/remotes/{p.remote}/{branch}", check=False).returncode == 0:
                j = _open_joins(p).get(branch)
                v.refuse(f"{tag} is a lock of {branch}, which is on {p.remote}: a join's locks go "
                         "with the join"
                         + (f", `join --abandon{j.flag() if areas_locked(p) else ''} --who "
                            f"\"{who}\"` or its landing"
                            if j is not None and j.number is not None else "")
                         + ". Nothing was released.")
            # From `v.AREA_LOCKS_SINCE` pinned on the main line: a numbered join's branch gone
            # from the remote but kept in this clone with commits nothing on the remote holds, its
            # tip not saved -- `join --abandon` saves it first (`salvataggio/`), which `--from`
            # resumes. Below the pin no abandonment saves, and the lock goes as the line says.
            name = branch[len(p.prefix):] if branch.startswith(p.prefix) else ""
            if (areas_locked(p) and name.startswith(B.JOIN) and name[len(B.JOIN):].isdigit()
                    and git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}",
                            check=False).returncode == 0
                    and git(p.root, "rev-parse", "--verify", "-q", f"{B.SAVED_REF}{name}",
                            check=False).returncode != 0
                    and git(p.root, "rev-list", "-n", "1", f"refs/heads/{branch}", "--not",
                            f"--remotes={p.remote}", check=False).stdout.strip()):
                v.refuse(f"{tag} is a lock of {branch}, gone from {p.remote} but kept in this "
                         "clone with no `salvataggio/` of its tip: `join --abandon"
                         f" --join {name[len(B.JOIN):]} --who \"{who}\"` saves it and takes the locks off. Nothing was "
                         "released.")
        holder = claims[tag].get("who")
        if holder != who and not args.theirs:
            v.refuse(f"{tag} is claimed by {holder}, not by {who}. Releasing somebody else's "
                     "claim removes the one thing that tells others it is taken: do it only "
                     "with them, and say so with `--theirs`.")
        if holder != who and gated:
            # From `v.PRODUCT_ROLES_SINCE`, on the areas of the element, on the main line.
            needs(p, roles, who, "join", f"{tag} is claimed by {holder}: releasing somebody "
                  "else's claim, for a thread abandoned, is an act of `join`",
                  lambda tag=tag: B.role_areas({B.lock_area(tag)}, p.view(p.base).arts)
                  if B.lock_area(tag) is not None else _main_areas(p, tag))
    if together:
        # The decisions a person leaves of a thread they decide part of -- an open decision a
        # launch waits for, decided alone, the others of its thread tied to it only by an
        # anchor --: never one decided together with an entry that stays held on that branch.
        main = p.view(p.base)
        going = set(tags)
        for tag in tags:
            branch = claims[tag].get("branch")
            kept = {t for t, c in claims.items() if c.get("branch") == branch
                    and t not in going}
            partners = {str(x) for x in v.as_list(main.entries.get(tag, {}).get("decide_with"))}
            partners |= {k for k, row in main.entries.items()
                         if tag in {str(x) for x in v.as_list(row.get("decide_with"))}}
            tied = sorted(partners & kept)
            if tied:
                v.refuse(f"{tag} is decided together with {', '.join(tied)} (`decide_with`), "
                         f"which {branch} keeps: they are decided together, on one branch. "
                         "Release them together, or decide them together.")
    outcome, said = p.push([f":{B.CLAIM_REF}{t}" for t in tags],
                           {f"{B.CLAIM_REF}{t}": None for t in tags}, ("--atomic",))
    if outcome != "ok":
        v.refuse(f"the release {'may not have gone' if outcome == 'unknown' else 'did not go'} "
                 f"through ({said}): run `list` to see what the remote holds.")
    for tag in tags:
        git(p.root, "tag", "-d", f"claim/{tag}", check=False)
    say(f"Released: {', '.join(tags)}. Reservations are never released.")
    return 0


def main_roles(p: Project) -> dict:
    """`.framework/work.yaml` as the main line has it after the fetch: where the job and
    `BR004` read the mode and the roles, and not the working tree, which may be behind it or
    on a branch that changes them. A file that cannot be read there reads as empty, and the
    refusals that follow say what is missing."""
    return B.work_at(p.root, p.base)


def delegated(p: Project) -> set[str]:
    """Whoever the delegations the last fetch brought name: read by `branches.delegates`, as
    the validator reads them."""
    try:
        return B.delegates(p.root)
    except B.BranchError as e:
        v.refuse(str(e))


def roles_on(p: Project) -> bool:
    """Whether the main line's `roles` is read: where the main line pins `v.ROLES_SINCE` or
    later, or no version that reads -- the pin of the commit whose `work.yaml` is read, so that
    neither this checkout nor a branch that adopts the version and writes the roles changes who
    may do what before a join lands them."""
    return v.roles_read(B.project_at(p.root, p.base))


def products_on(p: Project) -> bool:
    """Whether the main line's `product_roles` is read: where the main line pins
    `v.PRODUCT_ROLES_SINCE` or later, or no version that reads -- as `roles_on`, the pin of the
    commit whose `work.yaml` is read."""
    return v.product_roles_read(B.project_at(p.root, p.base))


def by_product(p: Project) -> frozenset:
    """The folders of `products/` on the main line a role by product may be held on, from
    `v.PRODUCT_ROLES_SINCE` pinned there; none below."""
    return B.product_dirs(p.root, p.base) if products_on(p) else frozenset()


def needs(p: Project, roles: dict, who: str, action: str, what: str, areas=None,
          done: str = "") -> None:
    """Refuse, saying the action that is missing and the roles that hold it, unless `who` holds
    `action` on the main line: for the repository, or, from `v.PRODUCT_ROLES_SINCE` pinned
    there, by a role by product on every one of `areas` (`B.can`). `areas` is a set of areas, a
    `B.Areas`, whose `why` the refusal says with the first three paths of each area, or a
    function with no argument giving either, called only where `who` does not hold `action` for
    the repository: reading the areas of a join costs two trees, and changes nothing for whoever
    holds the role for the repository. None is an act of the repository. `what` says what wants
    it, `done` what was not done."""
    on, given = roles_on(p), delegated(p)
    if B.can(roles, given, who, action, on):
        return
    found, why, folders = None, {}, frozenset()
    if areas is not None and products_on(p):
        folders = by_product(p)
        got = areas() if callable(areas) else areas
        found, why = (frozenset(got.values), got.why) if isinstance(got, B.Areas) else \
            (frozenset(got), {})
        if B.can(roles, given, who, action, on, found, folders):
            return
    where = (" for " + (", ".join(f"`{a}`" for a in sorted(found)) or f"`{B.AREA_ALL}`")
             if found is not None else "")
    because = "; ".join(f"`{a}` by {', '.join(why[a][:3])}" + (" ..." if len(why[a]) > 3 else "")
                        for a in sorted(found or ()) if why.get(a))
    v.refuse(f"{who} does not hold `{action}` on {p.base}{where}, and {what}. "
             f"{B.holding(roles, given, action, on, found, folders)}."
             + (f" What gives the areas: {because}." if because else "")
             + (f" {done}" if done else ""))


def main_person(p: Project, roles: dict, name: str | None, flag: str) -> str:
    """A name among the people of the main line's `work.yaml`, as `who` checks the working
    tree's for every other command."""
    name = (name or "").strip()
    people = B.names(roles.get("people"))
    if not name or (people and name not in people):
        v.refuse(f"`{flag} {name}` is not among the people {B.WORK} names on {p.base}: "
                 f"{', '.join(sorted(people))}.")
    return name


def cmd_delegate(p: Project, args) -> int:
    p.fetch()
    roles = main_roles(p)
    who = main_person(p, roles, args.who, "--who")
    if roles.get("mode") != "additive":
        v.refuse(f"{B.WORK} on {p.base} does not declare `mode: additive`, or cannot be read "
                 "there, and only that mode reads a delegation: here it would say somebody "
                 "decides and change nothing.")
    # A delegation is given by whoever holds `administer`, since the roles that stand in --
    # a deputy, a product owner -- are declared beforehand for the day nobody else can act.
    needs(p, roles, who, "administer", "a delegation is given with it")
    to = main_person(p, roles, args.to, "--to")
    # A delegation is of the repository: one given to whoever holds `join` on a product alone
    # gives it for the repository.
    if B.can(roles, set(), to, "join", roles_on(p)):
        v.refuse(f"{to} already holds `join`"
                 + (" for the repository" if products_on(p) else "")
                 + ", by a role, and with it `decide`: a delegation adds nothing.")
    name = B.slug(to)
    if not name:
        v.refuse(f"`{to}` gives no name a ref can carry.")
    held = p.held(B.DELEGATION_REF).get(name)
    if held is not None:
        v.refuse(f"{held.get('to', to)} already holds a delegation, given by {held.get('who', '?')} "
                 f"on {held.get('when', '?')}.")
    ref = f"{B.DELEGATION_REF}{name}"
    git(p.root, "tag", "-a", f"delega/{name}", "-m",
        f"delegate {to}\n\nwho: {who}\nto: {to}\nwhen: {stamp()}\n", p.base)
    mine = git(p.root, "rev-parse", ref).stdout.strip()
    outcome, said = p.push([f"{ref}:{ref}"], {ref: mine})
    if outcome == "unknown":
        v.refuse(f"the push of the delegation may or may not have landed: the remote did not "
                 f"answer ({said}). The local tag is kept; `list` says whether it is there.")
    if outcome != "ok":
        git(p.root, "tag", "-d", f"delega/{name}", check=False)
        v.refuse(f"the delegation did not go through ({said}); nothing was given.")
    say(f"{to} holds {', '.join(f'`{a}`' for a in B.DELEGATION)} until the delegation is "
        f"revoked: `revoke --to \"{to}\"`, by whoever holds `administer` or by {to}.")
    return 0


def cmd_revoke(p: Project, args) -> int:
    p.fetch()
    roles = main_roles(p)
    who = main_person(p, roles, args.who, "--who")
    # `--to` is not checked against the people: the delegation of somebody no longer among
    # them is the one most worth taking back. Found by the name it was given to, not by its
    # slug, which two names can share.
    to = (args.to or "").strip()
    if who != to:
        needs(p, roles, who, "administer", f"the delegation is {to}'s: whoever holds "
              "`administer` takes it back, or the delegate gives it up")
    found = [t for t, c in p.held(B.DELEGATION_REF).items() if c.get("to") == to]
    if not found:
        v.refuse(f"{to} holds no delegation on {p.remote}.")
    name = found[0]
    ref = f"{B.DELEGATION_REF}{name}"
    outcome, said = p.push([f":{ref}"], {ref: None})
    if outcome != "ok":
        v.refuse(f"the revocation {'may not have gone' if outcome == 'unknown' else 'did not go'} "
                 f"through ({said}): run `list` to see what the remote holds.")
    git(p.root, "tag", "-d", f"delega/{name}", check=False)
    say(f"Revoked: {to} no longer holds what the delegation gave.")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# join

# claim/ricongiungimento, the single lock: one join at a time below `v.AREA_LOCKS_SINCE` pinned on
# the main line at the opening, and from it a join that holds every area; from it the others take
# one lock for each area (`B.lock_name`), and several are open together (`_open_joins`).
JOIN_CLAIM = B.JOIN_LOCK
E_THREADS = "_filoni"
# The line `join --finish` writes beside `Ricongiungimento-di:`, since 4.12.0: the review the
# join had, the full one or the one pass of a lightning join for a hotfix. A join whose signature
# does not carry it -- signed by an older `work.py`, or by hand -- counts as one pass.
REVIEW_TRAILER = "Revisione"
REVIEWS = {"full": "completa", "one-pass": "una passata"}
# A change in one of these states is approved, or past it: one a join brought into them from none
# of them is a change that join approved.
APPROVED_ON = ("approved", "implemented", "verified", "rolled-back")


def _front_at(p: Project, ref: str, name: str) -> dict | None:
    """The front matter of `name`, a path from the top of the repository, as `ref` holds it;
    None where it holds no such file, or none that reads."""
    r = git(p.root, "show", f"{ref}:{name}", check=False)
    if r.returncode:
        return None
    meta = v.parse_front_matter(r.stdout)[0]
    return meta if isinstance(meta, dict) else None


def _approved_hotfixes(p: Project, before: str | None, after: str,
                       paths: bool = False) -> list:
    """The changes with `hotfix: true` that `after` holds approved, or past it, and `before` did
    not: those approved between the two commits, not those whose state only moved on. Read from
    the files the two differ in, or every file where there is no `before`. With `paths`, each
    with the path of its file from the top of the repository."""
    if before:
        names = git(p.root, "diff", "--name-only", "-z", "--no-renames", before, after, "--", ".",
                    check=False).stdout.split("\0")
    else:
        where = B.prefix(p.root)
        names = git(p.root, "ls-tree", "-r", "-z", "--name-only", "--full-tree", after,
                    *([where] if where else []), check=False).stdout.split("\0")
    out = set()
    for name in names:
        if not name.endswith(".md"):
            continue
        now = _front_at(p, after, name)
        if not now or now.get("artifact_type") != "change-contract" \
                or now.get("hotfix") is not True or now.get("status") not in APPROVED_ON:
            continue
        was = _front_at(p, before, name) if before else None
        if was and was.get("status") in APPROVED_ON:
            continue
        out.add((str(now.get("id") or name), name) if paths else str(now.get("id") or name))
    return sorted(out)


def _review_of(p: Project, sha: str) -> str:
    """The review the signature `sha` of a join says it had; one pass where it says none."""
    said = git(p.root, "log", "-1", f"--format=%(trailers:key={REVIEW_TRAILER},valueonly)", sha,
               check=False).stdout.strip().splitlines()
    mark = said[-1].strip() if said else ""
    return mark if mark in REVIEWS.values() else REVIEWS["one-pass"]


def _hotfix_file_areas(p: Project, name: str) -> frozenset:
    """The areas of the file of a hotfix's change, `name` from the top of the repository: its
    product's, the platform's or the root's (`B.path_areas`); everything for a file outside the
    documentation's folder, whose area does not read."""
    where = B.prefix(p.root)
    if not name.startswith(where):
        return frozenset({B.AREA_ALL})
    rel = name[len(where):]
    return B.path_areas(rel, B.Side(frozenset({rel}), (), lambda _: None)) \
        or frozenset({B.AREA_ALL})


def _hotfixes_to_review(p: Project, areas) -> list[tuple[str, str, frozenset]]:
    """The hotfixes a join's full review on `areas` reads outside its diff, each with the join
    that approved it and its areas -- those of the file of its change (`_hotfix_file_areas`), not
    the landing's, which for a lightning join whose block is in the root's policy is
    everything --: those the joins landed on the main line with one pass -- a lightning join's,
    or an older join with no `Revisione:` -- approved, not those whose state a join only moved
    on, whose areas meet `areas` and that no full landing since covered.

    Walked from the newest landing: a full one adds its areas to what is reviewed -- its `area:`
    lines (`B.landed_areas`) --; one with one pass gives its hotfixes. A hotfix is listed where
    the areas it meets are not all reviewed: everything reviewed covers every area, a hotfix of
    everything meets every join and only everything covers it. Where the main line the landing
    came onto, its first parent, pins `v.AREA_LOCKS_SINCE`, an `area: tutto` line covers no
    hotfix -- a landing whose diff writes only views and `_filoni/` writes it with nothing
    reviewed --, nor does a landing with no `area:` line, by hand or by an older plugin: the
    error left is a reading more, never one less. Below that pin a landing with no `area:` line
    covers everything, as before 4.16.0. The walk stops where what is reviewed covers `areas`.
    Below the pin every join holds the single lock and no landing has `area:` lines: it stops at
    the first full one, as before 4.16.0, and the list is that of before. `areas` are as the `area:` lines write them, the roles' (`B.role_areas`),
    `tutto` for the single lock; none is everything."""
    want = frozenset(areas) or frozenset({B.AREA_ALL})
    every = B.AREA_ALL

    def covered(met: frozenset, seen: set) -> bool:
        return every in seen or (every not in met and met <= seen)

    log = git(p.root, "log", "--first-parent", "--merges", "--format=%H%x00%P%x00%s%x00%b%x1e",
              p.base, check=False).stdout
    out: list[tuple[str, str, frozenset]] = []
    reviewed: set[str] = set()
    for record in log.split("\x1e"):
        parts = record.strip("\n").split("\x00")
        if len(parts) != 4:
            continue
        sha, parents, subject, body = parts[0], parts[1].split(), parts[2], parts[3]
        landed = B.landing(subject)
        if landed is None or len(parents) < 2:
            continue
        if _review_of(p, parents[1]) == REVIEWS["full"]:
            said = B.landed_areas(body)
            # The pin of the main line the landing came onto, its first parent: from it a landing
            # with no `area:` line, by hand or by an older plugin, covers nothing, as `area:
            # tutto`; below it, everything, as before 4.16.0.
            pinned = v.rules_hold(B.project_at(p.root, parents[0]), v.AREA_LOCKS_SINCE)
            reviewed |= (set() if pinned else {every}) if said is None else \
                (set(said) - {every} if pinned else set(said))
            if covered(want, reviewed):
                break
            continue
        name = re.search(rf"{re.escape(B.JOIN)}\d+", landed)
        for change, path in _approved_hotfixes(p, parents[0], sha, paths=True):
            mine = _hotfix_file_areas(p, path)
            met = mine if every in want else want if every in mine else mine & want
            if met and not covered(met, reviewed):
                out.append((change, name.group(0) if name else sha[:12], mine))
    return out


def _review_areas(p: Project, locks) -> frozenset:
    """The areas a join whose locks are `locks` reviews, as the `area:` lines of its landing write
    them (`B.role_areas`, on the main line): those of its locks, everything with the single lock.
    The vocabulary `_hotfixes_to_review` reads: a lock on the code of a product's repository lists
    the hotfixes of that product, which its landing covers."""
    areas = {B.lock_area(n) for n in locks} - {None}
    if not areas or B.AREA_ALL in areas:
        return frozenset({B.AREA_ALL})
    return B.role_areas(areas, p.view(p.base).arts)


def _say_hotfixes(p: Project, hot: list, head: str) -> None:
    """The hotfixes to review in full, under `head`, whose `{}` is their number: each with the
    join that approved it, and, from `v.AREA_LOCKS_SINCE` pinned on the main line, its areas."""
    if not hot:
        return
    say(head.format(len(hot)))
    pinned = areas_locked(p)
    for change, by, areas in hot:
        say(f"  - {change}, approved by {by}" + (f", {', '.join(sorted(areas))}" if pinned else ""))


def _default_review(p: Project, branch: str) -> str:
    """The review a `--finish` with no `--review` writes: the mark of the join's last signature,
    unless the join approved a hotfix after it -- a hotfix written on a join already reviewed
    and signed --; one pass with no signature before. A `--finish` by hand, in doubt, has the
    hotfixes it approved read again by the next full review: the skill always gives `--review`.
    The last signature is the last on the join's line (`B.join_line`), and a hotfix counts only
    where the main line does not hold it approved already: one a `sync` brought from another
    join's landing is that join's."""
    last = B.join_line(p.root, branch, _join_span(p, branch)).signature()
    if last is None or (set(_approved_hotfixes(p, last, branch))
                        & set(_approved_hotfixes(p, p.base, branch))):
        return REVIEWS["one-pass"]
    return _review_of(p, last)


def _joiner(p: Project, args, fetch: bool = True) -> tuple[dict, str]:
    """The main line's roles, and the person, who holds `join` there. With no `fetch` for the
    two steps that work on the join's copy alone, `--corrections` and `--drop-act`: the main line
    as the last fetch brought it, which is what they read.

    From `v.PRODUCT_ROLES_SINCE` pinned there, `join` held for the repository or for a product
    (`B.products_with`): what each step writes is checked by the step -- the forecast at the
    opening and when threads are added, the true diff of a resume, at `--finish`, at `--merge`
    with who signed, and at `--abandon` (`_may_join`); `--close`, `--corrections` and
    `--drop-act` land nothing, and want `join` on something alone."""
    if fetch:
        p.fetch()
    roles = main_roles(p)
    if roles.get("mode") != "additive":
        v.refuse(f"{B.WORK} on {p.base} does not declare `mode: additive`: a join lands threads, "
                 "and there are none here.")
    who = main_person(p, roles, args.who, "--who")
    on = roles_on(p)
    if products_on(p) and not B.can(roles, delegated(p), who, "join", on):
        folders = by_product(p)
        if not B.products_with(roles, who, "join", on, folders):
            every = frozenset(B.AREA_PRODUCT + f for f in folders)
            v.refuse(f"{who} does not hold `join` on {p.base} for the repository, nor for any "
                     "product, and a join is run with it. "
                     f"{B.holding(roles, delegated(p), 'join', on, every or None, folders)}.")
        return roles, who
    needs(p, roles, who, "join", "a join is run with it")
    return roles, who


_AREAS_READ: dict = {}


def _join_areas(p: Project, ref: str, signed: bool, raw: bool = False) -> "B.Areas":
    """From `v.PRODUCT_ROLES_SINCE`, the areas a join writes, on its true diff: from its common
    base with the main line to `ref`, and the code of the `merge-request:` lines of its merges --
    of its last signature, `signed`, which is what `--merge` merges --, read as the roles read
    them (`B.role_areas`) on the manifests of the common base alone (`B.roles_why`), or as they
    are, `raw`, which the locks of the joins read (`v.AREA_LOCKS_SINCE`). `ref` is what the step
    reads: the local branch at `--finish`, at a resume and at `sync`, the remote's at `--merge`,
    at `--abandon` the tip it keeps and the remote's, summed, and in `join` the local branch where
    this clone has one, the remote's otherwise. Read once for a commit and a main line: the roles
    and the locks of one step ask it both."""
    base = B.merge_base(p.root, p.base, ref)
    config = config_area(p)
    key = (str(p.root), git(p.root, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}",
                            check=False).stdout.strip(), base, signed, config)
    if key not in _AREAS_READ:
        line = B.join_line(p.root, ref, _join_span(p, ref))
        before, after = p.view(base).arts, p.view(ref).arts
        found = B.areas_of(p.root, base, ref, before, after,
                           line.signed_merge_requests() if signed else line.merge_requests(),
                           config=config)
        _AREAS_READ[key] = (found, B.roles_why(found, before))
    return _AREAS_READ[key][0 if raw else 1]


def _forecast(p: Project, r: dict, names: list[str], codes: dict[str, list[str]] | None,
              raw: bool = False) -> "B.Areas":
    """From `v.PRODUCT_ROLES_SINCE`, the areas a join will write with the threads `names`,
    before it merges them (`T.forecast_why`): for each, its true diff from its common base with
    the main line to its head on the remote, with the code of the `merge-request:` lines step 1
    gave it (`codes`) -- a hotfix's, merged on the forge already, gives none; None, the links the
    to-do read, with no question to the forge, and none of a hotfix's --, the areas of the path of
    each effect it wrote, at its head, which the join rewrites, and what the join writes at its
    step 5 for it -- the change a hotfix's parking branch carries or a mandate's thread claims,
    and the known issues that change alone repairs (`T.written_at_join`); read as the roles read
    them, on the manifests of the thread's common base alone (`B.role_areas`), each with what
    gave it, or as they are, `raw`, which the locks of the joins read (`v.AREA_LOCKS_SINCE`). Each
    thread read once for its head, the main line and its code."""
    why: dict[str, set] = {}
    main = git(p.root, "rev-parse", "--verify", "-q", p.base, check=False).stdout.strip()
    for name in names:
        head = f"refs/remotes/{p.remote}/{name}"
        base = B.merge_base(p.root, p.base, head)
        lines = None if codes is None else tuple(codes.get(name, []))
        key = (str(p.root), git(p.root, "rev-parse", "--verify", "-q", head,
                                check=False).stdout.strip(), base, main, lines)
        if key not in _FORECASTS:
            before, after = p.view(base).arts, p.view(head).arts
            found = T.forecast_why(p.root, r, name, _main_side(p, main),
                                   None if lines is None else list(lines),
                                   arts_at=lambda ref: p.view(ref).arts)
            pairs = list(found.why.items())
            _FORECASTS[key] = ([(a, set(x)) for a, x in pairs],
                               [(new, set(x)) for a, x in pairs
                                for new in B.role_areas({a}, before)])
        for area, reasons in _FORECASTS[key][0 if raw else 1]:
            why.setdefault(area, set()).update(reasons)
    return B.Areas(frozenset(why), {a: tuple(sorted(x)) for a, x in sorted(why.items())})


_FORECASTS: dict = {}
_MAIN_SIDES: dict = {}


def _main_side(p: Project, main: str) -> "B.Side":
    """The main line's tree, at `main`, read once a commit."""
    key = (str(p.root), main)
    if key not in _MAIN_SIDES:
        _MAIN_SIDES[key] = B.side_at(p.root, main or p.base, p.view(p.base).arts)
    return _MAIN_SIDES[key]


def _summed(*found: "B.Areas") -> "B.Areas":
    """Areas summed, with what gave each."""
    why: dict[str, set] = {}
    for one in found:
        for area, reasons in one.why.items():
            why.setdefault(area, set()).update(reasons)
        for area in one.values:
            why.setdefault(area, set())
    return B.Areas(frozenset(why), {a: tuple(sorted(r)) for a, r in sorted(why.items())})


def _may_join(p: Project, roles: dict, who: str, areas, done: str) -> None:
    """Refuses, with `done` -- "Nothing was opened.", "Nothing was signed.", "Nothing was
    merged." --, whoever does not hold `join` on `areas`, from `v.PRODUCT_ROLES_SINCE` pinned on
    the main line (`needs`): for the repository, or by product on every area. Empty, what a join
    writes reads as everything (P1), and wants the repository."""
    needs(p, roles, who, "join", "a join is run with it", areas, done)


def _signers(p: Project, ref: str) -> set[str]:
    """The names the last signature on the join's line carries, `Ricongiungimento-di:` -- one
    or more trailers, each one name or several separated by commas, as the validator reads them."""
    line = B.join_line(p.root, ref, _join_span(p, ref))
    sha = line.signature()
    return {n.strip() for n in re.split(r"[,\n]", line.graph[sha][1]) if n.strip()} if sha \
        else set()


def _unheld_signers(p: Project, roles: dict, ref: str, areas) -> list[str]:
    """From `v.PRODUCT_ROLES_SINCE` pinned on the main line, whatever `product_roles` says: the
    names of the last signature on the join's line at `ref` that do not hold `join` on what the
    join writes -- `areas`, a function giving them, called only where a name does not hold it for
    the repository. Each must: a trailer is who answers for what lands, and a name that does not
    hold `join` signs what nobody who holds it signed. Below the pin, none."""
    if not products_on(p):
        return []
    on, given = roles_on(p), delegated(p)
    lacking = sorted(n for n in _signers(p, ref) if not B.can(roles, given, n, "join", on))
    if not lacking:
        return []
    got = areas()
    found = frozenset(got.values if isinstance(got, B.Areas) else got)
    folders = by_product(p)
    return [n for n in lacking if not B.can(roles, given, n, "join", on, found, folders)]


def _joined(p: Project, ref: str) -> list[tuple[str, str]]:
    """The threads a join's branch merged, and at which commits: the `joined:` lines of the
    merges `join` made on its line, past the main line (`B.join_line`), each naming the thread
    the merge brought -- not a line written in a merge inside a thread."""
    return B.join_line(p.root, ref, p.base).joined()


def areas_locked(p: Project) -> bool:
    """Whether a join opened now takes its locks by area (`v.AREA_LOCKS_SINCE`, pinned on the main
    line), and the steps read `--join <n>` and `--widen`."""
    return v.rules_hold(B.project_at(p.root, p.base), v.AREA_LOCKS_SINCE)


def config_area(p: Project) -> int:
    """The table of the areas the main line pins (`v.area_table`), true from `v.CONFIG_AREA_SINCE`:
    whether what a join writes under `.framework/` and `.github/`, but `work.yaml`, the root's
    annotations and the root's policy, is the configuration, `configurazione`, and not everything;
    from `v.EFFECT_TEXT_SINCE`, also `_in-attesa/<area>/` the area it names; from
    `v.HARNESS_FILES_SINCE`, also a folder `.codex`, `.agents` or `.pi` everything and an
    `AGENTS.override.md` the root (`branches.TABLE_HARNESS`). Read by every step on
    the main line it reads, the forecast at the opening and the true diff at `--finish` and
    `--merge` alike. The main line does not move its pin while a join by area is open: an adoption
    holds every area."""
    return v.area_table(B.project_at(p.root, p.base))


# A join open (`B.Join`), as `B.open_joins` reads the locks: `list`, the to-do and the digest read it
# the same way.
Join = B.Join


def _open_joins(p: Project) -> dict[str, Join]:
    """The joins open, by branch, as the last fetch left the claims (`B.open_joins`): every lock
    (`B.lock_area`), grouped by the `branch:` of its message. Both forms are read whatever the
    pin: a join opened by a plugin before 4.16.0 holds the single lock, every area."""
    claims = p.held(B.CLAIM_REF)
    if not any(B.lock_area(name) is not None for name in claims):
        return {}
    return B.open_joins(claims, p.held(B.RESERVED_REF), set(remote_work_branches(p).values()),
                        p.prefix)


def _joins_said(joins) -> str:
    return "\n".join(f"  - {j.said()}" for j in joins)


def _abandon_line(j: Join, who: str) -> str:
    return f"`join --abandon{j.flag()} --who \"{who}\"`"


def _choosable(p: Project, joins: dict) -> list[Join]:
    """The open joins a step chooses among: those whose locks name a join's branch. Below
    `v.AREA_LOCKS_SINCE` pinned on the main line, as before it, the single lock is the join open
    whatever its `branch:` names -- a claim made by hand, or `branch_prefix` changed with a join
    open --, and it alone where there is one."""
    if areas_locked(p):
        return [j for j in joins.values() if j.number is not None]
    single = [j for j in joins.values() if j.single]
    return single or [j for j in joins.values() if j.number is not None]


def _the_join(p: Project, which: int | None, step: str, who: str,
              none: str = "no join is open: `join` opens one.") -> Join:
    """The join a step works on: `--join <n>`; else the join whose branch the copy is on, `--root`'s
    HEAD; else the only one open; else refused, each open join said with its `--join <n>`. From
    `v.AREA_LOCKS_SINCE` pinned on the main line, a join whose branch is not on the remote is
    chosen by `--abandon` alone, which takes its locks off; every other step refuses it. Below it,
    the single lock whatever its `branch:` names, as before (`_choosable`)."""
    joins = _open_joins(p)
    chosen = _choosable(p, joins)
    if which is not None:
        found = [j for j in chosen if j.number == which]
        if not found:
            v.refuse(f"`--join {which}`: no join {B.JOIN}{which} is open. "
                     + (f"Open:\n{_joins_said(joins.values())}" if joins else "None is open."))
        join = found[0]
    else:
        here = p.branch()
        if here in joins and joins[here] in chosen:
            join = joins[here]
        elif not chosen:
            v.refuse(none)
        elif len(chosen) > 1:
            v.refuse(f"{len(chosen)} joins are open, and `join {step}` works on one: say which, "
                     f"`--join <n>`, or run it in the join's copy.\n{_joins_said(joins.values())}")
        else:
            join = chosen[0]
    if not join.remote and step != "--abandon" and areas_locked(p):
        v.refuse(f"{join.branch} is not on {p.remote}, and holds "
                 + ", ".join(f"`{a}`" for a in sorted(join.areas))
                 + f": its locks were left by a join closed or abandoned while somebody took an "
                 f"area more. {_abandon_line(join, who)} takes them off.")
    return join


def _join_root(p: Project, branch: str) -> str:
    """The commit the join of `branch` started from: where its locks point -- every one is made at
    the commit of its reservation, `id/ricongiungimento-<n>`, which counts where they do not meet,
    made by hand --; "" where no lock names that branch."""
    join = _open_joins(p).get(branch)
    if join is None:
        return ""
    if join.number is not None:
        mark = git(p.root, "rev-parse", "--verify", "-q",
                   f"{B.RESERVED_REF}{B.JOIN}{join.number}^{{commit}}", check=False).stdout.strip()
        if mark:
            return mark
    name = JOIN_CLAIM if join.single else next(iter(join.locks))
    return git(p.root, "rev-parse", "--verify", "-q", f"{B.CLAIM_REF}{name}^{{commit}}",
               check=False).stdout.strip()


def _lock_commits(p: Project, join: Join) -> set[str]:
    """The commits the locks of `join` point at."""
    return {git(p.root, "rev-parse", "--verify", "-q", f"{B.CLAIM_REF}{name}^{{commit}}",
                check=False).stdout.strip() for name in join.locks}


def _jflag(p: Project, ref: str) -> str:
    """From `v.AREA_LOCKS_SINCE` pinned on the main line, the `--join <n>` of the join of the
    branch `ref` names, which every command line a step prints for it carries; "" below, and for
    a branch that is not a join's."""
    # `HEAD` read here, not by `p.branch()`: a step's helpers are also called with what a
    # project's root, prefix and remote alone give.
    name = (git(p.root, "rev-parse", "--abbrev-ref", "HEAD", check=False).stdout.strip()
            if ref == "HEAD" else _ref_branch(p, ref))
    m = re.fullmatch(rf"{re.escape(p.prefix)}{re.escape(B.JOIN)}(\d+)", name)
    return f" --join {m.group(1)}" if m and areas_locked(p) else ""


def _ref_branch(p: Project, ref: str) -> str:
    """The branch a ref names, as the steps pass one: `refs/remotes/<r>/<branch>`, `<r>/<branch>`,
    `refs/heads/<branch>`, `HEAD` -- the copy's --, or the branch itself."""
    for head in (f"refs/remotes/{p.remote}/", f"{p.remote}/", "refs/heads/"):
        if ref.startswith(head):
            return ref[len(head):]
    return p.branch() if ref == "HEAD" else ref


def _join_span(p: Project, ref: str) -> str:
    """The base above which the join's line is read (4.16.0, A3): before it lands, the main line,
    so that what a `sync` brought of another join's landing is not this one's; after, the first
    parent of the merge that brought it there, as the main-line job reads a landing
    (`ci/branches.yml`, `$sha^1..$sha^2`). The claim where it landed with no merge of its own --
    a fast-forward --, as before. With no claim it reads as not landed, so the main line: every
    step that reads it refuses before, with no join open. The join is the one of the branch `ref`
    names (`_ref_branch`): a commit names none, and reads as not landed."""
    root = _join_root(p, _ref_branch(p, ref))
    landed = (git(p.root, "merge-base", "--is-ancestor", ref, p.base, check=False).returncode == 0
              and bool(root) and git(p.root, "rev-list", "-1", f"{root}..{ref}",
                                     check=False).stdout.strip())
    if not landed:
        return p.base
    path = git(p.root, "rev-list", "--first-parent", "--ancestry-path", f"{ref}..{p.base}",
               check=False).stdout.split()
    if path:
        before = git(p.root, "rev-parse", "--verify", "-q", f"{path[-1]}^1", check=False).stdout.strip()
        if before and git(p.root, "merge-base", "--is-ancestor", ref, before,
                          check=False).returncode != 0:
            return before
    return root


def _join_landed(p: Project, branch: str) -> bool:
    """The open join is on the main line: its branch, as the remote has it, signed on its own
    line (`B.join_line`, above `_join_span`) -- not by another join's signature a `sync` brought,
    nor by a trailer written in a thread --, and contained in the main line. Read the same by
    every step, since a push of the main line whose answer was lost leaves exactly this state to
    be closed."""
    ref = f"refs/remotes/{p.remote}/{branch}"
    root = _join_root(p, branch)
    if not root or git(p.root, "rev-parse", "--verify", "-q", ref, check=False).returncode:
        return False
    signed = B.join_line(p.root, ref, _join_span(p, ref)).signed
    return bool(signed) and git(p.root, "merge-base", "--is-ancestor", ref, p.base,
                                check=False).returncode == 0


def _landed(p: Project, ref: str) -> list[tuple[str, str]]:
    """The threads a finished join merged, from the commit that carries its trailer: read the
    same before and after the join reaches the main line, when its merges are no longer past
    it. The last signature on the join's line (`B.join_line`, above `_join_span`): not another
    join's, which a `sync` brings, nor a trailer written in a thread."""
    return B.join_line(p.root, ref, _join_span(p, ref)).signed_joined()


def _merge_requests(p: Project, ref: str, signed: bool = False) -> list[tuple[str, ...]]:
    """The `merge-request:` lines of the open join, from 4.13.0 -- each a thread, the change, the
    link, the delivery's commit, how the join takes it and, merged on GitHub at another head,
    that head --: of its merges, or, `signed`, of the commit that finishes it, which `--merge`
    reads as `_landed` reads the threads."""
    if signed:
        return B.join_line(p.root, ref, _join_span(p, ref)).signed_merge_requests()
    return B.join_line(p.root, ref, p.base).merge_requests()


def _not_implemented(p: Project, ref: str, signed: bool = False,
                     threads: bool = False) -> list[str]:
    """The changes a join brings in with their code, as its `merge-request:` lines name them,
    that `ref` does not hold `implemented` (V-2): their code would be merged, or would have been,
    under a mandate main would still offer, or one withdrawn. With `threads`, the threads that
    bring them."""
    states = {a.id: a.meta.get("status") for a in p.view(ref).arts
              if a.type == "change-contract" and isinstance(a.id, str)}
    if threads:
        return sorted({line[0] for line in _merge_requests(p, ref, signed)
                       if states.get(line[1]) not in ("implemented", "verified")})
    return sorted({f"{line[1]} ({states.get(line[1]) or 'not written'}), of {line[0]}"
                   for line in _merge_requests(p, ref, signed)
                   if states.get(line[1]) not in ("implemented", "verified")})


def _untied(p: Project, ref: str, threads: bool = False) -> list[str]:
    """From `v.DECISIONS_SINCE`: the decisions the threads `ref` merged say their code rests on
    (`_filoni/<slug>/decisioni.md`, at the commit each was merged) that `ref` does not hold
    accepted -- a correction after the review left one `proposed`, or its thread is not in the
    join --: that code would be merged on a decision the join leaves out, which `_tied` read only
    when the threads were merged. A parking branch ties nothing."""
    if not v.rules_hold(B.project_at(p.root, p.base), v.DECISIONS_SINCE):
        return []
    states = {a.id: a.meta.get("status") for a in p.view(ref).arts
              if a.type == "decision-record" and isinstance(a.id, str)}
    if threads:
        return sorted({name for name, sha in _joined(p, ref)
                       if not name[len(p.prefix):].startswith(B.PARKING)
                       for dec, _ in T.decisions_on(p.root, sha, names_on(p))
                       if states.get(dec) != "accepted"})
    return sorted({f"{dec} ({states.get(dec) or 'not written'}), which the code of {name} rests "
                   f"on" for name, sha in _joined(p, ref)
                   if not name[len(p.prefix):].startswith(B.PARKING)
                   for dec, _ in T.decisions_on(p.root, sha, names_on(p))
                   if states.get(dec) != "accepted"})


def _misplaced_policy(p: Project, ref: str) -> list[tuple[str, str, str]]:
    """From `v.POLICY_SPLIT_SINCE` pinned at `ref`, what of the contribution policy the whole
    tree of `ref` holds no reader reads (`B.merge_policy`): a block in the file of a product
    that is not its change's, a key in the root and in its product's file, a key a product's
    file does not hold, a product's file that does not read. Below the pin, nothing: a
    product's file is not read there."""
    if not v.rules_hold(B.project_at(p.root, ref), v.POLICY_SPLIT_SINCE):
        return []
    return B.policy_at(p.root, ref, True)[1]


def _policy_in_place(p: Project, ref: str, branch: str, merging: bool = False) -> None:
    """Refuses, exit 2, a join whose tip holds a contribution policy no reader reads
    (`_misplaced_policy`): unread, a block lands and its thread waits at the join after with
    nothing saying why. The tree is read whole, so that one the main line holds already is
    corrected by the first join that finds it."""
    found = _misplaced_policy(p, ref)
    if not found:
        return
    v.refuse(f"the contribution policy on {branch} holds what no reader reads: "
             + "; ".join(f"{rel}{f', `{key}`' if key else ''}: {why}" for rel, key, why in found)
             + ". A change's block is written once, in `.framework/contribution-policy.json` or "
             "in the `products/<p>/contribution-policy.json` of its change's product, which holds "
             "`schema` and `mandates` alone. Correct it on the join's branch and commit, then "
             + (f"`join{_jflag(p, branch)} --finish` and `--merge` again. Nothing was merged."
                if merging else f"`join{_jflag(p, branch)} --finish` again. Nothing was signed."))


def _signed_tip(p: Project, ref: str) -> bool:
    """Whether the last commit of the join's branch carries its trailer: what lands is signed
    whole, a `sync` or a correction after `--finish` included."""
    return bool(git(p.root, "log", "-1", f"--format=%(trailers:key={B.JOIN_TRAILER},valueonly)",
                    ref, check=False).stdout.strip())


def _signature_excess(p: Project, ref: str) -> tuple[set, set]:
    """The `joined:` and `merge-request:` lines of the join's last signature that no merge of
    `join` on its line carries (4.16.0, A3): written by a `--finish` before 4.16.0, which copied
    them from every merge of the branch, a line written in a merge inside a thread included."""
    line = B.join_line(p.root, ref, _join_span(p, ref))
    return (set(line.signed_joined()) - set(line.joined()),
            set(line.signed_merge_requests()) - set(line.merge_requests()))


def _finished(p: Project, ref: str) -> bool:
    """Whether the join's branch carries its trailer on its line past the main line: not one
    written in a thread it merged."""
    return bool(B.join_line(p.root, ref, p.base).signed)


def _join_tree(p: Project, branch: str) -> Path:
    """The join's worktree, beside the main checkout; one left there holding another branch is
    somebody's, and is not reused."""
    path = p.worktree_for(branch[len(p.prefix):])
    if path.exists():
        held = git(path, "rev-parse", "--abbrev-ref", "HEAD", check=False).stdout.strip()
        if held != branch:
            v.refuse(f"{path} exists and holds {held or 'no branch'}, not {branch}: remove or "
                     "move it first.")
        return path
    if git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False).returncode:
        git(p.root, "branch", "--no-track", branch, f"refs/remotes/{p.remote}/{branch}")
    git(p.root, "worktree", "add", str(path), branch)
    return path


def _validator(*argv: str, env: dict[str, str | None] | None = None) -> subprocess.CompletedProcess:
    """The validator on `argv`, as a process gave it -- exit code, stdout, stderr --, run in this
    one (`v.run`, 4.22.0): eight places here ran it as a process, two for each thread a join
    merges, and a process for each was most of a join's time. `env`, the variables the process
    was given, None for one taken off."""
    err = io.StringIO()
    code, out = v.run(list(argv), env=env, stderr=err)
    return subprocess.CompletedProcess(["validate.py", *argv], code, out, err.getvalue())


def _regenerate(root: Path, then: str = "") -> list[str]:
    """The views regenerated from the tree at `root`, staged: what each of them derives from.
    `then`: what the refusal adds where the caller has left something to pick up again."""
    r = _validator("--root", str(root), "--emit-index", "--json", "--stale-days", "36500")
    try:
        written = json.loads(r.stdout).get("generated", []) if r.returncode in (0, 1) else None
    except json.JSONDecodeError:
        written = None
    if written is None:
        v.refuse(f"the views could not be regenerated (exit {r.returncode}): "
                 f"{(r.stderr or '').strip()[-300:]}.{then}")
    for rel in written:
        git(root, "add", "--", rel)
    return written


def _branch_findings(p: Project, name: str, ref: str) -> list[str]:
    """What the validator says of a thread's branch against the main line, `BR005` first -- a
    write that is not additive: nothing else runs it, since a thread has no pull request. Run
    with `--base` in a worktree of its own, detached at the remote branch, because git does not
    check one branch out twice, and with the branch's name in `GITHUB_HEAD_REF`, which the
    validator reads when HEAD is detached."""
    with tempfile.TemporaryDirectory(prefix=v._temporary.prefix("join")) as tmp:
        tree = Path(tmp) / "tree"
        if git(p.root, "worktree", "add", "-q", "--detach", str(tree), ref, check=False).returncode:
            return ["its branch could not be checked out to run the validator on it"]
        try:
            where = B.prefix(p.root)
            r = _validator("--root", str(tree / where if where else tree), "--base", p.base,
                           "--json", "--stale-days", "36500", env={"GITHUB_HEAD_REF": name})
            try:
                found = json.loads(r.stdout).get("findings", [])
            except ValueError:
                return [f"the validator gave no report on its branch (exit {r.returncode})"]
        finally:
            git(p.root, "worktree", "remove", "--force", str(tree), check=False)
    found = sorted((f for f in found if str(f.get("code", "")).startswith("BR")),
                   key=lambda f: (f["code"] not in ("BR005", "BR006"), f["code"], f["path"]))
    said = [f"{f['code']} {f['path']}: {f['message'][:200]}" for f in found[:10]]
    return said + ([f"and {len(found) - 10} more findings of the branches"] if len(found) > 10 else [])


def _policy_notes(changed: set[str], where: str, split: bool) -> list[str]:
    """What `_before_merging` says of the contribution policy a thread's branch changes: the
    root's file and, with `split` -- `v.POLICY_SPLIT_SINCE` pinned on the join's branch, or no
    version that reads --, a product's file too; and a policy delivered, which whoever runs the
    join carries where its blocks belong: below the pin into `.framework/`."""
    said = []
    if f"{where}{B.POLICY}" in changed:
        said.append("the contribution policy changes on the thread's branch")
    if split:
        said += [f"the contribution policy of products/{B.product_policy(c[len(where):])} "
                 "changes on the thread's branch" for c in sorted(changed)
                 if c.startswith(where) and B.product_policy(c[len(where):])]
    for path in sorted(c for c in changed if c.endswith(f"/{B.PRODUCT_POLICY}")
                       and f"/{E_THREADS}/" in f"/{c}"):
        said.append(f"a contribution policy delivered, {path}: whoever runs the join carries "
                    + ("each block of a change of `products/<p>/changes/` into "
                       "`products/<p>/contribution-policy.json`, unless "
                       "`.framework/contribution-policy.json` holds its key already, where it is "
                       "updated, and an address or a test it adds into `.framework/`, after "
                       "reading it" if split else "it into `.framework/`, after reading it"))
    return said


def _file_areas(p: Project, ref: str, rel: str) -> frozenset:
    """The areas of a file of the documentation, `rel` relative to its folder, at the head `ref`
    of a thread and at its common base with the main line where it is there, summed
    (`B.path_areas`), by the table the main line pins (`config_area`)."""
    base = B.merge_base(p.root, p.base, ref)
    found = set()
    config = config_area(p)
    for at in (base, ref):
        arts = p.view(at).arts
        if at == ref or any(a.rel.replace("\\", "/") == rel for a in arts):
            found |= B.path_areas(rel, B.side_at(p.root, at, arts), config=config)
    return frozenset(found)


def _before_merging(p: Project, r: dict, names: list[str], every: list[str],
                    roles: dict | None = None, branch: str | None = None) -> None:
    """What the threads bring that the roles keep to whoever holds `join` (§10), the effects each
    wrote outside what it forecast -- first those another thread of this join forecast --, what
    it brought with no anchor, the choices of form it took by default in its `scelte.md`, with
    the lines of it that do not read, and what the checks of the branches find on each: shown
    to whoever runs the join before anything is merged, to be read, not judged here.

    From `v.ROLES_SINCE` pinned on the main line, the decisions a thread brings to `accepted`
    whose `approvers` names nobody who holds `join` come first, apart: taken by a role that holds
    `decide` alone, they come in without a yes, and whoever runs the join who does not agree, or
    a review that finds substance on one, keeps that thread out until it is talked over. From
    `v.DECISIONS_SINCE`, the lines of a `decisioni.md` that do not read, or name the thread
    itself, come next: ties the join does not see (`EFF003`). From `v.PRODUCT_ROLES_SINCE`,
    `join` is read on the areas of the decision's file too, at the common base where it is there
    and at the thread's head, summed, as `BR004` reads them: a decision moved from `[all]` to
    `[p]` and accepted by whoever holds `join` on `p` alone still comes in without a yes."""
    tree = r.get("tree")
    where = B.prefix(p.root)
    roles = roles if roles is not None else main_roles(p)
    apart = roles_on(p)
    joiners = B.holders(roles, delegated(p), "join", True) if apart else set()
    product = apart and products_on(p)
    folders = by_product(p) if product else frozenset()
    tie_on = v.rules_hold(B.project_at(p.root, p.base), v.DECISIONS_SINCE)
    policy = T.policy_at(p.root, p.base)
    # Where a delivered policy goes, by the pin of the join's branch (`v.POLICY_SPLIT_SINCE`).
    split = v.rules_hold(B.project_at(p.root, branch or p.base), v.POLICY_SPLIT_SINCE)
    declared: dict[str, set[str]] = {}
    for name in every:
        anchors: set[str] = set()
        for ident, _ in r.get("open", {}).get(name, {}).get("claims", []):
            bare_id = ident.rsplit("/", 1)[-1]
            if tree and bare_id in tree.entries:
                anchors |= {str(x) for x in v.as_list(tree.entries[bare_id].get("affects"))}
            if tree and bare_id in tree.changes:
                change = tree.changes[bare_id]
                anchors |= {str(x) for x in v.as_list(change.meta.get("affects"))}
                # The forecast: the mandate's prefixes too, its `documents` included, which the
                # to-do reads only below 4.11.0 and the join reads whatever the version.
                mandate = (policy.get("mandates") or {}).get(change.rel.replace("\\", "/")) or {}
                for repo, prefixes in (mandate.get("paths") or {}).items():
                    kind = "doc" if repo == "documents" else f"code:{repo}"
                    anchors |= {f"{kind}:{str(x).rstrip('/')}" for x in v.as_list(prefixes)}
            if tree and ident in tree.roadmap:
                anchors.add(f"{tree.roadmap[ident]}#{bare_id}")
        declared[name] = anchors
    for name in names:
        ref = f"refs/remotes/{p.remote}/{name}"
        said, taken = [], []
        out = git(p.root, "diff", "--name-only", f"{p.base}...{ref}", plain=names_on(p)).stdout
        changed = set(filter(None, out.split("\n")) if names_on(p) else out.split())
        said += _policy_notes(changed, where, split)
        before = {a.rel.replace("\\", "/"): a for a in p.view(p.base).arts}
        for a in p.view(ref).arts:
            rel = a.rel.replace("\\", "/")
            if f"{where}{rel}" not in changed:
                continue
            was = (before.get(rel).meta.get("status") if before.get(rel) else None)
            now = a.meta.get("status")
            if now == was:
                continue
            if a.type == "impact-classification" and now == "accepted":
                said.append(f"{a.id or rel} accepted: a classification is confirmed by whoever "
                            "holds `decide`")
            elif a.type == "change-contract" and now == "verified":
                said.append(f"{a.id or rel} verified")
            elif a.type == "decision-record" and now == "proposed" and was is None:
                said.append(f"{a.id or rel} proposed: accept it -- and write its cascade on the "
                            "join's branch -- or leave it proposed")
            elif a.type == "decision-record" and now == "accepted" and apart:
                named = {str(n) for n in v.as_list(a.meta.get("approvers"))}
                if not named & joiners and product and named & B.holders(
                        roles, delegated(p), "join", True, _file_areas(p, ref, rel), folders):
                    continue
                if not named & joiners:
                    taken.append(f"{a.id or rel} accepted by {', '.join(sorted(named)) or 'nobody'}"
                                 ", who does not hold `join`: it comes in without a yes. Not "
                                 "agreed, or with substance in the review, the thread stays out "
                                 "until it is talked over")
        # The evaluation plan: one already there that changes -- its thresholds are decisions --
        # and an evaluation report new on the thread that records a freeze of it.
        for a in p.view(ref).arts:
            rel = a.rel.replace("\\", "/")
            if f"{where}{rel}" not in changed:
                continue
            old = before.get(rel)
            if a.type == "evaluation-plan" and old is not None \
                    and (old.meta != a.meta or old.body != a.body):
                said.append(f"{rel} changes")
            elif a.type == "evaluation-report" and old is None and a.meta.get("evp_hash"):
                said.append(f"{a.id or rel} records a freeze of the evaluation plan "
                            f"{a.meta.get('evp_version', '')}".rstrip())
        thread_view, main_view = p.view(ref), p.view(p.base)
        for k, row in thread_view.entries.items():
            if k.startswith("KI-") and thread_view.closed(k) and not main_view.closed(k):
                closers = sorted(thread_view.closers(k))
                if not any(c.startswith("CHG-") for c in closers):
                    said.append(f"{k} closed by {', '.join(closers) or 'its row'}, not by a "
                                "change: a commit, or kept as it is, which whoever runs the "
                                "join says")
        # What the thread brought with no anchor -- an entry still open, a change in draft or
        # approved, with no `affects` --: written at this join, by whoever runs it, before
        # anything is approved. A skill writes the anchor always; this is the exception.
        unanchored = [f"{k} brought with no anchor: write its `affects` at this join"
                      for k, row in sorted(thread_view.entries.items())
                      if k not in main_view.entries and row.get("status") == "open"
                      and not thread_view.closed(k) and not v.as_list(row.get("affects"))]
        on_main = {a.rel.replace("\\", "/") for a in main_view.arts}
        unanchored += [f"{a.id or a.rel} brought with no anchor: write its `affects` at this join"
                       for a in thread_view.arts
                       if a.type == "change-contract" and a.rel.replace("\\", "/") not in on_main
                       and a.meta.get("status") in ("draft", "approved")
                       and not v.as_list(a.meta.get("affects"))]
        listed = git(p.root, "ls-tree", "-r", "--name-only", "--full-tree", ref, "--",
                     f"{where}{E_THREADS}", plain=names_on(p)).stdout.split("\n")
        # The choices of form the thread took by default instead of asking (from 4.12.0), each
        # with what it took and the alternatives: to confirm or change on the join's branch.
        chosen = []
        for path in (x for x in listed if x.endswith(f"/{E.CHOICES}")):
            choices, unread = E.read_choices(git(p.root, "show", f"{ref}:{path}").stdout)
            chosen += [f"choice taken by default -- {c.what}: {c.taken} (alternatives: "
                       f"{c.alternatives}; why: {c.why})" for c in choices]
            chosen += [f"{path} line {line}: {problem}" for line, problem in unread]
        # The decisions its code rests on (from `v.DECISIONS_SINCE`): a line of `decisioni.md`
        # that does not read, or names this thread, is a tie the to-do and `_tied` do not see
        # (`EFF003`), and the code would come in without the decision it rests on.
        untied = []
        for path in (x for x in listed if tie_on and x.endswith(f"/{E.DECISIONS}")):
            found, unread = E.read_decisions(git(p.root, "show", f"{ref}:{path}").stdout)
            own = path.split("/")[-2]
            untied += [f"{path} line {line}: {problem} The line is not read as a tie (`EFF003`)"
                       for line, problem in unread]
            untied += [f"{path}: {dec} said held by {own}, this thread -- not read as a tie"
                       for dec, there in found if there == own]
        outside = []
        shown: dict[str, str | None] = {}

        def text_on(rel: str) -> str | None:
            if rel not in shown:
                got = git(p.root, "show", f"{ref}:{where}{rel}", check=False)
                shown[rel] = got.stdout if got.returncode == 0 else None
            return shown[rel]
        for path in (x for x in listed if x.endswith(f"/{E.EFFECTS}")):
            for eff in E.read(git(p.root, "show", f"{ref}:{path}").stdout)[0]:
                # A passage, by the anchor that holds its lines on the thread (4.22.0, after the
                # gate G-E1): with no anchor of its own it would be on the whole document.
                target = E.located(text_on(eff.path), eff) if eff.before is not None else eff.target
                within, other = T.placed(target, declared[name],
                                         {n: declared[n] for n in every if n != name},
                                         flat=tree.keys if tree else frozenset())
                if within:
                    continue
                outside.append((not other, f"effect on {target}, outside the forecast"
                                + (f" -- {', '.join(other)} forecast it" if other else "")))
        said = (taken + untied + [line for _, line in sorted(outside)] + said + unanchored + chosen
                + _branch_findings(p, name, ref))
        if said:
            say(f"{name}, before it is merged:")
            for line in said:
                say(f"  - {line}")


# ─────────────────────────────────────────────────────────────────────────────
# The code a join brings in, where the main line pins 4.13.0 or later, or no version that reads
# (`T.LINK_SINCE`): a thread with a change ready with the line of its merge request, and the
# parking branch of a hotfix, which lands once its code is merged.

# A merge request on GitHub, the one forge `join` calls, through `gh`: its link names the host,
# the repository and the number. Any other link is a forge `join` does not call, where whoever
# runs the join says whether the code is merged, and at which commit.
GITHUB_PR = B.GITHUB_PR
# Who brings a code branch up to date with its base (V-5): the documentation session, joining
# the base into it on the person's yes, and the code session verifying it again. The delivery
# was integrated, and its launch closed with it: the first call of a new one writes the brief
# from the copy the launch kept, out of the code session's reach -- never one carried into the
# exchange by hand --; a launch made before 4.14.0 has no copy, and its brief, reviewed whole,
# is given to that call (`--brief`), which from 4.14.0 pinned takes no other.
BASE_WAY = ("whoever holds the thread brings the code's branch up to date on the person's yes: "
            "`exchange.py --root <thread worktree> code <CHG> --repo <repository> --join-base`, "
            "whose first call writes the brief again from the copy of its launch -- its launch "
            "closed at the integration; one launched with a plugin before 4.14.0 has no copy, "
            "and its brief, reviewed whole, is given to that call from a file of the "
            "documentation session, `--brief <file>`, never from the exchange, or, below 4.14.0 "
            "pinned, put back in `in-arrivo/<CHG>/` --, and "
            "which joins the base into the branch -- or re-applies the branch on it, where the "
            "code is merged by a rebase: `--join-base rebase` --, a new launch that verifies it "
            "again, and the "
            "new delivery integrated, whose line of its merge request names the new commit")
# What a merge request the forge lets merge now says of itself: clean, with checks that are not
# required failing, or with hooks of its own. A draft (`DRAFT`), a conflict or a protection that
# blocks it is the forge's to say, and the thread waits for the next join; a branch behind a
# base that wants it up to date (`BEHIND`), or in conflict with it, for the base joined into it
# and a new delivery (`BASE_WAY`).
# The trial of 9/11 read `state`, `mergeable` (`CONFLICTING`), `mergeStateStatus` (`DIRTY`),
# `headRefName` and `headRefOid`, the ways a repository admits, the compare between two commits
# and `--match-head-commit`. What else is read here -- `MERGEABLE`, `UNKNOWN`, `CLEAN`,
# `UNSTABLE`, `HAS_HOOKS`, `BEHIND` and `DRAFT` (which GitHub's documentation marks as going, a
# draft then reading as blocked), `HOST/OWNER/REPO` and `api --hostname`, the diff's media type,
# the compare's `status` -- is GitHub's and `gh`'s documentation, not tried: read otherwise, the
# thread waits at step 1, or the forge refuses at `--merge`, and nothing lands unchecked.
MERGEABLE = ("CLEAN", "UNSTABLE", "HAS_HOOKS")
GH_ENV = {"GH_PROMPT_DISABLED": "1", "NO_COLOR": "1", "GH_NO_UPDATE_NOTIFIER": "1",
          "LC_ALL": "C", "LANG": "C"}
GH_METHODS = (("merge", "mergeCommitAllowed"), ("squash", "squashMergeAllowed"),
              ("rebase", "rebaseMergeAllowed"))
NO_GH = ("`gh`, GitHub's command line, is not on the PATH of this machine: install it and "
         "`gh auth login`, and the join after that brings it in")
# The `gh` to call, where the environment names one: the behaviour runner points it at a fake
# that records the call and answers for the forge, so that a run never reaches the person's
# account. Not the `PATH`, which the shell of a run takes again from the person's profile -- as
# `exchange.py` finds the `claude` it launches (`CLAUDE_VAR` there).
GH_VAR = "FRAMEWORK_DATA_AI_GH"


def gh_binary() -> str | None:
    """The `gh` this command calls: the one `GH_VAR` names, else the one on the PATH."""
    return os.environ.get(GH_VAR) or shutil.which("gh")
# What a hotfix's change, approved, cannot be: corrected (`cycle`, *A hotfix*).
HOTFIX_NOTE = ("; the change of a hotfix approved is not corrected: what its code does that the "
               "change does not say is a new change deriving from it")


def _gh(*args: str) -> subprocess.CompletedProcess | None:
    """`gh`, which never asks anything here; None where there is none (`gh_binary`)."""
    exe = gh_binary()
    if exe is None:
        return None
    try:
        return subprocess.run([exe, *args], capture_output=True, text=True, timeout=300,
                              env={**os.environ, **GH_ENV})
    except (OSError, subprocess.SubprocessError) as e:
        return subprocess.CompletedProcess([exe, *args], 1, "", str(e))


def _gh_said(r: subprocess.CompletedProcess) -> str:
    """The last line `gh` wrote: its reason."""
    lines = (r.stderr or r.stdout or "").strip().splitlines()
    return lines[-1][:300] if lines else f"exit {r.returncode}"


def _gh_json(r: subprocess.CompletedProcess | None) -> dict | None:
    try:
        data = json.loads(r.stdout) if r is not None and r.returncode == 0 else None
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def _is_hotfix(p: Project, name: str) -> bool:
    return name[len(p.prefix):].startswith(f"{B.PARKING}hotfix-")


def _codes_of(p: Project, r: dict, name: str) -> tuple[list[tuple[str, str, str]], str | None]:
    """What `name` brings of code: the element, the link and the commit of each merge request,
    as the to-do read them -- a thread's from the line in its changes' verification, the parking
    branch of a hotfix's from `mr-link.txt` in the delivery folders it holds --, or why it
    waits. The to-do makes a hotfix's branch ready only with them; a thread, with them or with
    its changes written `implemented`, or closed otherwise, on its branch with no line, whose
    code step 1 asks whoever runs the join about (V-1)."""
    links = r.get("open", {}).get(name, {}).get("links", {})
    found = [(c, link, sha) for c, (link, sha) in sorted(links.items())]
    if not found and _is_hotfix(p, name):
        return [], ("no `Merge request: <link> @ <commit>` line in a `consegne/<CHG>/mr-link.txt` "
                    "of its delivery: the parking branch of a hotfix lands once its code is "
                    f"merged, and its delivery says where. A parking branch that is no hotfix's "
                    f"has no `hotfix-` after `{B.PARKING}`: its commits go on one opened with "
                    "another name")
    return found, None


# A repository as `canonical_repo` writes it, and on github.com in lower case: `branches.py`'s.
_repo_key = B.repo_key


def _change_repositories(p: Project, element: str) -> set[str] | None:
    """The repositories the contribution policy of the main line gives a change (4.16.0, h2): the
    address of each identifier its block names (`mandates.<rel>.repositories`, `repositories`),
    read at `p.base`, so that a join does not authorize itself -- the block, from
    `v.POLICY_SPLIT_SINCE` pinned there, from the root's file or its product's, `repositories`
    from the root's (`T.policy_at`). None where the policy says nothing of it: no policy, no
    block, a block with no repository with an address. A change named by its bare identifier is
    looked for in every product, its blocks together: the root's in any, a product's file's only
    where the main line holds the change under that product's `changes/` and no other's
    (`_change_products`), since a block read from `products/<q>/contribution-policy.json` binds
    the changes of `q` alone, and a file named for the change in a second product -- one
    sequence across the repository -- leaves its product unsaid, which closes. Below
    `v.POLICY_SPLIT_SINCE` no product's file is read, and nothing changes."""
    policy = T.policy_at(p.root, p.base)
    mandates, repos = policy.get("mandates") or {}, policy.get("repositories") or {}
    if not isinstance(mandates, dict) or not isinstance(repos, dict):
        return None
    product, _, bare = element.rpartition("/")
    keys = [k for k in mandates if PurePosixPath(k).name.startswith(f"{bare}-")
            or PurePosixPath(k).name == f"{bare}.md"]
    if product:
        keys = [k for k in keys if f"/{product}/" in f"/{k}"]
    else:
        # A key of the joined policy that is not the root's is a product's file's: a key written
        # in both is read from neither (`B.merge_policy`).
        own = B.policy_at(p.root, p.base, False)[0].get("mandates")
        own = own if isinstance(own, dict) else {}
        if any(k not in own for k in keys):
            homes = _change_products(p, bare)
            keys = [k for k in keys if k in own or homes == {B._change_folder(k)}]
    ids = {str(i) for k in keys if isinstance(mandates[k], dict)
           for i in v.as_list(mandates[k].get("repositories"))}
    found = {_repo_key(repos[i]) for i in ids if isinstance(repos.get(i), str) and repos[i].strip()}
    return found or None


def _change_products(p: Project, bare: str) -> set[str]:
    """The folders of `products/` whose `changes/` holds, on the main line (`p.base`), a file
    named for the change `bare` -- `<bare>-<slug>.md` or `<bare>.md`, as the keys of the policy
    are matched --: the products a change named bare is of. The thread's own branch is not read,
    so that a join does not authorize itself; none where git does not answer."""
    try:
        where = B.prefix(p.root)
        listing = str(B.git(p.root, "ls-tree", "-r", "-z", "--name-only", "--full-tree", p.base,
                            "--", f"{where}products"))
    except B.BranchError:
        return set()
    homes = set()
    for name in listing.split("\0"):
        rel = name[len(where):] if name and name.startswith(where) else ""
        leaf = PurePosixPath(rel).name
        folder = B._change_folder(rel) if rel else None
        if folder and (leaf.startswith(f"{bare}-") or leaf == f"{bare}.md"):
            homes.add(folder)
    return homes


def _code_refusal(p: Project, element: str | None, link: str, pr: dict,
                  place: tuple[str, str, str], merged: bool) -> tuple[str | None, str | None]:
    """Whether a merge request, of the thread's branch, the caller has read, is one `join`
    merges (4.16.0, A3 and h2): not from a fork, from a repository the change's block in the
    policy names. `merged`, merged on the forge already, where `join` merges nothing of it and
    the caller only says why. (why it is refused, what is said)."""
    if pr.get("isCrossRepository") is not False:
        return (f"{link} comes from a fork, or the forge did not say where it comes from: the "
                "code `join` merges is a branch of the code repository itself"), None
    if element is None:
        return None, None
    host, owner, repo = place
    allowed = _change_repositories(p, element)
    if allowed is None:
        if v.rules_hold(B.project_at(p.root, p.base), v.CODE_REPOSITORY_SINCE):
            return (f"the contribution policy of {p.base} names no repository of {element}: from "
                    f"{v.CODE_REPOSITORY_SINCE} `join` merges a change's code only from a "
                    "repository its block names"
                    + ("" if merged else ". The block names it at a join, and this thread comes "
                       "in at the one after")), None
        return None, (f"{link}: no block of the contribution policy names a repository of "
                      f"{element}, so its repository was not checked")
    if _repo_key(f"https://{host}/{owner}/{repo}") not in allowed:
        return (f"{link} is a merge request of {host}/{owner}/{repo}, a repository the block of "
                f"{element} in the contribution policy of {p.base} does not name"), None
    return None, None


def _code_check(p: Project, roles: dict, args, name: str, link: str, sha: str,
                out: list, element: str | None = None) -> dict:
    """Step 1 for one merge request. `{"how": ...}` where it comes in -- `merge`, `squash` or
    `rebase`, merged by `--merge`; `merged` or `merged-elsewhere`, on the forge already --,
    `{"wait": why}` where it waits for a later join, `{"ask": question}` where whoever runs the
    join says; `"said"`, what to tell in either case, and `"merges"`, where `--merge` merges it, what
    it will do; `"moved_to"`, with a wait, the head of a request open at another head than the
    delivery's commit, which a resume reads (4.16.0, D-3 a). `out` holds the folder the diffs go
    to, made when the first is written."""
    hotfix = _is_hotfix(p, name)
    short = name[len(p.prefix):]
    m = GITHUB_PR.fullmatch(link)
    if m is None:
        # Another forge (R-18, R-23): the person merges there, and whoever runs the join says.
        if name in args.merged:
            return {"how": "merged", "said": [f"{link}: merged at the delivery's commit "
                                              f"{sha[:12]}, as whoever runs the join says"]}
        if name in args.merged_elsewhere:
            return {"how": "merged-elsewhere", "said": [
                f"{link}: merged at another head than the delivery's commit {sha[:12]}, as "
                "whoever runs the join says, on a forge `join` does not call: the commits after "
                "the delivery were read by nobody. Whoever runs the join looks at them on the "
                "forge and, where the documentation does not cover them, corrects it on the "
                "join's branch"
                + (HOTFIX_NOTE if hotfix else "")]}
        return {"ask": f"{name}: {link} is on a forge `join` does not call. Is its code merged, "
                       f"and at the delivery's commit {sha[:12]}? At that commit, `--merged "
                       f"{short}`; at another head, `--merged-elsewhere {short}`; not merged, it "
                       "waits: name the threads to join without it"}
    host, owner, repo, _ = m.groups()
    r = _gh("pr", "view", link, "--json",
            "state,mergeable,mergeStateStatus,headRefName,headRefOid,isCrossRepository")
    if r is None:
        return {"wait": NO_GH}
    pr = _gh_json(r)
    if pr is None:
        return {"wait": f"`gh` could not read {link} ({_gh_said(r)}): without an access to its "
                        "repository -- `gh auth login`, or a token that reaches it -- it waits "
                        "for a join run where `gh` reads it"}
    head, state = str(pr.get("headRefOid") or ""), pr.get("state")
    if pr.get("headRefName") != name:
        return {"wait": f"{link} is the merge request of {pr.get('headRefName')!r}, not of {name}: "
                        "the code's branch has the name of the documentation's"}
    # Merged on the forge already, `join` merges nothing of it: where it comes from a fork, from a
    # repository the change's block does not name, or, from `v.CODE_REPOSITORY_SINCE`, from one the
    # policy says nothing of, it is said and counted (4.16.0, h4).
    why, note = _code_refusal(p, element, link, pr, (host, owner, repo), state == "MERGED")
    seen = ([f"{link}: merged on the forge already, so `join` merges nothing of it; but {why}"]
            if why else []) + ([note] if note else [])
    if state == "MERGED" and head == sha:
        return {"how": "merged", "said": [f"{link}: merged on the forge at the delivery's commit "
                                          f"{sha[:12]} already -- counted as merged, and not "
                                          "merged again"] + seen}
    if state == "MERGED":
        got = _merged_elsewhere(p, name, link, sha, head, (host, owner, repo), out)
        got["said"] = got.get("said", []) + seen
        return got
    if state != "OPEN":
        # Nothing automatic (V-3): what waits is said with its way out.
        return {"wait": f"{link} is closed without being merged. "
                        + (f"The hotfix's branch waits for its code merged; if that code will "
                           "not reach production, whoever runs a join withdraws the hotfix there, "
                           "`withdrawn_by` the `DEC` that says so, and its parking branch is "
                           f"deleted: `git push {p.remote} --delete {name}`" if hotfix else
                           "The thread waits for a new delivery -- a new launch on its branch, its "
                           "merge request, the line of its verification rewritten --; if its code "
                           "will not come, whoever holds it releases it, `work.py release <CHG> "
                           "--who <name>`, and its mandate is withdrawn at a join")}
    if hotfix:
        return {"wait": f"{link} is not merged yet: the parking branch of a hotfix lands once its "
                        "code is merged, by the project's own way to production and never by a "
                        "join"}
    if why:
        return {"wait": why}
    if head != sha:
        return {"wait": f"{link} is at {head[:12]}, not at the delivery's commit {sha[:12]}: the "
                        "thread waits for its new delivery, a new launch whose verification "
                        "names the new commit", "moved_to": head}
    status, mergeable = pr.get("mergeStateStatus"), pr.get("mergeable")
    if status == "DRAFT":
        return {"wait": f"{link} is a draft: the forge does not merge it"}
    if "UNKNOWN" in (status, mergeable):
        return {"wait": f"the forge has not said yet whether {link} merges: `join` again in a "
                        "minute"}
    if status == "BEHIND":
        return {"wait": f"{link} is behind its base, which wants it up to date before it merges: "
                        f"the thread waits for a new delivery -- {BASE_WAY}"}
    if mergeable != "MERGEABLE" or status not in MERGEABLE:
        return {"wait": f"the forge does not let {link} merge now ({mergeable}, {status}): a "
                        "draft, a conflict, checks failing, approvals missing, or a protection of "
                        "its branch -- the forge's to say. The thread stays ready for the next "
                        f"join; in conflict with its base, {BASE_WAY}"}
    rv = _gh("repo", "view", f"{host}/{owner}/{repo}", "--json",
             ",".join(k for _, k in GH_METHODS))
    allowed_by = _gh_json(rv)
    if allowed_by is None:
        return {"wait": f"`gh` could not say how {owner}/{repo} lets a merge request merge "
                        f"({_gh_said(rv) if rv is not None else 'no gh'})"}
    allowed = [way for way, key in GH_METHODS if allowed_by.get(key) is True]
    key, given = roles.get("merge_method"), args.merge_method
    if not allowed:
        return {"wait": f"{owner}/{repo} admits no way to merge a merge request"}
    if key in allowed:
        how, said = key, []
    elif len(allowed) == 1:
        how = allowed[0]
        said = [f"{owner}/{repo} admits only {how}"
                + (f", not the `merge_method: {key}` of {B.WORK}" if key else
                   f", and {B.WORK} says no `merge_method`")]
    elif given in allowed:
        how, said = given, [f"{link}: to be merged with {given}, as whoever runs the join says"]
    else:
        return {"ask": f"how to merge {link}: {B.WORK} says "
                       + (f"`merge_method: {key}`, which {owner}/{repo} does not admit"
                          if key else "no `merge_method`")
                       + f"; {owner}/{repo} admits {', '.join(allowed)}"
                       + (f", not {given}" if given else "")
                       + ". `--merge-method <one>`, said once for this run"}
    # What `--merge` will do, said apart: step 1 drops it for a thread that waits.
    return {"how": how, "said": said + seen, "merges": f"{link}: at the delivery's commit, mergeable; "
                                                f"`join --merge` merges it with {how} before the "
                                                "documentation lands"}


def _merged_elsewhere(p: Project, name: str, link: str, sha: str, head: str,
                      where: tuple[str, str, str], out: list) -> dict:
    """A merge request merged outside the join at another head than the delivery's commit (R-17,
    R-24): it comes in, with the commits after the delivery said and their diff written for the
    review of the join, which reads it with the documentation of `name`."""
    host, owner, repo = where
    path = f"repos/{owner}/{repo}/compare/{sha}...{head}"
    compared = _gh("api", "--hostname", host, path)
    listed = _gh_json(compared)
    diff = _gh("api", "--hostname", host, "-H", "Accept: application/vnd.github.diff", path)
    if listed is None or diff is None or diff.returncode:
        failed = compared if listed is None else diff
        return {"wait": f"{link} was merged at {head[:12]}, not at the delivery's commit "
                        f"{sha[:12]}, and `gh` could not read the commits between "
                        f"({_gh_said(failed) if failed is not None else 'no gh'}): it waits for "
                        "a join where it can"}
    commits = [(str(c.get("sha") or ""), str((c.get("commit") or {}).get("message") or "")
                .split("\n", 1)[0]) for c in listed.get("commits") or [] if isinstance(c, dict)]
    if not out:
        out.append(Path(tempfile.mkdtemp(prefix=v._temporary.prefix("join-commits"))))
    out[0].mkdir(parents=True, exist_ok=True)
    file = out[0] / f"{name.replace('/', '--')}.diff"
    file.write_text("\n".join([f"# {name}: {link}", f"# delivered at {sha}, merged at {head}",
                               *(f"# {s[:12]} {msg}" for s, msg in commits), ""])
                    + diff.stdout, encoding="utf-8")
    said = [f"{link}: merged on the forge at {head[:12]}, not at the delivery's commit "
            f"{sha[:12]}: {len(commits)} commit(s) after the delivery"
            + (" -- " + "; ".join(f"{s[:12]} {msg}" for s, msg in commits[:10]) if commits else "")
            + (f" and {len(commits) - 10} more" if len(commits) > 10 else "")]
    if listed.get("status") not in ("ahead", "identical"):
        said.append(f"the head merged does not contain the delivery's commit {sha[:12]} "
                    f"({listed.get('status')})")
    said.append(f"their diff is in {file}: the review of this join reads it with the "
                f"documentation of {name}" + (HOTFIX_NOTE if _is_hotfix(p, name) else ""))
    return {"how": "merged-elsewhere", "head": head, "said": said}


def _answers(p: Project, args) -> str:
    """The answers to step 1 this run was given, as a command that goes on repeats them: the
    threads it has not merged yet are asked again."""
    said = [f"--{flag.replace('_', '-')} {n[len(p.prefix):]}"
            for flag in ("merged", "merged_elsewhere")
            for n in sorted(getattr(args, flag, None) or ())]
    if getattr(args, "merge_method", None):
        said.append(f"--merge-method {args.merge_method}")
    if getattr(args, "out", None):
        said.append(f"--out \"{args.out}\"")
    return "".join(f" {x}" for x in said)


def _code_gate(p: Project, r: dict, roles: dict, who: str, args, pending: list[str],
               wanted: list[str], opened: bool,
               already: list[tuple[str, ...]] = (), flag: str = "") -> dict[str, list[str]] | None:
    """Step 1, from 4.13.0: what each thread to merge brings of code, asked of the forge. The
    `merge-request:` lines each merge message carries, by thread; None, after saying why, where
    a thread waits or whoever runs the join is asked -- and then nothing is opened or merged."""
    if not r.get("link_on"):
        return {}
    lines: dict[str, list[str]] = {}
    waits: dict[str, list[str]] = {}
    asks: list[str] = []
    tells: dict[str, list[str]] = {}
    merges: dict[str, list[str]] = {}
    # What takes a turn of its code repository (V-4): a merge request `--merge` merges, and one
    # whose way to merge whoever runs the join is asked, so that the command said holds once
    # answered.
    turns: dict[str, list[tuple[str, str]]] = {}
    out = [args.out] if args.out else []
    for name in pending:
        codes, why = _codes_of(p, r, name)
        if why:
            waits[name] = [why]
            continue
        told = tells.setdefault(name, [])
        # A change written `implemented` -- or closed otherwise, its state said -- on the branch
        # with no line (V-1): before the adoption, or a change with no code. Nothing tells `join`
        # its code is merged: whoever runs the join does.
        short = name[len(p.prefix):]
        closed = r.get("open", {}).get(name, {}).get("implemented", {})
        for element, state in sorted(closed.items()):
            if name in args.merged:
                told.append(f"{element}: written `{state}` on its branch with no line of its "
                            "merge request, its code merged or none, as whoever runs the join "
                            "says")
            else:
                asks.append(f"{name}: {element} is written `{state}` on its branch with no "
                            "line of its merge request -- the way before 4.13.0, or a change "
                            "with no code --, and nothing tells `join` its code is merged. "
                            f"Merged, or no code to merge, `--merged {short}`; otherwise it "
                            "waits: name the threads to join without it")
        for element, link, sha in codes:
            got = _code_check(p, roles, args, name, link, sha, out, element)
            told += got.get("said", [])
            if "wait" in got:
                waits.setdefault(name, []).append(f"{element}: {got['wait']}")
            elif "ask" in got:
                asks.append(got["ask"])
                if GITHUB_PR.fullmatch(link):
                    turns.setdefault(name, []).append((element, link))
            else:
                lines.setdefault(name, []).append(f"{B.MERGE_REQUEST}{name} {element} {link} "
                                                  f"{sha} {got['how']}"
                                                  + (f" {got['head']}" if got.get("head") else ""))
                if got["how"] in B.MERGE_METHODS:
                    turns.setdefault(name, []).append((element, link))
                if "merges" in got:
                    merges.setdefault(name, []).append(got["merges"])
    # One merge request per code repository in a join (V-4): one merged first can leave the next
    # behind a base that wants it up to date, and a head brought up to date is no longer the
    # delivery's commit. Those merged on the forge already take no turn; a thread kept out takes
    # the turn of none of its repositories.
    taken = {GITHUB_PR.fullmatch(line[2]).groups()[:3]: line[0] for line in already
             if len(line) > 4 and line[4] in B.MERGE_METHODS and GITHUB_PR.fullmatch(line[2])}
    for name in [n for n in pending if n in turns and n not in waits]:
        theirs = [(element, GITHUB_PR.fullmatch(link).groups()[:3])
                  for element, link in turns[name]]
        held = [(element, where, taken[where]) for element, where in theirs
                if taken.get(where, name) != name]
        for element, (_, owner, repo), first in held:
            waits.setdefault(name, []).append(
                f"{element}: a join merges one merge request per code repository, and "
                f"{owner}/{repo}'s in this one is {first}'s. It waits for the next "
                "join; where its base, moved by this one, wants it up to date, "
                f"{BASE_WAY}")
        if held:
            lines.pop(name, None)
        else:
            for _, where in theirs:
                taken.setdefault(where, name)
    for name in pending:
        told = tells.get(name, []) + ([] if name in waits else merges.get(name, []))
        if told:
            say(f"{name}, its code:")
            for line in told:
                say(f"  - {line}")
    if not waits and not asks:
        return lines
    for name, why in waits.items():
        say(f"{name} waits for a later join:")
        for line in why:
            say(f"  - {line}")
    for question in asks:
        say(f"For whoever runs the join -- {question}.")
    nothing = f"Nothing was {'merged' if opened else 'opened or merged'}"
    rest = " ".join(n[len(p.prefix):] for n in wanted if n not in waits)
    if not waits:
        say(f"{nothing}: `join` again with the answers.")
    elif rest or not opened:
        say(f"{nothing}. To go on without what waits: `join --who \"{who}\"{flag} "
            f"{rest or '--no-threads'}{_answers(p, args)}`"
            + (", with the answers" if asks else "") + ".")
    else:
        say(f"{nothing}: every thread named waits.")
    return None


def _tied(p: Project, r: dict, who: str, args, wanted: list[str], merged: set[str],
          opened: bool = False, flag: str = "") -> bool:
    """From `v.DECISIONS_SINCE`: whether each thread to merge comes in with the decisions its
    code rests on (`_filoni/<slug>/decisioni.md`, as the to-do read it) -- landed on the main
    line, or held accepted by a thread this join brings too. Where the code lands before the
    review -- on a forge `join` does not call, or answered `--merged` or `--merged-elsewhere` --,
    only landed: the decision has to be reviewed before code that rests on it is merged. Says
    why, and the command without what waits, where one does not; nothing is opened or merged
    then. `--finish` and `--merge` read the ties again (`_untied`)."""
    waits = _tie_waits(p, r, args, wanted, merged)
    if not waits:
        return True
    for name, why in waits.items():
        say(f"{name} waits for a later join:")
        for line in why:
            say(f"  - {line}")
    rest = " ".join(n[len(p.prefix):] for n in wanted if n not in waits)
    say(f"Nothing was {'merged' if opened else 'opened or merged'}. To go on without what "
        f"waits: `join --who \"{who}\"{flag} {rest or '--no-threads'}{_answers(p, args)}`.")
    return False


def _tie_waits(p: Project, r: dict, args, wanted: list[str],
               merged: set[str], resume: bool = False) -> dict[str, list[str]]:
    """Why each thread of `wanted` not in `merged` waits for the decisions its code rests on, as
    `_tied` reads them; a resume reads them for a thread it merges at its head of now (`resume`),
    and brings no thread its join did not merge."""
    joining = set(wanted) | merged
    waits: dict[str, list[str]] = {}
    for name in [n for n in wanted if n not in merged]:
        t = r.get("open", {}).get(name, {})
        early = name in args.merged or name in args.merged_elsewhere or any(
            GITHUB_PR.fullmatch(link) is None for link, _ in t.get("links", {}).values())
        for dec, other in t.get("tied", []):
            there = f"{p.prefix}{other}"
            held = (r.get("trees", {}).get(there).decisions.get(dec)
                    if r.get("trees", {}).get(there) is not None else None)
            if there not in r.get("open", {}):
                waits.setdefault(name, []).append(
                    f"its code rests on {dec}, which neither the main line holds accepted nor "
                    f"an open thread {there} holds: the decision is taken again, in the thread "
                    "of its entry, and one taken differently wants a new launch on a brief that "
                    "cites it")
            elif there not in joining:
                waits.setdefault(name, []).append(
                    f"its code rests on {dec}, which {there} holds and this join does not "
                    "bring: " + ("its code is merged before this join's review, so it waits "
                                 f"for the join after the one that lands {there}" if early else
                                 "a resume brings no thread its join did not merge, so it waits "
                                 "for the join that brings that thread, or a later one" if resume
                                 else "name both, or it waits for the join that brings that "
                                 "thread, or a later one"))
            elif held != "accepted":
                waits.setdefault(name, []).append(
                    f"its code rests on {dec}, which {there} does not hold accepted "
                    f"({held or 'not there'}): it waits until the decision is taken there")
            elif early:
                waits.setdefault(name, []).append(
                    f"its code rests on {dec}, which {there} brings to this join, and is merged "
                    "before this join's review -- on a forge `join` does not call, or as "
                    "`--merged` or `--merged-elsewhere` says --: it waits for the join after "
                    f"the one that lands {there}")
    return waits


def _next_join(p: Project) -> tuple[str, str]:
    """The number and the branch of the next join: one more than the joins on the main line, and
    than every number a join reserved -- a join abandoned leaves nothing on the main line, and its
    number, reused, would give the next join the name of a branch some clone still holds --,
    refused where this clone has a branch of that name, left by a join that did not land."""
    signed = git(p.root, "log", f"--format=%s%x00%(trailers:key={B.JOIN_TRAILER},valueonly)%x1e",
                 p.base).stdout
    landed = [int(m.group(1)) for s, _, who in (r.strip().partition("\x00") for r in signed.split("\x1e"))
              if who.strip() and (m := re.search(rf"{re.escape(B.JOIN)}(\d+)", s))]
    reserved = [int(m.group(1)) for m in (re.fullmatch(rf"{re.escape(B.JOIN)}(\d+)", t)
                                          for t in p.held(B.RESERVED_REF)) if m]
    n = 1 + max([*landed, *reserved], default=0)
    branch = f"{p.prefix}{B.JOIN}{n}"
    if git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False).returncode == 0:
        v.refuse(f"{branch} is left here by a join that did not land: remove it -- "
                 f"{_remove_hint(p, branch, force=True)} -- and `join` again.")
    return f"{B.JOIN}{n}", branch


def _open_join(p: Project, who: str, branch: str, number: str, at: str,
               heads: str = "", locks=(JOIN_CLAIM,)) -> tuple[str, str]:
    """The atomic push that opens a join, `join` and `join --from` alike: the branch as this clone
    holds it, with a lease that wants it absent on the remote, its locks -- the single lock,
    `claim/ricongiungimento`, or from `v.AREA_LOCKS_SINCE` one for each of its areas
    (`B.lock_name`) -- and the reservation of its number, `id/<number>`, all annotated at `at` --
    the main line, or the commit the join resumed started from, where a resume of it finds them on
    its first-parent line. Everything or nothing: a lock or the number another join took first
    refuses the whole push, as the remote refuses a single lock beside a lock by area. The tags
    made here are removed where the push did not go through, or a refusal of git stopped it; the
    branch is the caller's. The outcome and git's words, as `Project.push` gives them. `heads`,
    the `head:` lines `join` adds to the reservation's message where it opens a join
    (`_fixed_heads`)."""
    made: list[str] = []
    try:
        for name in locks:
            git(p.root, "tag", "-a", f"claim/{name}", "-m", message(who, branch, f"claim {name}"),
                at)
            made.append(f"claim/{name}")
        git(p.root, "tag", "-a", f"id/{number}", "-m",
            message(who, branch, f"reserve {number}") + heads, at)
        made.append(f"id/{number}")
        tags = {f"refs/tags/{t}": git(p.root, "rev-parse", f"refs/tags/{t}").stdout.strip()
                for t in made}
        head = git(p.root, "rev-parse", branch).stdout.strip()
        outcome, said = p.push([f"refs/heads/{branch}:refs/heads/{branch}",
                                *(f"{t}:{t}" for t in tags)],
                               {f"refs/heads/{branch}": head, **tags},
                               ("--atomic", f"--force-with-lease=refs/heads/{branch}:"))
    except BaseException:
        for t in made:
            git(p.root, "tag", "-d", t, check=False)
        raise
    if outcome != "ok":
        for t in made:
            git(p.root, "tag", "-d", t, check=False)
    return outcome, said


AREA_FORMS = ("`prodotto:<folder>` -- or a product's name --, `piattaforma`, `radice`, "
              f"`{B.AREA_CONFIG}` -- from {v.CONFIG_AREA_SINCE} pinned on the main line --, "
              "`tutto`, or `codice:<repository-id>`, the id as the policy writes it: "
              "`codice:repository:product:<name>:<repo>` or `codice:repository:platform:<repo>`")


def _widened(p: Project, args) -> "B.Areas":
    """The areas `--widen` declares (`B.read_area`), each with `--widen` as what gave it: a
    product's name its manifest declares on the main line turned into its folder; a folder the main
    line does not have taken as written, and said -- a product born on the join's branch;
    `configurazione` from `v.CONFIG_AREA_SINCE` pinned on the main line alone, where the table
    gives it. Anything else is refused, with the forms."""
    found: set[str] = set()
    folders = None
    for text in getattr(args, "widen", None) or ():
        area = B.read_area(text)
        if area is None:
            v.refuse(f"`--widen {text}`: not an area. An area is {AREA_FORMS}. Nothing was done.")
        if area == B.AREA_CONFIG and not config_area(p):
            v.refuse(f"`--widen {text}`: `{B.AREA_CONFIG}` is an area from "
                     f"{v.CONFIG_AREA_SINCE} pinned on the main line, and {p.base} pins "
                     f"{B.project_at(p.root, p.base).get('framework_version')}: below it what "
                     "is under `.framework/` and `.github/` is everything, `tutto`, which a join "
                     "takes with no other open -- `--no-threads` and no `--widen`. Nothing was "
                     "done.")
        if area.startswith(B.AREA_PRODUCT):
            name = area[len(B.AREA_PRODUCT):]
            folders = B.product_dirs(p.root, p.base) if folders is None else folders
            if name not in folders:
                named = B.product_folders(name, p.view(p.base).arts) & folders
                if named:
                    found |= {B.AREA_PRODUCT + f for f in named}
                    continue
                say(f"`{area}`: `products/{name}/` is not on {p.base} -- a product born on the "
                    "join's branch --: its lock is taken as written.")
        found.add(area)
    return B.Areas(frozenset(found), {a: ("--widen",) for a in sorted(found)})


def _lock_names(values) -> list[str]:
    """The locks of a join that writes `values`: one for each area, or the single lock where they
    are none -- nothing declared --, or everything, or an area with no name of ref."""
    names = {B.lock_name(a) for a in values}
    if not names or None in names or JOIN_CLAIM in names:
        return [JOIN_CLAIM]
    return sorted(names)


def _locks_taken(p: Project, names, mine: str | None = None,
                 joins: dict | None = None) -> list[tuple[str, Join]]:
    """Each lock of `names` another open join keeps out, with that join: the same lock; any, where
    it holds the single lock; and the single lock, where it holds any. `mine`, the branch of the
    join that takes them, which keeps out nothing of its own."""
    joins = _open_joins(p) if joins is None else joins
    return [(name, j) for name in names for j in joins.values() if j.branch != mine
            and (name in j.locks or j.single or name == JOIN_CLAIM)]


def _taken_said(p: Project, taken: list[tuple[str, Join]], who: str) -> str:
    """Who holds what a join wanted to take: each area with the join that holds it."""
    out: list[str] = []
    gone = lambda j: f" ({_abandon_line(j, who)} takes its locks off)" if not j.remote else ""
    every = list(dict.fromkeys(j for name, j in taken if name == JOIN_CLAIM))
    if every:
        out.append(f"a join that holds every area -- `claim/{JOIN_CLAIM}`: it declares nothing, "
                   "or writes the configuration -- from 4.20.0 pinned, an adoption, `work.yaml`, "
                   "the root's policy or the framework's sections of `AGENTS.md`, what is "
                   f"under `.framework/` and `.github/` besides being `{B.AREA_CONFIG}` -- or an "
                   "area with no name of ref -- opens only where no other join is open, and open "
                   "are: "
                   + "; ".join(j.said() + gone(j) for j in every)
                   + (". To work in one of them, its `--join <n>`" if any(
                       j.number is not None for j in every) else ""))
    for name, j in taken:
        if name != JOIN_CLAIM:
            out.append(f"`{B.lock_area(name)}` is held by {j.said()}{gone(j)}")
    return "; ".join(dict.fromkeys(out)) + "."


def _bring_into(p: Project, taken: list[tuple[str, Join]], who: str, args,
                wanted: list[str]) -> str:
    """The way out of an opening refused on areas one open join holds, where threads were to come
    in: those threads merged into that join, which takes the areas it lacks before any merge. None
    where the opening wanted every area and that join holds its own (`_lock_more` refuses it)."""
    by = list(dict.fromkeys(j for _, j in taken))
    if len(by) != 1 or by[0].number is None or not by[0].remote or not wanted \
            or (not by[0].single and any(name == JOIN_CLAIM for name, _ in taken)):
        return ""
    return (f" To merge {'it' if len(wanted) == 1 else 'them'} into {by[0].branch}, which takes "
            f"the areas it lacks first: `join --join {by[0].number} --who \"{who}\""
            + "".join(f" --widen {w}" for w in (getattr(args, "widen", None) or []))
            + "".join(f" {_short(p, n)}" for n in wanted) + "`; or wait for it to land.")


def _short(p: Project, name: str) -> str:
    return name[len(p.prefix):] if name.startswith(p.prefix) else name


def _choose_join(p: Project, r: dict, who: str, args, joins: dict, wanted: list[str],
                 named: list[str], widen: "B.Areas") -> tuple[Join | None, list[str]]:
    """The join `join` goes on with, or None to open one, and the threads it merges. Below
    `v.AREA_LOCKS_SINCE` pinned on the main line, the one open, as before. From it, read before
    anything else: `--join <n>`; the join whose branch `--root` is on; the one open join that holds
    every area the threads and `--widen` write -- on the forecast the to-do read, with no
    question to the forge (`T.forecast`), nothing written being everything --; else a new one.
    With no thread named and no `--no-threads`, the threads ready whose areas no join holds open
    a new one, and each other is said with the join that holds what it writes (D-1)."""
    chosen = _choosable(p, joins)
    if not areas_locked(p):
        return (chosen[0] if chosen else None), wanted
    which = getattr(args, "which", None)
    if which is not None:
        return _the_join(p, which, "", who), wanted
    here = p.branch()
    if here in joins and joins[here].number is not None:
        return _the_join(p, joins[here].number, "", who), wanted
    chosen = [j for j in chosen if j.remote]
    if not joins:
        return None, wanted
    # The forecast the to-do read for each thread ready (`T.forecast`), with no question to the
    # forge: what the choice reads before step 1.
    per = {n: frozenset(r["open"][n]["forecast"] if "forecast" in r.get("open", {}).get(n, {})
                        else _forecast(p, r, [n], None, raw=True).values) or
           frozenset({B.AREA_ALL}) for n in wanted}
    need = frozenset().union(*per.values(), widen.values) or frozenset({B.AREA_ALL})
    holders = [j for j in chosen if all(j.holds(a) for a in need)]
    if len(holders) == 1:
        return holders[0], wanted
    if named or args.no_threads or not wanted:
        return None, wanted
    # D-1: what no join holds opens a new join; the rest waits, each with who holds its areas.
    free, waits = [], {}
    for n in wanted:
        taken = _locks_taken(p, _lock_names(per[n]), joins=joins)
        if taken:
            waits[n] = taken
        else:
            free.append(n)
    for n, taken in waits.items():
        by = list(dict.fromkeys(j for _, j in taken))
        say(f"{n} waits for " + ", ".join(f"{j.branch}" for j in by)
            + f": {_taken_said(p, taken, who)} "
            + (f"To bring it into {by[0].branch}: `join --join {by[0].number} --who \"{who}\" "
               f"{_short(p, n)}`." if len(by) == 1 and by[0].number is not None else
               "It waits for those joins to land."))
    if not free:
        v.refuse("no thread ready is free of the joins open: each waits, as said above. Nothing "
                 "was opened.")
    return None, free


def _lock_more(p: Project, who: str, args, r: dict, held: Join, adding: list[str],
               codes: dict, widen: "B.Areas", wanted: list[str]) -> None:
    """The locks a join by area lacks for the threads it adds and for `--widen`, taken before any
    merge (`_take_locks`). Refused, with the command without what wants them: an area another join
    holds; everything, or an area with no name of ref, which a join by area never takes -- the
    single lock is not born beside the locks by area --: it waits for this join to land, and comes
    in a new one, which takes the single lock where no other is open."""
    per = {n: _forecast(p, r, [n], codes, raw=True) for n in adding}
    flag = held.flag()

    def without(out: set[str]) -> str:
        rest = " ".join(_short(p, n) for n in sorted(set(wanted)) if n not in out)
        wide = "".join(f" --widen {a}" for a in sorted(widen.values)) if "--widen" not in out \
            else ""
        return (f"`join --who \"{who}\"{flag}{wide} {rest or '--no-threads'}"
                f"{_answers(p, args)}`")
    whole = {n: sorted(w for a in f.values if B.lock_name(a) in (None, JOIN_CLAIM)
                       for w in f.why.get(a, ()))[:3] for n, f in per.items()}
    whole = {n: w for n, w in whole.items() if w}
    if any(B.lock_name(a) in (None, JOIN_CLAIM) for a in widen.values):
        whole["--widen"] = sorted(widen.values)
    if whole:
        v.refuse(f"{held.branch} holds its areas, not every one, and "
                 + "; ".join(f"{n} writes everything, or an area with no name of ref: "
                             f"{', '.join(w)}" for n, w in sorted(whole.items()))
                 + ". Every area is taken only when a join opens, with the single lock. Without "
                 f"it, {without(set(whole))}; or it waits for {held.branch} to land and comes in "
                 "a new join, which takes the single lock where no other join is open. Nothing "
                 "was merged.")
    owners: dict[str, set] = {}
    for n, f in per.items():
        for a in f.values:
            owners.setdefault(B.lock_name(a), set()).add(n)
    for a in widen.values:
        owners.setdefault(B.lock_name(a), set()).add("--widen")
    new = sorted(n for n in owners if n not in held.locks)
    if not new:
        return
    taken = _locks_taken(p, new, mine=held.branch)
    if taken:
        out = {t for name, _ in taken for t in owners[name]}
        v.refuse(_taken_said(p, taken, who) + f" Without what writes it: {without(out)}. Nothing "
                 "was merged.")
    _take_locks(p, who, held, new, "Nothing was merged.")


def _take_locks(p: Project, who: str, join: Join, names: list[str], done: str) -> None:
    """The locks `names` taken for an open join, at its root (`_join_root`), in one atomic push
    with its branch pushed onto itself -- the commit the fetch read, never the local branch, whose
    cascades and corrections only `--finish` pushes -- under a lease on that commit: a join closed
    or abandoned meanwhile has its branch gone, or moved, when the remote answers, and the push is
    refused whole. The lease of a branch pushed onto itself is the client's, read on that answer:
    one let go in the instant after has its lock taken off by the second read of `--close` and
    `--abandon` (`_release_left`), or left with no branch, which `list` says and
    `join --abandon --join <n>` takes off. Moved, it is read again and tried once more; gone,
    refused; a lock another join took meanwhile, refused with that join."""
    root = _join_root(p, join.branch)
    remote_branch = f"refs/remotes/{p.remote}/{join.branch}"
    head = f"refs/heads/{join.branch}"
    sha = git(p.root, "rev-parse", "--verify", "-q", remote_branch, check=False).stdout.strip()
    for attempt in range(2):
        if not sha:
            v.refuse(f"{join.branch} is no longer on {p.remote}: closed or abandoned meanwhile, "
                     f"and it takes no area more. {done}")
        made: list[str] = []
        try:
            for name in names:
                git(p.root, "tag", "-a", f"claim/{name}", "-m",
                    message(who, join.branch, f"claim {name}"), root)
                made.append(name)
            tags = {f"{B.CLAIM_REF}{n}": git(p.root, "rev-parse", f"{B.CLAIM_REF}{n}").stdout.strip()
                    for n in names}
            outcome, said = p.push([f"{sha}:{head}", *(f"{t}:{t}" for t in tags)],
                                   {head: sha, **tags},
                                   ("--atomic", f"--force-with-lease={head}:{sha}",
                                    *(f"--force-with-lease={t}:" for t in tags)))
        except BaseException:
            for name in made:
                git(p.root, "tag", "-d", f"claim/{name}", check=False)
            raise
        if outcome == "ok":
            say(f"{join.branch} takes {', '.join(f'`{B.lock_area(n)}`' for n in names)}: "
                f"{', '.join(names)}, pushed.")
            return
        for name in made:
            git(p.root, "tag", "-d", f"claim/{name}", check=False)
        p.fetch(f"Whether {join.branch} took its areas is not known: `list` says. {done}")
        taken = _locks_taken(p, names, mine=join.branch)
        if taken:
            v.refuse(_taken_said(p, taken, who) + f" {done}")
        now = git(p.root, "rev-parse", "--verify", "-q", remote_branch, check=False).stdout.strip()
        if now == sha:
            v.refuse(f"the locks of {join.branch} could not be taken ({said}). {done}")
        sha = now
    v.refuse(f"{join.branch} moved on {p.remote} twice while it took its areas: run it again. "
             f"{done}")


def _outside_locks(join: Join, found: "B.Areas") -> dict[str, tuple]:
    """P3: the areas of `found`, a join's footprint as it is (`_join_areas(..., raw=True)`), whose
    lock `join` does not hold, each with what gave it: none with the single lock, and none for no
    area -- what is written is read, and "none is everything" is the opening's alone --;
    everything, or an area with no name of ref, as `tutto`, which a join by area never holds."""
    if join.single:
        return {}
    out: dict[str, set] = {}
    for area in found.values:
        name = B.lock_name(area)
        key = B.AREA_ALL if name in (None, JOIN_CLAIM) else area
        if key == B.AREA_ALL or name not in join.locks:
            out.setdefault(key, set()).update(found.why.get(area, ()))
    return {a: tuple(sorted(w)) for a, w in sorted(out.items())}


def _unused_locks(join: Join, found: "B.Areas") -> list[str]:
    """The locks of a join by area that its footprint `found` (`_join_areas(..., raw=True)`) does
    not write: a thread left out after its areas were taken, a `--widen` of more than it wrote.
    What `--finish` lets go in the push that signs, and `list` and `check` say before. None with
    the single lock, and none where it writes no area: a join with no lock left is no join open."""
    if join.single or not found.values:
        return []
    used = {B.lock_name(a) for a in found.values}
    return sorted(n for n in join.locks if n not in used)


def _unused_said(join: Join, names: list[str]) -> str:
    return (f"{join.branch} holds and does not write, on its true diff, "
            + ", ".join(f"`{B.lock_area(n)}`" for n in names)
            + f": `join{join.flag()} --finish` lets {'it' if len(names) == 1 else 'them'} go, in "
            "the push that signs, so that another join may take "
            + ("it" if len(names) == 1 else "them") + ".")


def _outside_said(p: Project, join: Join, outside: dict[str, tuple], who: str) -> str:
    """What `--finish`, `--merge` and `check` say of a footprint grown past the locks: each area,
    three of what wrote it, the join that holds it, and the ways out."""
    others = [j for j in _open_joins(p).values() if j.branch != join.branch]
    flag, n = join.flag(), join.number
    lines = []
    for area, why in outside.items():
        holder = [j for j in others if area != B.AREA_ALL and j.holds(area)]
        off = f"the change taken off -- `join{flag} --drop-act <ID>`, or a correction committed"
        way = (f"{off}; or the join abandoned and resumed, `join{flag} --abandon --who \"{who}\"` "
               f"then `join --from {n} --who \"{who}\"`, which takes the single lock where no "
               "other join is open" if area == B.AREA_ALL else
               f"`join --join {n} --widen {area} --who \"{who}\"` takes it"
               + (" once that join lets it go" if holder else "") + f"; or {off}")
        lines.append(f"  - `{area}`, written by {', '.join(why[:3]) or 'the diff'}"
                     + (f", held by {holder[0].said()}" if holder else "") + f": {way}")
    return (f"{join.branch} writes outside the locks it holds -- "
            + ", ".join(f"`{a}`" for a in sorted(join.areas)) + " --:\n" + "\n".join(lines))


def _join_widen(p: Project, who: str, args, roles: dict) -> int:
    """`join --widen <area>` with no thread, from `v.AREA_LOCKS_SINCE`: the open join takes the
    locks of those areas (`_take_locks`), held by whoever holds `join` on them. A join that holds
    every area takes nothing; one landed is refused, `--close` letting its locks go; everything, or
    an area with no name of ref, is refused -- the single lock is born only at the opening, never
    beside the locks by area --, with the ways out."""
    join = _the_join(p, getattr(args, "which", None), "--widen", who)
    flag = join.flag()
    if _join_landed(p, join.branch):
        v.refuse(f"{join.branch} is on {p.base} already: it takes no area more, and "
                 f"`join{flag} --close` lets its locks go. Nothing was taken.")
    widen = _widened(p, args)
    _may_join(p, roles, who, lambda: B.roles_why(widen, p.view(p.base).arts),
              "Nothing was taken.")
    if join.single:
        say(f"{join.branch} holds every area, the single lock `claim/{JOIN_CLAIM}`: nothing to "
            "take.")
        return 0
    names = {B.lock_name(a) for a in widen.values}
    if None in names or JOIN_CLAIM in names:
        v.refuse(f"{join.branch} holds its areas, and every area is taken only when a join opens, "
                 f"with the single lock, which is not born beside the locks by area: "
                 + ", ".join(f"`{a}`" for a in sorted(widen.values)
                             if B.lock_name(a) in (None, JOIN_CLAIM))
                 + " is everything, or an area with no name of ref. The change that writes it is "
                 f"taken off -- `join{flag} --drop-act <ID>`, or a correction committed --; or the "
                 f"join is abandoned and resumed, `join{flag} --abandon --who \"{who}\"` then "
                 f"`join --from {join.number} --who \"{who}\"`, which takes the single lock where "
                 "no other join is open. Nothing was taken.")
    new = sorted(n for n in names if n not in join.locks)
    if not new:
        say(f"{join.branch} holds them already: nothing to take.")
        return 0
    taken = _locks_taken(p, new, mine=join.branch)
    if taken:
        v.refuse(_taken_said(p, taken, who) + " Nothing was taken.")
    _take_locks(p, who, join, new, "Nothing was taken.")
    _say_hotfixes(p, _hotfixes_to_review(p, _review_areas(p, new)),
                  "Hotfixes to review in full on the areas it took, outside its diff ({}): approved "
                  f"by a join with one pass since the last `{REVIEW_TRAILER}: {REVIEWS['full']}` "
                  "on those areas, read by the full review with the diff (`contribute`, the join).")
    return 0


def _join_start(p: Project, who: str, args, roles: dict) -> int:
    """`join` with threads, `--no-threads`, or with neither, the threads ready: it opens a join, or
    goes on with the one open. From `v.AREA_LOCKS_SINCE` pinned on the main line, several are open
    together, each holding the locks of its areas (`B.lock_name`), and the join is chosen before
    anything else (`_choose_join`): `--join <n>`, the join whose copy this is, or the one open
    join that holds every area of the threads and of `--widen`, read on the forecast with no
    question to the forge; else a new one opens, with the threads whose areas no join holds where
    none are named (D-1). Opened, it takes the lock of each area of its forecast after step 1 and
    of `--widen` -- the single lock, every area, where they are none, or everything, or an area
    with no name of ref --, refused where another join holds one, and takes the next number where
    another opening took this one at the same moment. Gone on with, the locks it lacks for the
    threads it adds and for `--widen` are taken before any merge (`_take_locks`). The entries to
    anchor it lists are those of its areas."""
    by_area = areas_locked(p)
    joins = _open_joins(p)
    r = T.compute(p.root, p.remote, p.main)
    ready = r.get("ready", [])
    named = [x if x.startswith(p.prefix) else p.prefix + x for x in args.threads]
    wanted = [] if args.no_threads else (named or ready)
    not_ready = [x for x in wanted if x not in ready]
    if not_ready:
        v.refuse(f"not ready: {', '.join(not_ready)}. A join merges the threads that are ready: "
                 f"{', '.join(ready) or 'none now'}.")
    widen = _widened(p, args)
    held, wanted = _choose_join(p, r, who, args, joins, wanted, named, widen)
    flag = held.flag() if held is not None and by_area else ""
    # The main line and the heads of the threads as the checks below read them: a fetch later in
    # this run -- the number or a lock tried again -- that moved one stops it (`moved`), so that
    # what is merged is what was checked, at the heads the reservation's `head:` lines fix.
    seen = {ref: git(p.root, "rev-parse", "--verify", "-q", ref, check=False).stdout.strip()
            for ref in [p.base, *(f"refs/remotes/{p.remote}/{n}" for n in wanted)]}

    def moved(nothing: str, base: bool = True) -> None:
        gone = [ref.removeprefix("refs/remotes/") for ref, sha in seen.items()
                if (base or ref != p.base) and git(p.root, "rev-parse", "--verify", "-q", ref,
                                                   check=False).stdout.strip() != sha]
        if gone:
            v.refuse(f"{', '.join(gone)} moved on {p.remote} while this run read it again: what "
                     f"it checked is not what it would merge. Run `join` again. {nothing}")
    # The decisions a mandate's code rests on, held by another thread: both come in, or the
    # mandate waits (`_tied`), before anything is opened. The threads an open join merged are
    # read from its local branch where this clone has one, as below: its merges are pushed only
    # by `--finish`.
    in_join: set[str] = set()
    if held:
        # The join's branch, and its line as this clone has it -- its own branch where there is
        # one, the remote's otherwise --, read once for everything below.
        branch = held.branch
        remote_branch = f"refs/remotes/{p.remote}/{branch}"
        local = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}",
                    check=False).stdout.strip()
        line = branch if local else remote_branch
        in_join = {n for n, _ in _joined(p, line)}
        if not _join_takes(p, who, args, branch, line, wanted if named else [], in_join, flag):
            return 1
    if not _tied(p, r, who, args, wanted, in_join, bool(held), flag):
        return 1
    if not wanted and not args.no_threads and not held:
        v.refuse("no thread is ready. `--no-threads` opens a join with no thread, for what is "
                 "written only on a join's branch: `work.yaml`, an adoption, the contribution "
                 "policy, annotations -- from 4.20.0 pinned what is under `.framework/` and "
                 "`.github/` but `work.yaml`, the root's annotations and the root's policy is the "
                 "configuration, "
                 f"`--widen {B.AREA_CONFIG}`, beside the joins of the products, and with no "
                 "`--widen` a join holds every area --, and what only whoever holds `join` "
                 "writes -- a release, a "
                 "change verified, the freeze of the evaluation plan, an approval, a mandate "
                 "withdrawn or the forecast of an approved one, or from 4.15.0 pinned what it "
                 "waits for, and from 4.11.0 a mandate no "
                 "thread held written implemented once its code is merged; from 4.12.0 a "
                 "hotfix, in a lightning join with one pass of review (`contribute`).")
    main_arts = None

    def widened_roles() -> "B.Areas":
        nonlocal main_arts
        if not widen.values:
            return widen
        main_arts = main_arts if main_arts is not None else p.view(p.base).arts
        return B.roles_why(widen, main_arts)
    if held:
        if _join_landed(p, branch):
            v.refuse(f"{branch} is on {p.base} already: `join{flag} --close` releases what it "
                     "landed.")
        if _finished(p, branch) or _finished(p, f"refs/remotes/{p.remote}/{branch}"):
            then = (f"`join{flag} --merge` lands it"
                    if _signed_tip(p, f"refs/remotes/{p.remote}/{branch}")
                    else f"it has commits after its last signature, which `join{flag} --finish` "
                         f"signs; then `join{flag} --merge` lands it")
            v.refuse(f"{branch} is finished: {then}, `join{flag} --abandon` drops it. A thread "
                     "ready since waits for the next join.")
        if local and git(p.root, "merge-base", "--is-ancestor", remote_branch, local,
                         check=False).returncode:
            v.refuse(f"{branch} here is behind or apart from {p.remote}'s: bring it to the remote's "
                     "commit first.")
        if not named and not args.no_threads:
            v.refuse(f"{branch} is open, and merged {', '.join(n for n, _ in _joined(p, remote_branch)) or 'no thread yet'}: "
                     "name the threads to merge in it, as when it was opened -- a thread ready since "
                     f"is not added by itself: `join --who \"{who}\"{flag} <thread> ...`.")
        merged = in_join
        adding = [x for x in wanted if x not in merged]
        codes = _code_gate(p, r, roles, who, args, adding, wanted, True,
                           _merge_requests(p, line), flag)
        if codes is None:
            return 1
        # From `v.PRODUCT_ROLES_SINCE`: `join` on what the join writes already and on the
        # forecast of the threads it adds, and on `--widen`, before any merge.
        _may_join(p, roles, who, lambda: _summed(
            _join_areas(p, line, False),
            _forecast(p, r, adding, codes), widened_roles()),
            "Nothing was merged.")
        # From `v.AREA_LOCKS_SINCE`: the locks of what the threads added and `--widen` write that
        # the join does not hold, taken before any merge.
        if by_area and not held.single:
            _lock_more(p, who, args, r, held, adding, codes, widen, wanted)
            moved("Nothing was merged.", base=False)
        say(f"A join is open: {branch}, by {held.who} since {held.when}. "
            "It goes on from where it is.")
        locks = set(held.locks) | set(_open_joins(p).get(branch, held).locks)
    else:
        codes = _code_gate(p, r, roles, who, args, wanted, wanted, False)
        if codes is None:
            return 1
        # From `v.PRODUCT_ROLES_SINCE`: `join` on the forecast of the threads it opens with and
        # on `--widen`, before the branch is made and the push that opens it; none, with
        # `--no-threads` and nothing declared, is everything, and wants the repository.
        _may_join(p, roles, who, lambda: _summed(_forecast(p, r, wanted, codes),
                                                 widened_roles()), "Nothing was opened.")
        locks = [JOIN_CLAIM]
        if by_area:
            locks = _lock_names(_summed(_forecast(p, r, wanted, codes, raw=True), widen).values)
            taken = _locks_taken(p, locks, joins=_open_joins(p))
            if taken:
                v.refuse(_taken_said(p, taken, who) + _bring_into(p, taken, who, args, wanted)
                         + " Nothing was opened.")
        heads = _fixed_heads(p, wanted)
        for attempt in range(3):
            number, branch = _next_join(p)
            git(p.root, "branch", "--no-track", branch, p.base)
            outcome, said = _open_join(p, who, branch, number, p.base, heads, locks)
            if outcome == "ok":
                break
            git(p.root, "branch", "-D", branch, check=False)
            if not by_area or outcome != "rejected":
                v.refuse(f"the join could not be opened ({said}): another may have been opened a "
                         "moment ago; run `list`.")
            # Refused whole: another opening took an area or the number. Read again, an area
            # taken is refused, and a number taken goes to the next one.
            p.fetch("Nothing was opened: whether another join took an area or the number is "
                    "not known; run `join` again.")
            taken = _locks_taken(p, locks)
            if taken:
                v.refuse(_taken_said(p, taken, who) + _bring_into(p, taken, who, args, wanted)
                         + " Nothing was opened.")
            if number not in p.held(B.RESERVED_REF):
                v.refuse(f"the join could not be opened ({said}): run `list`. Nothing was "
                         "opened.")
            moved("Nothing was opened.")
            say(f"{number} was taken a moment ago by another join, opened on other areas: this "
                "one takes the next number.")
        else:
            v.refuse("the number of a join was taken three times in a row by other openings: run "
                     "`join` again. Nothing was opened.")
        flag = f" --join {number[len(B.JOIN):]}" if by_area else ""
        locks = set(locks)
    tree = _join_tree(p, branch)
    if git(tree, "rev-parse", "--verify", "-q", "MERGE_HEAD", check=False).returncode == 0:
        v.refuse(f"a merge is in progress in {tree}: resolve it and `git commit` -- its message "
                 "names the thread -- or `git merge --abort`, then `join` again.")
    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse(f"{tree} has changes not committed: commit them, or put them aside, first. A "
                 "merge is a commit of its own.")
    where = B.prefix(p.root)
    done = {name for name, _ in _joined(p, branch)}
    todo_now = sorted(set(wanted) - done)
    # The whole list the to-do keeps to be anchored, from the main line: it empties here. From
    # `v.AREA_LOCKS_SINCE`, a join by area anchors those whose areas it holds -- of the element,
    # and of the file its anchor is written in: the root's `OPEN.md` the root, whatever the
    # entry's `products:` --, and the rest wait for the join of theirs: anchored here, they would
    # be written outside its locks.
    anchor, elsewhere = list(r.get("unanchored") or []), []
    if anchor and by_area and JOIN_CLAIM not in locks:
        side = B.side_at(p.root, p.base, r["tree"].view.arts)
        homes = r["tree"].homes

        def written(i: str) -> frozenset:
            home = homes.get(i)
            return T.element_areas(r["tree"], i, side) | (
                B.path_areas(home, side) if home else frozenset({B.AREA_ALL}))
        inside = lambda node: all(B.lock_name(a) in locks for i in node.ids for a in written(i))
        anchor, elsewhere = [n for n in anchor if inside(n)], [n for n in anchor if not inside(n)]
    if anchor:
        say(f"To anchor at this join, from the to-do ({len(anchor)}): each its "
            "`affects`, the finest section it touches.")
        for node in anchor:
            say(f"  - {T.describe(node, r['tree'])}")
    if elsewhere:
        say(f"Not anchored here, outside the areas this join holds ({len(elsewhere)}): "
            + "; ".join(T.describe(n, r["tree"]) for n in elsewhere)
            + ". They wait for a join that holds theirs.")
    _say_hotfixes(p, _hotfixes_to_review(p, _review_areas(p, locks)),
                  f"Hotfixes to review in full at this join, outside its diff ({{}}): approved by a "
                  f"join with one pass since the last `{REVIEW_TRAILER}: {REVIEWS['full']}`"
                  + (" on its areas" if by_area else "")
                  + ", read by the full review with the diff (`contribute`, the join).")
    _before_merging(p, r, todo_now, sorted(done | set(todo_now)), roles, branch)
    if v.rules_hold(B.project_at(p.root, branch), v.PARTIAL_LANDING_SINCE):
        brought = done | set(wanted)
        reserved = {tag.rsplit("/", 1)[-1]: c.get("branch", "")
                    for tag, c in p.held(B.RESERVED_REF).items()}
        for name, ident, other in _named_elsewhere(
                p, {n: git(p.root, "rev-parse", f"refs/remotes/{p.remote}/{n}").stdout.strip()
                    for n in todo_now},
                {i: o for i, o in reserved.items()
                 if o in r.get("open", {}) and o not in brought}):
            say(f"{name} names {ident}, reserved for {other}, which this join does not bring: "
                "merged without it, the join's branch names an element it does not hold.")
    again = (f"--who \"{who}\"{flag} " + (" ".join(n[len(p.prefix):] for n in sorted(set(wanted)))
                                           or "--no-threads") + _answers(p, args))
    for name in todo_now:
        sha = git(p.root, "rev-parse", f"refs/remotes/{p.remote}/{name}").stdout.strip()
        both = _collisions(p, branch, sha)
        unheld = [] if both else _unreserved(p, name, sha)
        if both or unheld:
            rest = " ".join(n[len(p.prefix):] for n in sorted(set(wanted)) if n != name)
            why = (f"{name} and this join both created {', '.join(both)}" if both else
                   f"{name} created {', '.join(unheld)} with no reservation of its own -- "
                   "written with none, or reserved for another branch --, which `BR003` asks")
            say(f"Not merged: {why}. {name} waits for a later join: the skill of whoever holds "
                f"it renumbers it on its branch (`work.py renumber`). To go on without it: "
                f"`join --who \"{who}\"{flag} {rest or '--no-threads'}{_answers(p, args)}`.")
            return 1
        msg = (f"Join {branch}: merge {name}\n\n{B.JOINED}{name} {sha}\n"
               + "".join(f"{line}\n" for line in codes.get(name, [])))
        r = git(tree, "-c", "merge.conflictStyle=diff3", "-c", "rerere.enabled=false", "merge",
                "--no-ff", "--no-commit", "-m", msg, sha, check=False)
        if r.returncode and not git(tree, "ls-files", "-u").stdout.strip():
            git(tree, "merge", "--abort", check=False)
            v.refuse(f"the merge of {name} stopped: {(r.stderr or r.stdout).strip()[-300:]}")
        root = tree / where if where else tree
        left = _settle(p, root, tree, where, True, branch_ours=False, main_line="ours")
        if left:
            say(f"\n{name}: left for a person: {', '.join(left)}. Resolve them in {tree}, "
                "`git add` them and `git commit` -- the message is ready, and it names the thread "
                f"and its commit -- then run `join {again}` again.")
            return 1
        _regenerate(root)
        git(tree, "commit", "-q", "-m", msg)
        say(f"Merged {name} at {sha[:12]}.")
    say(_what_is_left(branch, tree, v.load_project(tree / where if where else tree), flag))
    return 0


# From `v.PARTIAL_LANDING_SINCE` pinned on the main line when `join` opens a join: the head of each
# thread it opens with, read after its fetch, one line for each in the message of the join's
# reservation, `id/ricongiungimento-<n>`, which the opening pushes atomically with the claim and
# nobody moves. A thread whose head moved since waits for the next join: what `join` shows and
# checks before it merges is read at the head of now. A resume writes none (`join --from`, `join
# --drop`): it merges every thread in its construction.
HEAD_LINE = "head: "


def _fixed_heads(p: Project, wanted: list[str]) -> str:
    """The `head:` lines of the threads a join opens with, as the remote has them after the
    fetch; none where the main line pins less than `v.PARTIAL_LANDING_SINCE`."""
    if not v.rules_hold(B.project_at(p.root, p.base), v.PARTIAL_LANDING_SINCE):
        return ""
    return "".join(f"{HEAD_LINE}{name} "
                   f"{git(p.root, 'rev-parse', f'refs/remotes/{p.remote}/{name}').stdout.strip()}\n"
                   for name in sorted(set(wanted)))


def _passes_spent(p: Project, branch: str, ref: str) -> tuple[int, str]:
    """The passes the review of the open join has spent, the `read:` lines of its log: as the
    join's copy holds it -- the reviser writes the log before `join --corrections` commits it --
    and at `ref`, the tip of its branch; the most of the two. With the log's path."""
    rel = f"{B.prefix(p.root)}{E_THREADS}/{branch[len(p.prefix):]}/{REVIEW_LOG}"
    texts = []
    tree = p.worktree_for(branch[len(p.prefix):])
    if tree.is_dir() and git(tree, "rev-parse", "--abbrev-ref", "HEAD",
                             check=False).stdout.strip() == branch and (tree / rel).is_file():
        texts.append((tree / rel).read_bytes().decode("utf-8", "replace"))
    shown = git(p.root, "show", f"{ref}:{rel}", check=False)
    if shown.returncode == 0:
        texts.append(shown.stdout)
    count = max((sum(1 for line in text.splitlines() if line.strip().startswith(READ_LINE))
                 for text in texts), default=0)
    return count, rel


def _join_takes(p: Project, who: str, args, branch: str, ref: str, wanted: list[str],
                in_join: set[str], flag: str = "") -> bool:
    """From `v.PARTIAL_LANDING_SINCE` pinned on the open join's branch at `ref`, what a run on it
    takes of the threads named and not merged yet, before anything else reads them. Once its
    review has spent a pass, none: refused, each waits for the next join -- or the join is
    abandoned and resumed, and the thread joined before the resume's first pass. Before, a thread
    whose head moved since the join fixed it at its opening (`HEAD_LINE`) waits for the next join,
    and nothing is merged in this run: False, after saying why and the command without it."""
    if not v.rules_hold(B.project_at(p.root, ref), v.PARTIAL_LANDING_SINCE):
        return True
    late = sorted(n for n in set(wanted) if n not in in_join)
    if not late:
        return True
    short = lambda n: n[len(p.prefix):]
    passes, rel = _passes_spent(p, branch, ref)
    if passes:
        number = branch[len(p.prefix):]
        spent = f"{passes} pass{'es' if passes > 1 else ''}"
        v.refuse(f"not merged: {', '.join(late)}. The review of {branch} has spent {spent} -- "
                 f"the `{READ_LINE.strip()}` lines of {rel} --, "
                 "and once it has begun a join merges no more threads: what one brings would be "
                 f"read by a pass more alone. {'They wait' if len(late) > 1 else 'It waits'} for "
                 "the next join. To bring it into this one, with a review from the start, the join "
                 "is abandoned and resumed, and the thread merged before the resume's first pass "
                 f"(`join{flag} --corrections` first, so that the texts are kept):\n"
                 f"  join --abandon{flag} --who \"{who}\"\n"
                 f"  join --from {number[len(B.JOIN):]} --who \"{who}\"\n"
                 f"  join --who \"{who}\" "
                 + " ".join(short(n) for n in sorted(in_join | set(wanted))) + _answers(p, args))
    body = git(p.root, "for-each-ref", "--format=%(contents)",
               f"{B.RESERVED_REF}{branch[len(p.prefix):]}", check=False).stdout
    fixed = {n: s for n, s in B.marked_lines(body, HEAD_LINE, (2,))}
    moved = []
    for name in late:
        now = git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{name}",
                  check=False).stdout.strip()
        if name in fixed and now != fixed[name]:
            moved.append(name)
            say(f"{name} waits for the next join: {branch} fixed its head at {fixed[name][:12]} "
                f"when it opened, and its branch is at {now[:12] or 'nothing'} now -- what `join` "
                "shows and checks before it merges a thread is read at its head of now.")
    if not moved:
        return True
    rest = " ".join(short(n) for n in sorted(set(wanted)) if n not in moved)
    say(f"Nothing was merged. To go on without it: `join --who \"{who}\"{flag} "
        f"{rest or '--no-threads'}{_answers(p, args)}`.")
    return False


def _named_elsewhere(p: Project, heads: dict[str, str],
                     held: dict[str, str]) -> list[tuple[str, str, str]]:
    """Each thread of `heads`, at its head, that names an element of another thread: an
    identifier of `held` -- reserved for, or taken by, the thread it maps to -- that a line it
    adds since it parted from the main line holds as a whole word, with that thread. One the main
    line declares is nobody's to bring."""
    declared = {ident for _, ident in p.view(p.base).ids()}
    held = {i: o for i, o in held.items() if i not in declared}
    out: list[tuple[str, str, str]] = []
    if not held:
        return out
    for name, sha in sorted(heads.items()):
        base = git(p.root, "merge-base", p.base, sha, check=False).stdout.strip()
        if not base:
            continue
        diff = _raw(p.root, "diff", "-U0", *DIFF_PLAIN, base, sha).stdout.decode("utf-8", "replace")
        added = "\n".join(line[1:] for line in diff.splitlines()
                          if line.startswith("+") and not line.startswith("+++"))
        for ident, other in sorted(held.items()):
            if other != name and re.search(rf"(?<![\w-]){re.escape(ident)}(?!\w)", added):
                out.append((name, ident, other))
    return out


def _what_is_left(branch: str, tree: Path, project: dict, flag: str = "") -> str:
    """What `join` says is left once the threads are merged, in the order the project's pin
    reads: from `REVIEW_BEFORE_DECIDING_SINCE` the review before anybody decides and the acts
    of decision after it; before, the approvals among the texts and the review after them. From
    `v.EFFECT_TEXT_SINCE`, the effects written by `join --effects`, not rewritten by the agent. From
    `v.PARTIAL_LANDING_SINCE` the review's corrections are committed by `join --corrections` and
    an act is left by `join --drop-act` and a thread by `join --drop`, the acts of decision are
    committed as `ACTS_COMMIT`, and the meeting cards and the rehearsal's outcome are texts of the
    join, in its folder on the branch (`JOIN_TEXTS`). `flag`, from `v.AREA_LOCKS_SINCE`, the
    `--join <n>` each command it names carries."""
    code = v.rules_hold(project, T.LINK_SINCE)
    partial = v.rules_hold(project, v.PARTIAL_LANDING_SINCE)
    folder = f"{E_THREADS}/{branch[max(branch.rfind(B.JOIN), 0):]}"     # after the prefix
    if not v.rules_hold(project, REVIEW_BEFORE_DECIDING_SINCE):
        return (f"\nJoin: {branch}, in {tree}. Now rewrite the living documents from the effects "
                f"in `{E_THREADS}/*/effetti.md`, confirm or change the choices in "
                f"`{E_THREADS}/*/{E.CHOICES}`, anchor what is listed to anchor, approve the "
                "changes to approve, accept or leave the decisions proposed, regenerate the views "
                "(`work.py check`), commit, have the reviser read the diff, commit its "
                f"corrections with its log, and `join{flag} --finish`.")
    written = v.rules_hold(project, v.EFFECT_TEXT_SINCE)
    return (f"\nJoin: {branch}, in {tree}. What is left, in this order (`contribute`, the join). "
            + (f"The texts: `join{flag} --effects`, which writes the effects of the threads and "
               f"those waiting in `{E.PENDING}/`, each with its text, byte for byte, a commit for "
               "each thread, and stops on two that meet -- `--take <target>=<thread>` --, on an "
               "anchor or a passage (`Prima`) not there, on one whose anchor changed after its "
               "thread read it, on one whose `Da` names two acts with no `Quando` and on an effect "
               "described, whose text, on the person's yes, takes its place in the thread's file, "
               "committed by `join --corrections`; what is described on a risk or on the stack it "
               "leaves you, written as before; each effect written "
               "read again against the main line, and those overtaken said to the person, never "
               "rewritten; the cascade of each act to take in a commit of its own, `join: the "
               "cascade of <ID>`, confirm or "
               if written else
               f"The texts: rewrite the living documents from the effects in "
               f"`{E_THREADS}/*/effetti.md`, with the cascade of each act to take in a commit of "
               "its own, `join: the cascade of <ID>`, confirm or ")
            + f"change the choices in `{E_THREADS}/*/{E.CHOICES}`, anchor what is listed to "
            "anchor, ask whoever runs the join about the stages of a roadmap a branch brings a new "
            "increment or an effect to, `work.py check`, and commit"
            + (f"; the meetings' cards are written by `work.py meetings`, with no `--out`, in "
               f"`{folder}/{JOIN_MEETINGS}/`" if partial else "")
            + ". The rehearsal: the acts of "
            "decision applied without a commit, `check`, and what they and `check` wrote taken "
            "away"
            + (f", then what it said written in `{folder}/{JOIN_REHEARSAL}`" if partial else "")
            + ". The review, before anybody decides, with what the rehearsal said"
            + (" and the diff of the commits a merge request brought after its delivery, where "
               "`join` wrote one" if code else "")
            + (f", its corrections committed after each launch by `join{flag} --corrections`, one "
               "commit for each act, thread or set of them whose lines they change, the rest "
               "apart and the review's log with the join's texts last, and an act left taken off "
               f"by `join{flag} --drop-act <ID>`, its "
               "cascade and its corrections in one commit, which settles no conflict, with a "
               f"whole pass after it; a thread left by `join{flag} --drop <thread>`, which resumes "
               "the join without it, with a new review" if partial else
               ", its corrections committed with its log, and an act left taken back by `git "
               "revert` of its cascade's commit")
            + ". The acts of decision -- the changes approved, "
            "the decisions accepted"
            + (", each change a thread or a hotfix's parking branch brought in with its code "
               "(`merge-request:` in its merge) written `implemented`, with the known issues it "
               "repairs closed" if code else "")
            + (f" -- committed with the views in one commit, `{ACTS_COMMIT}`, which a resume "
               "does not take again" if partial else " -- committed with the views")
            + f". `check`, then `join{flag} --finish`, and `join{flag} --merge` "
            "on the yes of whoever runs the join"
            + (", which merges the code on the forge before the documentation lands." if code
               else "."))


def _join_finish(p: Project, who: str, review: str | None = None,
                 which: int | None = None) -> int:
    join = _the_join(p, which, "--finish", who)
    branch = join.branch
    J = _jflag(p, branch)
    if _join_landed(p, branch):
        v.refuse(f"{branch} is on {p.base} already: `join{J} --close` releases what it landed.")
    tree = _join_tree(p, branch)
    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse(f"{tree} has changes not committed: commit the rewritten documents first.")
    remote_branch = f"refs/remotes/{p.remote}/{branch}"
    if git(p.root, "merge-base", "--is-ancestor", remote_branch, branch, check=False).returncode:
        v.refuse(f"{branch} here is behind or apart from {p.remote}'s, which another clone may "
                 "have finished: bring it to the remote's commit first.")
    # Each change the join brings in with its code is written `implemented` before it is signed
    # (V-2): its code is merged by `--merge`, or was.
    left = _not_implemented(p, branch)
    if left:
        v.refuse(f"not `implemented` on {branch}, and brought in with their code: "
                 f"{'; '.join(left)}. Write each `implemented` at the acts of decision, with the "
                 "known issues it repairs, and commit -- or, to leave its thread out, "
                 f"{_leave_out(p, branch, _not_implemented(p, branch, threads=True), who)}. "
                 "Nothing was signed.")
    # The decisions a mandate's code rests on, read again (§3.1): one a correction left
    # `proposed` keeps that code out.
    loose = _untied(p, branch)
    if loose:
        v.refuse(f"not accepted on {branch}: {'; '.join(loose)}. A mandate's code comes in only "
                 "with the decisions it rests on: accepted on the join's branch, and committed -- "
                 "or, the decision left out, "
                 + (f"{_leave_out(p, branch, _untied(p, branch, threads=True), who)}, and the "
                    "mandate's thread waits"
                    if v.rules_hold(B.project_at(p.root, branch), v.PARTIAL_LANDING_SINCE) else
                    f"`join{J} --abandon` and a join without the mandate's thread, which waits")
                 + " for that decision -- taken again, and different, it wants "
                 "a new launch on a brief that cites it. Nothing was signed.")
    _policy_in_place(p, branch, branch)
    # From `v.EFFECT_TEXT_SINCE` pinned on the join's branch: what waits, kept in `_in-attesa/`,
    # read before anything is signed (`_effects_kept`).
    kept = _effects_kept(p, join, branch, tree) \
        if v.rules_hold(B.project_at(p.root, branch), v.EFFECT_TEXT_SINCE) else None
    # From `v.PRODUCT_ROLES_SINCE`: `join` on the join's true diff, as this clone holds it,
    # before anything is signed.
    roles = main_roles(p)
    held_areas: dict = {}

    def areas() -> "B.Areas":
        if "found" not in held_areas:
            held_areas["found"] = _join_areas(p, branch, False)
        return held_areas["found"]
    _may_join(p, roles, who, areas, "Nothing was signed.")
    # P3: what the join writes, on its true diff, within the locks it holds -- the form it opened
    # with, `v.AREA_LOCKS_SINCE` --, before anything is signed.
    outside = _outside_locks(join, _join_areas(p, branch, False, raw=True)) \
        if not join.single else {}
    if outside:
        v.refuse(_outside_said(p, join, outside, who) + "\nNothing was signed.")
    # Signed again too where the review given is not the one the last signature says: what lands
    # carries the review it had; where the last signature lacks a `merge-request:` line the
    # join's merges carry -- made by a plugin older than 4.13.0 --, which `--merge` reads; and,
    # from `v.PRODUCT_ROLES_SINCE`, where a name it carries does not hold `join` on what the join
    # writes, which `--merge` refuses: signed again by whoever does.
    mark = REVIEWS[review] if review else None
    lost = set(_merge_requests(p, branch)) - set(_merge_requests(p, branch, signed=True))
    extra = any(_signature_excess(p, branch))
    if not _signed_tip(p, branch) or (mark and _review_of(p, branch) != mark) or lost or extra \
            or _unheld_signers(p, roles, branch, areas):
        mark = mark or _default_review(p, branch)
        where = B.prefix(p.root)
        folder = (tree / where / E_THREADS) if where else tree / E_THREADS
        rewritten = []
        for path in sorted(folder.glob(f"*/{E.EFFECTS}")) if folder.is_dir() else []:
            for eff in E.read(path.read_text(encoding="utf-8"))[0]:
                rewritten.append(f"- {eff.target} (from {path.parent.name})")
        if folder.exists():
            git(tree, "rm", "-r", "-q", "--", str(folder.relative_to(tree)))
        for rel, text in sorted((kept[0] if kept else {}).items()):
            path = tree / where / rel if where else tree / rel
            if text is None:
                if git(tree, "ls-files", "--error-unmatch", "--", f"{where}{rel}",
                       check=False).returncode == 0:
                    git(tree, "rm", "-q", "--", f"{where}{rel}")
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            git(tree, "add", "--", f"{where}{rel}")
        if kept is not None:
            # Below the pin a signature lists every effect as rewritten; from it, what the
            # commits of `join --effects` wrote is in their messages, and what waits is said.
            rewritten = [f"- {e.target} (from {s}), when `{e.when}`" for s, e in kept[1]]
        joined = _joined(p, branch)
        body = (f"Join {branch} finished: {', '.join(n for n, _ in joined) or 'no thread'}\n\n"
                + (("Waiting for their condition, in `_in-attesa/`:\n" if kept is not None else
                    "Rewritten from the effects:\n") + "\n".join(rewritten) + "\n\n"
                   if rewritten else "")
                + "".join(f"{B.JOINED}{n} {sha}\n" for n, sha in joined)
                + "".join(f"{B.MERGE_REQUEST}{' '.join(c)}\n" for c in _merge_requests(p, branch))
                + "\n"
                + f"{B.JOIN_TRAILER}: {who}\n{REVIEW_TRAILER}: {mark}\n")
        git(tree, "commit", "-q", "--allow-empty", "-m", body)
    # What the branches' checks say of the join's own branch -- who approved, what was withdrawn
    # and when, a forecast moved --: warnings nothing else shows before it lands.
    where = B.prefix(p.root)
    check = _validator("--root", str(tree / where if where else tree), "--base", p.base,
                       "--json", "--stale-days", "36500")
    try:
        own = [f for f in json.loads(check.stdout).get("findings", [])
               if str(f.get("code", "")).startswith("BR")]
    except ValueError:
        own = []
        say(f"the checks of the branches could not be read on {branch} (exit "
            f"{check.returncode}): run `validate.py --base {p.base}` in {tree} before `--merge`.")
    for f in own[:10]:
        say(f"  {f['code']} {f['path']}: {f['message'][:200]}")
    if own:
        # From the plugin of 4.17.0 one yes runs `--finish` and `--merge` together: these are the
        # findings `check` gave on the same tree, read back before that yes.
        say(f"{len(own)} findings of the branches on {branch}, those `check` gives on this tree: "
            f"read back before the yes that lands it, `--finish` and `join{J} --merge`; a "
            f"correction is committed and `join{J} --finish` run again.")
    if any(f.get("code") in ("BR001", "BR003") for f in own):
        say("A `BR001` or `BR003` on a number the join itself wrote is renumbered here, "
            f"`work.py renumber <ID>`. {_at_join(p, branch)}")
    # Signed again only when something came after the last signature -- a `sync` because the
    # main line moved, a correction --, so that what lands is signed whole; finished already and
    # not pushed, pushed again.
    head = git(tree, "rev-parse", "HEAD").stdout.strip()
    # From `v.AREA_LOCKS_SINCE` pinned on the main line, the locks of the areas the true diff of
    # what is pushed does not write go in the same push, atomic, each under a lease on the tag
    # the fetch saw: a join holds no area it does not write while it waits to land. Written
    # again after, P3 stops it at `--merge`, and `--widen` takes the area back.
    spare = _unused_locks(join, _join_areas(p, branch, False, raw=True)) \
        if areas_locked(p) else []
    outcome, said = p.push([f"refs/heads/{branch}:refs/heads/{branch}",
                            *(f":{B.CLAIM_REF}{n}" for n in spare)],
                           {f"refs/heads/{branch}": head, **{f"{B.CLAIM_REF}{n}": None
                                                            for n in spare}},
                           ("--atomic", *(f"--force-with-lease={B.CLAIM_REF}{n}:"
                                          f"{join.locks[n].get('object', '')}" for n in spare))
                           if spare else ())
    if outcome != "ok":
        v.refuse(f"the join is finished here and the push "
                 f"{'may not have gone' if outcome == 'unknown' else 'did not go'} through "
                 f"({said})" + (", nor the locks it lets go with it" if spare else "")
                 + f". Never --force: `join{J} --finish` again pushes what is committed.")
    for n in spare:
        git(p.root, "tag", "-d", f"claim/{n}", check=False)
    if spare:
        say(f"{branch} lets go of " + ", ".join(f"`{B.lock_area(n)}`" for n in spare)
            + f", which its true diff does not write: {', '.join(spare)}, deleted in the push "
            f"that signs. Written again, `--merge` refuses it until `join{J} --widen <area>` "
            "takes it back.")
    if kept and kept[1]:
        say(f"Waiting for their condition, kept in `{E.PENDING}/` for the join at which it holds: "
            + "; ".join(f"{e.target} ({s}, `{e.when}`)" for s, e in kept[1][:10])
            + (f" and {len(kept[1]) - 10} more" if len(kept[1]) > 10 else "") + ".")
    say(f"{branch} finished and pushed, `{REVIEW_TRAILER}: {_review_of(p, branch)}`. "
        f"`join{J} --merge --who {who}` lands it on "
        f"{p.main}.")
    return 0


def _main_checkout(p: Project) -> Path:
    common = git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    return Path(common).parent


def _join_merge(p: Project, who: str, which: int | None = None) -> int:
    join = _the_join(p, which, "--merge", who)
    branch = join.branch
    J = _jflag(p, branch)
    remote_branch = f"refs/remotes/{p.remote}/{branch}"
    # From `v.PARTIAL_LANDING_SINCE` pinned on the join's branch, `sync` there wants `--who`.
    sync_line = (f"`sync --who \"{who}\"`" if v.rules_hold(B.project_at(p.root, remote_branch),
                                                         v.PARTIAL_LANDING_SINCE) else "`sync`")
    if not _signed_tip(p, remote_branch):
        v.refuse(f"{branch} on {p.remote} ends with a commit no `{B.JOIN_TRAILER}:` trailer signs "
                 f"-- not finished, or with commits after its last signature: `join{J} --finish` "
                 "signs it.")
    if git(p.root, "merge-base", "--is-ancestor", p.base, remote_branch, check=False).returncode:
        v.refuse(f"{p.base} moved past {branch}: bring the join up to date -- {sync_line} in its "
                 "worktree -- and finish it again.")
    # From `v.PRODUCT_ROLES_SINCE`: `join` on what lands, the true diff of the remote's branch
    # and the code of its signature, held by whoever runs `--merge` and by each name of the
    # signature, before anything is touched here or asked of the forge. Read once, whoever runs
    # it: the merge below writes them (`B.AREA_LINE`). Below the pin, not read.
    roles = main_roles(p)
    landed = _join_areas(p, remote_branch, True) if products_on(p) else None
    _may_join(p, roles, who, landed, "Nothing was merged.")
    # P3, the locks read again after the fetch, before anything is touched here or asked of the
    # forge: a lock taken off by hand since `--finish` stops it too.
    outside = _outside_locks(join, _join_areas(p, remote_branch, True, raw=True)) \
        if not join.single else {}
    if outside:
        v.refuse(_outside_said(p, join, outside, who) + f"\n{p.main} did not move. Nothing was "
                 "merged.")
    unheld = _unheld_signers(p, roles, remote_branch, lambda: landed)
    if unheld:
        found = landed.values
        v.refuse(f"{branch} is signed by {', '.join(unheld)}, who "
                 f"{'does' if len(unheld) == 1 else 'do'} not hold `join` on {p.base} for "
                 + (", ".join(f"`{a}`" for a in sorted(found)) or f"`{B.AREA_ALL}`")
                 + ", what it lands: what lands is signed by whoever holds it. "
                 f"{B.holding(roles, delegated(p), 'join', roles_on(p), found, by_product(p))}. "
                 f"`join{J} --finish --who \"{who}\"` signs it again, then `join{J} --merge`. Nothing "
                 "was merged.")
    # What is validated is what is merged: the join's tree at the commit the remote holds.
    tree = _join_tree(p, branch)
    tip = git(p.root, "rev-parse", remote_branch).stdout.strip()
    if git(tree, "rev-parse", "HEAD").stdout.strip() != tip or \
            git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse(f"{tree} is not {branch} as {p.remote} holds it, clean: push or pull it first.")
    _policy_in_place(p, remote_branch, branch, merging=True)
    main = _main_checkout(p)
    if git(main, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() != p.main:
        v.refuse(f"{main} is not on {p.main}: the merge is made there.")
    r = git(main, "merge", "--ff-only", "-q", p.base, check=False)
    if r.returncode:
        v.refuse(f"{p.main} in {main} has commits of its own, or changes: it cannot move to "
                 f"{p.base}. Nothing was merged.")
    # `--ff-only` says nothing, and exits 0, when the local line is ahead of the remote's: its
    # own commits would go out in the push below, inside the join, read by nobody. One is
    # allowed, the merge this command made before a push that was refused or did not go: the
    # join's tip as its second parent, the remote's line as its first. Run again, the merge
    # below finds the tip merged already and adds nothing, and the push lands it.
    base_sha = git(main, "rev-parse", p.base).stdout.strip()
    ahead = git(main, "rev-list", f"{p.base}..HEAD", "--not", tip).stdout.split()
    own = len(ahead) == 1 and git(main, "rev-list", "--parents", "-n", "1",
                                  ahead[0]).stdout.split()[1:] == [base_sha, tip]
    if ahead and not own:
        v.refuse(f"{p.main} in {main} has {len(ahead)} commit(s) {p.remote} does not have: they "
                 f"would land with the join, unread. Move them off it -- `git -C {main} branch "
                 f"<name>`, then `git -C {main} reset --keep {p.base}` -- and bring them in on a "
                 "parking branch, which the next join lands. Nothing was merged.")
    # The main checkout, looked at before any code is merged on the forge (4.16.0, F-3-3): a
    # change there -- in the index or not -- or a file nobody tracks that the join's arrival
    # adds stopped the local merge below only after the code was merged, or landed beside it.
    changed = git(main, "status", "--porcelain", "-z", "--no-renames",
                  "--untracked-files=no").stdout.split("\0")
    untracked = set(git(main, "ls-files", "-z", "--others", "--exclude-standard", "--full-name",
                        check=False).stdout.split("\0")) - {""}
    added = set(git(main, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=A", "HEAD",
                    tip, check=False).stdout.split("\0")) - {""}
    dirty = sorted({c[3:] for c in changed if c.strip()} | (untracked & added))
    if dirty:
        v.refuse(f"{main} has changes, or files nobody tracks that the join would bring: "
                 f"{', '.join(dirty[:10])}{' ...' if len(dirty) > 10 else ''}. Commit them on a "
                 f"branch of their own, or move them away, and `join{J} --merge` again. Nothing was "
                 "merged, on the forge or here.")
    where = B.prefix(p.root)
    check = _validator("--root", str(tree / where if where else tree), "--base", p.base,
                       "--json", "--stale-days", "36500")
    try:
        errors = [f for f in json.loads(check.stdout).get("findings", []) if f["level"] == "error"]
    except (ValueError, KeyError):
        v.refuse(f"the validator gave no report on the join ({check.stderr.strip()[-200:]}).")
        return 2
    if errors:
        for f in errors[:10]:
            say(f"  {f['code']} {f['path']}: {f['message'][:160]}")
        v.refuse(f"the join has {len(errors)} errors: nothing was merged.")
    # Signed by a plugin that does not know the code a join brings -- older than 4.13.0 --,
    # `--finish` dropped the lines its merges carry, and nothing would merge that code.
    lost = set(_merge_requests(p, remote_branch)) - set(_merge_requests(p, remote_branch, True))
    if lost:
        v.refuse(f"{branch} was finished by a plugin that does not know the code a join brings: "
                 f"its signature lacks {len(lost)} `{B.MERGE_REQUEST.strip()}` line(s) its "
                 f"merges carry. `join{J} --finish --who \"{who}\"` again with this plugin. Nothing "
                 "was merged.")
    # And signed by a plugin before 4.16.0, which copied into the signature the lines of every
    # merge of the branch, one written in a merge inside a thread included: what no merge of
    # `join` carries is not merged, and `--finish` signs again without it.
    joined_extra, code_extra = _signature_excess(p, remote_branch)
    if joined_extra or code_extra:
        names = sorted({n for n, _ in joined_extra} | {c[0] for c in code_extra})
        v.refuse(f"the signature of {branch} names {', '.join(names)}, which no merge of the join "
                 "brought: a line written in a thread, which a plugin before 4.16.0 copied into "
                 f"it. `join{J} --finish --who \"{who}\"` again signs it with what the join merged. "
                 "Nothing was merged.")
    left = _not_implemented(p, remote_branch, signed=True)
    if left:
        v.refuse(f"not `implemented` on {branch}, and brought in with their code: "
                 f"{'; '.join(left)}. Write each `implemented`, commit, `join{J} --finish`, and "
                 "`--merge` again -- or, to leave its thread out, "
                 + _leave_out(p, remote_branch,
                              _not_implemented(p, remote_branch, signed=True, threads=True), who)
                 + ". Nothing was merged.")
    loose = _untied(p, remote_branch)
    if loose:
        v.refuse(f"not accepted on {branch}: {'; '.join(loose)}. A mandate's code comes in only "
                 f"with the decisions it rests on: accept each, commit, `join{J} --finish`, and "
                 "`--merge` again -- or, the decision left out, "
                 + (_leave_out(p, remote_branch, _untied(p, remote_branch, threads=True), who)
                    if v.rules_hold(B.project_at(p.root, remote_branch), v.PARTIAL_LANDING_SINCE)
                    else f"`join{J} --abandon` and a join without the mandate's thread")
                 + ". Nothing was merged.")
    _merge_code(p, who, remote_branch)
    # From `v.PRODUCT_ROLES_SINCE` pinned on the main line, or no version that reads, whoever
    # runs it, the merge says the areas of what it lands, one `area:` line each, `tutto` for none
    # (P1): what `validate.read_joins` reads of who may land it, by product; a merge by hand
    # writes none, and reads as everything. Read above, on the remote's branch whose tip this
    # merges: the main line is its first parent, which the check "moved past" holds.
    lines = [f"{B.AREA_LINE}{a}" for a in sorted(landed.values or {B.AREA_ALL})] \
        if landed is not None else []
    git(main, "merge", "--no-ff", "-q", "-m", f"Merge {branch} into {p.main}",
        *(["-m", "\n".join(lines)] if lines else []), tip)
    head = git(main, "rev-parse", "HEAD").stdout.strip()
    outcome, said = p.push([f"refs/heads/{p.main}:refs/heads/{p.main}"],
                           {f"refs/heads/{p.main}": head})
    if outcome == "rejected" and "[remote rejected]" in said and "cannot lock ref" not in said:
        v.refuse(f"{p.remote} refused the push of {p.main} ({said}): a hook or a protection rule, "
                 "the person's to look at. The merge is here, not pushed: once the remote takes "
                 f"it, `join{J} --merge --who {who}` again pushes this merge and releases what it "
                 "landed. Never --force.")
    if outcome == "rejected":
        v.refuse(f"{p.main} moved on {p.remote} while this merged ({said}). Undo the local merge "
                 f"-- `git -C {main} reset --keep HEAD~1` --, bring the join up to date with "
                 f"{sync_line} in its worktree, `join{J} --finish`, and `join{J} --merge` again. Never "
                 "--force.")
    if outcome != "ok":
        v.refuse(f"{p.main} is merged here and the push "
                 f"{'may not have gone' if outcome == 'unknown' else 'did not go'} through "
                 f"({said}). Never --force: push it once the remote answers, then `join{J} --close`.")
    say(f"{branch} landed on {p.main}, pushed.")
    return _join_close(p, who, join.number)


def _merge_code(p: Project, who: str, ref: str) -> None:
    """Step 6, from 4.13.0: the code of each thread the join brings in, merged on the forge
    before the documentation lands, at the delivery's commit and the way step 1 found; a merge
    request merged there already, at that commit, counts as merged. Refused, or not merged
    after the call, nothing of the documentation lands, and what was merged stays merged and is
    said. From `v.AREA_LOCKS_SINCE` pinned on the main line, every request is read again before
    the first is merged, and one behind a base that wants it up to date (`BEHIND`) -- something
    merged into that base since step 1 --, or in conflict with it (`CONFLICTING`, `DIRTY`), stops
    it with nothing merged: the thread's new delivery (`BASE_WAY`), then the join abandoned and
    resumed, which takes the thread's new head with a new review. What the forge has not said
    yet (`UNKNOWN`), or does not say, is the forge's to refuse at the merge, as below the pin; and
    so is a request a merge of this same run puts behind on the same base, read before it: what
    was merged stays merged, and `stop` says it."""
    J = _jflag(p, ref)
    behind_stops = areas_locked(p)
    merged: list[str] = []
    # From `v.PARTIAL_LANDING_SINCE` pinned on the join's branch, a stop on one thread leaves that
    # thread out, `join --drop`, and keeps the rest of the join.
    drops = v.rules_hold(B.project_at(p.root, ref), v.PARTIAL_LANDING_SINCE)
    one = lambda name, then: (f"{_leave_out(p, ref, [name], who)}, {then}" if drops else
                              f"`join{J} --abandon`, {then}")

    def stop(why: str, way_out: str = "") -> None:
        v.refuse(f"{why}. The documentation did not land"
                 + (f"; merged on the forge, and merged it stays: {', '.join(merged)}"
                    if merged else "") + ". "
                 + (way_out or f"Once the forge allows it, `join{J} --merge --who \"{who}\"` again; "
                    f"or `join{J} --abandon`, and at the next join what was merged counts as merged "
                    "-- behind its base, or in conflict with it, the thread waits there until "
                    f"{BASE_WAY}."))
    # Every request read and checked before the first is merged (4.16.0, A3 and h2): of the
    # thread's branch, not from a fork, from a repository the change's block names -- a join
    # taken before this plugin, or a policy or a pin changed since step 1, finds it here. Of one
    # merged since step 1 at the delivery's commit, which `join` merges nothing of, the fork and
    # the repository are only said (h4, j); its branch stops it as any other's.
    rows = []
    for name, element, link, sha, how, *_ in _merge_requests(p, ref, signed=True):
        if how not in B.MERGE_METHODS:
            continue
        r = _gh("pr", "view", link, "--json",
                "state,headRefOid,headRefName,isCrossRepository,mergeStateStatus,mergeable")
        if r is None:
            stop(f"`gh` is not on the PATH: `join{J} --merge` merges {link}, the code of {name}, on "
                 "the forge before the documentation lands")
        pr = _gh_json(r)
        if pr is None:
            stop(f"`gh` could not read {link}, the code of {name} ({_gh_said(r)})")
        head = str(pr.get("headRefOid") or "")
        if pr.get("headRefName") != name:
            stop(f"{link} is the merge request of {pr.get('headRefName')!r}, not of {name}: the "
                 "code's branch has the name of the documentation's",
                 one(name, "and at the next join the thread waits at step 1, which says why."))
        place = GITHUB_PR.fullmatch(link)
        at_delivery = pr.get("state") == "MERGED" and head == sha
        why, note = (_code_refusal(p, element, link, pr, place.groups()[:3], at_delivery)
                     if place else (None, None))
        if note:
            say(note + ".")
        if at_delivery:
            if why:
                say(f"{link}: merged on the forge since the join checked it, so `join` merges "
                    f"nothing of it; but {why}.")
            rows.append((name, link, sha, how, True))
            continue
        if pr.get("state") == "MERGED":
            stop(f"{link} was merged on the forge at {head[:12]} since the join checked it, not "
                 f"at the delivery's commit {sha[:12]}: commits nobody read would land with it",
                 one(name, "and the next join reads them."))
        if pr.get("state") != "OPEN":
            stop(f"{link}, the code of {name}, was closed since the join checked it",
                 one(name, "and the thread waits for its new delivery."))
        if why:
            stop(why, one(name, "and at the next join the thread waits at step 1, which says "
                                "why."))
        status, mergeable = pr.get("mergeStateStatus"), pr.get("mergeable")
        if behind_stops and (status in ("BEHIND", "DIRTY") or mergeable == "CONFLICTING"):
            n = J.split()[-1] if J else "<n>"
            v.refuse((f"{link} is behind its base, which wants it up to date -- something merged "
                      "into that base since step 1, a hotfix's say --." if status == "BEHIND"
                      else f"{link} is in conflict with its base.")
                     + " Nothing was merged on the forge, and the documentation did not land. "
                     # Merged before this run, by hand or by a `--merge` the forge stopped after
                     # its first merge: said, since it stays merged.
                     + "".join(f"{was} was merged there already, at {at[:12]}, and stays so. "
                               for _, was, at, _, done in rows if done)
                     + f"The code of {name} waits for its new delivery: {BASE_WAY}. Then "
                     f"`join --abandon --join {n} --who \"{who}\"` and `join --from {n} --who "
                     f"\"{who}\"`, which takes the thread's new head with a new review.")
        rows.append((name, link, sha, how, False))
    for name, link, sha, how, already in rows:
        if already:
            say(f"{link}: merged on the forge already, at {sha[:12]}.")
            continue
        m = _gh("pr", "merge", link, f"--{how}", "--match-head-commit", sha)
        if m is None or m.returncode:
            stop(f"the forge refused to merge {link}, the code of {name}, with {how} at "
                 f"{sha[:12]} ({_gh_said(m) if m is not None else 'no gh'})")
        # `gh pr merge` exits 0 also where the forge only takes it for later -- a merge queue
        # the base branch requires --: merged is what the forge says after it.
        after = _gh_json(_gh("pr", "view", link, "--json", "state,headRefOid"))
        if after is None or after.get("state") != "MERGED":
            stop(f"the forge did not merge {link}, the code of {name}, now ({_gh_said(m)}): a "
                 "merge queue, or a merge it leaves for later",
                 f"Once the forge says it merged, at {sha[:12]}, `join{J} --merge --who \"{who}\"` "
                 f"again, which counts it as merged; or `join{J} --abandon`.")
        merged.append(link)
        say(f"{link}: merged on the forge with {how}, at {sha[:12]}.")


def _join_close(p: Project, who: str, which: int | None = None) -> int:
    p.fetch()
    join = _the_join(p, which, "--close", who, "no join is open.")
    branch = join.branch
    remote_branch = f"refs/remotes/{p.remote}/{branch}"
    if not _join_landed(p, branch):
        v.refuse(f"{branch} is not on {p.base}: the join has not landed, and nothing is released.")
    tip = git(p.root, "rev-parse", remote_branch).stdout.strip()
    landing = [row.split()[0] for row in git(p.root, "log", "--merges", "--format=%H %P%x00%s",
                                             f"{_join_root(p, branch)}..{p.base}").stdout.splitlines()
               if tip in row.split("\x00")[0].split()[2:]
               and branch in (B.landing(row.split("\x00", 1)[-1]) or "")]
    if not _signed_tip(p, remote_branch):
        say(f"{branch} reached {p.main} with commits after its last signature, merged by hand: "
            "the validator reads them as text that came outside a join, and `LC006` speaks on "
            "them; a later join that changes the same text covers them. `join --merge` lands "
            "only a branch signed whole.")
    if not landing:
        say(f"{branch} reached {p.main} without a merge of its own that names it -- a fast-forward, "
            "or a merge by hand with another message: the validator does not read what it brought "
            "as a join's, and `LC006` speaks on it where the rereading is optional. `join --merge` "
            "merges with --no-ff and names the branch.")
    claims = p.held(B.CLAIM_REF)
    kept, failed = [], []
    # A signature of a plugin before 4.16.0 may name a thread no merge of the join brought -- a
    # line written in a thread, copied into it --: that thread did not land, and stays.
    extra, code_extra = _signature_excess(p, remote_branch)
    for name, sha in sorted(extra):
        say(f"{name}: left -- the join's signature names it at {sha[:12]}, and no merge of the "
            "join brought it: a line written in a thread, which a plugin before 4.16.0 copied "
            "into the signature. Its branch and claims stay.")
    for line in sorted(code_extra):
        say(f"{line[0]}: the `{B.MERGE_REQUEST.strip()}` line of {line[1]}, {line[2]}, left -- "
            "the join's signature carries it, and no merge of the join brought it: a line written "
            "in a thread, which a plugin before 4.16.0 copied into the signature.")
    for name, sha in _landed(p, remote_branch):
        if (name, sha) in extra:
            continue
        there = git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{name}",
                    check=False).stdout.strip()
        if there and there != sha:
            kept.append(name)
            say(f"{name}: kept -- it has commits after the join merged it; it and its claims "
                "stay, for the next join.")
            continue
        if there:
            outcome, said = p.push([f":refs/heads/{name}"], {f"refs/heads/{name}": None},
                                   (f"--force-with-lease=refs/heads/{name}:{sha}",))
            if outcome != "ok":
                failed.append(name)
                say(f"{name}: not deleted ({said}).")
                continue
        tags = [tag for tag, c in claims.items() if c.get("branch") == name]
        if tags:
            outcome, said = p.push([f":{B.CLAIM_REF}{tag}" for tag in tags],
                                   {f"{B.CLAIM_REF}{tag}": None for tag in tags}, ("--atomic",))
            if outcome != "ok":
                failed.append(name)
                say(f"{name}: claims not released ({said}).")
                continue
            for tag in tags:
                git(p.root, "tag", "-d", f"claim/{tag}", check=False)
        say(f"{name}: landed; branch deleted and claims released ({', '.join(tags) or 'none'}), "
            f"by role, by {who}. {_tidy(p, name, p.base)}")
    if failed:
        say(f"The join stays open, so that `join{_jflag(p, branch)} --close` again finishes what "
            "did not go through.")
        return 1
    tip = git(p.root, "rev-parse", remote_branch).stdout.strip()
    # The branch and every lock of the join the fetch saw, in one push; then those a step that
    # took an area more pushed meanwhile (`_release_left`).
    outcome, said = p.push([f":refs/heads/{branch}", *(f":{B.CLAIM_REF}{n}" for n in join.locks)],
                           {f"refs/heads/{branch}": None,
                            **{f"{B.CLAIM_REF}{n}": None for n in join.locks}},
                           ("--atomic", f"--force-with-lease=refs/heads/{branch}:{tip}"))
    if outcome != "ok":
        v.refuse(f"the join's branch and claim could not be removed ({said}): "
                 f"`join{_jflag(p, branch)} --close` again once the remote answers.")
    for name in join.locks:
        git(p.root, "tag", "-d", f"claim/{name}", check=False)
    _release_left(p, join, who)
    say(f"{branch} closed. {_tidy(p, branch, p.base)}")
    return 1 if kept else 0


def _release_left(p: Project, join: Join, who: str) -> None:
    """After the push that closes or abandons `join`, the claims read again: a lock with its
    `branch:` that a step taking an area more (`--widen`, a thread added) pushed between this
    one's fetch and its push -- whose lease held, the branch being at the same commit -- is taken
    off in a second push. One pushed after is refused by itself, the branch being gone. Where the
    second push does not go through, the line that takes them off is said. A fetch that fails is
    said, and stops nothing: the push before went through, and what it let go stays let go."""
    if not areas_locked(p):
        return
    try:
        p.fetch(f"The join's branch and the locks the fetch before saw are removed; whether a "
                f"lock was taken meanwhile is not known: `list` says it, and "
                f"{_abandon_line(join, who)} takes it off.")
    except SystemExit:
        return
    left = sorted(n for n, c in p.held(B.CLAIM_REF).items()
                  if B.lock_area(n) is not None and c.get("branch") == join.branch)
    if not left:
        return
    outcome, said = p.push([f":{B.CLAIM_REF}{n}" for n in left],
                           {f"{B.CLAIM_REF}{n}": None for n in left}, ("--atomic",))
    if outcome != "ok":
        say(f"{join.branch} still holds on {p.remote} {', '.join(left)}, taken while it was let "
            f"go, which could not be taken off ({said}): {_abandon_line(join, who)} takes them "
            "off.")
        return
    for n in left:
        git(p.root, "tag", "-d", f"claim/{n}", check=False)
    say(f"Taken off too, taken while {join.branch} was let go: {', '.join(left)}.")


def _join_abandon(p: Project, who: str, which: int | None = None) -> int:
    """`join --abandon`: the open join dropped, its branch and claim deleted on the remote, nothing
    landed. From `v.PARTIAL_LANDING_SINCE` pinned on the tip it keeps, that tip is kept first, in an
    annotated tag, `salvataggio/ricongiungimento-<n>` (`B.SAVED_REF`), whose message names the tip
    and the claim, created in the same atomic push that deletes the branch, with a lease on the
    remote's tip, and the claim: the commits only this clone holds -- the cascades and the
    corrections are not pushed before `--finish` -- and the texts of the join reach the remote
    with it, and `join --from <n>` resumes it. The tip kept is the branch of this clone where it
    holds the remote's, or is apart from it -- and then the remote's commits it lacks are named,
    which only the other clones hold --; the remote's where this clone's is behind it or missing.
    What the join's copy holds that no commit does -- changes, files nobody added, a merge, a
    revert or a cherry-pick in progress -- is named, not saved: the skill commits the texts with
    `join --corrections` first. Below the pin, or with no branch anywhere, as before: no tag.

    Every lock of the join goes in the same push, each written in the tag, `lock: <name> <commit>`;
    and, from `v.AREA_LOCKS_SINCE`, a lock taken meanwhile is taken off after (`_release_left`). A
    join whose branch is not on the remote -- its locks left by a race -- has its locks alone taken
    off where its tip is saved already, `salvataggio/` touched by nothing, or where this clone has
    no branch of it; else this clone's branch is the tip kept, as above."""
    join = _the_join(p, which, "--abandon", who, "no join is open.")
    branch = join.branch
    remote_branch = f"refs/remotes/{p.remote}/{branch}"
    tip = git(p.root, "rev-parse", "--verify", "-q", remote_branch, check=False).stdout.strip()
    if _join_landed(p, branch):
        v.refuse(f"{branch} is on {p.base} already: it landed, and `join{_jflag(p, branch)} "
                 "--close` releases what it landed.")
    local = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}",
                check=False).stdout.strip()
    number = branch[len(p.prefix):]
    saved = f"{B.SAVED_REF}{number}"
    if not tip and areas_locked(p) and git(p.root, "rev-parse", "--verify", "-q", saved,
                                           check=False).returncode == 0:
        local = ""                       # locks left by a race, its tip saved: they alone go
    keep, lacked = (tip or None), ""
    if local and (not tip or git(p.root, "merge-base", "--is-ancestor", local, tip,
                                 check=False).returncode):
        keep = local                     # holds the remote's, or is apart from it
        if tip and git(p.root, "merge-base", "--is-ancestor", tip, local, check=False).returncode:
            lacked = git(p.root, "log", "--oneline", "--no-decorate", f"{local}..{tip}",
                         check=False).stdout.strip()
    # From `v.PRODUCT_ROLES_SINCE` pinned on the main line: abandoning takes off what the join
    # wrote, so whoever holds `join` on the areas of its true diff does it -- at the tip it keeps
    # and at the remote's, summed, since the push deletes the remote's commits this clone lacks,
    # which no tag saves --; a join that writes nothing, whoever opened it too.
    roles = main_roles(p)
    if products_on(p) and not B.can(roles, delegated(p), who, "join", roles_on(p)):
        found = _summed(*(_join_areas(p, ref, False) for ref in dict.fromkeys((keep, tip))
                          if ref))
        if found.values or who != join.who:
            _may_join(p, roles, who, found, "Nothing was abandoned, and the join stays open."
                      + ("" if found.values else f" A join that writes nothing is abandoned by "
                         f"whoever opened it, {join.who}, or by whoever holds `join` "
                         "for the repository."))
    keeps = bool(keep) and number.startswith(B.JOIN) and \
        v.rules_hold(B.project_at(p.root, keep), v.PARTIAL_LANDING_SINCE)
    refspecs = [f":{B.CLAIM_REF}{n}" for n in join.locks] + ([f":refs/heads/{branch}"] if tip else [])
    expect = {**{f"{B.CLAIM_REF}{n}": None for n in join.locks},
              **({f"refs/heads/{branch}": None} if tip else {})}
    unsaved: list[str] = []
    if keeps:
        if git(p.root, "rev-parse", "--verify", "-q", saved, check=False).returncode == 0:
            was = git(p.root, "rev-parse", "--verify", "-q", f"{saved}^{{commit}}",
                      check=False).stdout.strip()
            v.refuse(f"`{saved[len('refs/tags/'):]}` exists already, as the last fetch brought it: "
                     f"a tip of {branch} kept before, which is never replaced -- the number of a "
                     "join is never used twice but where its reservation `id/"
                     f"{number}` was deleted by hand, or the tag was made by hand. Nothing was "
                     "abandoned, and the join stays open. The way out is of whoever holds "
                     "`administer`: that tip kept under another name and the name freed, in one "
                     f"push -- `git push --atomic {p.remote} {saved}:{saved}-{was[:12] or 'before'} "
                     f":{saved}`, which the copy of `ci/refs.yml` reports as a saved tip deleted "
                     f"--, then `join{_jflag(p, branch)} --abandon` again.")
        tree = p.worktree_for(number)
        if tree.is_dir() and git(tree, "rev-parse", "--abbrev-ref", "HEAD",
                                 check=False).stdout.strip() == branch:
            unsaved = [row for row in git(tree, "status", "--porcelain", "--untracked-files=all",
                                          check=False).stdout.splitlines() if row.strip()]
            for head, what in (("MERGE_HEAD", "a merge"), ("REVERT_HEAD", "a revert"),
                               ("CHERRY_PICK_HEAD", "a cherry-pick")):
                if git(tree, "rev-parse", "-q", "--verify", head, check=False).returncode == 0:
                    unsaved.insert(0, f"{what} in progress")
        locks = "".join(
            f"{SAVED_LOCK}{n} "
            + git(p.root, "rev-parse", "--verify", "-q", f"{B.CLAIM_REF}{n}^{{commit}}",
                  check=False).stdout.strip() + "\n" for n in join.locks)
        git(p.root, "tag", "-a", saved[len("refs/tags/"):], "-m",
            message(who, branch, f"save {number}") + f"{SAVED_TIP}{keep}\n" + locks, keep)
        refspecs.append(f"{saved}:{saved}")
        expect[saved] = git(p.root, "rev-parse", saved).stdout.strip()
    outcome, said = p.push(refspecs, expect, ("--atomic",) + (
        (f"--force-with-lease=refs/heads/{branch}:{tip}",) if tip else ()))
    if outcome != "ok":
        if keeps:
            git(p.root, "tag", "-d", saved[len("refs/tags/"):], check=False)
        v.refuse(f"the join could not be abandoned ({said}).")
    for n in join.locks:
        git(p.root, "tag", "-d", f"claim/{n}", check=False)
    _release_left(p, join, who)
    if not tip and areas_locked(p) and not keeps:
        say(f"{branch}, not on {p.remote}, let go by {who}: its locks are taken off "
            f"({', '.join(join.locks)}). Nothing else was touched.")
        return 0
    if not tip:
        say(f"{branch} was not on {p.remote}, its locks left by a race, and no tip of it was "
            "kept: this clone's is, as every abandon keeps one.")
    if not keeps:
        say(f"{branch} abandoned by {who}: nothing landed, the threads keep their branches and "
            f"claims. {_tidy(p, branch, None, force=True)}")
        return 0
    say(f"{branch} abandoned by {who}: nothing landed, the threads keep their branches and "
        f"claims. Its tip, {keep[:12]}, is kept in `{saved[len('refs/tags/'):]}` on {p.remote}, "
        "with the commits and the texts of the join it holds.")
    if lacked:
        say(f"{p.remote}/{branch} had commits this clone's {branch} does not, pushed from another "
            f"clone: they are not in the tip kept, and live only in the clones that hold them:\n"
            f"{lacked}")
    if unsaved:
        say(f"Not kept, held by no commit of the join's copy (`git status --porcelain`): "
            + "; ".join(unsaved) + ".")
    say(f"To resume it, a join of its own from where it started: `join --from "
        f"{number[len(B.JOIN):]} --who \"{who}\"`. {_tidy(p, branch, saved, force=True)}")
    return 0


# The two commands the recommended sandbox lets out, as `references/workstation.md` writes them:
# a reservation pushes a tag `id/<ID>` and nothing else, and `renumber` reserves first.
SANDBOX_EXCLUDED = ("python3 *work.py* reserve *", "python3 *work.py* renumber *")
# From 4.13.0 the third: every call of `exchange.py code`, whose first call creates the code
# session's worktree beside the code repository and whose `--launch` starts it (trial of 9/11).
CODE_EXCLUDED = "python3 *exchange.py* code *"
# From 4.18.0 the fourth, by the owner's choice: every call of `consult.py`, whose steps run the
# commands of a team's site -- in its checkout, outside the repository -- on the person's yes, and
# only once the person confirmed them on this machine (`consult.py trust`). Let out, they have the
# person's whole access; left in, each step is a line to paste.
CONSULT_EXCLUDED = "python3 *consult.py* *"
CASCADE = "join: the cascade of "      # the subject of a cascade's commit of its own (step 2)
# From `v.PARTIAL_LANDING_SINCE`, the commits `join --corrections` and `join --drop-act` make on a
# join's line, and the lines their bodies carry. No subject starts with `CASCADE`: `meetings`
# reads the cascades from it.
CORRECTIONS = "join: the corrections "   # `of <ID>`, `of thread <branch>`, `shared by ...`, `of the rest`
REVIEW_LOG_COMMIT = "join: the review's log"
REMOVAL = "join: the removal of "
# From `v.PARTIAL_LANDING_SINCE`: the two lines `join --abandon` adds to the message of the tag
# that keeps a join's tip, the tip and the claim of the join; the commit `join --from` makes after
# the commits it resumed, `RESUMES` in its body; the line of the removal `join --from --drop-act`
# makes, one for each commit it did not take; and the commit of the acts of decision, which a
# resume does not take, as it does not take a signature: what follows the review is done again.
SAVED_TIP, SAVED_LOCK = "tip: ", "lock: "
RESUMED = "join: resumes "
SKIPS = "skips: "
ACTS_COMMIT = "join: the acts of decision"
CORRECTS, REVERTS, CORRECTED = "corrects: ", "reverts: ", "corrections: "
REVIEW_LOG = "revisione.md"           # `_filoni/ricongiungimento-<n>/revisione.md`, the review's log
READ_LINE = "read: "                  # a pass of the review, in its log (from 4.16.0, Q8)
# From `v.PARTIAL_LANDING_SINCE`, the texts of a join on its branch, in `_filoni/ricongiungimento-
# <n>/`: the review's log, the rehearsal's outcome, the questions of the review with the person's
# answers, and the meeting cards `meetings` writes there with no `--out`. `join --corrections`
# commits them, tracked or not, in its last commit, `join: the review's log`, outside the division
# by hunk; `join --from` carries them into the folder of the join that resumes.
JOIN_REHEARSAL, JOIN_QUESTIONS, JOIN_MEETINGS = "prova.md", "domande.md", "incontri"
JOIN_TEXTS = (REVIEW_LOG, JOIN_REHEARSAL, JOIN_QUESTIONS, JOIN_MEETINGS)


def _line_commits(root: Path, ref: str, path: str, first: int | None = None,
                  last: int | None = None) -> tuple[dict[int, str], dict[str, int]]:
    """The commit that last wrote each line of `path` as `ref` holds it -- lines `first` to
    `last` where given, all of them otherwise --, and the author's time of each of those commits.
    `path` is read from `root`, as git reads a path after `--`. Empty where git cannot blame it.
    The porcelain gives a commit's fields only at its first line, so they are kept by commit.
    No revision is skipped: an empty `--ignore-revs-file` clears `blame.ignoreRevsFile`."""
    r = subprocess.run(["git", "-C", str(root), "blame", "--porcelain", "--ignore-revs-file", "",
                        *(["-L", f"{first},{last}"] if first else []), ref, "--", path],
                       capture_output=True, env=ENV)
    if r.returncode or not r.stdout:
        return {}, {}
    lines: dict[int, str] = {}
    times: dict[str, int] = {}
    sha = ""
    for row in r.stdout.decode("utf-8", "replace").split("\n"):
        if row.startswith("\t"):
            continue                       # the line's text
        head = re.match(r"^([0-9a-f]{40,64}) \d+ (\d+)(?: \d+)?$", row)
        if head:
            sha = head.group(1)
            lines[int(head.group(2))] = sha
        elif sha and row.startswith("author-time "):
            when = row[len("author-time "):].strip()
            if when.isdigit():
                times[sha] = int(when)
    return lines, times


def _line_commit(p: Project, ref: str, path: str, first: int, last: int) -> tuple[str, str]:
    """The last commit that wrote one of the lines `first` to `last` of `path` as `ref` holds
    it, and its day: the latest by author's time of `_line_commits`. `path` is read from
    `p.root`, as git reads a path after `--`."""
    _, times = _line_commits(p.root, ref, path, first, last)
    if not times:
        return "?", "?"
    sha = max(times, key=lambda s: times[s])
    return sha[:12], datetime.fromtimestamp(times[sha]).date().isoformat()


def _last_commit(p: Project, sha: str, bases: list[str], rel: str) -> str:
    """The last commit of a thread at `sha`, since it left the main line at `bases`, that
    changed `rel`, and its day."""
    r = git(p.root, "log", "-1", "--format=%H%x00%as", sha, "--not", *bases, "--", rel,
            check=False).stdout.strip()
    got, _, day = r.partition("\x00")
    return f"{got[:12]}, {day}" if got else "?, ?"


def _front_anchors(path: str, meta: dict, was: dict) -> set[str]:
    """What a change of the front matter of `path` changed, as the anchors an effect can name:
    `<path>#<key>` for each key of a map an anchor can name (`E.ANCHOR_MAPS`) whose row was
    added, removed or changed, and `<path>` whole for any other key that changed."""
    maps = {m for names in E.ANCHOR_MAPS.values() for m in names}
    out: set[str] = set()
    for m in maps:
        now, then = v.as_map(meta.get(m)), v.as_map(was.get(m))
        out |= {f"{path}#{k}" for k in set(now) | set(then) if now.get(k) != then.get(k)}
    if {k: x for k, x in meta.items() if k not in maps} != \
            {k: x for k, x in was.items() if k not in maps}:
        out.add(path)
    return out


def _hunk_anchors(path: str, first: int, spans: list, start: int, count: int) -> set[str]:
    """What one hunk of `path` changed in its body, as the anchors an effect can name: the lines
    `start` to `start + count - 1` of its new side, or the one line `start` where it only
    removed, as `git diff -U0` gives them; `<path>#<marker>` for each marked section of `spans`
    holding one of them, every enclosing one too, and `<path>` whole for a line outside any. The
    lines before `first`, the front matter, give nothing here: `_front_anchors` reads them."""
    out: set[str] = set()
    for n in (range(start, start + count) if count else [max(start, 1)]):
        if n < first:
            continue
        inside = [s for s in spans if s.start_line <= n <= s.end_line]
        out |= {f"{path}#{s.marker}" for s in inside}
        if not inside:
            out.add(path)
    return out


def _touched_anchors(p: Project, sha: str) -> set[str]:
    """What one commit changed, as the anchors an effect can name: `<path>#<key>` for each key
    of a map an anchor can name (`E.ANCHOR_MAPS`) whose row it added, removed or changed;
    `<path>#<marker>` for each marked section whose lines it changed, every enclosing one too;
    and `<path>` whole for a change outside any marked section, in the front matter outside
    those maps, or to a file it deleted or whose front matter does not read. The front matter by
    `_front_anchors`, the body hunk by hunk by `_hunk_anchors`."""
    out: set[str] = set()
    where = B.prefix(p.root)
    listing = git(p.root, "diff", "--name-only", "-z", "--relative", "--no-renames", f"{sha}^",
                  sha, check=False).stdout
    for path in filter(None, listing.split("\0")):
        new = git(p.root, "show", f"{sha}:{where}{path}", check=False)
        if new.returncode:
            out.add(path)                  # deleted: the whole document
            continue
        old = git(p.root, "show", f"{sha}^:{where}{path}", check=False)
        meta, body, error = v.parse_front_matter(new.stdout)
        was = v.parse_front_matter(old.stdout)[0] if old.returncode == 0 else {}
        if meta is None and error != "no front matter":
            out.add(path)
            continue
        out |= _front_anchors(path, meta or {}, was or {})
        try:
            first = v.body_first_line(new.stdout, body)
        except ValueError:
            out.add(path)
            continue
        spans = [s for s in v.locate_sections(body, first_line=first) if s.marker]
        hunks = git(p.root, "diff", "-U0", "--no-renames", f"{sha}^", sha, "--", path,
                    check=False).stdout
        for row in hunks.splitlines():
            h = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", row)
            if h:
                out |= _hunk_anchors(path, first, spans, int(h.group(1)), int(h.group(2) or "1"))
    return out


def _outside(p: Project, out: Path, what: str) -> Path:
    """`out`, refused inside every checkout of the repository: this worktree, the main one, the
    others, and the `.git` they share."""
    top = Path(git(p.root, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    common = Path(git(p.root, "rev-parse", "--path-format=absolute",
                      "--git-common-dir").stdout.strip()).resolve()
    trees = [Path(l[len("worktree "):]).resolve() for l in
             git(p.root, "worktree", "list", "--porcelain").stdout.splitlines()
             if l.startswith("worktree ")]
    out = out.resolve()
    inside = next((t for t in (top, common, *trees) if out == t or t in out.parents), None)
    if inside is not None:
        v.refuse(f"{out} is inside the repository ({inside}): {what} the session's, never "
                 "the documentation's. Give the session's scratchpad.")
    return out


def cmd_meetings(p: Project, args) -> int:
    """`meetings [--out <dir>]`, SINCE 4.12.0: at a join, one card for each place where two of
    the threads it merged meet, for the skill to read at step 2, where two texts that differ
    are put to whoever runs the join, and to hand to the review at step 4 (`contribute`, the
    join).
    Offline. With `--out`, the cards go there, outside the repository -- the session's
    scratchpad --; with none, from `v.PARTIAL_LANDING_SINCE` pinned on the join's branch, in
    `_filoni/<the join>/incontri/` of the join's copy, among the texts of the join that `join
    --corrections` commits; below it `--out` is required. Nothing else is written in the
    repository; while it reads them, the trees of the threads go in `$TMPDIR`.

    A meeting is: effects of two threads or more on one target, or on two of which one is
    inside the other (`todo.meet`), those the forecasts already held included; an effect and
    the cascade of a decision written at this join on the same section, read from the cascade's
    commit of its own, `join: the cascade of <ID>`; an entry or a document whose state two
    threads changed; and elements two threads created deriving from the same one. Two acts of
    the join that meet, with no thread's effect among them, are not a meeting; the cascade of an
    act taken off by `join --drop-act`, which stays on the line reverted, is not counted. Each card
    gives each text with its thread, who holds it, the commit and the day it was written -- for
    an effect the last commit on any of its lines, for a state or a creation the thread's last
    on its file --, and the effect's `Da:` and `Perché:`. It decides nothing."""
    branch = p.branch()
    if not branch[len(p.prefix):].startswith(B.JOIN):
        v.refuse(f"on {branch}, not a join's branch: the meetings are those of the threads a "
                 "join merged. Run it in the join's worktree.")
    if args.out is not None:
        out = _outside(p, args.out, "the cards are")
    elif v.rules_hold(B.project_at(p.root, "HEAD"), v.PARTIAL_LANDING_SINCE):
        out = p.root / E_THREADS / branch[len(p.prefix):] / JOIN_MEETINGS
    else:
        v.refuse(f"`--out` is required: the join's branch pins "
                 f"{B.project_at(p.root, 'HEAD').get('framework_version')}, and below "
                 f"{v.PARTIAL_LANDING_SINCE} the cards go outside the repository, in the "
                 "session's scratchpad. From it, with no `--out`, in "
                 f"`{E_THREADS}/{branch[len(p.prefix):]}/{JOIN_MEETINGS}/`.")
    where = B.prefix(p.root)
    merged = _joined(p, "HEAD")
    holders = {c.get("branch"): c.get("who") for c in p.held(B.CLAIM_REF).values()}
    head = p.view(None)
    flat = T.Tree(list(head.arts), p.registry).keys

    # The texts, each as (who writes it, the target, the lines of its card, the effect or None).
    # An effect runs from its heading to the next one, and its commit is the last that wrote any
    # of its lines.
    texts: list[tuple[str, str, list[str], "E.Effect | None"]] = []
    for name, sha in merged:
        rel = f"{E_THREADS}/{name[len(p.prefix):]}/{E.EFFECTS}"
        shown = git(p.root, "show", f"{sha}:{where}{rel}", check=False)
        if shown.returncode:
            continue
        for eff in E.read(shown.stdout)[0]:
            # Its lines, from its heading to its last line (`Effect.end`): a fenced `Testo` may
            # hold anything.
            commit, day = _line_commit(p, sha, rel, eff.line, max(eff.end, eff.line))
            # From 4.22.0 an effect written shows what it writes, `Tipo` and `Testo`.
            said = ([f"Tipo: {eff.kind}" + (f" -- quando: {eff.when}" if eff.when else "")]
                    + (["Prima:", "", *(f"> {x}" for x in eff.before.rstrip("\n").split("\n")), ""]
                       if eff.before is not None else [])
                    + ["Testo:", "", *(f"> {x}" for x in (eff.text or "-").rstrip("\n").split("\n"))]
                    + (["", "Campi:", "", *(f"> {x}" for x in eff.fields.rstrip("\n").split("\n"))]
                       if eff.fields is not None else [])
                    if eff.written else
                    ["Diventa vero:", "", *(f"> {x}" for x in (eff.becomes or "-").splitlines())])
            texts.append((name, eff.target, [
                f"## {name} -- held by {holders.get(name) or 'nobody now'}, {commit}, {day}", "",
                f"Effect on `{eff.target}`, {rel} line {eff.line}.",
                f"Da: {', '.join(eff.sources) or '-'}", f"Perché: {eff.why or '-'}",
                *said, ""], eff))
    log = git(p.root, "log", "--no-merges", "--format=%H%x00%s%x00%as%x00%b%x1e",
              f"{p.base}..HEAD", check=False).stdout
    # The cascade of an act taken off by `join --drop-act` stays on the line, reverted: not counted.
    joined_line = B.join_line(p.root, "HEAD", p.base)
    removed = _removed_acts(joined_line)
    for record in (r.strip("\n") for r in log.split("\x1e") if r.strip()):
        sha, _, rest = record.partition("\x00")
        subject, _, rest = rest.partition("\x00")
        day, _, body = rest.partition("\x00")
        if not subject.startswith(CASCADE):
            continue
        # A cascade `join --effects` wrote holds effects of the threads, each a text of its thread
        # already: not set against itself (4.22.0).
        if _effect_rows(body, EFFECT_LINE) or _effect_rows(body, EFFECT_LEFT):
            continue
        ident = subject[len(CASCADE):].strip()
        if ident in removed:
            continue
        for anchor in sorted(_touched_anchors(p, sha)):
            path = anchor.split("#", 1)[0]
            texts.append((f"the cascade of {ident}", anchor, [
                f"## The cascade of {ident}, written at this join -- {sha[:12]}, {day}", "",
                f"Changes `{anchor}`: `git show {sha[:12]} -- {path}`.", ""], None))

    # One card per set of texts that meet, from two writers or more.
    parent = list(range(len(texts)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    # A passage (4.22.0, after the gate G-E1) meets another effect by the lines each holds, as
    # `join --effects` reads them, on the texts of the join once its threads are merged -- what
    # each thread wrote there itself in, no effect yet --: two passages of one long document meet
    # only on one paragraph, and one not found there meets nothing, as at `--effects`, where it
    # stops. Against a cascade, by name, as every other text.
    merged_at = joined_line.joins[0] if joined_line.joins else p.base
    at_merge: dict[str, str | None] = {}

    def merged_text(path: str) -> str | None:
        if path not in at_merge:
            shown = git(p.root, "show", f"{merged_at}:{where}{path}", check=False)
            at_merge[path] = shown.stdout if shown.returncode == 0 else None
        return at_merge[path]

    def texts_meet(a: tuple, b: tuple) -> bool:
        ea, eb = a[3], b[3]
        if ea is not None and eb is not None and (ea.before is not None or eb.before is not None):
            if ea.path != eb.path:
                return False
            x, y = E.spans(merged_text(ea.path), ea), E.spans(merged_text(eb.path), eb)
            return bool(x and y and any(p_ <= t and s_ <= q for p_, q in x for s_, t in y))
        return bool(T.meet({a[1]}, {b[1]}, flat=flat))

    for i, (wi, _, _, _) in enumerate(texts):
        for j in range(i + 1, len(texts)):
            if wi != texts[j][0] and texts_meet(texts[i], texts[j]):
                parent[find(i)] = find(j)
    groups: dict[int, list[int]] = {}
    for i in range(len(texts)):
        groups.setdefault(find(i), []).append(i)
    cards: list[tuple[str, list[str]]] = []
    threads = {name for name, _ in merged}
    for members in groups.values():
        # Two writers, a thread among them: two acts of the join that meet, and nothing of a
        # thread, are the join's own text, not a meeting.
        writers = {texts[i][0] for i in members}
        if len(writers) < 2 or not writers & threads:
            continue
        targets = sorted({texts[i][1] for i in members})
        cards.append((f"texts on {', '.join(f'`{t}`' for t in targets)}",
                      [line for i in members for line in texts[i][2]]))

    # States two threads changed, and elements two threads created from the same one: each
    # thread read against where it left the main line, every common ancestor of the two, and
    # not against the main line as it is now, which may have moved since.
    states: dict[str, list[str]] = {}
    sources: dict[str, list[tuple[str, str, str]]] = {}
    for name, sha in merged:
        held_by = holders.get(name) or "nobody now"
        try:
            bases, starts = B.base_views(p.root, sha, p.base, p.registry, p.scan)
        except B.BranchError as e:
            v.refuse(f"where {name} left {p.base} could not be read: {e}")
        view = p.view(sha)
        register = {str(k): a.rel.replace("\\", "/") for a in view.arts
                    if a.type == "open-register" for k in v.as_map(a.meta.get("entries"))}
        for k, row in view.entries.items():
            then = {str(s.entries[k].get("status")) for s in starts if k in s.entries}
            if not then:
                for d in v.as_list(row.get("derives_from")):
                    sources.setdefault(str(d), []).append(
                        (name, k, _last_commit(p, sha, bases, register.get(k, "."))))
            elif str(row.get("status")) not in then:
                states.setdefault(k, []).append(
                    f"- {name} ({held_by}), {_last_commit(p, sha, bases, register.get(k, '.'))}: "
                    f"{' or '.join(sorted(then))} -> {row.get('status')}")
        before = [{a.rel.replace("\\", "/"): a for a in s.arts} for s in starts]
        for a in view.arts:
            rel = a.rel.replace("\\", "/")
            olds = [b[rel] for b in before if rel in b]
            if not olds:
                if a.id:
                    when = _last_commit(p, sha, bases, rel)
                    for d in v.as_list(a.meta.get("derives_from")):
                        sources.setdefault(str(d), []).append((name, str(a.id), when))
                continue
            then = {str(o.meta.get("status")) for o in olds}
            if str(a.meta.get("status")) not in then:
                states.setdefault(str(a.id) if a.id else rel, []).append(
                    f"- {name} ({held_by}), {_last_commit(p, sha, bases, rel)}: "
                    f"{' or '.join(sorted(then))} -> {a.meta.get('status')}")
    for key, lines in sorted(states.items()):
        if len(lines) > 1:
            cards.append((f"the state of {key}, changed by two threads", ["", *lines, ""]))
    for d, made in sorted(sources.items()):
        if len({n for n, _, _ in made}) > 1:
            cards.append((f"elements deriving from {d}, created by two threads",
                          ["", *(f"- {n} ({holders.get(n) or 'nobody now'}), {when}: {i}"
                                 for n, i, when in made), ""]))

    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("incontro-*.md"):
        old.unlink()
    for n, (title, lines) in enumerate(cards, 1):
        (out / f"incontro-{n}.md").write_text(
            "\n".join([f"# Meeting {n} of {branch}: {title}", "",
                       "Two texts that are the same become one, said; two that differ are put "
                       "to whoever runs the join, with where each comes from. Nothing here "
                       "decides.",
                       "", *lines]).rstrip() + "\n", encoding="utf-8")
    if not cards:
        say(f"No meeting among the {len(merged)} threads merged on {branch}: no card written.")
        return 0
    say(f"{len(cards)} meetings among the threads merged on {branch}, cards in {out}:")
    for n, (title, _) in enumerate(cards, 1):
        say(f"  incontro-{n}.md: {title}")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# a join's review, act by act (`v.PARTIAL_LANDING_SINCE`)
#
# A JOIN'S BRANCH IS PUSHED, AND IS NEVER REWRITTEN: it goes on only by commits, and an act is
# taken off by reverting its commits. So that the revert comes out clean, the corrections of the
# review go each into a commit of whoever wrote the lines it changes. Who wrote a line is its
# blame, read by the rule of the join's line (`B.join_line`): on the line, a cascade's commit is
# its act's, and a commit of corrections is of what its `corrects:` lines name; off the line, a
# commit a thread brought -- reachable from the head of a `joined:` line, not from the main line
# nor from where the join started -- is that thread's; anything else is nobody's: a merge of
# `join` with its conflicts settled, the rest with the views, the main line, a removal. A hunk
# belongs to the owners of the lines it replaces and of the line just above and just below it --
# a revert conflicts on a change that touches its own --, and to an act where a commit of that
# act only removed lines, at that place. Lines of nobody do not count: a hunk on an act's lines
# and nobody's goes to the act, and its revert gives back the text the review read.


def _raw(root: Path, *args: str, stdin: bytes | None = None) -> subprocess.CompletedProcess:
    """git at `root`, its output as bytes: the texts the index takes are composed byte for byte."""
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, env=ENV,
                          input=stdin)


DIFF_PLAIN = ("--no-renames", "--no-color", "--no-ext-diff", "--no-textconv")


def _zero_hunks(diff: str) -> list[tuple[int, int, int, int]]:
    """The hunks of a `git diff -U0`: the first old line and how many, the first new line and how
    many. A count of 0 numbers the line before, as git does: `+4,0` is the place after line 4."""
    return [(int(h.group(1)), int(h.group(2) or "1"), int(h.group(3)), int(h.group(4) or "1"))
            for h in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", diff, re.M)]


def _carry(gaps: list[int], hunks: list[tuple[int, int, int, int]]) -> set[int]:
    """The places `gaps` -- each `k`, the place after line `k` -- carried over `hunks`, from their
    old side to their new. A place a hunk touches, its lines on either side or the place itself
    rewritten, is every place of that hunk's new side: whoever changes any of them conflicts with
    the revert of the commit that left it."""
    out: set[int] = set()
    for k in gaps:
        touched = [(c, d) for a, b, c, d in hunks if (a - 1 <= k <= a + b - 1 if b else a == k)]
        if touched:
            for c, d in touched:
                out |= set(range(c - 1, c + d)) if d else {c}
            continue
        out.add(k + sum(d - b for a, b, c, d in hunks if (a + b - 1 < k if b else a < k)))
    return out


def _hunk_owners(a: int, b: int, lines: dict[int, set], gaps: dict[int, set]) -> set[str]:
    """Who a hunk of `git diff -U0` belongs to, from its old side: the owners of the lines it
    replaces, of the line just above and just below, and of the places where an act only removed
    lines, inside it or at its edges; for a hunk that only adds after line `a`, the owners of
    lines `a` and `a + 1` and of the place between them. Measured with git 2.53: a revert
    conflicts with a change that touches what it gives back, and comes out clean with one line
    left as it was in between."""
    span, between = ((range(a - 1, a + b + 1), range(a - 1, a + b)) if b
                     else ((a, a + 1), (a,)))
    out: set[str] = set()
    for n in span:
        out |= lines.get(n, set())
    for k in between:
        out |= gaps.get(k, set())
    return out


def _removed_acts(line) -> set[str]:
    """The acts taken off on a join's line: those a `join: the removal of` commit names."""
    out: set[str] = set()
    for c in line.commits:
        parents, _, body = line.graph[c]
        subject = body.partition("\n")[0]
        if len(parents) == 1 and subject.startswith(REMOVAL):
            out |= {x.strip() for x in subject[len(REMOVAL):].split(",") if x.strip()}
    return out


def _join_owners(p: Project, line, branch: str) -> tuple[dict[str, set], set[str], set[str]]:
    """Who each commit of the open join belongs to, by the rule above: each commit that is
    somebody's with its owners -- an act's identifier, or a thread's branch --; the acts taken
    off already, named by a `join: the removal of` commit; and the commits on the line, the
    single-parent ones that can be reverted. A commit a removal reverted is nobody's."""
    owners: dict[str, set] = {}
    removed: set[str] = set()
    reverted: set[str] = set()
    on_line: set[str] = set()
    cascades: dict[str, str] = {}
    for c in line.commits:
        parents, _, body = line.graph[c]
        if len(parents) != 1:
            continue
        on_line.add(c)
        subject, _, rest = body.partition("\n")
        if subject.startswith(REMOVAL):
            removed |= {x.strip() for x in subject[len(REMOVAL):].split(",") if x.strip()}
            reverted |= {x[len(REVERTS):].strip() for x in rest.splitlines()
                         if x.startswith(REVERTS)}
        elif subject.startswith(CASCADE):
            # From `v.EFFECT_TEXT_SINCE`, a cascade `join --effects` made is the threads' whose
            # effects it applied too: left out with any of them (`_effect_owners`).
            owners[c] = {subject[len(CASCADE):].strip()} | _effect_owners(p, subject, rest)
            cascades[c] = subject[len(CASCADE):].strip()
        elif subject.startswith(EFFECTS_COMMIT):
            if _effect_owners(p, subject, rest):
                owners[c] = _effect_owners(p, subject, rest)
        elif subject.startswith(CORRECTIONS):
            named = {x[len(CORRECTS):].strip() for x in rest.splitlines() if x.startswith(CORRECTS)}
            if named:
                owners[c] = named
    for c in list(owners):
        owners[c] -= removed
        # The cascade of an act taken off is nobody's, the threads whose effects it held too.
        if c in reverted or not owners[c] or cascades.get(c) in removed:
            del owners[c]
    every = set(line.commits)
    root = _join_root(p, branch)
    for name, sha in line.joined():
        brought = git(p.root, "rev-list", sha, f"^{p.base}", *([f"^{root}"] if root else []),
                      check=False).stdout.split()
        for c in brought:
            if c not in every:
                owners.setdefault(c, set()).add(name)
    return owners, removed, on_line


def _join_local(p: Project, flag: str, which: int | None = None,
                who: str = "") -> tuple[str, Path]:
    """The open join's branch and copy, for the steps that work there alone, with no fetch and no
    push: found as `--finish` finds them, from the claim, and refused as it refuses -- no join
    open, one landed, the branch here behind the remote's or apart --, below
    `v.PARTIAL_LANDING_SINCE` pinned on the join's branch, and with a merge, a revert or a
    cherry-pick in progress in the copy."""
    branch = _the_join(p, which, flag, who).branch
    if _join_landed(p, branch):
        v.refuse(f"{branch} is on {p.base} already: `join{_jflag(p, branch)} --close` releases "
                 "what it landed.")
    tree = _join_tree(p, branch)
    remote_branch = f"refs/remotes/{p.remote}/{branch}"
    if git(p.root, "merge-base", "--is-ancestor", remote_branch, branch, check=False).returncode:
        v.refuse(f"{branch} here is behind or apart from {p.remote}'s, as the last fetch brought "
                 "it, which another clone may have moved: bring it to the remote's commit first.")
    pin = B.project_at(p.root, branch).get("framework_version")
    if not v.rules_hold(B.project_at(p.root, branch), v.PARTIAL_LANDING_SINCE):
        v.refuse(f"`join {flag}` is of {v.PARTIAL_LANDING_SINCE} pinned, on the join's branch, "
                 f"which pins {pin}: adopt {v.PARTIAL_LANDING_SINCE} first, at a join. Below it "
                 "the review's corrections are committed with its log, and an act left is taken "
                 "back by `git revert` of its cascade's commit (`contribute`, the join).")
    for head, what, verb in (("MERGE_HEAD", "a merge", "merge"), ("REVERT_HEAD", "a revert", "revert"),
                             ("CHERRY_PICK_HEAD", "a cherry-pick", "cherry-pick")):
        if git(tree, "rev-parse", "-q", "--verify", head, check=False).returncode == 0:
            v.refuse(f"{what} is in progress in {tree}: finish it, or `git {verb} --abort`, "
                     f"then `join {flag}` again.")
    if git(tree, "ls-files", "-u").stdout.strip():
        v.refuse(f"{tree} has paths in conflict: settle them, or put them back, first.")
    return branch, tree


def _owner_words(key) -> str:
    return ", ".join(sorted(key)) or "the rest"


def _corrections_title(p: Project, key: frozenset) -> str:
    if not key:
        return f"{CORRECTIONS}of the rest"
    if len(key) > 1:
        return f"{CORRECTIONS}shared by {', '.join(sorted(key))}"
    (one,) = key
    return f"{CORRECTIONS}of thread {one}" if one.startswith(p.prefix) else f"{CORRECTIONS}of {one}"


def _split_lines(data: bytes) -> list[bytes]:
    """The lines of a text as git counts them, each with its end: a last line with no newline is
    a line."""
    parts = data.split(b"\n")
    return [x + b"\n" for x in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def _diff_lines(diff: bytes) -> list[tuple[int, int, int, int, list[bytes]]]:
    """The hunks of a `git diff -U0` of one file, each with the lines of its new side, byte for
    byte: `\\ No newline at end of file` after a `+` line takes that line's newline away."""
    out: list[list] = []
    last = ""
    for row in diff.split(b"\n"):
        h = re.match(rb"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", row)
        if h:
            out.append([int(h.group(1)), int(h.group(2) or b"1"), int(h.group(3)),
                        int(h.group(4) or b"1"), []])
            last = ""
        elif not out:
            continue                       # the header of the file
        elif row.startswith(b"+"):
            out[-1][4].append(row[1:] + b"\n")
            last = "+"
        elif row.startswith(b"-"):
            last = "-"
        elif row.startswith(b"\\") and last == "+" and out[-1][4]:
            out[-1][4][-1] = out[-1][4][-1][:-1]
    return [tuple(h) for h in out]


def _compose(old: list[bytes], hunks: list) -> tuple[bytes, dict]:
    """`old` with `hunks` applied, and where each landed: its first line and how many in the
    result, numbered as `git diff -U0` numbers a new side."""
    out: list[bytes] = []
    pos, landed = 0, {}
    for a, b, c, d, new in sorted(hunks, key=lambda h: h[0]):
        cut = a - 1 if b else a
        out += old[pos:cut]
        landed[(a, b)] = (len(out) + 1 if d else len(out), d)
        out += new
        pos = cut + b
    out += old[pos:]
    return b"".join(out), landed


def _join_corrections(p: Project, who: str, which: int | None = None) -> int:
    """`join --corrections`, from `v.PARTIAL_LANDING_SINCE`: the changes of the join's copy against
    its last commit -- tracked, or in the index, and the views it regenerates first; never a file
    nobody added, which it names and leaves, nor the texts of the join (`JOIN_TEXTS`), which go
    last -- in one commit for each set of owners (above): an act, `join: the corrections of
    <ID>`; a thread, `join: the corrections of thread <branch>`; several, `join: the corrections
    shared by <A>, <B>`; nobody, `join: the corrections of the rest`; and the texts, `join: the
    review's log`, the log with a `corrections:` line for each, and the rehearsal's outcome, the
    questions and the meeting cards of the join's folder, tracked or not. Each body a
    `corrects:` line for each owner, then a line for each hunk, `<file>:<first>-<last>
    <anchors>`. The index is built from the last commit, group by group; the copy is not touched
    after the views but for the log. Local: no fetch, no push."""
    branch, tree = _join_local(p, "--corrections", which, who)
    where = B.prefix(p.root)
    root = tree / where if where else tree
    folder = f"{where}{E_THREADS}/{branch[len(p.prefix):]}/"
    log = f"{folder}{REVIEW_LOG}"
    shown = lambda path: path[len(where):] if where and path.startswith(where) else path
    # The texts of the join, kept out of the division by hunk and committed with the log.
    is_text = lambda path: path.startswith(folder) and (
        path[len(folder):] in JOIN_TEXTS or path[len(folder):].startswith(f"{JOIN_MEETINGS}/"))
    _regenerate(root)
    start = git(tree, "rev-parse", "HEAD").stdout.strip()
    entries: list[tuple[str, str, str, str]] = []     # status, old mode, new mode, path
    fields = _raw(tree, "diff", "--raw", "-z", *DIFF_PLAIN, "HEAD").stdout.split(b"\0")
    for meta, path in zip(fields[0::2], fields[1::2]):
        parts = meta.decode("ascii", "replace").lstrip(":").split()
        if len(parts) >= 5:
            entries.append((parts[4][:1], parts[0], parts[1], os.fsdecode(path)))
    binary = set()
    for row in _raw(tree, "diff", "--numstat", "-z", *DIFF_PLAIN, "HEAD").stdout.split(b"\0"):
        if row.startswith(b"-\t-\t"):
            binary.add(os.fsdecode(row[4:]))
    untracked = [os.fsdecode(x) for x in _raw(tree, "ls-files", "--others", "--exclude-standard",
                                               "-z").stdout.split(b"\0") if x]
    texts = sorted({path for *_, path in entries if is_text(path)}
                   | {x for x in untracked if is_text(x)})
    log_changed = bool(texts)
    entries = [e for e in entries if not is_text(e[3])]
    left = sorted(x for x in untracked if not is_text(x))
    leave = (f" Left as they are, added by nobody: {', '.join(shown(x) for x in left)} -- `git add` "
             "those that belong to the join, and run it again." if left else "")
    if not entries and not log_changed:
        say(f"Nothing to commit on {branch}: no correction in {tree}, the views as they "
            f"were.{leave}")
        return 0

    line = B.join_line(p.root, branch, p.base)
    owners, _, on_line = _join_owners(p, line, branch)
    touched: dict[str, set[str]] = {}

    def touches(c: str) -> set[str]:
        if c not in touched:
            touched[c] = {os.fsdecode(x) for x in _raw(tree, "diff", "--name-only", "-z",
                                                       *DIFF_PLAIN, f"{c}^", c).stdout.split(b"\0")
                          if x}
        return touched[c]

    hunks: dict[str, list] = {}                       # path -> its hunks, each with its owners
    whole: list[str] = []                             # paths that go to the rest whole
    for status, old_mode, new_mode, path in entries:
        if status not in ("M", "D") or path in binary or "120000" in (old_mode, new_mode) \
                or "160000" in (old_mode, new_mode):
            whole.append(path)
            continue
        diff = _raw(tree, "--literal-pathspecs", "diff", "-U0", *DIFF_PLAIN, "HEAD", "--",
                    path).stdout
        found = _diff_lines(diff)
        if not found:
            whole.append(path)                         # its mode alone
            continue
        blame, _ = _line_commits(tree, "HEAD", path)
        if not blame and _raw(tree, "cat-file", "blob", f"HEAD:{path}").stdout:
            v.refuse(f"git blame could not read {shown(path)} as {branch} holds it: its "
                     "corrections cannot be given to whoever wrote the lines they change. Nothing "
                     "committed, the views regenerated.")
        lines = {n: owners.get(c, set()) for n, c in blame.items()}
        gaps: dict[int, set] = {}
        for c in owners:
            if c in on_line and path in touches(c):
                own = _zero_hunks(_raw(tree, "--literal-pathspecs", "diff", "-U0", *DIFF_PLAIN,
                                       f"{c}^", c, "--", path).stdout.decode("utf-8", "replace"))
                left_at = [cc for a, b, cc, d in own if d == 0]
                if not left_at:
                    continue
                later = _zero_hunks(_raw(tree, "--literal-pathspecs", "diff", "-U0",
                                         *DIFF_PLAIN, c, "HEAD", "--",
                                         path).stdout.decode("utf-8", "replace"))
                for k in _carry(left_at, later):
                    gaps.setdefault(k, set()).update(owners[c])
        hunks[path] = [(h, frozenset(_hunk_owners(h[0], h[1], lines, gaps))) for h in found]

    keys = {key for found in hunks.values() for _, key in found} | ({frozenset()} if whole else set())
    order = sorted(keys, key=lambda k: (0 if len(k) == 1 and not next(iter(k)).startswith(p.prefix)
                                        else 1 if len(k) == 1 else 2 if k else 3, sorted(k)))
    rank = {k: i for i, k in enumerate(order)}
    olds = {path: _split_lines(_raw(tree, "cat-file", "blob", f"HEAD:{path}").stdout)
            for path in hunks}
    modes = {path: (old_mode, new_mode) for _, old_mode, new_mode, path in entries}
    saved = git(tree, "write-tree").stdout.strip()
    log_file = tree / log
    log_was = log_file.read_bytes() if log_file.is_file() else None   # put back if anything fails
    made: list[tuple[str, frozenset, int]] = []
    try:
        git(tree, "reset", "-q")                      # the index back at HEAD; the copy as it is
        for i, key in enumerate(order):
            rows = []
            for path, found in sorted(hunks.items()):
                if not any(rank[k] == i for _, k in found):
                    continue
                upto = [h for h, k in found if rank[k] <= i]
                content, landed = _compose(olds[path], upto)
                done = len(upto) == len(found)
                if done and not (tree / path).exists() and not (tree / path).is_symlink():
                    git(tree, "update-index", "--force-remove", "--", path)
                else:
                    blob = _raw(tree, "hash-object", "-w", "--stdin", stdin=content)
                    if blob.returncode:
                        v.refuse(f"git hash-object: {blob.stderr.decode('utf-8', 'replace').strip()}")
                    old_mode, new_mode = modes[path]
                    mode = new_mode if done and new_mode != "000000" else old_mode
                    git(tree, "update-index", "--add", "--cacheinfo",
                        f"{mode},{blob.stdout.decode().strip()},{path}")
                text = content.decode("utf-8", "replace")
                meta, body, error = v.parse_front_matter(text)
                try:
                    first = v.body_first_line(text, body) if meta is not None or \
                        error == "no front matter" else None
                except ValueError:
                    first = None
                spans = [s for s in v.locate_sections(body, first_line=first) if s.marker] \
                    if first is not None else []
                prior, _ = _compose(olds[path], [h for h, k in found if rank[k] < i])
                was = v.parse_front_matter(prior.decode("utf-8", "replace"))[0]
                front = _front_anchors(shown(path), meta or {}, was or {}) \
                    if first is not None else set()
                for h, k in found:
                    if rank[k] != i:
                        continue
                    at, count = landed[(h[0], h[1])]
                    names = (_hunk_anchors(shown(path), first, spans, at, count)
                             if first is not None else {shown(path)})
                    if first is not None and at < first:
                        names |= front or {shown(path)}
                    rows.append(f"{shown(path)}:{at}-{max(at, at + count - 1)} "
                                f"{' '.join(sorted(names))}")
            if not key:
                for path in whole:
                    if (tree / path).exists() or (tree / path).is_symlink():
                        git(tree, "--literal-pathspecs", "add", "-f", "--", path)
                    else:
                        git(tree, "update-index", "--force-remove", "--", path)
                    rows.append(f"{shown(path)}: the whole file")
            git(tree, "commit", "-q", "-m", _corrections_title(p, key) + "\n\n"
                + "".join(f"{CORRECTS}{x}\n" for x in sorted(key)) + "\n".join(rows) + "\n")
            made.append((git(tree, "rev-parse", "HEAD").stdout.strip(), key, len(rows)))
        paths = [path for *_, path in entries]
        if (paths and git(tree, "--literal-pathspecs", "diff", "--quiet", "HEAD", "--", *paths,
                          check=False).returncode) \
                or git(tree, "diff", "--cached", "--quiet", check=False).returncode:
            raise RuntimeError("what was committed is not what the copy holds")
        # The log last, with the commits it names, and the other texts of the join with it.
        written = log_was.decode("utf-8") if log_was is not None else ""
        if made:
            written = (written if not written or written.endswith("\n") else written + "\n") + \
                "".join(f"{CORRECTED}{sha[:12]} {_owner_words(key)}\n" for sha, key, _ in made)
            log_file.parent.mkdir(parents=True, exist_ok=True)
            log_file.write_text(written, encoding="utf-8")
        for path in sorted(set(texts) | ({log} if log_file.exists() else set())):
            if (tree / path).exists() or (tree / path).is_symlink():
                git(tree, "--literal-pathspecs", "add", "-f", "--", path)
            else:
                git(tree, "update-index", "--force-remove", "--", path)
        if texts or log_file.exists():
            if git(tree, "diff", "--cached", "--quiet", check=False).returncode:
                git(tree, "commit", "-q", "-m", REVIEW_LOG_COMMIT)
                made.append((git(tree, "rev-parse", "HEAD").stdout.strip(), None, 0))
    except (SystemExit, Exception) as e:
        git(tree, "reset", "-q", "--soft", start, check=False)
        git(tree, "read-tree", saved, check=False)
        if log_was is not None:
            log_file.write_bytes(log_was)
        elif log_file.is_file():
            log_file.unlink()
        # A refusal of git said its words already, on the error stream.
        why = "" if isinstance(e, SystemExit) else f" ({str(e)[-300:]})"
        v.refuse(f"the corrections could not be committed by owner{why}: "
                 f"{branch} is back at {start[:12]}, the copy as it was, the views regenerated, "
                 "nothing committed. Commit them by hand in one commit -- an act it touches is "
                 "then left only by abandoning the join -- and say it to whoever keeps the "
                 "framework.")
    say(f"Committed on {branch}, in {tree} -- nothing pushed, `join{_jflag(p, branch)} --finish` "
        "pushes:")
    for sha, key, count in made:
        subject = git(tree, "log", "-1", "--format=%s", sha).stdout.strip()
        say(f"  {sha[:12]} {subject}" + (f" ({count} hunks)" if key is not None else ""))
    if leave:
        say(leave.strip())
    return 0


def _park(path: Path, rows: list[str]) -> bool:
    """`rows` at the end of the section under the level-one heading that starts with `# §3` in
    the register at `path` -- the heading `sync` keeps parking lines under --, above the rule
    that closes it. False where the file or the heading is not there."""
    if not path.is_file():
        return False
    data = path.read_bytes()
    newline = "\r\n" if b"\r\n" in data else "\n"
    text = data.decode("utf-8").replace("\r\n", "\n")
    lines = text.split("\n")
    _, end = v._front_matter_lines(text)
    after = end + 1 if end else 0
    heading = next((n for n in range(after, len(lines)) if lines[n].startswith("# §3")), None)
    if heading is None:
        return False
    stop = next((n for n in range(heading + 1, len(lines)) if lines[n].startswith("# ")),
                len(lines))
    rule = re.compile(r"^\s*(?:-\s*){3,}$|^\s*(?:\*\s*){3,}$|^\s*(?:_\s*){3,}$")
    last = next((n for n in range(stop - 1, heading, -1)
                 if lines[n].strip() and not rule.match(lines[n])), heading)
    block = ([] if last != heading and re.match(r"^\s*[-*+] ", lines[last]) else [""]) + rows
    if last + 1 < len(lines) and lines[last + 1].strip():
        block.append("")
    lines[last + 1:last + 1] = block
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines).replace("\n", newline))
    return True


def _act_register(p: Project, commits: list[str]) -> str:
    """The register the parking line of acts taken off goes to, relative to the documentation's
    folder: `products/<p>/OPEN.md` where the commits taken off, or left, write the one product
    `p` -- their areas, each commit read against its parent (`B.areas_of`) and summed, are
    `prodotto:<p>` alone --, else the root's `OPEN.md`. Each commit against its parent, and never
    the join's base against its tip: there, what other commits of the join did to the same files
    would count -- a parking line a thread added to the root's register would give the root to
    the act of one product. Where the commits cannot be read, the root's."""
    snaps: dict[str, list] = {}

    def arts(ref: str) -> list:
        if ref not in snaps:
            snaps[ref] = B.snapshot(p.root, ref, p.registry, p.scan)
        return snaps[ref]
    found: set[str] = set()
    try:
        for c in commits:
            found |= set(B.areas_of(p.root, f"{c}^", c, arts(f"{c}^"), arts(c)).values)
    except (B.BranchError, OSError, ValueError, UnicodeError) as e:
        say(f"The areas of the commits taken off could not be read ({e}): their parking line goes "
            "to the root's OPEN.md.")
        return "OPEN.md"
    (one,) = found if len(found) == 1 else ("",)
    folder = one[len(B.AREA_PRODUCT):] if one.startswith(B.AREA_PRODUCT) else ""
    if folder in ("", ".", "..") or "/" in folder:
        return "OPEN.md"
    return f"products/{folder}/OPEN.md"


def _park_act(p: Project, top: Path, commits: list[str], rows: list[str]) \
        -> tuple[str | None, str | None]:
    """The parking lines of acts taken off, `rows`, written where the rule of the parking lot
    sends them, from 4.16.0 (`_act_register`): at the end of `# §3` of the register of the one
    product `commits` write, else of the root's -- with a `# §3` of its own: a product's register
    without one sends them to the root's. `top` is the documentation's folder in the copy. The
    register written, relative to it, or None where neither has the heading; and the product's
    register that had none, or None."""
    register = _act_register(p, commits)
    if register != "OPEN.md":
        if _park(top / register, rows):
            return register, None
        return ("OPEN.md" if _park(top / "OPEN.md", rows) else None), register
    return ("OPEN.md" if _park(top / "OPEN.md", rows) else None), None


def _parked_said(written: str | None, missed: str | None, rows: list[str]) -> str:
    """What `_park_act` did, said: the register that holds the lines, and where a product's
    register had no `# §3` that the join now writes the root too."""
    name = lambda rel: "the root's OPEN.md" if rel == "OPEN.md" else rel
    lines = "\n".join(f"  {x}" for x in rows)
    if written and missed:
        return (f"Parked at the end of `# §3` in the root's OPEN.md, since {missed} has no "
                "level-one heading that starts with `# §3`, or is not there: the join now writes "
                f"the root too. To keep it off the root, give {missed} its `# §3` and move the "
                f"lines there, with a correction a whole pass reads.\n{lines}")
    if written:
        return f"Parked at the end of `# §3` in {name(written)}:\n{lines}"
    return ("No parking line: " + (f"neither {missed} nor the root's OPEN.md has a" if missed
                                   else "the root's OPEN.md has no")
            + " level-one heading that starts with `# §3`, or the file is not there. Say there "
            "that the act was taken off, with a correction a whole pass reads.")


def _back(tree: Path, start: str) -> None:
    """The copy back at `start`, clean, after a revert that did not go: nothing was committed,
    and it held no change before."""
    git(tree, "revert", "--abort", check=False)
    if git(tree, "rev-parse", "HEAD").stdout.strip() != start or \
            git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        git(tree, "reset", "-q", "--hard", start, check=False)
    git(tree, "revert", "--quit", check=False)


def _join_drop(p: Project, who: str, ids: list[str], which: int | None = None) -> int:
    """`join --drop-act <ID>`, from `v.PARTIAL_LANDING_SINCE`: an act of the join taken off, its
    cascade and the commits of corrections that name it, read on the join's line, reverted from
    the most recent in one commit, `join: the removal of <A>[, <B>]`, a `reverts:` line for each,
    with the parking line, `- <ID>: taken off ricongiungimento-<n> after its review, to take up
    again.`, at the end of `# §3` of the register of the one product the commits taken off
    write, `products/<p>/OPEN.md`, else of the root's `OPEN.md` (`_park_act`), and the views. An
    act sharing a commit with another is taken off only with it: that one named too, the command
    stops before touching anything and gives the line that names them all; a commit shared with
    a thread goes with the act, and the thread is said. A revert that conflicts is put back, and
    the act stays: it never settles a conflict. Local: no fetch, no push."""
    branch, tree = _join_local(p, "--drop-act", which, who)
    wanted = sorted({i.strip() for i in ids if i and i.strip()})
    threads_named = [i for i in wanted if i.startswith(p.prefix)]
    if threads_named:
        v.refuse(f"{', '.join(threads_named)}: a thread, not an act. `--drop-act` takes off an act "
                 "of the join, its cascade and its corrections; a thread already merged is left "
                 f"out with {_leave_out(p, branch, threads_named, who)}.")
    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse(f"{tree} has changes not committed: `join{_jflag(p, branch)} --corrections "
                 f"--who \"{who}\"` commits them first, by owner, and the act is then taken off "
                 "with its own.")
    line = B.join_line(p.root, branch, p.base)
    owners, removed, on_line = _join_owners(p, line, branch)
    mine = {c: owners[c] for c in line.commits if c in on_line and c in owners}
    gone = [i for i in wanted if i in removed]
    if gone:
        v.refuse(f"{', '.join(gone)}: taken off already on {branch}, by a `{REMOVAL}...` commit.")
    missing = [i for i in wanted if not any(i in o for o in mine.values())]
    if missing:
        v.refuse(f"no commit of {', '.join(missing)} on {branch}: no cascade, `{CASCADE}<ID>`, "
                 "and no commit of corrections naming it. An act with no cascade of its own is "
                 "taken at the acts of decision, and is left by not taking it there. `renumber` "
                 "rewrites neither the subjects of the cascades nor the `corrects:` lines: an act "
                 "renumbered is named as its commits name it.")
    acts = set(wanted)
    while True:
        more = {o for o_ in mine.values() if o_ & acts for o in o_
                if not o.startswith(p.prefix)} - acts
        if not more:
            break
        acts |= more
    subject = lambda c: line.graph[c][2].partition("\n")[0]
    if acts != set(wanted):
        say(f"Not taken off: an act is taken off only with every act it shares a commit with -- "
            f"dividing a commit would be a correction -- and these commits of {branch} are shared "
            "with an act not named:")
        for c, o_ in mine.items():
            if o_ & acts and {o for o in o_ if not o.startswith(p.prefix)} - set(wanted):
                say(f"  - {c[:12]} {subject(c)}: {', '.join(sorted(o_))}")
        say(f"Nothing was changed. To take them all off: `join "
            + " ".join(f"--drop-act {a}" for a in sorted(acts)) + f" --who \"{who}\"`.")
        return 1
    every = set(line.commits)
    order = {c: n for n, c in enumerate(git(tree, "rev-list", "--topo-order", "HEAD",
                                            f"^{p.base}").stdout.split())}
    commits = sorted((c for c, o_ in mine.items() if o_ & acts), key=lambda c: order.get(c, 0))
    threads = sorted({o for c in commits for o in mine[c] if o.startswith(p.prefix)})
    clash = sorted({path for c in commits for path in (
        os.fsdecode(x) for x in _raw(tree, "diff", "--name-only", "-z", *DIFF_PLAIN,
                                     "--diff-filter=DM", f"{c}^", c).stdout.split(b"\0") if x)
        if ((tree / path).exists() or (tree / path).is_symlink())
        and git(tree, "cat-file", "-e", f"HEAD:{path}", check=False).returncode})
    if clash:
        v.refuse(f"taking {', '.join(sorted(acts))} off writes {', '.join(clash)} back, and in "
                 f"{tree} a file nobody added is there: move it away first. Nothing was changed.")
    start = git(tree, "rev-parse", "HEAD").stdout.strip()
    untracked = lambda: {os.fsdecode(x) for x in _raw(tree, "ls-files", "--others",
                                                      "--exclude-standard", "-z").stdout.split(b"\0")
                         if x}
    stray = untracked()
    r = git(tree, "-c", "rerere.enabled=false", "revert", "--no-commit", *commits, check=False)
    if r.returncode:
        conflicted = sorted({os.fsdecode(row.split(b"\t", 1)[1]) for row in
                             _raw(tree, "ls-files", "-u", "-z").stdout.split(b"\0")
                             if b"\t" in row})
        said = (r.stderr or r.stdout).strip().splitlines()
        _back(tree, start)
        first = commits[-1]
        say(f"Not taken off: reverting {', '.join(sorted(acts))} "
            + (f"conflicts in {', '.join(conflicted)}." if conflicted else
               f"stopped: {said[-1] if said else 'git said nothing'}."))
        for path in conflicted:
            later = [row.partition("\x00") for row in git(
                tree, "--literal-pathspecs", "log", "--format=%H%x00%s", f"{first}..{start}",
                "--", path, check=False).stdout.splitlines()]
            later = [(c, s) for c, _, s in later if c in every and c not in commits]
            say(f"  {path}, written after the first cascade by: "
                + ("; ".join(f"{c[:12]} {s}" for c, s in later) or "no commit of the line"))
        say(f"{', '.join(sorted(acts))} {'stays' if len(acts) == 1 else 'stay'}: "
            "`join --drop-act` settles no conflict. Where a commit named above is an act's, take "
            "that act off too, named together; with a pass of the review left, revert by hand, "
            "from the latest, " + ", ".join(c[:12] for c in commits) + ", the lines it resolves "
            "a correction -- a removal no command reads: the meeting cards still count it, the "
            "parking line is yours to write, and it is not named to `join --drop-act` again --; "
            f"or abandon the join, `join{_jflag(p, branch)} --abandon`. "
            f"{branch} is where it was, the copy clean.")
        return 1
    rows = [f"- {a}: taken off {branch[len(p.prefix):]} after its review, to take up again."
            for a in sorted(acts)]
    where = B.prefix(p.root)
    root = tree / where if where else tree
    try:
        written, missed = _park_act(p, root, commits, rows)
        if written:
            git(tree, "add", "--", f"{where}{written}")
        _regenerate(root)
        git(tree, "commit", "-q", "-m", f"{REMOVAL}{', '.join(sorted(acts))}\n\n"
            + "".join(f"{REVERTS}{c}\n" for c in commits))
    except (SystemExit, Exception):
        _back(tree, start)
        left = sorted(untracked() - stray)
        if left:
            say(f"Left in {tree} by this run, tracked by nobody: {', '.join(left)} -- what the "
                "views began to write; remove them before running it again.")
        raise
    sha = git(tree, "rev-parse", "HEAD").stdout.strip()
    say(f"Taken off on {branch}, in one commit, {sha[:12]} `{REMOVAL}{', '.join(sorted(acts))}`: "
        f"reverted, from the most recent:")
    for c in commits:
        say(f"  - {c[:12]} {subject(c)}")
    if threads:
        # A commit `join --effects` wrote is the thread's effects (4.22.0); a correction else.
        bodies = [line.graph[c][2] for c in commits]
        kind = ("an effect" if any(_effect_owners(p, b.partition("\n")[0], b) & set(threads)
                                   for b in bodies) else "a correction")
        say(f"Among them {kind} of {', '.join(threads)} too: the whole pass "
            "reads its text "
            "again.")
    say(_parked_said(written, missed, rows))
    say(f"Nothing pushed, `join{_jflag(p, branch)} --finish` pushes. Now a whole pass of the "
        "review: the diff of the "
        "whole join, with the inputs of the first pass, the rehearsal and the meetings' cards "
        "made again (`meetings`), which no longer count it.")
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# the effects written by the script (`v.EFFECT_TEXT_SINCE`)
#
# FROM 4.22.0 PINNED ON THE JOIN'S BRANCH, `join --effects` WRITES THE EFFECTS, and the agent no
# longer rewrites a document from them: each effect with its text, byte for byte
# (`effects.outcome`), on the texts of the join's copy, in one commit for each thread,
# `join: the effects of <thread>`, whose `effect:` lines name each effect it applied, so that
# `_join_owners` gives it to the thread -- `join --drop` and `--from --without` leave it out with
# the thread, `join --corrections` gives the corrections of its lines to the thread, and a
# thread that comes back at a later join applies its effects once --; an effect waiting on an act
# of decision this join means to take -- its `DEC` proposed on the join's branch, and not taken
# off -- in a commit of the cascade of that act, `join: the cascade of <DEC>`, which `--drop-act`
# takes off with it; the effects waiting from an earlier join, in `_in-attesa/`, of the areas
# this join holds, in a commit `join: the effects of in-attesa`. An effect whose condition holds
# only because a thread of this join brings the merge request of its change belongs to that
# thread too, a `with:` line, so that the join left without it leaves the effect out. What it
# settles without writing is said too, `effect-left:`: a row of a table described, written by
# whoever runs the join, and an effect not taken, in the commit of the one taken in its place.
# `--finish` reads these lines, and keeps waiting, in `_in-attesa/<area>/effetti.md`, every
# effect of the join neither applied nor settled: its condition does not hold, or the act it
# waited on was taken off.
EFFECTS_COMMIT = "join: the effects of "
EFFECT_LINE, EFFECT_LEFT, EFFECT_WITH = "effect: ", "effect-left: ", "with: "


def _effect_rows(body: str, mark: str) -> list[tuple[str, str]]:
    """The `effect:` or `effect-left:` lines of a message, each `(source, target)`: the target is
    the rest of the line, since an anchor may hold a space, as a term of a glossary does."""
    out = []
    for row in body.splitlines():
        if row.startswith(mark):
            source, _, target = row[len(mark):].strip().partition(" ")
            if source and target.strip():
                out.append((source, target.strip()))
    return out


def _effect_owners(p: Project, subject: str, body: str) -> set[str]:
    """The threads a commit `join --effects` made belongs to: the one its subject names, those
    whose effects it applied, and those its `with:` lines name. An act's cascade is its act's
    too (`_join_owners`)."""
    out = {s for s, _ in _effect_rows(body, EFFECT_LINE) if s.startswith(p.prefix)}
    out |= {row[len(EFFECT_WITH):].strip() for row in body.splitlines()
            if row.startswith(EFFECT_WITH) and row[len(EFFECT_WITH):].strip()}
    if subject.startswith(EFFECTS_COMMIT):
        named = subject[len(EFFECTS_COMMIT):].strip()
        if named.startswith(p.prefix):
            out.add(named)
    return out


def _effects_settled(p: Project, line, since: str | None = None) -> Counter:
    """What the commits of the join's line say they settled, each `(source, target)` counted as
    many times as it is said: applied, `effect:`, or settled otherwise, `effect-left:`. A commit a
    removal reverted -- `join --drop-act` -- says nothing, nor the cascade of an act taken off,
    read by its name as `_join_owners` reads it, so that a join resumed, whose commits are picked
    again with new names, reads the same. With `since`, a signature of `--finish` that wrote
    `_in-attesa/` (4.22.0, after the gate G-E1), only the commits after it: it wrote there what
    was not settled, and what was settled before it -- `in-attesa` once, the same key as one of
    a thread it moved there -- settles nothing since."""
    reverted: set[str] = set()
    for c in line.commits:
        parents, _, body = line.graph[c]
        if len(parents) == 1 and body.partition("\n")[0].startswith(REMOVAL):
            reverted |= {x[len(REVERTS):].strip() for x in body.splitlines()
                         if x.startswith(REVERTS)}
    removed = _removed_acts(line)
    out: Counter = Counter()
    after = set(line.commits[:line.commits.index(since)]) if since else None
    for c in line.commits:
        parents, _, body = line.graph[c]
        subject = body.partition("\n")[0]
        if (after is not None and c not in after) or len(parents) != 1 or c in reverted or not (
                subject.startswith(EFFECTS_COMMIT) or subject.startswith(CASCADE)):
            continue
        if subject.startswith(CASCADE) and subject[len(CASCADE):].strip() in removed:
            continue
        out.update(_effect_rows(body, EFFECT_LINE))
        out.update(_effect_rows(body, EFFECT_LEFT))
    return out


def _unsettled(effects: list[tuple[str, "E.Effect"]], settled: Counter) -> list:
    """`effects`, each `(source, effect)`, without those `settled` counts, the first ones first: by
    `Effect.key`, its target and, for a passage, its `Prima`, so that of the passages one thread
    writes on one document, the one written and the one waiting are told apart."""
    left = Counter(settled)
    out = []
    for source, e in effects:
        if left[(source, e.key)] > 0:
            left[(source, e.key)] -= 1
            continue
        out.append((source, e))
    return out


def _last_text(tree: Path, rel: str) -> str | None:
    """A file of the join's line as the line last held it: at HEAD, or, taken off since -- the
    threads' folders by `--finish` --, just before the commit that took it off."""
    shown = git(tree, "show", f"HEAD:{rel}", check=False)
    if shown.returncode == 0:
        return shown.stdout
    last = git(tree, "log", "-1", "--format=%H", "HEAD", "--", rel, check=False).stdout.strip()
    if not last:
        return None
    shown = git(tree, "show", f"{last}^:{rel}", check=False)
    return shown.stdout if shown.returncode == 0 else None


def _pending_moved(tree: Path, line: "B.JoinLine", base: str, folder: str) -> str | None:
    """The last signature of `--finish` on the join's line that wrote `_in-attesa/` -- with what
    the threads it merged left waiting and was not settled; a join finished merges no more --, or
    None (4.22.0, after the gate G-E1)."""
    signed = set(line.signed)
    touched = git(tree, "log", "--first-parent", "--format=%H", f"{base}..HEAD", "--", folder,
                  check=False).stdout.split()
    sigs = [c for c in touched if c in signed]
    return sigs[0] if sigs else None


class _Effects:
    """The effects of the open join, read once for `--effects` and `--finish`: those of each
    thread it merged, from the thread's file as the join's line holds it -- rewritten there by a
    correction, it is the correction that counts --, in the order of the merges, and those
    waiting in `_in-attesa/` of the areas the join holds, first, from the join's line too -- once
    a `--finish` wrote there what the threads it had merged left waiting, read there and not again
    from their files (`_pending_moved`) --; what the line settled already; and whether each
    condition holds, and how."""

    def __init__(self, p: Project, join, branch: str, tree: Path):
        self.p, self.branch, self.tree = p, branch, tree
        self.where = B.prefix(p.root)
        self.line = B.join_line(p.root, branch, p.base)
        self.removed = _removed_acts(self.line)
        self.problems: list[str] = []
        self.table = config_area(p)
        main_arts = p.view(p.base).arts
        join_arts = p.view(branch).arts
        self.side = B.side_at(p.root, branch, join_arts)
        self.living = {a.rel.replace("\\", "/") for a in join_arts
                       if a.meta.get("lifecycle") == "living"}
        acts = lambda arts: {str(a.id): a for a in arts
                             if a.type in E.ACT_TYPES and isinstance(a.id, str)}
        mains, joins = acts(main_arts), acts(join_arts)
        self.on_main = {i: str(a.meta.get("status")) for i, a in mains.items()}
        self.on_join = {i: str(a.meta.get("status")) for i, a in joins.items()}
        # The acts the join brings (4.22.0, after the gate G-E1): a `DEC`, a `CHG`, an `ICG` its
        # line has and the main line has not, or has otherwise -- proposed by one of its threads,
        # accepted or approved at the join. An effect with no `Quando` whose `Da` names one waits
        # for it (`implied`), and one waiting for an act holds where the join brings it.
        self.brought = {i for i, a in joins.items()
                        if i not in mains or mains[i].meta != a.meta or mains[i].body != a.body}
        self.tips = dict(self.line.joined())
        self.requests = {T.bare(r[1]): r[0] for r in self.line.merge_requests()}
        self.holds_area = join.holds
        # Waiting from earlier joins, of the areas this join holds -- no other join writes them
        # while it holds the lock --, as the join's line holds them: from 4.22.0, after the gate
        # G-E1, one corrected at the join by `--corrections`, or taken off, counts, as a thread's
        # does, and one that stops is settled there, before `--finish` and after it. Before, read
        # from the main line.
        self.waiting: list[tuple[str, E.Effect]] = []
        self.files: dict[str, list[str]] = {}        # a file of `_in-attesa/` -> its lines
        moved = _pending_moved(tree, self.line, p.base, f"{self.where}{E.PENDING}")
        self.settled = _effects_settled(p, self.line, moved)
        listed = git(tree, "ls-tree", "-r", "--name-only", "--full-tree", "HEAD", "--",
                     f"{self.where}{E.PENDING}", check=False).stdout.split("\n")
        for path in sorted(x for x in listed if x.endswith(f"/{E.EFFECTS}")):
            rel = path[len(self.where):]
            if not join.holds(B.pending_area(rel)):
                continue
            text = git(tree, "show", f"HEAD:{path}").stdout
            found, unread = E.read(text)
            self.problems += [f"{rel} line {n}: {why}" for n, why in unread]
            self.files[rel] = text.splitlines()
            self.waiting += [(E.WAITING, e) for e in found]
            # Rewritten at this join -- not as the main line kept it, or as the last `--finish`
            # wrote it --: read against the join's copy, not held to its `Visto` (`fresh`).
            kept = git(tree, "show", f"{moved or p.base}:{path}", check=False)
            mine = {_writes(x) for x in E.read(kept.stdout)[0]} if kept.returncode == 0 else set()
            for e in found:
                e.home = rel
                e.fresh = _writes(e) not in mine
        self.threads: list[tuple[str, E.Effect]] = []
        self.texts: dict[str, list[str]] = {}         # a thread's file -> its lines
        # Once a `--finish` wrote `_in-attesa/`, what the threads did not settle waits there --
        # that `--finish` refused the rest, and a join finished merges no more threads --, and is
        # read there: a second `--finish` keeps it once, and a correction of it since counts.
        for name, _ in ([] if moved else reversed(self.line.joined())):
            rel = f"{E_THREADS}/{name[len(p.prefix):]}/{E.EFFECTS}"
            text = _last_text(tree, f"{self.where}{rel}")
            if text is None:
                continue
            found, unread = E.read(text)
            self.problems += [f"{rel} line {n}: {why}" for n, why in unread]
            self.texts[rel] = text.splitlines()
            # An effect whose text was written or rewritten at the join, by a correction, is not
            # its thread's as the join merged it: read against the join's copy, not held to what
            # the thread read (`Effect.fresh`). By what it writes -- where, how, `Prima`,
            # `Testo`, `Campi` --: a `Quando` or a `Perché` added at the join leaves it its
            # thread's, held as before.
            own = git(p.root, "show", f"{self.tips.get(name, name)}:{self.where}{rel}", check=False)
            mine = {_writes(x) for x in E.read(own.stdout)[0]} if own.returncode == 0 else set()
            for e in found:
                e.home = rel
                e.fresh = _writes(e) not in mine
            self.threads += [(name, e) for e in found]

    def implied(self, e: "E.Effect") -> list[str]:
        """The acts an effect with no `Quando` waits for: those its `Da` names that the join brings
        and the main line has not taken -- one taken off by `--drop-act` among them, so that its
        effects wait with it rather than stay written. One is its condition; two stop it
        (`effects.CONDITION`), and `--finish` asks which."""
        if e.condition is not None:
            return []
        return [a for a in E.acts_named(e)
                if a in self.brought
                and E.standing(("act", a), self.on_main.get(a)) != E.HOLDS]

    def how(self, e: "E.Effect") -> tuple[str, str | None] | None:
        """How an effect's condition holds: `("always", None)` with none; `("main", None)`, on the
        main line already -- the change `implemented` or `verified` for its merge; for an act, the
        decision or the classification `accepted`, the change `approved` or after --;
        `("request", <thread>)`, the merge request of its change brought by that thread of this
        join; `("act", <ID>)`, an act the join brings, in a state its record may take there -- a
        `DEC` or an `ICG` proposed or accepted, a `CHG` in draft, approved or after --, and not
        taken off, so meant at this join; None, it does not hold. With no `Quando`, the act its
        `Da` implies (`implied`); two, None."""
        cond = e.condition
        if cond is None:
            acts = self.implied(e)
            if not acts:
                return ("always", None)
            if len(acts) > 1:
                return None
            cond = ("act", acts[0])
        ident = T.bare(cond[1])
        if cond[0] == "merge" and ident in self.requests:
            return ("request", self.requests[ident])
        if E.standing(cond, self.on_main.get(ident)) == E.HOLDS:
            return ("main", None)
        if cond[0] == "merge":
            return None
        if ident not in self.removed and ident in self.brought \
                and self.on_join.get(ident) in E.MEANT.get(E.family(ident), ()):
            return ("act", ident)
        return None

    def dead(self, e: "E.Effect") -> str | None:
        """Why an effect's condition can no longer hold, or None: its change withdrawn or rolled
        back, its decision or its classification superseded, on the main line (`EFF005`)."""
        cond = e.condition
        if cond is None:
            return None
        ident = T.bare(cond[1])
        state = self.on_main.get(ident)
        return f"{ident} is `{state}`" if E.standing(cond, state) == E.DEAD else None

    def seen(self, effects: list[tuple[str, "E.Effect"]]) -> dict[str, dict[str, str]]:
        """What each thread read of the documents its `sostituisce` and `toglie` on an anchor write
        over (`effects.behind`): each at the thread's head as the join merged it -- the main line
        where the thread last left it, with what the thread wrote there itself, a new entry, a
        state, a parking line, which `sync` would not take away. An effect waiting from an
        earlier join has none -- what its thread read is not kept --, nor one rewritten at the
        join (`Effect.fresh`)."""
        out: dict[str, dict[str, str]] = {}
        for source, e in effects:
            if source == E.WAITING or source not in self.tips or e.fresh or e.before is not None \
                    or e.kind not in (E.REPLACE, E.REMOVE) or not e.anchor:
                continue
            docs = out.setdefault(source, {})
            if e.path not in docs:
                shown = git(self.p.root, "show", f"{self.tips[source]}:{self.where}{e.path}",
                            check=False)
                if shown.returncode == 0:
                    docs[e.path] = shown.stdout
        return out

    def file_of(self, e: "E.Effect") -> str | None:
        """The file of `_in-attesa/` an effect of the join waits in: of the area of its document's
        own folder -- a product's, the platform's --, else the root's, else its first area, as the
        main line's table reads it (`B.pending_folder`)."""
        areas = B.path_areas(e.path, self.side, config=self.table)
        parts = e.path.split("/")
        own = (B.AREA_PRODUCT + parts[1] if len(parts) >= 3 and parts[0] == "products" else
               B.AREA_PLATFORM if parts[0] == "platform" else B.AREA_ROOT)
        area = own if own in areas else (B.AREA_ROOT if B.AREA_ROOT in areas else
                                         sorted(a for a in areas if a != B.AREA_ALL)[0]
                                         if areas - {B.AREA_ALL} else B.AREA_ALL)
        folder = B.pending_folder(area)
        return f"{folder}/{E.EFFECTS}" if folder else None

    def seen_as(self, source: str, e: "E.Effect") -> str | None:
        """What `--finish` writes as `Visto` beside a `sostituisce` or a `toglie` on an anchor it
        keeps waiting (4.22.0, after the gate G-E1): the fingerprint of what the anchor held as it
        was read -- at the thread's head as the join merged it, on the join's copy where it was
        rewritten here --; None for another effect, and for one waiting from before and not
        rewritten here, which keeps its own, or none."""
        if e.before is not None or e.kind not in (E.REPLACE, E.REMOVE) or not e.anchor \
                or (source == E.WAITING and not e.fresh):
            return None
        rev = "HEAD" if e.fresh else self.tips.get(source, source)
        shown = git(self.tree, "show", f"{rev}:{self.where}{e.path}", check=False)
        return E.fingerprint(shown.stdout, e) if shown.returncode == 0 else None

    def raw(self, e: "E.Effect") -> list[str]:
        """The lines an effect is written in, in the file it was read from, word for word."""
        lines = (self.files.get(e.home) or self.texts.get(e.home) or [])
        return lines[e.line - 1:e.end]


def _writes(e: "E.Effect") -> tuple:
    """What an effect writes, for whether it was rewritten at the join (`Effect.fresh`)."""
    return (e.target, e.kind, e.before, e.text, e.fields)


def _implied_when(found: "_Effects", e: "E.Effect") -> str:
    """The `Quando` the act an effect's `Da` implies would be (`_Effects.implied`)."""
    acts = found.implied(e)
    return f"dopo l'atto su {acts[0]}" if acts else ""


def _with_when(raw: list[str], when: str) -> list[str]:
    """The lines of an effect with `- Quando: <when>`, after its `Tipo`, else under its heading: a
    line of its own, at the top level, which no fenced block holds and no line continues -- `Da`
    and `Tipo` are one line each; a line indented under `Diventa vero` or `Perché` continues it."""
    at = next((n + 1 for n, x in enumerate(raw) if x.startswith("- Tipo:")), 1)
    return raw[:at] + [f"- Quando: {when}"] + raw[at:]


def _with_seen(raw: list[str], seen_as: str) -> list[str]:
    """The lines of an effect with `- Visto: <seen_as>` (`effects.fingerprint`) in place of the
    one it has, else after its `Tipo`, as `_with_when` places its `Quando`."""
    rows = [x for x in raw if not x.startswith("- Visto:")]
    at = next((n + 1 for n, x in enumerate(rows) if x.startswith("- Tipo:")), 1)
    return rows[:at] + [f"- Visto: {seen_as}"] + rows[at:]


def _said_effect(source: str, e: "E.Effect") -> list[str]:
    """An effect as `--effects` shows it at a stop: its source, what it does, and its text."""
    rows = [f"  {source}: `{e.target}`, {e.home}:{e.line}"
            + (f", {e.kind}" if e.kind else ", described")
            + (f", when `{e.when}`" if e.when else "")]
    if e.before is not None:
        rows += [f"    | (Prima) {x}" for x in e.before.rstrip("\n").split("\n")]
    if e.text is not None:
        rows += [f"    | {x}" for x in e.text.rstrip("\n").split("\n")]
    if e.fields is not None:
        rows += [f"    | (Campi) {x}" for x in e.fields.rstrip("\n").split("\n")]
    if e.becomes:
        rows.append(f"    Diventa vero: {e.becomes}")
    return rows


def _join_effects(p: Project, who: str, which: int | None, takes: list[str]) -> int:
    """`join --effects [--take <target>=<source>]`, from `v.EFFECT_TEXT_SINCE` pinned on the join's
    branch: the effects of the open join written in its copy, by the script, in the commits above
    (`_Effects`, `effects.outcome`). Nothing is written where something stops it: two sources on
    what meets -- anchors by name, the whole document and a section of it among them, a passage
    by its lines --; an anchor, or a passage, not there; a `sostituisce` or a `toglie` on an anchor
    changed after its thread read it (`_Effects.seen`); two acts a `Da` names with no `Quando`; an
    effect described, but on `RSK` and `STACK`; a text that cannot go where it is anchored; an
    effect that does not read. An effect whose condition does not hold waits, and `--finish` keeps
    it. Applied in the order of the commits they go in. Run again, it writes what is left: what
    the line settled is not written twice. Local: no fetch, no push."""
    join = _the_join(p, which, "--effects", who)
    branch, tree = _join_local(p, "--effects", which, who)
    J = _jflag(p, branch)
    if not v.rules_hold(B.project_at(p.root, branch), v.EFFECT_TEXT_SINCE):
        v.refuse(f"`join --effects` is of {v.EFFECT_TEXT_SINCE} pinned on the join's branch, which "
                 f"pins {B.project_at(p.root, branch).get('framework_version')}: adopt it first, at "
                 "a join. Below it the living documents are rewritten from the effects by whoever "
                 "runs the join (`contribute`, the join).")
    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse(f"{tree} has changes not committed: `join{J} --corrections --who \"{who}\"` "
                 "commits them first -- an effect rewritten in its thread's file goes to that "
                 "thread --, then `join --effects` again. Nothing was written.")
    take: dict[str, str] = {}
    for given in takes or []:
        target, sep, source = given.rpartition("=")
        source = source.strip()
        if not sep or not target.strip() or not source:
            v.refuse(f"`--take {given}`: `--take <target>=<source>`, the target as an effect names "
                     f"it, `<path>#<anchor>` or `<path>`, and the thread taken there, or "
                     f"`{E.WAITING}`. Nothing was written.")
        if source != E.WAITING and not source.startswith(p.prefix):
            source = p.prefix + source
        take[target.strip()] = source
    found = _Effects(p, join, branch, tree)
    if found.problems:
        say(f"Not written: effects that do not read (`EFF001`) -- in a thread's file, a correction "
            f"of that thread (`join{J} --corrections`); in `{E.PENDING}/`, a text of the join:")
        for x in found.problems[:20]:
            say(f"  - {x}")
        return 1
    every = _unsettled(found.waiting + found.threads, found.settled)
    if not every and not take:
        say(f"Nothing to write on {branch}: every effect of the join is written or settled "
            "already.")
        return 0
    # The waiting ones whose document is outside the areas this join holds wait for a join that
    # holds them; and whose condition can no longer hold, are said and wait.
    outside, dead, ours = [], [], []
    for source, e in every:
        areas = B.path_areas(e.path, found.side, config=found.table)
        if source == E.WAITING and not all(join.holds(a) for a in areas):
            outside.append((e, areas))
        elif source == E.WAITING and found.dead(e):
            dead.append((e, found.dead(e)))
        else:
            ours.append((source, e))
    texts = {}
    for path in sorted({e.path for _, e in ours}):
        if path in found.living:
            data = (tree / found.where / path).read_bytes() if found.where else \
                (tree / path).read_bytes()
            texts[path] = data.decode("utf-8")

    def commit_of(source: str, e: "E.Effect") -> tuple:
        # The commit an effect goes in: its act's cascade, else its thread's, with the threads
        # of the merge requests it waited on.
        how = found.how(e)
        if how and how[0] == "act":
            return ("act", how[1], frozenset())
        withs = frozenset({how[1]}) if how and how[0] == "request" and how[1] != source \
            else frozenset()
        return ("effects", source, withs)
    # Applied in the order the commits write them, each commit's in the order they came: the
    # passages of one thread on one document that go in two commits -- one in an act's cascade
    # -- are written together as they are commit by commit, and one that rests on a passage
    # written after it stops (`ABSENT`) rather than at the commits.
    first: dict[tuple, int] = {}
    for n, (source, e) in enumerate(ours):
        first.setdefault(commit_of(source, e), n)
    ours = sorted(ours, key=lambda x: first[commit_of(*x)])
    done = E.outcome(texts, ours, holds=lambda e: found.how(e) is not None, take=take,
                     seen=found.seen(ours), implied=found.implied)
    if done.stops:
        say(f"Not written on {branch}: {len(done.stops)} stop{'s' if len(done.stops) > 1 else ''}, "
            "and nothing is written until every one is settled.")
        by_target = {}
        for source, e in ours:
            by_target.setdefault(e.target, []).append((source, e))
        for s in done.stops:
            say(f"- {s.kind}: {s.why}")
            if s.kind == E.MEETING:
                for t in s.targets:
                    for source, e in by_target.get(t, []):
                        for row in _said_effect(source, e):
                            say(row)
        say(f"Then `join{J} --effects --who \"{who}\"` again, with each `--take` it needs.")
        return 1
    # One commit for each thread, act or set of owners, in the order their first effect came.
    groups: dict[tuple, dict] = {}

    def group(key: tuple) -> dict:
        return groups.setdefault(key, {"apply": [], "applied": [], "left": []})
    for source, e in done.applied:
        g = group(commit_of(source, e))
        g["apply"].append((source, e))
        g["applied"].append(f"{EFFECT_LINE}{source} {e.key}")
    for source, e, why, chosen in done.left:
        # One not taken goes in the commit of the effect taken in its place (4.22.0, after the
        # gate G-E1): the cascade of an act taken off takes the choice off too, and the two meet
        # again at the next `--effects`. Else, its source's or the source chosen's.
        taker = done.taken_by.get(id(e))
        if taker is not None and any(x is taker[1] for _, x in done.applied):
            g = group(commit_of(*taker))
        else:
            g = group(("effects", chosen or source, frozenset()))
        g["left"].append(f"{EFFECT_LEFT}{source} {e.key}")
    start = git(tree, "rev-parse", "HEAD").stdout.strip()
    current = dict(texts)
    views: set[str] = set()      # living documents a regeneration rewrote: the root's `OPEN.md`
    made: list[tuple[str, str, int, int]] = []
    try:
        for (kind, name, withs), g in groups.items():
            if g["apply"]:
                step = E.outcome(current, g["apply"])
                if step.stops:
                    raise RuntimeError("; ".join(s.why for s in step.stops))
                metadata = False
                for path, text in step.texts.items():
                    if text != current.get(path):
                        target = (tree / found.where / path) if found.where else tree / path
                        target.write_bytes(text.encode("utf-8"))
                        git(tree, "--literal-pathspecs", "add", "--", f"{found.where}{path}")
                        # A `.yaml` is all front matter (`effects.front_matter`).
                        metadata = metadata or \
                            E.front_matter(text) != E.front_matter(current.get(path) or "")
                current = dict(step.texts)
                # The views in the same commit, as a merge of the join has them: taken off with
                # the effects of a thread left out, they come back as they were. Run as for a
                # merge, by the validator on the join's copy, its branch checked out. Only where
                # an effect changed a front matter or a `.yaml` -- `Campi`, a passage there --:
                # the views read the metadata of a living document and never its body.
                if metadata:
                    at = tree / found.where if found.where else tree
                    # What it rewrote of a living document -- the union at the root's `OPEN.md`
                    # -- is what a later commit of this run writes on, not the text before it.
                    for rel in _regenerate(at):
                        if rel in current:
                            current[rel] = (at / rel).read_bytes().decode("utf-8")
                            views.add(rel)
            subject = f"{CASCADE}{name}" if kind == "act" else f"{EFFECTS_COMMIT}{name}"
            body = "\n".join(g["applied"] + g["left"] + [f"{EFFECT_WITH}{w}" for w in sorted(withs)])
            git(tree, "commit", "-q", "--allow-empty", "-m", f"{subject}\n\n{body}\n")
            made.append((git(tree, "rev-parse", "HEAD").stdout.strip(), subject,
                         len(g["applied"]), len(g["left"])))
        if any(current.get(k) != done.texts.get(k) for k in set(current) | set(done.texts)
               if k not in views):
            raise RuntimeError("the effects written commit by commit are not what they are "
                               "written together: one depends on the order of another")
    except (SystemExit, Exception) as e:
        git(tree, "reset", "-q", "--hard", start, check=False)
        why = "" if isinstance(e, SystemExit) else f" ({str(e)[-300:]})"
        v.refuse(f"the effects could not be committed{why}: {branch} is back at {start[:12]}, "
                 "nothing written. Say it to whoever keeps the framework.")
    say(f"Written on {branch}, in {tree} -- nothing pushed, `join{J} --finish` pushes:"
        if made else f"Nothing written on {branch}: no effect of the join holds now.")
    for sha, subject, applied, left in made:
        say(f"  {sha[:12]} {subject}: {applied} written"
            + (f", {left} settled without writing" if left else ""))
    rows = E.rows_left(texts, done.left)
    if rows:
        say("Described on `RSK` or `STACK`, for you to write now as before -- a risk with the row "
            "of its `§events` from its `Perché:` (`contribute`, the join):")
        for source, e, chosen in rows:
            say(f"  - {e.target} ({source}): {e.becomes}"
                + (f" -- not taken, `--take` chose {chosen} there: to write with it, or to leave"
                   if chosen else ""))
    if done.waiting:
        say("Waiting for their condition, kept by `--finish` in `_in-attesa/`:")
        for source, e in done.waiting:
            say(f"  - {e.target} ({source}): `{e.when or _implied_when(found, e)}`")
    if outside:
        say("Waiting from an earlier join, on a document outside the areas this join holds: they "
            "wait for a join that holds them -- " + "; ".join(
                f"{e.target} ({', '.join(sorted(a))})" for e, a in outside) + ".")
    if dead:
        say(f"Waiting in `{E.PENDING}/`, and their condition can no longer hold (`EFF005`): take "
            "each off, or rewrite it, in its file, on the person's yes, committed by "
            f"`join{J} --corrections` -- " + "; ".join(
                f"{e.target}, {why}" for e, why in dead) + ".")
    say("Now read each effect written against the main line as it is, and say to the person "
        "those overtaken -- a reservation fallen, a fact changed after the thread --: corrected "
        "or confirmed, never rewritten by you.")
    return 0


def _effects_kept(p: Project, join, branch: str, tree: Path) -> tuple[dict[str, str | None], list]:
    """What `--finish` keeps waiting, from `v.EFFECT_TEXT_SINCE` pinned on the join's branch: each
    file of `_in-attesa/` of the areas the join holds, written whole -- None, taken off: nothing
    waits there --, the effects waiting from the main line the join did not settle and those of its
    threads it did not, in their files (`_Effects.file_of`), each word for word as it was written
    -- one waiting for the act its `Da` implies with that `Quando` written --; and what waits,
    `(source, effect)`. Read from the commit messages of the join's line, its `_in-attesa/` and the
    threads' files as the line last held them (`_Effects`, `_last_text`), so that a second
    `--finish` keeps the same, and what was corrected in `_in-attesa/` after the first. Refused
    before anything is signed: an effect that does not read; an effect of a thread whose condition holds and that
    `join --effects` did not write or settle -- it never ran, or ran before a correction --, which
    would come back at the next join and be written twice, and from 4.22.0 one waiting from an
    earlier join whose condition holds now, on a document whose areas the join holds -- its act
    taken after `--effects` ran --, which would land a join after its act; one whose `Da` implies
    two acts; and one to keep in an area the join does not hold."""
    found = _Effects(p, join, branch, tree)
    J = _jflag(p, branch)
    if found.problems:
        v.refuse("effects that do not read (`EFF001`), which no join could write or keep: "
                 + "; ".join(found.problems[:10]) + f". Correct them, `join{J} --corrections`, "
                 "and `--finish` again. Nothing was signed.")
    left = _unsettled(found.waiting + found.threads, found.settled)
    # A thread's whose condition holds; and, from 4.22.0, after the gate G-E1, one waiting from an
    # earlier join whose condition holds now -- its act taken at this join after `--effects` ran
    # -- on a document whose areas the join holds: kept, it would land a join after its act. One
    # `--effects` stops on is settled at the join, its file corrected (`_Effects`).
    unwritten = [(s, e) for s, e in left if found.how(e) is not None and (
        s != E.WAITING or all(join.holds(a) for a in B.path_areas(e.path, found.side,
                                                                  config=found.table)))]
    if unwritten:
        v.refuse(f"effects whose condition holds, neither written nor settled by `join{J} "
                 "--effects`: " + "; ".join(f"{e.target} ({s})" for s, e in unwritten[:10])
                 + (f" and {len(unwritten) - 10} more" if len(unwritten) > 10 else "")
                 + f". `join{J} --effects --who \"<name>\"` writes them -- kept waiting, the next "
                 "join would write them again over what was written by hand, or a join after their "
                 "act --; one it stops on is settled as the stop says, its text corrected or taken "
                 f"off in its file, in `{E_THREADS}/` or in `{E.PENDING}/`, by `join{J} "
                 "--corrections`. Nothing was signed.")
    files: dict[str, list[list[str]]] = {rel: [] for rel in found.files}
    for s, e in left:
        raw = found.raw(e)
        # An effect that waits for the act its `Da` implies is kept with that `Quando` written,
        # so that at the next join, where the act may not be brought again, it still waits.
        acts = found.implied(e)
        if len(acts) > 1:
            v.refuse(f"{e.target} ({s}) has no `Quando`, and its `Da` names {', '.join(acts)}, acts "
                     "this join brings: which one it waits for is not known. Its `Quando`, one, "
                     f"written by a correction (`join{J} --corrections`), and `--finish` again. "
                     "Nothing was signed.")
        if acts:
            e.when = _implied_when(found, e)
            raw = _with_when(raw, e.when)
        # And a `sostituisce` or a `toglie` on an anchor with what its anchor held as it was read
        # (`Visto`), which the join that writes it holds it to, as a thread's is held to its view.
        seen_as = found.seen_as(s, e)
        if seen_as:
            raw = _with_seen(raw, seen_as)
        rel = e.home if s == E.WAITING else found.file_of(e)
        area = B.pending_area(rel) if rel else None
        if rel is None or not join.holds(area):
            v.refuse(f"{e.target} ({s}) waits for `{e.when}`, and is kept in "
                     f"`{rel or E.PENDING}`, of {area or 'no area'}, which {branch} does not hold: "
                     f"`join{J} --widen {area}` takes it. Nothing was signed.")
        files.setdefault(rel, []).append(raw)
    out: dict[str, str | None] = {}
    for rel, blocks in sorted(files.items()):
        out[rel] = ("# Effetti in attesa\n\n" + "\n\n".join(
            "\n".join(b).rstrip("\n") for b in blocks) + "\n") if blocks else None
    return out, left


# ─────────────────────────────────────────────────────────────────────────────
# a join resumed (`v.PARTIAL_LANDING_SINCE`)
#
# A JOIN ABANDONED IS RESUMED FROM WHERE IT STARTED, by a join of its own with a new number: its
# branch is born at the commit the abandoned one started from -- the commit of its reservation,
# `id/ricongiungimento-<n>`, which `join` made in the same push and at the same commit as its claim,
# and which nobody moves -- and takes the saved line again commit by commit, along the first
# parent. Where the tree is the one the commit of then started from, the same commit comes out:
# a merge takes the tree of then, a resolution a person gave included, and a commit picked applies
# to the same text. A signature, the acts of decision and an act taken off are left, and what
# comes after them is done again, which can stop. The main line comes in last, by the merge
# `sync` makes. Nothing is pushed before it all went through; a stop goes back to before.
#
# A THREAD LEFT OUT (4.16.0, Q6) is the same resume without what is the thread's: its merge, the
# cascades of its acts, the corrections of its text and of its acts, the removals of those alone.
# `join --from <n> --without` asks it of a join abandoned; `join --drop`, of the open one, which it
# builds from the open tip first and abandons only once that went through. A thread merged again
# whose merge request is open at the head its new delivery names comes in at its head of now.


class _Stopped(Exception):
    """A resume that cannot go on by itself: the commit of the saved line it stopped at (None for
    the merge of the main line), what stopped it, and the files left, as the documentation's
    root names them, and the threads it stopped on -- one merged at its head of now whose head
    does not come in --, which it would resume without."""

    def __init__(self, sha: str | None, subject: str, why: str, paths: list[str],
                 threads: list[str] = ()):
        super().__init__(why)
        self.sha, self.subject, self.why, self.paths = sha, subject, why, paths
        self.threads = list(threads)


def _saved_fields(p: Project, ref: str) -> dict:
    """The lines of the message of the tag `ref` that keeps a join's tip: `who`, `branch`, `when`,
    and those `join --abandon` adds, `tip` and, under `locks`, every `lock:` line, each split in
    its words -- one, the single lock, before 4.16.0 pinned on the main line at the opening; one
    for each area after."""
    body = git(p.root, "for-each-ref", "--format=%(contents)", ref, check=False).stdout
    out: dict = dict(B.message_fields(body))
    out["locks"] = []
    for line in body.splitlines():
        if line.startswith(SAVED_TIP):
            out["tip"] = line[len(SAVED_TIP):].strip()
        elif line.startswith(SAVED_LOCK):
            out["locks"].append(line[len(SAVED_LOCK):].split())
    return out


def _views_at(p: Project, ref: str, root: Path) -> set[str]:
    """The views the generator writes whole for the documentation as `ref` holds it, as its root
    names them: those of a product are placed beside its manifest, read in a temporary copy."""
    try:
        arts = B.snapshot(p.root, ref, p.registry, p.scan)
        if not arts:
            return set()
        one = arts[0]
        top = one.path.parents[len(PurePosixPath(one.rel.replace("\\", "/")).parts) - 1]
        out = set()
        for x in v.build_indices(root, arts):
            for base in (root, top):
                try:
                    out.add(str(x.relative_to(base)).replace("\\", "/"))
                    break
                except ValueError:
                    continue
        return out
    except (B.BranchError, OSError, ValueError, IndexError):
        return set()


def _views_or_texts(p: Project, root: Path, tree: Path, where: str, picked: str,
                    texts_free: bool) -> list[str]:
    """In the cherry-pick of `picked` in conflict in `tree`: what is mechanical resolved and
    staged, the files left returned, as the documentation's root names them. A view the
    generator writes whole -- in this tree, or in the commit picked or the one before it -- is
    taken from whichever side holds it where this tree's generator writes it, and regenerated
    after, and removed where it does not: a view an act left created, which a later commit wrote
    again, goes with the act. A file whose conflicts all fall in regions the generator owns, or,
    from the plugin's 4.17.0, inside an attestation block, is resolved by `resolve`, which takes
    those from the commit picked -- its attestation the latest reading. Where `texts_free` -- after a
    signature left, which took `_filoni/` away -- a conflict confined to `_filoni/` takes the
    commit picked's version of each file there, or its removal. Anything else is left: a commit
    picked never has its content settled."""
    stages: dict[str, set[str]] = {}
    for row in filter(None, git(tree, "ls-files", "-u", "-z").stdout.split("\0")):
        meta, _, path = row.partition("\t")
        stages.setdefault(path, set()).add(meta.split()[2])
    now = {str(x.relative_to(root)).replace("\\", "/")
           for x in v.build_indices(root, v.discover(root, p.scan, p.registry, B._Sink()))}
    views = now | _views_at(p, picked, root) | _views_at(p, f"{picked}^", root)
    rel = lambda path: path[len(where):] if where and path.startswith(where) else path
    left, threads = [], []
    for path in sorted(stages):
        have = stages[path]
        if where and not path.startswith(where):
            left.append(f"{path} (from the repository's top)")
            continue
        if rel(path).startswith(f"{E_THREADS}/"):
            threads.append(path)
            continue
        if rel(path) in views:
            side = "3" if "3" in have else "2" if "2" in have else None
            if rel(path) in now and side:
                git(tree, "checkout", "--theirs" if side == "3" else "--ours", "--", path)
                git(tree, "add", "--", path)
                say(f"  {rel(path)}: a view, written again by the generator from this tree")
            else:
                git(tree, "rm", "-q", "--cached", "--", path)
                (tree / path).unlink(missing_ok=True)
                say(f"  {rel(path)}: a view this tree's generator does not write, removed")
            continue
        try:
            raw = (tree / path).read_bytes().decode("utf-8")
            crlf = "\r\n" in raw             # written back CRLF throughout, as `_settle` does
            text = raw.replace("\r\n", "\n")
            resolved, count, done = resolve(text, rel(path), picked=True)
        except (UnicodeDecodeError, OSError, Unreadable):
            left.append(rel(path))
            continue
        if {"1", "2", "3"} <= have and not count and done and \
                all(line.endswith(("generated region: the side merged in, regenerated after",
                                   PICKED_ATTESTATION)) for line in done):
            (tree / path).write_bytes((resolved.replace("\n", "\r\n") if crlf else resolved)
                                      .encode("utf-8"))
            git(tree, "add", "--", path)
            say(f"  {rel(path)}: " + ("its generated regions written again by the generator"
                                      if all(line.endswith("regenerated after") for line in done)
                                      else "; ".join(line.partition(": ")[2] for line in done)))
            continue
        left.append(rel(path))
    if threads and (left or not texts_free):
        return left + [rel(x) for x in threads]
    for path in threads:
        if "3" in stages[path]:
            git(tree, "checkout", "--theirs", "--", path)
            git(tree, "add", "--", path)
        else:
            git(tree, "rm", "-q", "--cached", "--", path)
            (tree / path).unlink(missing_ok=True)
        say(f"  {rel(path)}: taken as the commit resumed has it, after a signature left")
    return left


def _join_resume(p: Project, who: str, args, roles: dict) -> int:
    """`join --from <n>`, from `v.PARTIAL_LANDING_SINCE` pinned on the tip it resumes: the join
    abandoned whose tip `salvataggio/ricongiungimento-<n>` keeps, resumed by a join of its own, a
    new number, from where it started (above). It checks, before anything is made: no join open
    -- from `v.AREA_LOCKS_SINCE` pinned on the main line, no join open that resumes it, and the
    locks it takes, of the form it held (`_resume_locks`), free once its line is built --;
    the tag annotated, at the tip its `tip:` line names, of that join's branch, its `lock:` the
    commit of the reservation `id/ricongiungimento-<n>`, which is where it started, on the main
    line and on the tip's first-parent line, each `lock:` line a lock at that commit; the tip
    not landed, by hand or by a resume; on that
    line only the merges a join makes -- of a thread or a parking branch by `join`, of something
    on the main line by `sync` --; each thread merged neither landed since nor left or rewritten,
    and merged again at the commit of then where it moved on; with `--drop-act`, the acts named,
    as `join --drop-act` takes them; and the code of each `merge-request:` line, asked of the
    forge again at its delivery's commit, which a wait or a question stops, as at step 1. Then,
    locally, the branch, its copy beside the main checkout, the line taken again, a signature,
    the acts of decision and the commits of an act taken off left; `join: resumes
    ricongiungimento-<n>`, with the texts of the join moved into its own folder and a review's log
    with no pass; with `--drop-act`, `join: the removal of <ID>`, a `skips:` line for each commit
    left and the parking line of `join --drop-act`, naming `<n>`; the main line, merged as `sync`
    merges it where it moved. A stop -- a conflict a person would settle, a refusal of what it
    calls -- puts back what this run made, pushes nothing and exits 1. Last the push that opens a
    join (`_open_join`), with its tags where the join resumed started. From 4.16.0, with
    `--without`, the threads named left out, and a thread whose new delivery names the head of its
    merge request merged at its head of now, once what `join` reads before a merge passes at that
    head -- of the numbers the join's line created, those before its merge -- (`_resume_built`)."""
    n = args.resume
    number = f"{B.JOIN}{n}"
    old = f"{p.prefix}{number}"
    saved = f"{B.SAVED_REF}{number}"
    shown = saved[len("refs/tags/"):]
    since = v.PARTIAL_LANDING_SINCE
    joins = _open_joins(p)
    if joins and not areas_locked(p):
        held = next(iter(joins.values()))
        v.refuse(f"a join is open: {held.branch}, by {held.who} since {held.when}. `join --from` "
                 "opens a join of its own: that one lands or is abandoned first. Nothing was "
                 "made.")
    # From `v.AREA_LOCKS_SINCE`: a join open beside it, unless it resumes this one -- the
    # `resumes:` line its opening pushed (`B.JoinLine.resumed`): two resumes of one tip would
    # carry the same reservations, which `BR003` accepts on both.
    for j in joins.values():
        ref = f"refs/remotes/{p.remote}/{j.branch}"
        if j.remote and any(name == number for name, _ in
                            B.join_line(p.root, ref, p.base).resumed()):
            v.refuse(f"a join is open that resumes {old}: {j.branch} resumes it, by {j.who} since "
                     f"{j.when}. {B.JOIN}{j.number} resumes it already: that one lands, or is "
                     f"abandoned and resumed in its turn. Nothing was made.")
    tip = git(p.root, "rev-parse", "--verify", "-q", f"{saved}^{{commit}}",
              check=False).stdout.strip()
    pin = B.project_at(p.root, tip) if tip else B.project_at(p.root, p.base)
    if not v.rules_hold(pin, since):
        v.refuse(f"`join --from` is of {since} pinned: "
                 + (f"`{shown}` names a tip that pins {pin.get('framework_version')}, and a join is "
                    "resumed by the rules of the tip it resumes" if tip else
                    f"{p.base} pins {pin.get('framework_version')}, no `{shown}` is here, and below "
                    f"{since} `join --abandon` keeps no tip")
                 + f". Adopt {since} first, at a join. Nothing was made.")
    if not tip:
        v.refuse(f"no `{shown}` on {p.remote}, as the fetch brought it: `join --abandon` keeps the "
                 f"tip of a join it drops there, from {since} pinned on that tip. `list` says the "
                 "joins open; a join abandoned before is not resumed. Nothing was made.")
    fields = _saved_fields(p, saved)
    mark = git(p.root, "rev-parse", "--verify", "-q", f"{B.RESERVED_REF}{number}^{{commit}}",
               check=False).stdout.strip()
    locks = fields.get("locks", [])
    lock = [w for one in locks for w in one]
    wrong = (f"`{shown}` is a lightweight tag, which says nothing of what it keeps"
             if git(p.root, "cat-file", "-t", saved, check=False).stdout.strip() != "tag" else
             f"`{shown}` points at {tip[:12]}, and its `{SAVED_TIP.strip()}` line names "
             f"{fields.get('tip', 'no commit')[:12]}: moved after `join --abandon` made it"
             if fields.get("tip") != tip else
             f"`{shown}` was made for {fields.get('branch') or 'no branch it names'}, not {old}"
             if fields.get("branch") != old else
             f"no reservation `id/{number}` is here: where {old} started is read from it"
             if not mark else
             f"the `{SAVED_LOCK.strip()}` line of `{shown}` names {' '.join(lock) or 'nothing'}, "
             f"and `id/{number}` is at {mark[:12]}: the claim of a join and the reservation of its "
             "number are made at one commit, where it started"
             if not locks or any(len(one) != 2 or B.lock_area(one[0]) is None or one[1] != mark
                                 for one in locks) else "")
    if wrong:
        v.refuse(f"{wrong}. `join --from` takes only the tip its tag names, of the join it names; "
                 "say it to whoever keeps the framework. Nothing was made.")
    return _resume_built(p, who, args, roles, n, tip, mark,
                         {x if x.startswith(p.prefix) else p.prefix + x
                          for x in getattr(args, "without", None) or ()}, False,
                         [one[0] for one in locks])


def _resume_locks(p: Project, branch: str, form) -> list[str]:
    """The locks a resume opens with, the form of what it resumes kept, from `v.AREA_LOCKS_SINCE`
    pinned on the main line: the single lock for one that held it; else one for each area of the
    true diff of the line built (`_join_areas(..., raw=True)`), or the names it held where that
    is none -- the single lock where it is everything, or an area with no name of ref: an
    opening, where the single lock is born. Below the pin, the single lock."""
    if not areas_locked(p) or not form or JOIN_CLAIM in form:
        return [JOIN_CLAIM]
    found = _join_areas(p, branch, False, raw=True).values
    return _lock_names(found) if found else sorted(form)


def _resume_built(p: Project, who: str, args, roles: dict, n: int, tip: str, mark: str,
                  leave: set[str], dropping: bool, form=(JOIN_CLAIM,)) -> int:
    """The resume of `ricongiungimento-<n>` from `tip`, from `mark`, the commit of its reservation,
    where it started: the checks from the root on, the line taken again, and the opening
    (`_join_resume`, above). From 4.16.0 the threads of `leave` are left out with what is theirs
    (`_left_with`): `join --from <n> --without`, and `join --drop`, which builds from the open
    join's tip and, `dropping`, abandons it -- kept in `salvataggio/` -- once the line went through,
    before the resume is opened. A thread merged at its head of now (D-3 a) is taken as `join`
    takes one, at that head (`_renewed_taken`), and the ties and mentions of the threads that stay
    are read at the heads they are merged at (`_left_ties`)."""
    number = f"{B.JOIN}{n}"
    old = f"{p.prefix}{number}"
    shown = f"{B.SAVED_REF}{number}"[len("refs/tags/"):]
    nothing = "changed" if dropping else "made"
    # The way out of a refusal on the line: a new join, or, leaving the open join out of it, the
    # join as it is (`join --drop`).
    instead = ("the join stays open as it was" if dropping else "open a new join")
    root = mark
    if git(p.root, "merge-base", "--is-ancestor", root, p.base, check=False).returncode or \
            root not in git(p.root, "rev-list", "--first-parent", tip).stdout.split():
        v.refuse(f"{old} started at {root[:12]}, as `id/{number}` says, and that commit is not on "
                 f"{p.base}, or not on the first-parent line of the tip kept: it did not start "
                 f"from the main line, as a join does. Nothing was {nothing}.")
    if git(p.root, "merge-base", "--is-ancestor", tip, p.base, check=False).returncode == 0:
        v.refuse(f"the tip kept, {tip[:12]}, is on {p.base} already: {old} landed, with no "
                 "signature -- a merge by hand -- since `join --abandon` let it go. Nothing to "
                 "resume; nothing was made.")
    landed = git(p.root, "log", "-1", "-F", f"--grep={B.RESUMES}{number} ", "--format=%H %s",
                 p.base, check=False).stdout.strip()
    if landed:
        v.refuse(f"{old} landed already, resumed by another join: {landed[:12]}{landed[40:]} on "
                 f"{p.base} says `{B.RESUMES}{number}`. Nothing was {nothing}.")
    graph = B.read_graph(p.root, tip, root)
    line = git(p.root, "rev-list", "--first-parent", "--reverse", f"{root}..{tip}").stdout.split()
    joins: dict[str, tuple[str, str, list[tuple[str, ...]]]] = {}
    mains: set[str] = set()
    for c in line:
        parents, _, body = graph[c]
        if len(parents) < 2:
            continue
        merged = [(name, sha) for name, sha in B.marked_lines(body, B.JOINED, (2,))
                  if sha == parents[1]]
        if merged:
            joins[c] = (*merged[0], B.marked_lines(body, B.MERGE_REQUEST, (5, 6)))
        elif git(p.root, "merge-base", "--is-ancestor", parents[1], p.base,
                 check=False).returncode == 0:
            mains.add(c)
        else:
            v.refuse(f"{c[:12]} `{body.partition(chr(10))[0]}`, on the line of {old}, is a merge a "
                     f"join does not make: its second parent, {parents[1][:12]}, is neither a "
                     f"thread a `joined:` line names nor on {p.base} -- a merge by hand, or a "
                     "`sync` that merged a copy of the branch pushed from another clone. A "
                     "resume takes the merges `join` and `sync` make, and no other: "
                     f"{instead}. Nothing was {nothing}.")
    left_with = _left_with(p, old, graph, line, joins, leave, dropping)
    moved = []
    for c, (name, sha, _) in joins.items():
        if name in leave:
            continue                     # gone, rewritten or closed: what sends it out
        there = git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{name}",
                    check=False).stdout.strip()
        why = (f"it is on {p.base} since, at {sha[:12]}" if git(
                   p.root, "merge-base", "--is-ancestor", sha, p.base, check=False).returncode == 0
               else f"its branch is gone from {p.remote}: left" if not there
               else f"its branch on {p.remote} no longer holds {sha[:12]}: rewritten"
               if git(p.root, "merge-base", "--is-ancestor", sha, there, check=False).returncode
               else "")
        if why:
            way = _resume_way(p, n, leave | {name},
                              [i.strip() for i in args.drop_act or () if i.strip()], dropping, who)
            v.refuse(f"{old} merged {name} at {sha[:12]}, and {why}. A resume merges each thread "
                     f"at the commit it merged then; to resume it without that thread, `{way}`, "
                     f"or {instead}. Nothing was {nothing}.")
        if there != sha:
            moved.append(name)
    # The acts to leave (`--drop-act`), read on the saved line as `join --drop-act` reads them.
    skip: dict[str, str] = {}
    acts: set[str] = set()
    if args.drop_act:
        saved_line = B.join_line(p.root, tip, p.base)
        owners, removed, on_line = _join_owners(p, saved_line, old)
        mine = {c: owners[c] for c in saved_line.commits if c in on_line and c in owners}
        wanted = sorted({i.strip() for i in args.drop_act if i and i.strip()})
        named = [i for i in wanted if i.startswith(p.prefix)]
        gone = [i for i in wanted if i in removed]
        missing = [i for i in wanted if i not in gone and not any(i in o for o in mine.values())]
        if named or gone or missing:
            v.refuse((f"{', '.join(named)}: a thread, not an act -- a resume merges every thread "
                      "the join merged but those it leaves out, "
                      + ("`--drop <thread>`" if dropping else "`--without <thread>`")
                      if named else
                      f"{', '.join(gone)}: taken off already on the line of {old}, by a "
                      f"`{REMOVAL}...` commit, which the resume takes again" if gone else
                      f"no commit of {', '.join(missing)} on the line of {old}: no cascade, "
                      f"`{CASCADE}<ID>`, and no commit of corrections naming it")
                     + f". Nothing was {nothing}.")
        # The acts of a thread left out go with it (`_left_with`), with no removal and no
        # parking line of their own, and so do the commits it leaves: neither is an act's to
        # leave, nor asks for another act.
        left_acts = set(_left_acts(p, set(leave)))
        wanted = [i for i in wanted if i not in left_acts]
        mine = {c: o_ for c, o_ in mine.items() if c not in left_with}
        acts = set(wanted)
        while True:
            more = {o for o_ in mine.values() if o_ & acts for o in o_
                    if not o.startswith(p.prefix)} - acts - left_acts
            if not more:
                break
            acts |= more
        if acts != set(wanted):
            say(f"Not resumed: an act is left only with every act it shares a commit with -- "
                f"dividing a commit would be a correction -- and these commits of {old} are "
                "shared with an act not named:")
            for c, o_ in mine.items():
                if o_ & acts and {o for o in o_ if not o.startswith(p.prefix)} - set(wanted):
                    say(f"  - {c[:12]} {graph[c][2].partition(chr(10))[0]}: {', '.join(sorted(o_))}")
            say(f"Nothing was {nothing}. To leave them all: "
                f"`{_resume_way(p, n, leave, acts, dropping, who)}`.")
            return 1
        for c, o_ in mine.items():
            if o_ & acts:
                skip[c] = ", ".join(sorted(o_))
    # The code, asked again of the forge, at each delivery's commit (step 1).
    out = [args.out] if args.out else []
    lines: dict[str, list[str]] = {}
    waits: list[str] = []
    told: list[str] = []
    newer: dict[str, list[tuple[str, str, str, str]]] = {}
    for c, (name, sha, requests) in joins.items():
        if name in leave:
            continue
        for request in requests:
            thread, element, link, at = request[:4]
            got = _code_check(p, roles, args, thread, link, at, out, element)
            told += [f"{thread}: {x}" for x in got.get("said", [])]
            if got.get("moved_to"):
                newer.setdefault(c, []).append((element, link, got["moved_to"], got["wait"]))
            elif "wait" in got:
                waits.append(f"{thread}, {element}: {got['wait']}")
            elif "ask" in got:
                waits.append(f"for whoever runs the join -- {got['ask']}")
            else:
                lines.setdefault(c, []).append(
                    f"{B.MERGE_REQUEST}{thread} {element} {link} {at} {got['how']}"
                    + (f" {got['head']}" if got.get("head") else ""))
    todo = T.compute(p.root, p.remote, p.main, forecasts=False) if newer else {}
    renewed = _new_deliveries(p, todo, roles, args, out, joins, newer, lines, waits, told)
    # A merge request open at another head than its delivery's commit, among what waits
    # (`_code_check`'s words, which `_new_deliveries` keeps in the wait it says).
    new_head = any("not at the delivery's commit" in why for why in waits)
    for line_said in told:
        say(f"  - {line_said}")
    if waits:
        say(f"{old} is not resumed: the code of the threads it merged, asked of the forge again, "
            "does not all come in.")
        for why in waits:
            say(f"  - {why}")
        if new_head:
            say("A merge request open at another head than its delivery's commit comes in at "
                "that head where the thread's delivery, read at its head of now, names it -- a "
                "new launch whose verification names the new commit --: the thread is merged "
                "there, and the new review reads it whole; otherwise it waits for that delivery.")
        say("Where what waits is answered or comes in, "
            f"`{_resume_way(p, n, leave, sorted(acts), dropping, who)}` again; or leave the "
            "thread out, `"
            + _resume_way(p, n, leave | {c.split(',')[0] for c in waits if c.startswith(p.prefix)},
                          sorted(acts), dropping, who)
            + "`. Nothing was " + ("changed" if dropping else "made") + ".")
        return 1
    heads = {name: sha for name, sha, _ in joins.values() if name not in leave}
    if not _left_ties(p, who, n, heads, leave, dropping, sorted(acts)):
        return 1
    if renewed and not _renewed_taken(p, who, args, roles, todo, n, old, heads, renewed, leave,
                                      sorted(acts), dropping):
        return 1

    m, branch = _next_join(p)
    path = p.worktree_for(branch[len(p.prefix):])
    if path.exists():
        v.refuse(f"{path} exists, where the copy of {branch} goes: remove or move it first. "
                 f"Nothing was {nothing}.")
    where = B.prefix(p.root)
    tree = path
    top = tree / where if where else tree
    made: list[str] = []
    taken: list[str] = []
    left_out: list[str] = []
    after_signature = False
    try:
        git(p.root, "branch", "--no-track", branch, root)
        made.append("branch")
        git(p.root, "worktree", "add", "-q", str(tree), branch)
        made.append("copy")
        for c in line:
            parents, signer, body = graph[c]
            subject = body.partition("\n")[0]
            if c in left_with:
                left_out.append(f"{c[:12]} {subject}: {left_with[c]}")
                continue
            same = git(tree, "rev-parse", "HEAD^{tree}").stdout == \
                git(p.root, "rev-parse", f"{parents[0]}^{{tree}}").stdout
            if c in joins or c in mains:
                if c in joins:
                    name, sha, _ = joins[c]
                    msg = (f"Join {branch}: merge {name}\n\n{B.JOINED}{name} {sha}\n"
                           + "".join(f"{x}\n" for x in lines.get(c, [])))
                    what = f"merged {name} again at {sha[:12]}"
                else:
                    sha = parents[1]
                    msg = f"Merge {p.base} ({sha[:12]}) into {branch}"
                    what = f"merged {p.base} again at {sha[:12]}"
                if same and sha == parents[1]:
                    new = git(tree, "commit-tree", f"{c}^{{tree}}", "-p", "HEAD", "-p", sha,
                              "-m", msg).stdout.strip()
                    git(tree, "merge", "--ff-only", "-q", new)
                    taken.append(f"{c[:12]} {subject}: {what}, with the tree of then")
                    continue
                if c in mains:
                    both = _collisions(p, branch, sha)
                    if both:
                        raise _Stopped(c, subject, f"this join and {p.base} both created "
                                       f"{', '.join(both)}", [])
                elif joins[c][0] in renewed:
                    # Taken at its head of now: what this join's branch and that head both
                    # created stops it, as before `join` merges a thread (`_renewed_taken`).
                    both = _collisions(p, branch, sha)
                    if both:
                        raise _Stopped(c, subject, f"{joins[c][0]}, at its head of now "
                                       f"{sha[:12]}, and this join both created "
                                       f"{', '.join(both)} -- the skill of whoever holds it "
                                       "renumbers it on its branch (`work.py renumber`)",
                                       [], [joins[c][0]])
                r = git(tree, "-c", "merge.conflictStyle=diff3", "-c", "rerere.enabled=false",
                        "merge", "--no-ff", "--no-commit", "-m", msg, sha, check=False)
                if r.returncode and not git(tree, "ls-files", "-u").stdout.strip():
                    raise _Stopped(c, subject, (r.stderr or r.stdout).strip()[-300:], [])
                rest = _settle(p, top, tree, where, True, branch_ours=c in mains,
                               main_line="theirs" if c in mains else "ours")
                if rest:
                    raise _Stopped(c, subject, "a merge whose conflicts a person settles", rest)
                _regenerate(top)
                git(tree, "commit", "-q", "-m", msg)
                taken.append(f"{c[:12]} {subject}: {what}, merged again")
                continue
            if signer:
                after_signature = True
                left_out.append(f"{c[:12]} {subject}: a signature, and the join resumed is not "
                                "finished")
                continue
            if subject.startswith(ACTS_COMMIT):
                left_out.append(f"{c[:12]} {subject}: the acts of decision, taken again after "
                                "the new review")
                continue
            if c in skip:
                left_out.append(f"{c[:12]} {subject}: of {skip[c]}, left by --drop-act")
                continue
            r = git(tree, "-c", "merge.conflictStyle=diff3", "-c", "rerere.enabled=false",
                    "cherry-pick", "-x", c, check=False)
            if r.returncode:
                if not git(tree, "ls-files", "-u").stdout.strip():
                    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
                        raise _Stopped(c, subject, (r.stderr or r.stdout).strip()[-300:], [])
                    git(tree, "cherry-pick", "--skip")
                    left_out.append(f"{c[:12]} {subject}: empty here")
                    continue
                rest = _views_or_texts(p, top, tree, where, c, after_signature)
                if rest:
                    raise _Stopped(c, subject, "a commit that does not apply as it was", rest)
                _regenerate(top)
                r = git(tree, "-c", "core.editor=true", "cherry-pick", "--continue", check=False)
                if r.returncode:
                    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
                        raise _Stopped(c, subject, (r.stderr or r.stdout).strip()[-300:], [])
                    git(tree, "cherry-pick", "--skip")
                    left_out.append(f"{c[:12]} {subject}: empty here, once its views regenerated")
                    continue
                taken.append(f"{c[:12]} {subject}: taken again, what conflicted settled as said "
                             "above, the views regenerated")
                continue
            taken.append(f"{c[:12]} {subject}")
        # The texts of the join into its own folder, with a log of no pass.
        was = top / E_THREADS / number
        now = top / E_THREADS / m
        if now.exists():
            raise _Stopped(None, f"{RESUMED}{number}", f"{E_THREADS}/{m}/ is there already, on "
                           "the line resumed", [f"{E_THREADS}/{m}"])
        if was.is_dir():
            now.parent.mkdir(parents=True, exist_ok=True)
            git(tree, "mv", "--", str(was.relative_to(tree)), str(now.relative_to(tree)))
        now.mkdir(parents=True, exist_ok=True)
        other = re.compile(rf"{re.escape(number)}(?!\d)")
        for f in sorted(x for x in now.rglob("*") if x.is_file() and not x.is_symlink()):
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if other.search(text):
                f.write_text(other.sub(m, text), encoding="utf-8")
        (now / REVIEW_LOG).write_text(f"{B.RESUMES}{number} {tip[:12]} -- its review's log is in "
                                      f"{shown}\n", encoding="utf-8")
        git(tree, "add", "-A", "-f", "--", str(now.relative_to(tree)))
        _regenerate(top)
        git(tree, "commit", "-q", "--allow-empty", "-m",
            f"{RESUMED}{number}\n\n{B.RESUMES}{number} {tip}\n")
        rows: list[str] = []
        written = missed = None
        if acts:
            rows = [f"- {a}: taken off {number} after its review, to take up again."
                    for a in sorted(acts)]
            written, missed = _park_act(p, top, [c for c in line if c in skip], rows)
            if written:
                git(tree, "add", "--", f"{where}{written}")
            _regenerate(top)
            git(tree, "commit", "-q", "--allow-empty", "-m", f"{REMOVAL}{', '.join(sorted(acts))}\n\n"
                + "".join(f"{SKIPS}{c}\n" for c in line if c in skip))
        merge = None
        if git(tree, "merge-base", "--is-ancestor", p.base, "HEAD", check=False).returncode:
            incoming = git(p.root, "rev-parse", p.base).stdout.strip()
            both = _collisions(p, branch, p.base)
            if both:
                raise _Stopped(None, f"the merge of {p.base}", f"this join and {p.base} both "
                               f"created {', '.join(both)}", [])
            r = git(tree, "-c", "merge.conflictStyle=diff3", "-c", "rerere.enabled=false",
                    "merge", "--no-ff", "--no-commit", incoming, check=False)
            if r.returncode and not git(tree, "ls-files", "-u").stdout.strip():
                raise _Stopped(None, f"the merge of {p.base}", (r.stderr or r.stdout).strip()[-300:],
                               [])
            rest = _settle(p, top, tree, where, True, branch_ours=True, main_line="theirs")
            if rest:
                raise _Stopped(None, f"the merge of {p.base}", "a merge whose conflicts a person "
                               "settles", rest)
            _regenerate(top)
            git(tree, "commit", "-q", "-m", f"Merge {p.base} ({incoming[:12]}) into {branch}")
            merge = git(tree, "rev-parse", "HEAD").stdout.strip()
        # From `v.PRODUCT_ROLES_SINCE`: `join` on the true diff of the line built here, before the
        # open join is abandoned (`--drop`) and before the push that opens the resume: refused, it
        # goes back as any stop.
        _may_join(p, roles, who, lambda: _join_areas(p, branch, False), "Nothing was opened.")
        # From `v.AREA_LOCKS_SINCE`: the locks it opens with, which another join may hold --
        # `--drop` lets go of the open join's first, so those are its own.
        locks = _resume_locks(p, branch, form)
        held_by = _locks_taken(p, locks, mine=old if dropping else None) if areas_locked(p) \
            else []
        if held_by:
            say(_taken_said(p, held_by, who) + f" {branch} would take "
                + ", ".join(f"`{B.lock_area(x)}`" for x in locks) + ", and is not opened beside "
                "it: once that join lands or is abandoned, "
                f"`{_resume_way(p, n, leave, sorted(acts), dropping, who)}` again.")
            raise SystemExit(1)
    except BaseException as e:           # an interruption too: what this run made goes back
        _resume_back(p, tree, branch, made)
        _resume_stopped(p, who, n, old, root, tip, e, sorted(acts), leave, dropping)
        return 1
    if dropping and not _drop_abandons(p, who, tree, branch, made, old,
                                       _resume_way(p, n, leave, sorted(acts), False, who), n):
        return 1
    try:
        outcome, said = _open_join(p, who, branch, m, root, locks=locks)
    except BaseException as e:
        # A refusal of git inside it, or an interruption: its tags, the copy and the branch go
        # back, as where the push did not go through. A claim held here refused at the start --
        # with `--drop`, the open join's, which `_drop_abandons` released.
        for name in locks:
            git(p.root, "tag", "-d", f"claim/{name}", check=False)
        git(p.root, "tag", "-d", f"id/{m}", check=False)
        _resume_back(p, tree, branch, made)
        if dropping:
            say(f"{old} is abandoned, its tip kept in `{shown}`, and {branch} could not be opened ("
                + ("a refusal, said above" if isinstance(e, SystemExit) else
                   (str(e) or type(e).__name__)[-300:])
                + f"). `{_resume_way(p, n, leave, sorted(acts), False, who)}` resumes it without "
                "what this run left. What this run made here is removed.")
        raise
    if outcome != "ok" and dropping:
        _resume_back(p, tree, branch, made)
        say(f"{old} is abandoned, its tip kept in `{shown}`, and {branch} could not be opened "
            f"({said}): another join may have been opened a moment ago, or, where the remote did "
            f"not answer, {branch} itself -- `list` says; {branch} open goes on from the remote, "
            "in a copy `join` makes again. When no "
            f"join is open, `{_resume_way(p, n, leave, sorted(acts), False, who)}` resumes it "
            "without what this run left. What this run made here is removed.")
        return 1
    if outcome != "ok" and areas_locked(p) and outcome == "rejected":
        # From `v.AREA_LOCKS_SINCE`: an opening beside it took a lock or the number at the same
        # moment. No second try: the number is written in the commit of `resumes`.
        _resume_back(p, tree, branch, made)
        p.fetch(f"{branch} could not be opened ({said}), and what took its place is not known. "
                "What this run made here is removed.")
        held_by = _locks_taken(p, locks)
        say((_taken_said(p, held_by, who) + " " if held_by else
             f"{m} was taken a moment ago by another join. " if m in p.held(B.RESERVED_REF) else
             f"{branch} could not be opened ({said}). ")
            + f"What this run made here is removed, and nothing was pushed: "
            f"`{_resume_way(p, n, leave, sorted(acts), False, who)}` again.")
        return 1
    if outcome != "ok":
        _resume_back(p, tree, branch, made)
        v.refuse(f"{branch} could not be opened ({said}): another join may have been opened a "
                 "moment ago; run `list`. What this run made here is removed.")
    say(f"{old} resumed as {branch}, in {tree}, from {root[:12]}, where it started; pushed with "
        f"its claim and `id/{m}`.")
    for row in taken:
        say(f"  taken: {row}")
    for row in left_out:
        say(f"  left: {row}")
    moved = [x for x in moved if x not in renewed]
    if moved:
        say(f"Moved on since the join merged them, merged again at the commit of then: "
            f"{', '.join(moved)}. What came after waits for a later join.")
    _left_said(p, old, branch, joins, leave, renewed)
    shared = sorted({o for owners_ in skip.values() for o in owners_.split(", ")
                     if o.startswith(p.prefix)})
    if shared:
        say(f"Among the commits left, a correction of {', '.join(shared)} too: the whole pass "
            "reads its text again.")
    if acts:
        say(_parked_said(written, missed, rows))
    if merge:
        say(f"Merged {p.base} into {branch}.")
        _owed(top, merge)
    _say_hotfixes(p, _hotfixes_to_review(p, _review_areas(p, locks)),
                  "Hotfixes to review in full at this join, outside its diff ({}):")
    say(f"What is left: `work.py meetings` and the rehearsal again, a new review from a whole "
        f"pass -- the passes of {old} do not count, its log is in `{shown}` --, then as at any "
        "join." + _what_is_left(branch, tree, v.load_project(top)))
    return 0


def _join_leave(p: Project, who: str, args, roles: dict) -> int:
    """`join --drop <thread>`, from `v.PARTIAL_LANDING_SINCE` pinned on the open join's branch: a
    thread the join merged left out of it. The join is resumed without it, from where it started
    (`_resume_built`): its line read from the tip of its branch, this clone's -- the cascades and
    the corrections are not pushed before `--finish` --, built here with the thread's merge, the
    cascades of its acts, the corrections of its text and of its acts and the acts of decision
    left; then the join abandoned, its tip kept in `salvataggio/`, and the resume opened with the
    same reservations and a new review. A commit that does not apply as it was stops it before
    anything is abandoned: the join stays open as it was. Refused before anything: no join open,
    one landed, the branch here behind or apart from the remote's, a thread the join did not
    merge, changes not committed in the join's copy, a merge, a revert or a cherry-pick in
    progress there, and below the pin."""
    join = _the_join(p, getattr(args, "which", None), "--drop", who,
                     "no join is open: `join --drop` leaves a thread out of the join that is "
                     "open. A join abandoned is resumed without it by `join --from <n> --without "
                     "<thread>`.")
    branch = join.branch
    number = branch[len(p.prefix):]
    local = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}",
                check=False).stdout.strip()
    ref = branch if local else f"refs/remotes/{p.remote}/{branch}"
    since = v.PARTIAL_LANDING_SINCE
    if not v.rules_hold(B.project_at(p.root, ref), since):
        v.refuse(f"`join --drop` is of {since} pinned on the join's branch, which pins "
                 f"{B.project_at(p.root, ref).get('framework_version')}: adopt {since} first, at a "
                 "join. Below it a thread merged is left out by abandoning the join, `join "
                 "--abandon`, and a join without it. Nothing was changed.")
    branch, tree = _join_local(p, "--drop", join.number, who)
    if git(tree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        v.refuse(f"{tree} has changes not committed: `join{_jflag(p, branch)} --corrections --who "
                 f"\"{who}\"` commits them first, by owner, and `--drop` leaves out what is the "
                 "thread's. Nothing was changed.")
    mark = git(p.root, "rev-parse", "--verify", "-q", f"{B.RESERVED_REF}{number}^{{commit}}",
               check=False).stdout.strip()
    locks = _lock_commits(p, join)
    if not mark or locks != {mark}:
        v.refuse(f"`id/{number}` is {'not here' if not mark else f'at {mark[:12]}'}, and the claim "
                 f"of {branch} at {', '.join(sorted(c[:12] for c in locks))}: the claim of a join "
                 "and the reservation "
                 "of its number are made at one commit, where it started, which the resume starts "
                 "from. Say it to whoever keeps the framework. Nothing was changed.")
    leave = {x if x.startswith(p.prefix) else p.prefix + x for x in args.drop}
    merged = {name for name, _ in _joined(p, branch)}
    stray = sorted(leave - merged)
    if stray:
        v.refuse(f"{', '.join(stray)}: not a thread {branch} merged -- it merged "
                 f"{', '.join(sorted(merged)) or 'none'} --: a thread not merged is left out by "
                 "not naming it at the next run of `join`. Nothing was changed.")
    tip = git(p.root, "rev-parse", branch).stdout.strip()
    return _resume_built(p, who, args, roles, int(number[len(B.JOIN):]), tip, mark, leave, True,
                         list(join.locks))


def _resume_way(p: Project, n: int, leave, acts, dropping: bool, who: str) -> str:
    """The command that resumes `ricongiungimento-<n>` without the threads `leave` and the acts
    `acts`: `join --drop`, on the open join, `dropping`; `join --from <n> --without` otherwise."""
    short = lambda t: t[len(p.prefix):] if t.startswith(p.prefix) else t
    head = ("join " + " ".join(f"--drop {short(t)}" for t in sorted(leave)) if dropping else
            f"join --from {n}" + "".join(f" --without {short(t)}" for t in sorted(leave)))
    return head + "".join(f" --drop-act {a}" for a in sorted(acts)) + f" --who \"{who}\""


def _left_acts(p: Project, leave: set[str]) -> dict[str, str]:
    """The acts of the threads `leave`, each with its thread: every identifier reserved for its
    branch, and every one it took -- each number it created has a reservation of its own, and
    what it took stays its own until `--close`."""
    out: dict[str, str] = {}
    for ref in (B.RESERVED_REF, B.CLAIM_REF):
        for tag, c in p.held(ref).items():
            if c.get("branch") in leave:
                out[tag.rsplit("/", 1)[-1]] = c["branch"]
    return out


def _left_with(p: Project, old: str, graph: dict, line: list[str], joins: dict,
               leave: set[str], dropping: bool) -> dict[str, str]:
    """What a resume leaves out with the threads `leave` (4.16.0, Q6), each commit of the line
    with why: the merge whose `joined:` line names one; the cascade of one of its acts; a commit
    of corrections whose `corrects:` lines name one or an act of one -- shared, whole, the other
    owners said --; from `v.EFFECT_TEXT_SINCE`, a commit of `join --effects` that is one's
    (`_effect_owners`); a removal whose `reverts:` lines all name commits left. Refused, a thread the
    join did not merge. What the threads that stay rest on or name of theirs is read at the heads
    the resume merges them at (`_left_ties`)."""
    if not leave:
        return {}
    merged = {name for name, _, _ in joins.values()}
    stray = sorted(leave - merged)
    if stray:
        v.refuse(f"{', '.join(stray)}: not a thread {old} merged -- it merged "
                 f"{', '.join(sorted(merged)) or 'none'} --: a thread not merged is left out by "
                 "not naming it. Nothing was " + ("changed" if dropping else "made") + ".")
    acts = _left_acts(p, leave)
    gone: dict[str, str] = {}
    for c in line:
        parents, _, body = graph[c]
        subject, _, rest = body.partition("\n")
        if c in joins and joins[c][0] in leave:
            gone[c] = f"the merge of {joins[c][0]}, left out"
        elif len(parents) == 1 and subject.startswith(CASCADE) \
                and subject[len(CASCADE):].strip() in acts:
            gone[c] = (f"the cascade of an act of {acts[subject[len(CASCADE):].strip()]}, left "
                       "out with it")
        elif len(parents) == 1 and (subject.startswith(EFFECTS_COMMIT)
                                    or subject.startswith(CASCADE)) \
                and _effect_owners(p, subject, rest) & leave:
            # From `v.EFFECT_TEXT_SINCE`: the effects `join --effects` wrote of a thread left out,
            # or that hold by the merge request it brings, go with it; written again by `join
            # --effects` on the join resumed, where they still hold.
            gone[c] = (f"the effects of {', '.join(sorted(_effect_owners(p, subject, rest) & leave))}"
                       ", left out with it")
        elif len(parents) == 1 and subject.startswith(CORRECTIONS):
            named = {x[len(CORRECTS):].strip() for x in rest.splitlines() if x.startswith(CORRECTS)}
            theirs = {x for x in named if x in leave or x in acts}
            if theirs:
                others = sorted(named - theirs)
                gone[c] = (f"a correction of {', '.join(sorted(theirs))}, left out with it"
                           + (f"; shared with {', '.join(others)}, whose lines go back to the "
                              "text before it, which the new review reads again" if others else ""))
    for c in line:
        parents, _, body = graph[c]
        subject, _, rest = body.partition("\n")
        reverted = [x[len(REVERTS):].strip() for x in rest.splitlines() if x.startswith(REVERTS)]
        if len(parents) == 1 and subject.startswith(REMOVAL) and reverted \
                and all(x in gone for x in reverted):
            gone[c] = "a removal of commits left out"
    return gone


def _left_ties(p: Project, who: str, n: int, heads: dict[str, str], leave: set[str],
               dropping: bool, named_acts: list[str]) -> bool:
    """The threads a resume keeps, each at the head it merges it at -- the head of now for one
    whose new delivery it takes (`_new_deliveries`) --, against the threads `leave` it leaves out
    (4.16.0, Q6): one whose code rests on a decision one of them holds stops it (False), with the
    command that leaves both; one that names an element of theirs is said."""
    if not leave:
        return True
    acts = _left_acts(p, leave)
    ties = sorted({(name, dec, f"{p.prefix}{other}" if f"{p.prefix}{other}" in leave
                    else acts[dec])
                   for name, sha in heads.items()
                   if not name[len(p.prefix):].startswith(B.PARKING)
                   for dec, other in T.decisions_on(p.root, sha, names_on(p))
                   if f"{p.prefix}{other}" in leave or dec in acts})
    if ties:
        for name, dec, holder in ties:
            say(f"{name}: its code rests on {dec}, which {holder} holds -- resumed without "
                f"{holder}, the join would bring that code without the decision.")
        say("Nothing was " + ("changed" if dropping else "made") + ". To leave them all out: `"
            + _resume_way(p, n, leave | {t[0] for t in ties}, named_acts, dropping, who) + "`.")
        return False
    for name, ident, other in _named_elsewhere(p, heads, acts):
        say(f"{name} names {ident}, of {other}, which this resume leaves out: resumed without it, "
            "the join's branch names an element it does not hold.")
    return True


def _new_deliveries(p: Project, r: dict, roles: dict, args, out: list, joins: dict,
                    newer: dict, lines: dict, waits: list[str], told: list[str]) -> list[str]:
    """A resume's thread whose merge request is open at another head than the delivery's commit
    it merged (4.16.0, D-3 a): where the thread's delivery, read at its head of now, names that
    head for each such request, the thread is merged at its head of now, each request asked of the
    forge again at the delivery that head names -- the `joined:` line says the new head, and the
    new review reads it whole --; otherwise the request waits, said. What that delivery brings
    beyond the requests of then waits too, as step 1 reads it: a merge request no
    `merge-request:` line of then names, and a change written closed with no line but under
    `--merged`. `r`, the to-do, which reads each delivery at its thread's head of now. The
    threads merged anew; the merges' lines and `joins` rewritten for them."""
    renewed: list[str] = []
    if not newer:
        return renewed
    links = {name: t.get("links", {}) for name, t in r.get("open", {}).items()}
    for c, pending in newer.items():
        name, sha, requests = joins[c]
        there = git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{name}",
                    check=False).stdout.strip()
        now = links.get(name, {})
        late = [(element, wait, now.get(element)) for element, link, head, wait in pending
                if tuple(now.get(element) or ()) != (link, head)]
        # What its delivery at the head of now brings beyond the requests of then, as step 1
        # reads it before `join` merges a thread (`_code_gate`): a merge request no
        # `merge-request:` line of the join resumed names -- delivered after then, the forge was
        # not asked of it -- waits; a change written closed with no line comes in as `--merged`
        # says.
        then = {request[1] for request in requests}
        closed = {e: s for e, s in r.get("open", {}).get(name, {}).get("implemented", {}).items()
                  if e not in then}
        more = [f"{name}, {element}: its delivery at its head of now, {there[:12] or 'none'}, "
                f"brings its merge request, {now[element][0]} @ {now[element][1][:12]}, which no "
                "`merge-request:` line of the join resumed names: delivered after then, its code "
                "was not asked of the forge, as `join` asks it before a merge"
                for element in sorted(set(now) - then)]
        # A request of then whose element names another merge request at the head of now is
        # read as a new one: the rule of one request per repository is `_code_gate`'s, not
        # `_code_check`'s.
        was = {request[1]: request[2] for request in requests}
        more += [f"{name}, {element}: its delivery at its head of now names another merge "
                 f"request, {now[element][0]}, than the `merge-request:` line of the join resumed, "
                 f"{was[element]}: its code was not asked of the forge, as `join` asks it before "
                 "a merge"
                 for element in sorted(e for e in then if now.get(e) and now[e][0] != was[e])]
        if name in args.merged:
            told += [f"{name}: {element} is written `{state}` at its head of now with no line of "
                     "its merge request, its code merged or none, as whoever runs the join says"
                     for element, state in sorted(closed.items())]
        else:
            more += [f"{name}, {element}: written `{state}` at its head of now with no line of its "
                     "merge request, which no `merge-request:` line of the join resumed names, "
                     "and nothing tells the resume its code is merged -- merged, or no code to "
                     f"merge, `--merged {name[len(p.prefix):]}`, as `join` asks it"
                     for element, state in sorted(closed.items())]
        if late or not there or more:
            waits += [f"{name}, {element}: {wait} -- its delivery at its head of now, "
                      f"{there[:12] or 'none'}, names "
                      + (f"{got[1][:12]}" if got else "no merge request of it")
                      for element, wait, got in late] + more
            continue
        fresh: list[str] = []
        for request in requests:
            thread, element, link, at = request[:4]
            link, at = tuple(now.get(element) or (link, at))
            got = _code_check(p, roles, args, thread, link, at, out, element)
            told += [f"{thread}: {x}" for x in got.get("said", [])]
            if "wait" in got or "ask" in got:
                waits.append(f"{thread}, {element}: {got.get('wait') or got.get('ask')}")
                break
            fresh.append(f"{B.MERGE_REQUEST}{thread} {element} {link} {at} {got['how']}"
                         + (f" {got['head']}" if got.get("head") else ""))
        else:
            lines[c] = fresh
            joins[c] = (name, there, requests)
            renewed.append(name)
            told.append(f"{name}: its new delivery names the head of its merge request, so it is "
                        f"merged at its head of now, {there[:12]}, not at {sha[:12]}: the new "
                        "review reads it whole")
    return renewed


def _renewed_taken(p: Project, who: str, args, roles: dict, r: dict, n: int, old: str,
                   heads: dict[str, str], renewed: list[str], leave: set[str], acts: list[str],
                   dropping: bool) -> bool:
    """The threads a resume merges at their head of now (`_new_deliveries`), taken as `join` takes
    a thread, with what it reads before a merge read at that head: that it is ready, as the to-do
    reads it (`r["ready"]`); the decisions its code rests on (`_tie_waits`), the rest of the
    threads of `heads` brought with it -- each decision as its holder's head of now holds it, as
    `join` reads a thread an open join merged before; `--finish` reads the ties again
    (`_untied`) --; those a thread of `heads` that stays rests on and it holds, as it holds them
    there, and a thread resting on one that waits, waiting too; what it brings, shown
    (`_before_merging`), and the elements of an open thread the resume does not bring that it
    names, said; the numbers it created with no reservation of its own (`_unreserved`) -- those
    the join's branch created too, before its merge, are read where that merge is made again
    (`_collisions`). Its code, beyond the requests of then, is read by `_new_deliveries`. One that
    does not pass stops the resume before anything is made (False), with the command that leaves
    it out too: it waits for a later join."""
    stays = set(heads)
    why: dict[str, list[str]] = {name: ["it is not ready there, as the to-do reads it: a join "
                                        "merges the threads that are ready"]
                                 for name in renewed if name not in r.get("ready", [])}
    for name, rows in _tie_waits(p, r, args, renewed, stays - set(renewed), resume=True).items():
        why.setdefault(name, []).extend(rows)
    # A thread that stays, at the head it is merged at, whose code rests on a decision a thread
    # merged at its head of now holds: read at that head, as `join` reads a holder; and one
    # resting on a thread that waits for what is read up to here waits too, so that the line said
    # leaves out both, as `_left_ties` would ask the run after -- not for a number read below.
    main = r.get("tree")
    while True:
        more: dict[str, list[str]] = {}
        for name in sorted(stays - set(why)):
            if name[len(p.prefix):].startswith(B.PARKING):
                continue
            for dec, other in T.decisions_on(p.root, heads[name], names_on(p)):
                holder = f"{p.prefix}{other}"
                if main is not None and main.decisions.get(dec) == "accepted":
                    continue
                tree = r.get("trees", {}).get(holder)
                held = tree.decisions.get(dec) if tree is not None else None
                if holder in why:
                    more.setdefault(name, []).append(
                        f"its code rests on {dec}, which {holder} holds, and {holder} waits too")
                elif holder in renewed and held != "accepted":
                    more.setdefault(name, []).append(
                        f"its code rests on {dec}, which {holder}, at its head of now "
                        f"{heads[holder][:12]}, does not hold accepted ({held or 'not there'}): "
                        "it waits until the decision is taken there")
        if not more:
            break
        why.update(more)
    if not why:
        _before_merging(p, r, renewed, sorted(stays), roles)
        reserved = {tag.rsplit("/", 1)[-1]: c.get("branch", "")
                    for tag, c in p.held(B.RESERVED_REF).items()}
        for name, ident, other in _named_elsewhere(
                p, {x: heads[x] for x in renewed},
                {i: o for i, o in reserved.items()
                 if o in r.get("open", {}) and o not in stays and o not in leave}):
            say(f"{name} names {ident}, reserved for {other}, which this join does not bring: "
                "merged without it, the join's branch names an element it does not hold.")
        for name in renewed:
            unheld = _unreserved(p, name, heads[name])
            if unheld:
                why[name] = [f"it created {', '.join(unheld)} with no reservation of its own -- "
                             "written with none, or reserved for another branch --, which "
                             "`BR003` asks: the skill of whoever holds it renumbers it on its "
                             "branch (`work.py renumber`)"]
    if not why:
        return True
    say(f"{old} is not resumed: a thread merged at its head of now comes in as `join` takes a "
        "thread, with what `join` reads before a merge read at that head, and a thread that "
        "stays, at the head it is merged at, rests on the decisions it holds there.")
    for name, rows in why.items():
        for row in rows:
            say(f"  - {name}, at {heads[name][:12]}: {row}")
    say(f"To resume it without {'them' if len(why) > 1 else 'that thread'}, which "
        f"{'wait' if len(why) > 1 else 'waits'} for a later join: "
        f"`{_resume_way(p, n, set(leave) | set(why), acts, dropping, who)}`. Nothing was "
        + ("changed" if dropping else "made") + ".")
    return False


def _left_said(p: Project, old: str, branch: str, joins: dict, leave: set[str],
               renewed: list[str]) -> None:
    """What a resume says of the threads it left out, and of those it merged at a new head."""
    if renewed:
        say(f"Merged at their head of now, their new delivery: {', '.join(renewed)} -- the "
            "`joined:` line says the new head, and the new review reads the thread whole.")
    if not leave:
        return
    say(f"Left out of {branch}: {', '.join(sorted(leave))}. Each keeps its branch and its claims, "
        "as after `join --abandon`, and waits for a later join; no merge of it is on the new "
        "branch, so `--close` does not touch it.")
    for name, sha, requests in joins.values():
        if name not in leave:
            continue
        for request in requests:
            thread, element, link, at, how = request[:5]
            merged = how in ("merged", "merged-elsewhere")
            if not merged and how in B.MERGE_METHODS and GITHUB_PR.fullmatch(link):
                pr = _gh_json(_gh("pr", "view", link, "--json", "state"))
                merged = bool(pr) and pr.get("state") == "MERGED"
            if merged:
                say(f"{name}: its code, {link} ({element}), is merged on the forge and stays "
                    "merged there: the join after counts it merged, as after `join --abandon`.")


def _drop_abandons(p: Project, who: str, tree: Path, branch: str, made: list[str],
                   old: str, way: str, n: int | None = None) -> bool:
    """`join --drop`, its line built: the open join abandoned and its tip kept
    (`_join_abandon`), what it says but the line that resumes it -- this run resumes it. Refused,
    what this run made is removed and the join is open as it was. Stopped otherwise -- an
    interruption, an error it does not refuse --, what this run made is removed all the same,
    and the stop goes on: whether the abandonment reached the remote, `list` says, and `way`
    resumes the join where it did."""
    said = io.StringIO()
    # From the plugin's 4.17.0 the line that resumes it ends with what `_tidy` removed here, or
    # with what stays and the line that removes it: that part alone is shown.
    tail = lambda x: min((i for i in (x.find("Removed here: "), x.find("Here: ")) if i >= 0),
                         default=-1)
    shown = lambda: sys.stdout.write("".join(
        x if not x.startswith("To resume it") else x[tail(x):] if tail(x) >= 0 else ""
        for x in said.getvalue().splitlines(True)))
    try:
        with contextlib.redirect_stdout(said):
            _join_abandon(p, who, n)
    except BaseException as e:           # an interruption too: what this run made goes back
        shown()
        _resume_back(p, tree, branch, made)
        if isinstance(e, SystemExit):
            say(f"{old} could not be abandoned, so it is not resumed: what this run made here is "
                "removed, and the join is open as it was -- but where the remote did not answer "
                "the push, the abandonment may have landed: `list` says, and then "
                f"`{way}` resumes it without what this run left.")
        else:
            say(f"The abandonment of {old} stopped ({(str(e) or type(e).__name__)[-300:]}), so "
                f"it is not resumed: what this run made here is removed. Whether {old} is still "
                "open, `list` says: open, it is as it was; abandoned, its tip is kept in "
                f"`salvataggio/`, and `{way}` resumes it without what this run left.")
        raise
    shown()
    return True


def _resume_back(p: Project, tree: Path, branch: str, made: list[str]) -> None:
    """What a resume made here removed: the operation in progress in its copy, the copy and the
    branch, those this run created and no other."""
    if "copy" in made:
        for verb in ("cherry-pick", "merge"):
            git(tree, verb, "--abort", check=False)
        git(p.root, "worktree", "remove", "--force", "--force", str(tree), check=False)
        git(p.root, "worktree", "prune", check=False)
    if "branch" in made:
        git(p.root, "branch", "-D", branch, check=False)


def _resume_stopped(p: Project, who: str, n: int, old: str, root: str, tip: str,
                    stop: BaseException, acts: list[str], leave: set[str] = frozenset(),
                    dropping: bool = False) -> None:
    """What a stopped resume says: where, what, the commits of the saved line that wrote the files
    left, and the way on -- an act among their writers left too, `--drop-act`, or a new join. From
    4.16.0 a thread among them -- its merge, or a correction of it -- left too, `--without`, or
    `--drop` where the resume leaves a thread out of the open join (`dropping`), which a stop
    leaves open as it was; and the threads the stop names, those left too."""
    if not isinstance(stop, _Stopped):
        say(f"The resume of {old} stopped" + (" on a refusal, said above" if isinstance(
            stop, SystemExit) else f": {(str(stop) or type(stop).__name__)[-300:]}")
            + ". Nothing was opened: the branch and the copy this run made are removed, nothing "
            "was pushed" + (f"; {old} is open as it was." if dropping else "."))
        return
    at = f"{stop.sha[:12]} `{stop.subject}`" if stop.sha else stop.subject
    say(f"The resume of {old} stopped at {at}: {stop.why}"
        + (f", in {', '.join(stop.paths)}" if stop.paths else "") + ".")
    if stop.threads:
        say(f"Without {', '.join(stop.threads)}, which "
            + ("wait" if len(stop.threads) > 1 else "waits") + " for a later join: "
            f"`{_resume_way(p, n, set(leave) | set(stop.threads), acts, dropping, who)}`"
            + ("." if dropping else "; or a new join.")
            + " Nothing was opened: the branch and the copy this run made are removed, nothing "
            "was pushed" + (f"; {old} is open as it was." if dropping else "."))
        return
    saved_line = B.join_line(p.root, tip, p.base)
    owners, _, _ = _join_owners(p, saved_line, old)
    on = set(saved_line.commits)
    writers: dict[str, str] = {}
    for path in stop.paths:
        rows = git(p.root, "--literal-pathspecs", "log", "--full-history", "--no-merges",
                   "--format=%H%x00%s", f"{root}..{tip}", "--", path.split(" (", 1)[0],
                   check=False).stdout.splitlines()
        named = [(c, s) for c, _, s in (r.partition("\x00") for r in rows)
                 if c in on or c in owners]
        for c, s in named:
            writers[c] = s
        say(f"  {path}, written on the line of {old} by: "
            + ("; ".join(f"{c[:12]} {s}" for c, s in named) or "no commit of the line"))
    more = sorted({o for c in writers for o in owners.get(c, ()) if not o.startswith(p.prefix)}
                  - set(acts) - set(_left_acts(p, set(leave))))
    threads = sorted({o for c in writers for o in owners.get(c, ()) if o.startswith(p.prefix)}
                     - set(leave))
    if more:
        say(f"To resume it without what an act wrote there: "
            f"`{_resume_way(p, n, leave, set(acts) | set(more), dropping, who)}`.")
    if threads:
        say(f"Without what a thread wrote there -- its merge, or a correction of it: "
            f"`{_resume_way(p, n, set(leave) | set(threads), acts, dropping, who)}`.")
    if not more and not threads and dropping:
        jflag = f" --join {n}" if areas_locked(p) else ""
        say(f"No other act or thread of {old} wrote it: {old} stays open as it was, and what is "
            f"left out of it is left with `join --abandon{jflag}` and a new join.")
    elif not more and not threads:
        say(f"No act of {old} wrote it: open a new join, `join --who \"{who}\"` with the threads "
            "to merge.")
    elif not dropping:
        say("Or a new join.")
    say("Nothing was opened: the branch and the copy this run made are removed, nothing was "
        "pushed" + (f"; {old} is open as it was." if dropping else "."))


def _owed(root: Path, merge: str) -> None:
    """What the merge `merge` produced that nobody has read, as `LC006` sees it, said as `sync`
    says it: the regenerated union is not among them."""
    r = _validator("--root", str(root), "--json", "--stale-days", "36500")
    try:
        found = json.loads(r.stdout).get("findings", []) if r.stdout.strip() else None
    except json.JSONDecodeError:
        found = None
    if found is None:
        say("The validator gave no report after the merge, so which documents owe a reading is "
            "not known: run it, and reread what `LC006` names.")
        return
    owed = sorted({f["path"] for f in found if f["code"] == "LC006" and merge[:12] in f["message"]})
    if owed:
        say("The merge produced a version of these living documents that neither side had, "
            "and a merge records no reading: reread each, and have them attested in one command "
            "-- each proposed with `attest.py --propose`, then the person's `attest.py --all "
            "<code>`, "
            f"which commits them on their own: {', '.join(owed)}.")


def _pinned_options(p: Project, args) -> None:
    """`--join` and `--widen` are of `v.AREA_LOCKS_SINCE` pinned on the main line: below, one join
    at a time, and nothing to choose or to take."""
    used = [f for f, on in (("--join", getattr(args, "which", None) is not None),
                            ("--widen", bool(getattr(args, "widen", None)))) if on]
    if used and not areas_locked(p):
        v.refuse(f"`{'` and `'.join(used)}` are of {v.AREA_LOCKS_SINCE} pinned on {p.base}, "
                 f"which pins {B.project_at(p.root, p.base).get('framework_version')}: below it "
                 f"one join is open at a time, holding every area. Adopt {v.AREA_LOCKS_SINCE} "
                 "first, at a join. Nothing was done.")


def cmd_join(p: Project, args) -> int:
    # From `v.AREA_LOCKS_SINCE`: `--join <n>` says which join a step works on, `--widen <area>`
    # the areas a join opens with, or takes more of. A resume is a join of its own.
    if getattr(args, "which", None) is not None and getattr(args, "resume", None) is not None:
        v.refuse("`--join` says which open join a step works on, and `--from` resumes a join "
                 "abandoned as a join of its own, with a number of its own: not both.")
    if getattr(args, "widen", None) and (
            args.finish or args.merge or args.close or args.abandon
            or getattr(args, "corrections", False) or getattr(args, "drop_act", None)
            or getattr(args, "effects", False)
            or getattr(args, "drop", None) or getattr(args, "resume", None) is not None):
        v.refuse("`--widen` says the areas of a join when it opens, beside its threads or "
                 "`--no-threads`, or takes them for the open join, alone: not with `--finish`, "
                 "`--merge`, `--close`, `--abandon`, `--effects`, `--corrections`, `--drop-act`, "
                 "`--drop` or `--from`.")
    # A join abandoned resumed (`v.PARTIAL_LANDING_SINCE`): it fetches and pushes, `--drop-act`
    # with it included, so that the saved tips and the reservations are the remote's.
    if getattr(args, "without", None) and getattr(args, "resume", None) is None:
        v.refuse("`--without` goes with `--from`: it resumes a join abandoned without that "
                 "thread. On the join that is open, `--drop <thread>` leaves it out.")
    if getattr(args, "resume", None) is not None:
        if getattr(args, "drop", None):
            v.refuse("`--drop` leaves a thread out of the join that is open, `--from` resumes one "
                     "abandoned: with `--from`, `--without <thread>` leaves it out.")
        if args.threads or args.no_threads or args.finish or args.merge or args.close \
                or args.abandon or getattr(args, "corrections", False) \
                or getattr(args, "effects", False) or getattr(args, "review", None):
            v.refuse("`--from` resumes a join abandoned with the threads it merged: no thread is "
                     "named with it, nor `--no-threads`, `--finish`, `--merge`, `--close`, "
                     "`--abandon`, `--corrections` or `--review`, which are of the other steps. "
                     "`--without`, `--drop-act`, `--out` and the answers of step 1 go with it.")
        if args.resume < 1:
            v.refuse(f"`--from {args.resume}`: the number of a join, as its branch "
                     f"`{p.prefix}{B.JOIN}<n>` carries it.")
        if getattr(args, "out", None):
            args.out = _outside(p, args.out, "the diffs of the commits after a delivery are")
        roles, who = _joiner(p, args)
        for flag in ("merged", "merged_elsewhere"):
            setattr(args, flag, {x if x.startswith(p.prefix) else p.prefix + x
                                 for x in getattr(args, flag) or []})
        before = set(_open_joins(p)) if _tracker_on(p) else None
        done = _join_resume(p, who, args, roles)
        if done == 0 and before is not None:
            _joins_opened(p, before, who)
        return done
    # A thread left out of the open join (4.16.0, Q6): the resume built, the join abandoned and
    # the resume opened, so it fetches and pushes, `--drop-act` with it included.
    if getattr(args, "drop", None):
        if args.threads or args.no_threads or args.finish or args.merge or args.close \
                or args.abandon or getattr(args, "corrections", False) \
                or getattr(args, "effects", False) or getattr(args, "review", None):
            v.refuse("`--drop` leaves a thread the open join merged out of it: no thread is named "
                     "with it, nor `--no-threads`, `--finish`, `--merge`, `--close`, `--abandon`, "
                     "`--corrections` or `--review`, which are of the other steps. `--drop-act`, "
                     "`--out` and the answers of step 1 go with it.")
        if getattr(args, "out", None):
            args.out = _outside(p, args.out, "the diffs of the commits after a delivery are")
        roles, who = _joiner(p, args)
        _pinned_options(p, args)
        for flag in ("merged", "merged_elsewhere"):
            setattr(args, flag, {x if x.startswith(p.prefix) else p.prefix + x
                                 for x in getattr(args, flag) or []})
        # The tracker (4.18.0): the join left is abandoned, its resume opened.
        left = _join_before(p, getattr(args, "which", None), who, "--drop")
        before = set(_open_joins(p)) if left else None
        done = _join_leave(p, who, args, roles)
        if done == 0 and left:
            if left[2] not in _open_joins(p):
                _tell_join(p, left, "abandoned", who)
            _joins_opened(p, before, who)
        return done
    # The two steps of the review that work on the join's copy alone: no fetch, no push, so that
    # under the sandbox they are the session's (`v.PARTIAL_LANDING_SINCE`).
    if getattr(args, "take", None) and not getattr(args, "effects", False):
        v.refuse("`--take` goes with `--effects`: it says which effect is written where two meet.")
    local = getattr(args, "corrections", False) or getattr(args, "drop_act", None) \
        or getattr(args, "effects", False)
    if local and (args.threads or args.no_threads or getattr(args, "review", None)
                  or getattr(args, "merged", None) or getattr(args, "merged_elsewhere", None)
                  or getattr(args, "out", None)):
        v.refuse("`--effects`, `--corrections` and `--drop-act` work on the join that is open; its "
                 "threads were named when it was opened, and are not named here, nor `--review`, "
                 "`--merged`, `--merged-elsewhere` or `--out`, which are of the other steps.")
    if getattr(args, "out", None):
        args.out = _outside(p, args.out, "the diffs of the commits after a delivery are")
    roles, who = _joiner(p, args, fetch=not local)
    _pinned_options(p, args)
    which = getattr(args, "which", None)
    if getattr(args, "effects", False):
        return _join_effects(p, who, which, getattr(args, "take", None) or [])
    if getattr(args, "corrections", False):
        return _join_corrections(p, who, which)
    if getattr(args, "drop_act", None):
        return _join_drop(p, who, args.drop_act, which)
    # The threads the answers of step 1 name, as `join` names them: with the prefix or without.
    for flag in ("merged", "merged_elsewhere"):
        setattr(args, flag, {x if x.startswith(p.prefix) else p.prefix + x
                             for x in getattr(args, flag) or []})
    review = getattr(args, "review", None)
    if review and not args.finish:
        v.refuse("`--review` says which review a join had, and only `--finish` writes it.")
    if args.finish:
        return _join_finish(p, who, review, which)
    for flag, step in (("merge", _join_merge), ("close", _join_close),
                       ("abandon", _join_abandon)):
        if getattr(args, flag):
            # The tracker (4.18.0): the join landed or abandoned, read before the step, after
            # which its branch may be gone; told only once the step did its work.
            told = _join_before(p, which, who, f"--{flag}")
            done = step(p, who, which)
            if told and flag == "abandon" and done == 0:
                _tell_join(p, told, "abandoned", who)
            elif told and flag != "abandon" and _tip_landed(p, told[3]):
                # Landed, whatever the step said after: a `--close` finishing one, or a `--merge`
                # whose close kept a thread.
                _tell_join(p, told, "landed", who)
            return done
    if getattr(args, "widen", None) and not args.threads and not args.no_threads:
        return _join_widen(p, who, args, roles)
    before = set(_open_joins(p)) if _tracker_on(p) else None
    done = _join_start(p, who, args, roles)
    if done == 0 and before is not None:
        _joins_opened(p, before, who)
    return done


# ─────────────────────────────────────────────────────────────────────────────
# sync

OURS, BASE, THEIRS, END = "<<<<<<< ", "||||||| ", "=======", ">>>>>>> "


class Unreadable(ValueError):
    """A conflict whose markers do not close, or have no common ancestor: not for a script."""


def _hunks(text: str) -> list:
    """The lines of a file in conflict, as plain lines and diff3 hunks (ours, base, theirs)."""
    out, cur, part = [], None, None
    for line in text.split("\n"):
        if cur is None and line.startswith(OURS):
            cur, part = {"ours": [], "base": [], "theirs": [], "open": line}, "ours"
        elif cur is not None and part == "ours" and line.startswith(BASE):
            part, cur["base_mark"] = "base", line
        elif cur is not None and part in ("ours", "base") and line == THEIRS:
            if "base_mark" not in cur:
                raise Unreadable("a conflict without its common ancestor")
            part = "theirs"
        elif cur is not None and part == "theirs" and line.startswith(END):
            cur["close"] = line
            out.append(cur)
            cur = part = None
        elif cur is not None:
            cur[part].append(line)
        else:
            out.append(line)
    if cur is not None:
        raise Unreadable("a conflict whose markers do not close")
    return out


def _attestation_part(lines: list[str]) -> bool:
    """Lines that are an attestation block and nothing else, by the validator's own reading of
    where the block ends: an indented line under `last_review`, or under a `review_scope` with
    a plain value, is a comment and is text."""
    inside = {i for a, b in v.attestation_spans(lines, 0, len(lines)) for i in range(a, b)}
    return all(i in inside or not line.strip() for i, line in enumerate(lines))


# A key of a YAML mapping at the start of a line; an entry of a register; the heading of one.
KEY_LINE = re.compile(r"^(?P<indent> *)(?:'[^']*'|\"[^\"]*\"|[^\s#:'\"-][^:]*):(?:\s|$)")
ENTRY_KEY = re.compile(r"^(?P<indent> +)[A-Z]{2,3}-\d+:\s*$")
ENTRY_HEADING = re.compile(r"^###\s+(?:OD|KI)-\d+")


def _whole_keys(lines: list[str]) -> int | None:
    """The indentation of `lines` when they are whole keys of one mapping, each with what is
    indented under it; None otherwise."""
    first = KEY_LINE.match(lines[0]) if lines else None
    if first is None:
        return None
    indent = len(first.group("indent"))
    for line in lines[1:]:
        lead = len(line) - len(line.lstrip(" "))
        if line.strip() and not (lead > indent or (lead == indent and KEY_LINE.match(line))):
            return None
    return indent


def _keys_of(lines: list[str], indent: int) -> dict | None:
    """The keys `lines` hold, read as YAML with every key written once; None if they do not
    read so."""
    try:
        got = S.load("\n".join(line[indent:] for line in lines))
    except (v.yaml.YAMLError, ValueError, TypeError):    # DuplicateKey, or a date like 2026-09-31
        return None
    return got if isinstance(got, dict) else None


def _added(base: list[str], side: list[str]) -> list[str] | None:
    """The lines `side` added to `base`, when it only added: every line of the base still
    there, in its order."""
    ops = difflib.SequenceMatcher(None, base, side, autojunk=False).get_opcodes()
    if any(tag in ("replace", "delete") for tag, *_ in ops):
        return None
    return [line for tag, _, _, j1, j2 in ops if tag == "insert" for line in side[j1:j2]]


def _thread_added(p: dict, branch_ours: bool, start: int, inside_fm: bool,
                  ours_lines: list[str], after: str | None) -> list[str] | None:
    """The main line's side with the lines the thread added after it, in an open register, when
    the main line changed or removed lines of the base, the thread only added, in one place,
    and what it added stands by itself: parking lines, under the level-one heading that starts
    with `# §3`; a whole entry, in the body from its heading to the next heading, `---` or the
    end of the file, or in the front matter a whole key of `entries:`, with the main line's side
    still inside `entries:`. None otherwise, and the hunk is a person's: a line under an entry
    the main line moved would land, with no conflict, under another."""
    thread, main = (p["ours"], p["theirs"]) if branch_ours else (p["theirs"], p["ours"])
    if not p["base"] or main == p["base"]:
        return None
    ops = difflib.SequenceMatcher(None, p["base"], thread, autojunk=False).get_opcodes()
    inserts = [i1 for tag, i1, *_ in ops if tag == "insert"]
    if len(inserts) != 1:
        return None
    added = _added(p["base"], thread)
    if not added:
        return None
    if inside_fm:
        first = ENTRY_KEY.match(added[0])
        if first is None or _whole_keys(added) != len(first.group("indent")):
            return None
        indent = len(first.group("indent"))
        parent = next((l for l in reversed(ours_lines[:start])
                       if l.strip() and len(l) - len(l.lstrip(" ")) < indent), "")
        inside = all(len(l) - len(l.lstrip(" ")) >= indent for l in main if l.strip())
        return main + added if parent.strip() == "entries:" and inside else None
    heading = next((l for l in reversed(ours_lines[:start]) if l.startswith("# ")), "")
    # Still under `# §3` where the thread wrote, and where the result puts it: no level-one
    # heading in the base before that point, nor on the main line's side.
    parked = (heading.startswith("# §3")
              and not any(l.startswith("# ") for l in p["base"][:inserts[0]] + main))
    whole = bool(ENTRY_HEADING.match(added[0])) and (
        after is None or after.startswith("#") or after.strip() == "---")
    return main + added if parked or whole else None


def _front_matter_reads(text: str) -> bool:
    lo, hi = v._front_matter_lines(text)
    if hi <= lo:
        return True
    try:
        S.load("\n".join(text.split("\n")[lo:hi]))
    except (v.yaml.YAMLError, ValueError, TypeError):
        return False
    return True


PICKED_ATTESTATION = "attestation block: the commit taken again's, the latest reading"


def resolve(text: str, rel: str, additive: bool = False, branch_ours: bool = True,
            main_line: str | None = None, picked: bool = False) -> tuple[str, int, list[str]]:
    """Resolve the hunks of one file that are mechanical. Returns the text, how many hunks
    are left for a person, and one line per hunk saying what was done with it. Raises
    `Unreadable` for markers it cannot parse, and the file is then left whole for a person.

    `additive` -- a merge of the main line in a project in the additive mode -- adds two rules:
    keys both sides added to one map of the front matter are all kept, and lines a thread only
    added are put back over what the main line changed, where they stand by themselves (see
    `_thread_added`). Either one holds only if the front matter it leaves reads as YAML with
    every key written once; otherwise the file is resolved without them. `branch_ours` says
    which side is the thread: `ours` in `sync`, `theirs` in a join, where the main line is.

    `main_line`, in a merge on a join's branch, the side -- `ours` or `theirs` -- that is the
    main line, or the join's branch built on it: a conflict all inside an attestation block takes
    that side's (from the plugin's 4.17.0, D12), and the document is reread after the merge with
    the join's others, in its one attestation (`attest.py --all`). Elsewhere, `None`, this
    branch's, as before. `picked`, in a commit a resume takes again by a cherry-pick: that
    commit's, the latest reading -- a person's attestation over a merge of the main line a plugin
    before 4.17.0 settled with the join's block, which the resume merges again with the main
    line's (4.17.0)."""
    parts = _hunks(text)
    ours = "\n".join(l for p in parts for l in ([p] if isinstance(p, str) else p["ours"]))
    ours_lines = ours.split("\n")
    lo, hi = v._front_matter_lines(ours)
    names = v.GENERATED_REGIONS.get(rel, (None, ()))[1]
    regions = [(ours[:m.start()].count("\n"), ours[:m.end()].count("\n"))
               for m in v.REGION.finditer(ours) if m.group("name") in names]
    out, left, done, at, ruled = [], 0, [], 0, False
    # What the front matter would read with every hunk left to a person taken from this branch:
    # the check of the two rules, which a hunk with its markers still in would make fail.
    probe: list[str] = []
    register = rel.rsplit("/", 1)[-1] == "OPEN.md"
    for n, p in enumerate(parts):
        if isinstance(p, str):
            out.append(p)
            probe.append(p)
            at += 1
            continue
        start = at
        inside_fm = lo <= start < hi
        indent = _whole_keys(p["ours"]) if additive and inside_fm and not p["base"] else None
        # What the result puts after this hunk: a plain line, the end, or a hunk, whose side in
        # the result is not known yet -- and then a whole entry is not taken as standing alone.
        after = next(((q if isinstance(q, str) else "\0") for q in parts[n + 1:]
                      if not isinstance(q, str) or q.strip()), None)
        thread = (_thread_added(p, branch_ours, start, inside_fm, ours_lines, after)
                  if additive and register else None)
        if inside_fm and all(_attestation_part(p[k]) for k in ("ours", "base", "theirs")):
            chosen, why = ((p["theirs"], PICKED_ATTESTATION) if picked else
                           (p[main_line], "attestation block: the main line's; the document is "
                            "reread after the merge, in the join's one attestation")
                           if main_line else
                           (p["ours"], "attestation block: this branch's, to be reread after the "
                                       "merge"))
        elif any(a < start < b for a, b in regions):
            chosen, why = p["theirs"], "generated region: the side merged in, regenerated after"
        elif (rel.endswith(".md") and start >= hi and not p["base"]
              and p["ours"] and p["theirs"]):
            # Every line of both, and no line dropped because it looks like one of the other's:
            # a repeated table header or field label is not a duplicate of the entry it heads.
            chosen = p["ours"] + p["theirs"]
            why = "lines both sides added at one place of the body: all kept, this branch's first"
        elif (indent is not None and p["theirs"] and _whole_keys(p["theirs"]) == indent
              and (both := _keys_of(p["ours"] + p["theirs"], indent)) is not None
              and len(both) == len(_keys_of(p["ours"], indent) or {})
              + len(_keys_of(p["theirs"], indent) or {})):
            chosen, why, ruled = (p["ours"] + p["theirs"],
                                  "keys both sides added to one map: all kept", True)
        elif thread is not None:
            chosen, why, ruled = (thread, "lines the thread only added, put back over what the "
                                          "main line changed", True)
        else:
            out += [p["open"], *p["ours"], p["base_mark"], *p["base"], THEIRS, *p["theirs"],
                    p["close"]]
            probe += p["ours"]
            left += 1
            at += len(p["ours"])
            done.append(f"line {start + 1}: content, left for a person")
            continue
        out += chosen
        probe += chosen
        at += len(p["ours"])
        done.append(f"line {start + 1}: {why}")
    if ruled and not _front_matter_reads("\n".join(probe)):
        # The two rules left keys twice: a person reads it.
        return resolve(text, rel, main_line=main_line, picked=picked)
    return "\n".join(out), left, done


def _markers(top: Path, paths: list[str]) -> list[str]:
    """The staged files that still carry the opening or closing marker of a conflict."""
    out = []
    for path in paths:
        full = top / path
        try:
            text = full.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        if any(l.startswith((OURS, END)) for l in text.split("\n")):
            out.append(path)
    return out


def _collisions(p: Project, mine: str, theirs: str) -> list[str]:
    """Identifiers both sides created since they parted, as `scope:ID` where the scope matters.
    Against every common ancestor: two clones that both merged the main line share two."""
    try:
        start = B.shared(p.root, mine, theirs, p.registry, p.scan)
    except B.BranchError as e:
        v.refuse(f"the common history of {mine} and {theirs} could not be read: {e}")
    both = p.numbered((p.view(mine).ids() - start) & (p.view(theirs).ids() - start))
    return sorted(i if s == "*" else f"{s.removeprefix('product:')}:{i}" for s, i in both)


def _unreserved(p: Project, name: str, sha: str) -> list[str]:
    """The numbers thread `name` (at `sha`) created since it parted from the main line with no
    reservation made for it, as `scope:ID` where the scope matters: the `BR003` the thread's
    own branch shows, stricter than the join's branch, where a reservation made for any thread
    the join merged passes. Read from the reservations the last fetch brought; a lightweight
    tag is none, as `BR003` reads it."""
    try:
        start = B.shared(p.root, sha, p.base, p.registry, p.scan)
    except B.BranchError as e:
        v.refuse(f"the common history of {name} and {p.base} could not be read: {e}")
    held = p.held(B.RESERVED_REF)
    out = []
    for scope, ident in sorted(p.numbered(p.view(sha).ids() - start)):
        tag = ident if scope == "*" else f"{scope.removeprefix('product:')}/{ident}"
        made = held.get(tag) or {}
        if made.get("branch") != name or git(p.root, "cat-file", "-t", made["object"],
                                             check=False).stdout.strip() != "tag":
            out.append(ident if scope == "*" else f"{scope.removeprefix('product:')}:{ident}")
    return out


def _settle(p: Project, root: Path, top: Path, where: str, additive: bool,
            branch_ours: bool, main_line: str | None = None) -> list[str]:
    """Resolve what is mechanical in the merge in progress in `top`, and stage it: the files
    left for a person. `branch_ours` says which side is the thread -- this branch in `sync`, the
    side merged in at a join; `main_line`, on a join's branch, which side is the main line, whose
    attestation block a conflict all inside one takes (`resolve`)."""
    left_files: list[str] = []
    unmerged = git(top, "ls-files", "-u", "-z").stdout
    stages: dict[str, set[str]] = {}
    for row in filter(None, unmerged.split("\0")):
        meta, _, path = row.partition("\t")
        stages.setdefault(path, set()).add(meta.split()[2])
    arts = v.discover(root, p.scan, p.registry, B._Sink())
    generated = {str(x.relative_to(root)).replace("\\", "/")
                 for x in v.build_indices(root, arts)}
    for path, have in sorted(stages.items()):
        if where and not path.startswith(where):
            left_files.append(f"{path} (from the repository's top)")
            say(f"{path}: outside the documentation, left for a person.")
            continue
        rel = path[len(where):] if where else path
        full = top / path
        if not {"2", "3"} <= have:
            gone = "the side merged in" if "3" not in have else "this branch"
            left_files.append(rel)
            say(f"{rel}: deleted on {gone} and changed on the other side, left for a person.")
            continue
        ours = git(top, "show", f":2:{path}", check=False).stdout
        theirs = git(top, "show", f":3:{path}", check=False).stdout
        if rel in generated and v.GENERATED_MARK in ours and v.GENERATED_MARK in theirs:
            git(top, "checkout", "--theirs", "--", path)
            git(top, "add", "--", path)
            say(f"{rel}: written whole by the generator; taken from the side merged in, "
                "regenerated below.")
            continue
        if "1" not in have:
            left_files.append(rel)
            say(f"{rel}: created on both sides with different content, left for a person.")
            continue
        try:
            raw = full.read_bytes().decode("utf-8")
            crlf = "\r\n" in raw           # any CRLF and the file is written back CRLF throughout
            text = raw.replace("\r\n", "\n")
            if not any(l.startswith(OURS) for l in text.split("\n")):
                # Unmerged and no markers: a file git would not merge line by line (`-merge`,
                # `binary`), a change of mode, markers of another size. Never this branch's
                # by default.
                raise Unreadable("in conflict and without markers")
            resolved, left, done = resolve(text, rel, additive=additive, branch_ours=branch_ours,
                                           main_line=main_line)
        except UnicodeDecodeError:
            left_files.append(rel)
            say(f"{rel}: not text, left for a person.")
            continue
        except Unreadable as e:
            left_files.append(rel)
            say(f"{rel}: {e}, left whole for a person.")
            continue
        # The line endings the file had: a working tree on Windows keeps CRLF.
        full.write_bytes((resolved.replace("\n", "\r\n") if crlf else resolved).encode("utf-8"))
        for line in done:
            say(f"{rel}, {line}")
        if left:
            left_files.append(rel)
        else:
            git(top, "add", "--", path)
    return left_files


def _landed_at(p: Project, branch: str) -> str | None:
    """The commit at which a join landed this work branch, when the branch is gone from the
    remote: the `joined:` line of the join's commit on the main line. None otherwise -- a branch
    that was never pushed is not one a join landed, whatever its tip."""
    if git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{branch}",
           check=False).returncode == 0:
        return None
    return _landings(p).get(branch)


_LANDINGS: dict[tuple[str, str], dict[str, str]] = {}


def _landings(p: Project) -> dict[str, str]:
    """Each branch a join landed, with the commit it landed: the `joined:` lines of the signed
    commits and of the merges of `join` on the main line, walked as a join's (`B.join_line`) --
    not a line, or a trailer, written in a thread a join merged --, the most recent first, in
    the order of `git log` as before: the walk takes the whole first-parent chain before a second
    parent, so that a join landed by a fast-forward would come before a later one. A merge of
    `join` counts too: a thread merged after the last signature and landed by hand is on the main
    line all the same. Read once per command and main line."""
    head = git(p.root, "rev-parse", "--verify", "-q", f"{p.base}^{{commit}}", check=False).stdout.strip()
    key = (str(p.root), head)
    if key not in _LANDINGS:
        line, out = B.join_line(p.root, head), {}
        walked, joins = set(line.commits), set(line.joins)
        for c in (c for c in line.graph if c in walked):
            parents, signer, body = line.graph[c]
            for name, sha in B.marked_lines(body, B.JOINED, (2,)):
                if signer or (c in joins and sha == parents[1]):
                    out.setdefault(name, sha)
        _LANDINGS[key] = out
    return _LANDINGS[key]


def _landed_note(p: Project, branch: str, sha: str) -> str:
    after = git(p.root, "log", "--oneline", f"{sha}..{branch}", check=False).stdout.strip()
    return (f"{branch} was landed by a join, at {sha[:12]}, and deleted from {p.remote}: brought "
            "up to date and pushed, it would come back without its claims. "
            + (f"These commits came after the join, and are not on the main line -- take them "
               f"into a thread of their own, or drop them; that is yours to decide:\n{after}\n"
               if after else "")
            + f"Remove it here: {_remove_hint(p, branch, force=bool(after))}.")


def _in_use(path: Path, root: Path) -> str:
    """Why a session may be working in the worktree at `path`, which a step would remove; "" where
    none is: this command's folder, or its `--root`, inside it; else, where `/proc` tells --
    Linux, WSL --, the folder of a process of this user inside it, Claude Code's among them, which
    keeps the folder its session started in, and where the guard reads that session's place from.
    Where it cannot be told -- no `/proc`, as on macOS -- a session may be there (4.17.0). Under
    WSL a process of Windows -- an editor, a session on `\\wsl$` -- is not in `/proc`, and the
    worktree goes all the same: it loses nothing that is not made again, since one with a change,
    a file no commit has, a repository nested in it, an environment file or what is under a
    `.claude` folder stays (`_tidy`)."""
    target = str(path.resolve())

    def inside(where: str) -> bool:
        return where == target or where.startswith(target.rstrip(os.sep) + os.sep)
    try:
        here = os.getcwd()
    except OSError:
        here = ""
    if inside(here) or inside(str(root.resolve())):
        return "this command runs in it"
    proc = Path("/proc")
    try:
        if not (proc / "self" / "cwd").is_symlink():
            return "whether a session works in it cannot be told on this system"
        pids = [e for e in proc.iterdir() if e.name.isdigit()]
    except OSError:
        return "whether a session works in it cannot be told on this system"
    for entry in pids:
        try:
            if inside(os.readlink(entry / "cwd")):
                return "a process has its folder in it, a session perhaps"
        except OSError:
            continue                     # gone, or somebody else's
    return ""


def _lost(rel: str, tree: Path) -> str:
    """What a file or folder git ignores at `rel` in the worktree `tree` holds that nothing makes
    again, and removing the worktree would lose: a repository nested in it -- a folder with a
    `.git`, folder or file, `_meta/digest/` among them, whose commits may be nowhere else --, an
    environment file, `.env` or `.env.*` at any depth, or what is under a `.claude` folder; ""
    for what a build, a run or an install makes again -- a cache, `__pycache__`,
    `node_modules`, what a build writes."""
    parts = rel.rstrip("/").split("/")
    if rel.endswith("/") and (tree / rel / ".git").exists():
        return "a repository nested in it"
    if ".claude" in parts[:-1] or parts[-1] == ".claude":
        return "under a .claude folder"
    if parts[-1] == ".env" or parts[-1].startswith(".env."):
        return "an environment file"
    return ""


def _unkept(path: str) -> tuple[str, str]:
    """Why the worktree at `path` holds what removing it would lose -- a change, a file no commit
    has, or a file git ignores that nothing makes again (`_lost`) -- or "", and, where it holds
    none, the files git ignores and that are made again, which `git worktree remove` deletes
    with it, one entry for each folder that holds them, to be said in one line."""
    tree = Path(path)
    r = git(tree, "status", "--porcelain", "--ignored", "--untracked-files=all", check=False)
    if r.returncode:
        return "git could not say what it holds", ""
    kept = []
    for row in filter(str.strip, r.stdout.splitlines()):
        rel = row[3:]
        if row[:2] == "!!":
            why = _lost(rel, tree)
            if why:
                kept.append(f"{rel} ({why})")
        else:
            kept.append(f"{rel} ({'in no commit' if row[:2] == '??' else 'changed'})")
    if kept:
        return (f"it holds what removing it would lose: {', '.join(kept[:4])}"
                + (f" and {len(kept) - 4} more" if len(kept) > 4 else "")), ""
    r = git(tree, "status", "--porcelain", "--ignored", check=False)
    made = [row[3:] for row in r.stdout.splitlines() if row[:2] == "!!"] if not r.returncode else []
    return "", (", ".join(made[:6]) + (f" and {len(made) - 6} more" if len(made) > 6 else ""))


def _tidy(p: Project, branch: str, held: str | None, force: bool = False) -> str:
    """After a step that landed or let go of `branch`, its copy and its local branch removed here
    (4.17.0, the plugin's, whatever the pin): the worktree that holds it, only where it holds
    nothing that removing it would lose -- no change, no untracked file, and of the files git
    ignores, which `git worktree remove` deletes, no repository nested in it, no environment file
    and nothing under a `.claude` folder (`_unkept`); those made again -- a cache, `__pycache__`,
    `node_modules`, what a build writes -- go with it, and are said in one line -- and never with
    `--force`, nor where a session may be working (`_in_use`); then the branch, only where every commit of it is in `held`, the main
    line or the tip a save keeps; with `held` None, the branch stays. What stays is said with the
    line that removes it, and why -- with `force`, that `git branch -D` drops the commits nothing
    else holds --; where git refuses -- the sandbox, which does not let Bash write beside the
    repository, among the reasons -- the line is the person's. Nothing here changes what the step
    did, nor its exit."""
    main = _main_checkout(p)
    rows = git(main, "worktree", "list", "--porcelain", check=False).stdout.split("\n\n")
    path = next((b.splitlines()[0][len("worktree "):] for b in rows
                 if f"branch refs/heads/{branch}" in b.splitlines()), None)
    local = git(main, "rev-parse", "--verify", "-q", f"refs/heads/{branch}",
                check=False).stdout.strip()
    if path is None and not local:
        return "Nothing of it is left here."
    held_all = bool(local) and held is not None and git(
        main, "merge-base", "--is-ancestor", local, held, check=False).returncode == 0
    gone, why = [], []
    if path is not None:
        busy = ("it is the main checkout" if Path(path).resolve() == main.resolve()
                else _in_use(Path(path), p.root))
        busy, made = (busy, "") if busy else _unkept(path)
        if busy:
            why.append(f"{path} stays, {busy}: remove it once that is done with"
                       + (f", and `git branch -D` then drops any commit made on {branch} since"
                          if force and held_all else ""))
        else:
            r = git(main, "worktree", "remove", path, check=False)
            if r.returncode:
                said = (r.stderr or r.stdout).strip().splitlines()
                why.append(f"git kept {path}: {said[-1] if said else 'no reason given'}")
            else:
                gone.append(f"its copy {path}" + (f" (with what git ignores and is made again: "
                                                  f"{made})" if made else ""))
                path = None
    if local and path is None and held_all:
        r = git(main, "branch", "-D", branch, check=False)
        if r.returncode:
            said = (r.stderr or r.stdout).strip().splitlines()
            why.append(f"git kept {branch}: {said[-1] if said else 'no reason given'}")
        else:
            gone.append(f"its branch {branch}")
    elif local and not held_all:
        why.append(f"{branch} stays, holding commits "
                   + (f"{held[len('refs/tags/'):] if held.startswith('refs/tags/') else held} "
                      "does not hold" if held is not None else "kept nowhere else")
                   + (", which `git branch -D` drops with it" if force else ""))
    removed = f"Removed here: {' and '.join(gone)}." if gone else ""
    if not why:
        return removed
    return (f"{removed} " if removed else "") + (f"Here: {_remove_hint(p, branch, force)} -- "
                                                 + "; ".join(why) + ".")


def _remove_hint(p: Project, branch: str, force: bool = False) -> str:
    trees = git(p.root, "worktree", "list", "--porcelain").stdout.split("\n\n")
    path = next((b.splitlines()[0][len("worktree "):] for b in trees
                 if f"branch refs/heads/{branch}" in b.splitlines()), None)
    return ((f"`git worktree remove {path}` and " if path else "")
            + f"`git branch -{'D' if force else 'd'} {branch}`")


def cmd_sync(p: Project, args) -> int:
    branch = p.branch()
    if not branch.startswith(p.prefix):
        v.refuse(f"on {branch}, not on a work branch ({p.prefix}...). `sync` brings a work "
                 "branch up to date; the main line is written only by `join --merge`.")
    top = Path(git(p.root, "rev-parse", "--show-toplevel").stdout.strip())
    where = B.prefix(p.root)
    target = Path(git(p.root, "rev-parse", "--path-format=absolute", "--git-path",
                      "framework-data-ai-sync").stdout.strip())
    merging = git(p.root, "rev-parse", "--verify", "-q", "MERGE_HEAD", check=False).returncode == 0
    if args.cont and not merging:
        v.refuse("`--continue` with no merge in progress.")
    left_files: list[str] = []
    if not args.cont:
        if merging:
            v.refuse("a merge is in progress. Finish it -- resolve, `git add` -- and run "
                     "`sync --continue`, or abandon it with `git merge --abort`.")
        if git(p.root, "status", "--porcelain", "--untracked-files=no").stdout.strip():
            v.refuse("the working tree has uncommitted changes. Commit them first: the merge "
                     "is a commit of its own, and nothing of yours should be inside it.")
        p.fetch()
        landed = _landed_at(p, branch) if main_roles(p).get("mode") == "additive" else None
        if landed:
            v.refuse(_landed_note(p, branch, landed))
        # A join whose branch is not on the remote, its locks left by a race, is not open here:
        # pushed again, its branch would come back beside its saved tip (`_the_join`).
        open_here = _open_joins(p).get(branch)
        if branch[len(p.prefix):].startswith(B.JOIN) and (
                open_here is None or (not open_here.remote and areas_locked(p))):
            v.refuse(f"{branch} is the branch of a join that is closed or abandoned: pushed again, "
                     f"it would come back with no join. Remove it here: "
                     f"{_remove_hint(p, branch, force=True)}.")
        # From `v.PARTIAL_LANDING_SINCE` pinned on the branch, the branch of a join is brought up
        # to date by whoever runs it, `--no-push` too: it is worked by that person alone, and
        # pushed with `join`, as `--finish` and the other steps that push are (`_joiner`).
        if branch[len(p.prefix):].startswith(B.JOIN) and \
                v.rules_hold(B.project_at(p.root, "HEAD"), v.PARTIAL_LANDING_SINCE):
            if not (args.who or "").strip():
                v.refuse(f"`--who` is required on {branch}: from {v.PARTIAL_LANDING_SINCE} the "
                         "branch of a join is brought up to date and pushed by whoever runs it, "
                         "holding `join`. Nothing was merged.")
            # From `v.PRODUCT_ROLES_SINCE` pinned on the main line, on the areas of the branch's
            # true diff, read before the merge.
            roles = main_roles(p)
            needs(p, roles, main_person(p, roles, args.who, "--who"), "join",
                  "the branch of a join is brought up to date and pushed with it",
                  lambda: _join_areas(p, "HEAD", False),
                  "Nothing was merged." if products_on(p) else "")
        # Commits pushed to this same branch from another clone come in first: by fast-forward,
        # and then the main line in the same run; or by a merge with the same resolution, and
        # then the main line on the next run.
        own = f"{p.remote}/{branch}"
        if git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{own}", check=False).returncode == 0 \
                and git(p.root, "merge-base", "--is-ancestor", own, "HEAD", check=False).returncode:
            if git(p.root, "merge-base", "--is-ancestor", "HEAD", own, check=False).returncode == 0:
                # Nothing here that the remote branch lacks: move to it, with no merge commit --
                # two clones taking turns would otherwise add an empty merge each, for ever.
                git(p.root, "merge", "--ff-only", "-q", own)
                say(f"{own} had commits pushed from elsewhere: {branch} moved forward to them.")
            else:
                into = own
                say(f"{own} has commits this clone does not, pushed from elsewhere: they come "
                    "in first.")
        if git(p.root, "merge-base", "--is-ancestor", own, "HEAD", check=False).returncode == 0 \
                or git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{own}",
                       check=False).returncode:
            into = p.base
            if git(p.root, "merge-base", "--is-ancestor", p.base, "HEAD", check=False).returncode == 0:
                say(f"{branch} already contains {p.base}.")
                return 0
        # The two rules of the additive mode are for the main line coming into a thread, not for
        # the thread's own commits from another clone.
        additive = into == p.base and main_roles(p).get("mode") == "additive"
        both = _collisions(p, "HEAD", into)
        if both:
            say(f"Not merged: this branch and {into} both created {', '.join(both)}. Once both "
                "are in one tree, two rows of `entries:` become one without a word and two files "
                "carry one name. Renumber the ones this branch created -- `work.py renumber <ID>` "
                "for each, which reserves the new number and commits -- and run `sync` again."
                + (f" {_at_join(p, 'HEAD')}" if branch[len(p.prefix):].startswith(B.JOIN)
                   else ""))
            return 1
        # What this merge brings in, recorded where only this worktree reads it: `--continue`
        # finishes this merge and no other, and another session's fetch moving `origin/main`
        # meanwhile does not make it somebody else's.
        target.write_text(git(p.root, "rev-parse", into).stdout.strip() + "\n" + into + "\n")
        r = git(p.root, "-c", "merge.conflictStyle=diff3", "-c", "rerere.enabled=false",
                "merge", "--no-ff", "--no-commit", into, check=False)
        unmerged = git(top, "ls-files", "-u", "-z").stdout
        if r.returncode and not unmerged:
            git(p.root, "merge", "--abort", check=False)
            target.unlink(missing_ok=True)
            v.refuse(f"the merge stopped: {(r.stderr or r.stdout).strip()}")

        # On a join's branch the main line coming in is the side whose attestation block a
        # conflict all inside one takes (4.17.0, D12); a thread keeps its own, as before.
        joining = into == p.base and branch[len(p.prefix):].startswith(B.JOIN)
        left_files += _settle(p, p.root, top, where, additive, branch_ours=True,
                              main_line="theirs" if joining else None)
    else:
        # Only the merge `sync` started, with the refusal of a shared number.
        incoming = git(p.root, "rev-parse", "MERGE_HEAD").stdout.strip()
        recorded = target.read_text().split() if target.exists() else []
        began, into = (recorded + ["", ""])[:2]
        into = into or p.base                # a record written before the ref was kept
        if incoming != began:
            v.refuse(f"the merge in progress is not the one `sync` began (of {into}). "
                     "`--continue` finishes that merge and no other; finish or abort this one "
                     "with git.")
        both = _collisions(p, "HEAD", "MERGE_HEAD")
        if both:
            v.refuse(f"this branch and {into} both created {', '.join(both)}: abort the merge "
                     "(`git merge --abort`), renumber (`work.py renumber <ID>`), and run `sync` "
                     "again." + (f" {_at_join(p, 'HEAD')}"
                                 if branch[len(p.prefix):].startswith(B.JOIN)
                                 else ""))
        unmerged = git(top, "ls-files", "-u").stdout.strip()
        if unmerged:
            v.refuse("files are still unmerged: resolve them and `git add` each, then run "
                     "`sync --continue` again.")
        staged = git(p.root, "diff", "--cached", "--name-only", plain=names_on(p)).stdout.split("\n")
        marked = _markers(top, [s for s in staged if s])
        if marked:
            v.refuse(f"conflict markers are still in {', '.join(marked)}. A file staged with them "
                     "would be committed with them.")

    if left_files:
        say(f"\nLeft for a person: {', '.join(left_files)}. The markers are in the files, with "
            "this branch's text, the common ancestor's and the side merged in. Which one holds is "
            "a decision when the text is a decision's, and is put to whoever decides that "
            "matter. Then `git add` the files and run `work.py sync --continue`.")
        return 1

    # Regenerated from the merged tree, which is what each of them derives from.
    written = _regenerate(p.root, " The merge is resolved and not committed: repair what stops "
                                  "the validator, then `sync --continue`.")
    incoming = git(p.root, "rev-parse", "MERGE_HEAD").stdout.strip()
    into = (target.read_text().split() + ["", ""])[1] if target.exists() else p.base
    into = into or p.base
    git(p.root, "commit", "-q", "-m", f"Merge {into} ({incoming[:12]}) into {branch}")
    target.unlink(missing_ok=True)
    merge = git(p.root, "rev-parse", "HEAD").stdout.strip()
    say(f"Merged {into} at {incoming[:12]} into {branch}."
        + (f" Regenerated: {', '.join(written)}." if written else ""))
    if git(p.root, "merge-base", "--is-ancestor", p.base, "HEAD", check=False).returncode != 0:
        say(f"{p.base} is not in {branch} yet" + (" -- this run merged the branch's own commits"
            if into != p.base else ", having moved while this merge was resolved")
            + ": `sync` again.")

    # What the merge produced that nobody has read, as `LC006` sees it: the regenerated union
    # is not among them, because no reading vouches for it.
    r = _validator("--root", str(p.root), "--json", "--stale-days", "36500")
    try:
        found = json.loads(r.stdout).get("findings", []) if r.stdout.strip() else None
    except json.JSONDecodeError:
        found = None
    if found is None:
        say("The validator gave no report after the merge, so which documents owe a reading is "
            "not known: run it, and reread what `LC006` names.")
        found = []
    owed = sorted({f["path"] for f in found if f["code"] == "LC006" and merge[:12] in f["message"]})
    if owed:
        say("The merge produced a version of these living documents that neither side had, "
            "and a merge records no reading: reread each, and have them attested in one command "
            "-- each proposed with `attest.py --propose`, then the person's `attest.py --all "
            "<code>`, "
            f"which commits them on their own: {', '.join(owed)}.")
    if not args.no_push:
        outcome, said = p.push([f"refs/heads/{branch}:refs/heads/{branch}"],
                               {f"refs/heads/{branch}": merge})
        if outcome == "rejected" and "[remote rejected]" in said:
            say(f"The merge is committed and the remote refused it ({said}): a hook or a "
                "protection rule, which is the person's to look at. Never --force.")
            return 1
        if outcome == "rejected":
            say(f"The merge is committed and the remote refused it: {branch} there has commits "
                f"pushed from elsewhere ({said}). Run `sync` again: it fetches them and brings "
                "them in first, the same way. Never --force.")
            return 1
        if outcome != "ok":
            say(f"The merge is committed, and {'it may not have been' if outcome == 'unknown' else 'it was not'} "
                f"pushed ({said}). Push it when the remote answers; never with --force.")
            return 1
    return 0


# ── What a machine has ───────────────────────────────────────────────────────

# The commands that only read, which sweep no temporary folder (4.16.1).
READ_ONLY = ("doctor", "list", "check", "status")
# The commands that write nothing, which in Codex run without the guard's mark of the session
# (the plugin's 4.23.0): not `check`, which writes the views on the branch.
WRITES_NOTHING = ("doctor", "list", "status")

# The first version whose plugin brings the hooks: below it a project needs none.
SINCE_HOOKS = (4, 9, 0)


def _semver(text: str) -> tuple[int, ...] | None:
    return v._pin.triple(str(text or ""))


# The placeholders of the workflows in `ci/`, which a project fills when it copies one.
PLACEHOLDERS = {"OWNER/framework-data-ai": r"[\w.-]+/[\w.-]+", "COMMIT_OR_TAG": r"[\w./-]+"}


def _filled_copy(expected: str, copy: str) -> bool:
    """Whether `copy` is `expected` with its placeholders filled, and nothing else changed."""
    a, b = expected.splitlines(), copy.splitlines()
    if len(a) != len(b):
        return False
    for want, have in zip(a, b):
        if want == have:
            continue
        pattern = re.escape(want)
        for name, value in PLACEHOLDERS.items():
            pattern = pattern.replace(re.escape(name), value)
        if pattern == re.escape(want) or not re.fullmatch(pattern, have):
            return False
    return True


def pinned(p: Project) -> tuple[str, str]:
    """The version the project pins, and where it was read, as the to-do and the hook at the
    start of a session read it: on the main line -- `<remote>/<main>`, or `<main>` where that is
    not a commit here -- where its `work.yaml` declares the mode, in this checkout otherwise. `""`
    where none reads."""
    base = next((b for b in (p.base, p.main)
                 if not git(p.root, "rev-parse", "--verify", "-q", f"{b}^{{commit}}",
                            check=False).returncode), None)
    if base and B.work_at(p.root, base).get("mode") == "additive":
        data = v._pin.read(p.root, base).project     # the one reader of the pin (4.20.0)
        where = f"on {base}"
    else:
        data, where = v.load_project(p.root), "in this checkout"
    return str((data if isinstance(data, dict) else {}).get("framework_version") or ""), where


def plugin_folder(folder: Path) -> str | None:
    """What makes `folder` -- the framework the plugin is read from, the one `exchange.py code`
    gives the code session with `--plugin-dir` -- a folder where the framework is developed
    rather than a release (4.16.1): changes not committed, commits that no remote branch of
    its holds as the last fetch left them. `None` for a folder that is not a git checkout, or
    is clean and published. Read offline, with no hook, no fsmonitor and no index written."""
    if not (folder / ".git").exists():
        return None
    env = {**ENV, "GIT_OPTIONAL_LOCKS": "0"}

    def run(*args: str) -> subprocess.CompletedProcess | None:
        try:
            return subprocess.run(["git", "-c", f"core.hooksPath={os.devnull}", "-c",
                                   "core.fsmonitor=false", "-C", str(folder), *args],
                                  capture_output=True, text=True, env=env, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return None

    status = run("status", "--porcelain")
    changed = len([l for l in status.stdout.splitlines() if l.strip()]) \
        if status is not None and status.returncode == 0 else 0
    ahead = run("rev-list", "--count", "HEAD", "--not", "--remotes")
    unpublished = int(ahead.stdout.strip()) if ahead is not None and ahead.returncode == 0 \
        and ahead.stdout.strip().isdigit() else 0
    said = [f"{changed} file(s) changed and not committed" if changed else "",
            f"{unpublished} commit(s) that no remote branch holds" if unpublished else ""]
    said = [x for x in said if x]
    return " and ".join(said) if said else None


def cmd_tracker(p: Project, args) -> int:
    """What `contribute` tells the tracker and no command knows, from 4.18.0 where the main line
    declares one (`v.TRACKER_SINCE`): `pending`, the reservations it asked for the person, as
    JSON on stdout for the skill; `reserved`, one of them done or refused; `ready`, a thread
    pushed and ready; `join-review`, the review of a join starting; `trust`, the address the main
    line declares confirmed on this machine, once the person has seen it -- the key goes to no
    other (`tracker.connect`). Each line of what was sent goes to stderr, and the exit status is 0
    whatever the tracker said or did: it never stops the work. Where no tracker is declared,
    `pending` is an empty list and the others send nothing.

    What `pending` gives is the tracker's, and the skill writes it into a command line: an entry
    with a thread named as the to-do names threads and a board id of letters, digits and `-_.:`
    is given, with those keys alone and `who` the person `--who` names -- the tracker gave only
    the reservations asked for the key's owner (`mine`), whatever name it holds for them, and a
    name that differs is said, not a reason to leave the entry out; any other entry is left out,
    and said."""
    act = args.action
    if act in ("reserved", "ready") and not args.thread:
        v.refuse(f"`tracker {act}` wants `--thread <name>`, the thread as the to-do names it.")
    if args.thread and not SLUG.match(args.thread):
        v.refuse(f"`--thread {args.thread}`: lower case letters, digits and dashes.")
    if act == "pending" and not args.who:
        v.refuse("`tracker pending` wants `--who \"<name>\"`: the reservations given are those "
                 "asked for the person you work for, and no one else's.")
    if act == "reserved" and bool(args.ok) == bool(args.error):
        v.refuse("`tracker reserved` says the reservation done, `--ok` with its `--branch`, or "
                 "refused, `--error \"<why, in plain words>\"`: one of the two.")
    if act != "reserved" and (args.ok or args.error or args.branch or args.board):
        v.refuse("`--ok`, `--error`, `--branch` and `--board` go with `tracker reserved`.")
    if act != "join-review" and args.which is not None:
        v.refuse("`--join` goes with `tracker join-review`.")
    if act == "trust":
        return _tracker_trust(p)
    try:
        return _tracker_step(p, args, act)
    except Exception as e:  # noqa: BLE001 -- the tracker never stops the work
        print(f"tracker: not sent ({type(e).__name__}: {e})", file=sys.stderr)
        if act == "pending":
            print(json.dumps({"pending": []}))
        return 0


BOARD_ID = re.compile(r"^[A-Za-z0-9_.:-]{1,100}$")


def _tracker_trust(p: Project) -> int:
    """Confirm on this machine the tracker's address the main line declares: the session shows
    it to the person first, and runs this on their yes."""
    url = TR.declared_url(p.root, p.base) if _tracker_on(p) else None
    if not url:
        print(f"tracker: no tracker declared on {p.base}, at a version that reads it: nothing to "
              "confirm", file=sys.stderr)
        return 0
    why = TR.valid_url(url)
    if why:
        v.refuse(f"`tracker.url` {url}: {why}. Not confirmed.")
    path = TR.confirm(p.root, tracker_url=url)
    print(f"the tracker at {url} confirmed on this machine ({path})")
    return 0


def _tracker_step(p: Project, args, act: str) -> int:
    if not _tracker_on(p):
        print(f"tracker: no tracker declared on {p.base}, at a version that reads it: nothing "
              "sent", file=sys.stderr)
        if act == "pending":
            print(json.dumps({"pending": []}))
        return 0
    t = _connect(p)
    if t is None:
        if act == "pending":
            print(json.dumps({"pending": []}))
        return 0
    if act == "pending":
        who = p.who(args.who)
        got = t.send([("framework_pending_reservations", {"repo": t.repo, "mine": True})])
        res = got[0].get("result") if got and got[0]["ok"] else None
        listed = res.get("pending") if isinstance(res, dict) else res
        kept, left = [], 0
        for e in listed if isinstance(listed, list) else []:
            if (isinstance(e, dict) and isinstance(e.get("thread"), str)
                    and SLUG.match(e["thread"]) and len(e["thread"]) <= 100
                    and isinstance(e.get("boardId"), str) and BOARD_ID.match(e["boardId"])):
                if e.get("who") not in (None, who):
                    t.say(f"the tracker names {e.get('who')!r} for {e['thread']}, asked for this "
                          f"key's owner: reserved as {who}. Where the two names should agree: on "
                          "the board, the name it links to the framework's people, which a lead "
                          "of the board changes; or the name in work.yaml, if that one is wrong")
                kept.append({"boardId": e["boardId"], "thread": e["thread"], "who": who})
            else:
                left += 1
        if left:
            t.say(f"{left} reservation(s) left out: a thread or a board not named as the "
                  "framework names them")
        print(json.dumps({"pending": kept}, ensure_ascii=False, indent=1))
        return 0
    if act == "join-review":
        with contextlib.redirect_stdout(io.StringIO()):
            join = _the_join(p, args.which, "join-review", args.who or "")
        name, threads = _join_named(p, join.branch)
        t.send([("framework_join", {"join": name, "repo": t.repo, "state": "review",
                                    "threads": threads, **({"who": args.who} if args.who else {})})])
        return 0
    if act == "reserved":
        result = {"thread": args.thread, "ok": bool(args.ok),
                  **({"branch": args.branch or p.prefix + args.thread} if args.ok else
                     {"error": args.error})}
        if args.board:
            if not BOARD_ID.match(args.board):
                t.say(f"`--board {args.board}` is not a board's id: nothing sent")
                return 0
            for o in t.rpc([("framework_reservation_result", {"boardId": args.board, **result})]):
                t.say(f"{o['tool']} {'sent' if o['ok'] else 'not sent: ' + o['error']}")
            return 0
        calls = [("framework_reservation_result", result)]
    else:
        calls = [("framework_thread_ready", {"thread": args.thread})]
    products = list(args.product or []) or _thread_products(p, args.thread)
    if not products:
        t.say(f"{args.thread} names no product, and this clone did not take it: give "
              "`--product <folder>` for each board that follows it. Nothing sent.")
        return 0
    for product in products:
        t.send(calls, product)
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# `doctor` and `status` by harness, from the plugin's 4.23.0: the profile of `hooks/harness.py`,
# and what each harness keeps of the framework on the machine.

_HARNESS: list = []


def _harness():
    """`hooks/harness.py`, loaded once from this checkout of the plugin, as the witness is; None
    where it does not load -- a copy of the scripts without the hooks --, and the commands read as
    before the plugin's 4.23.0."""
    if not _HARNESS:
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("framework_harness_for_work",
                                                          v.FRAMEWORK / "hooks" / "harness.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception:  # noqa: BLE001 -- a checkout without it, or one it cannot read
            module = None
        _HARNESS.append(module)
    return _HARNESS[0]


def _in_codex(env, profile) -> bool:
    """Whether a command runs in Codex for what `doctor` reads and where `status` looks for its
    session: Codex's sign or its declaration, but where pi's signs make the profile pi's. Read on
    the variables, not on the profile's name alone: a declaration the framework does not know,
    beside Codex's sign, names the profile `sconosciuto`, and Codex it still is."""
    if profile is not None and profile.nome == "pi":
        return False
    return bool((env.get("CODEX_THREAD_ID") or "").strip()) \
        or (env.get("FRAMEWORK_DATA_AI_HARNESS") or "").strip() == "codex"


def _reading(env, h) -> tuple[str, object]:
    """Which harness's files `doctor` reads: `codex`, `pi`, or `claude-code` -- Claude Code's, and
    a harness the framework does not recognise, a terminal among them, as before the plugin's
    4.23.0 --, with the profile, None where it does not load."""
    profile = h.detect(env) if h is not None else None
    if profile is not None and profile.nome == "pi":
        return "pi", profile
    if _in_codex(env, profile):
        return "codex", profile
    return "claude-code", profile


# THE RECORD OF A SESSION'S START (4.23.0), in Codex and in pi: `<state>/framework-data-ai/avvii/
# <harness>-<id>.json`, which the start of the session writes wherever it starts
# (`hooks/session_start.py`), with `harness`, `session`, `version`, `at`, `source`,
# `plugin_root`, `started_in` and `project`, null outside a project of the framework. Read with
# `hooks/harness.py`'s own reader where this checkout has it, and the same file otherwise.
STARTS = "avvii"


def _start_record(h, harness: str, session: object) -> tuple[Path | None, dict | None]:
    """The path of a session's record of its start, and the record, None where none reads as an
    object; `(None, None)` where the id is no plain name."""
    if not h.plain(harness) or not h.plain(session):
        return None, None
    path = h.state_folder() / STARTS / f"{harness}-{session}.json"
    reader = getattr(h, "start_record", None)
    if reader is not None:
        return path, reader(harness, session)
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError, RecursionError):
        return path, None
    return path, record if isinstance(record, dict) else None


def _folder(value: object) -> Path | None:
    """A folder a record or a configuration names, resolved; None where it names none."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return Path(value.strip()).expanduser().resolve()
    except (OSError, RuntimeError, ValueError):
        return None


def _plugin_version(root: Path) -> str:
    """The version of the plugin in `root`, from its manifest; `""` where it does not read."""
    try:
        data = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return ""
    return str(data.get("version") or "") if isinstance(data, dict) else ""


# The window of Codex's trust, read before it is given (after the review of the final diff,
# 4.23.0): «Trust all and continue» trusts every hook new or changed -- another plugin's, a
# project's `.codex/` -- and they run outside the sandbox; «Review hooks» lists each with its
# Source. As `SEE_HOOKS` of `hooks/harness.py` says it, which `doctor` may run without.
TRUST_ONLY = ("«Trust all and continue» only where every hook listed is the framework's (Source "
              "`Plugin - framework-data-ai@…`) or one they have looked at")


def _record_lines(line, h, harness: str, session: str | None, ours: set[Path],
                  ran_now: bool | None) -> dict | None:
    """What the record of this session's start says of the framework's hooks, in Codex and in pi:
    `ran_now`, in Codex, whether the guard has left its mark in the last minutes. A record is
    written wherever the session starts, a project of the framework or not, so no record is hooks
    that did not run at the start; a record of a start elsewhere is hooks that ran, and a start
    that said nothing of this project."""
    path, record = _start_record(h, harness, session)
    if path is None:
        return None
    if record is None:
        if harness == "pi":
            line(False, f"no record of this session's start ({path}): the framework's extension "
                 "did not run when it started -- the package not installed then, or not loaded "
                 "since (`/reload`) --, and no guard stands before pi's writes")
        elif ran_now:
            line(False, f"no record of this session's start ({path}): the framework's hooks did "
                 "not run when it started, and run now, as the guard's mark says -- trusted "
                 "since --: the start's lines, the versions and the to-do, were not given; a new "
                 "session has them", needed=False)
        else:
            line(False, f"no record of this session's start ({path}): the framework's hooks did "
                 "not run when it started -- not trusted, or failing after an update of the "
                 "plugin until they are trusted again (Codex 0.179.0), or the plugin not enabled "
                 "then --, and the line beginning `framework-data-ai:` is missing from it: ask "
                 "the person to close this session of Codex, open a new one and choose «Review "
                 f"hooks» at its start, {TRUST_ONLY} -- `/hooks` in a session already open does "
                 "not trust them again (Codex 0.179.0) --")
        return None
    root = _folder(record.get("plugin_root"))
    version = record.get("version") if isinstance(record.get("version"), str) else None
    line(True, f"the framework's {'extension' if harness == 'pi' else 'hooks'} ran at this "
         f"session's start ({path}, {str(record.get('at') or '?')[:40]}): the plugin "
         f"{version or 'of no version that reads'}, from {root or 'a folder not said'}")
    project, started = _folder(record.get("project")), _folder(record.get("started_in"))
    if project is None:
        say(f"note  this session started outside a project of the framework, in "
            f"{started or 'a folder not said'}: its start said nothing of this documentation -- "
            "the versions, the to-do --, which a session started in it says")
    elif project not in ours:
        say(f"note  this session started in another project of the framework, {project}: its "
            "start spoke of that one, not of this documentation")
    return record


def _version_line(line, record: dict | None, framework: Path, pin: str, where: str,
                  ran: str = "hooks") -> None:
    """The plugin against the pin outside Claude Code: the one whose hooks -- in pi, extension --
    ran at this session's start, from its record, or else the one this command runs from."""
    have = record.get("version") if record and isinstance(record.get("version"), str) else ""
    whose = f"whose {ran} ran at this session's start"
    if not have:
        have, whose = _plugin_version(framework), f"this command runs from, {framework},"
    if not have:
        say(f"note  the version of the plugin {whose} does not read")
        return
    mine, want = _semver(have), _semver(pin)
    older = bool(mine and want and mine < want)
    line(bool(mine and want and mine >= want), f"the plugin {whose} is {have}, and the project "
         f"pins {pin or 'no version'} {where}"
         + (": older, so its skills and validator do not know what the project declares"
            if older else ": newer, which reads what the project declares"
            if mine and want and mine > want else ""), needed=older)


# CODEX (4.23.0). Its configuration, `config.toml` in `CODEX_HOME` -- `~/.codex` without it --,
# read with `tomllib` (Python 3.11 and later), never with `codex plugin list`, which Codex 0.179.0
# can hold for minutes; and its rules, `rules/*.rules` beside it, read by their text. Never a file
# of credentials. A key a profile of Codex's, or `-c` on its command line, sets is not read.
CODEX_CONFIG = "config.toml"
PYTHON_NAME = re.compile(r"python(?:3(?:\.\d+)?)?")
# Python's options that take no argument, which may stand between the interpreter and a script.
PYTHON_FLAGS = {"-I", "-u", "-B", "-E", "-s", "-S", "-O", "-OO", "-q", "-b", "-bb", "-d", "-v",
                "-P"}


def _key_said(key: str, value: object) -> str:
    """A key of Codex's configuration as it is set, a value that is no string shown by its type."""
    if value is None:
        return f"no `{key}`"
    shown = json.dumps(value[:60]) if isinstance(value, str) else f"a {type(value).__name__}"
    return f"`{key} = {shown}`"


def _codex_home(env) -> Path:
    home = (env.get("CODEX_HOME") or "").strip()
    return Path(home) if home else Path.home() / ".codex"


def _codex_config(env) -> tuple[Path, dict | None, str]:
    """Codex's `config.toml`: its path, the table -- `{}` where there is no file -- and, where it
    does not read, None and why."""
    path = _codex_home(env) / CODEX_CONFIG
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return path, {}, ""
    except OSError as e:
        return path, None, f"it does not read ({e.strerror or e})"
    try:
        import tomllib
    except ImportError:
        return path, None, (f"this Python, {sys.version.split()[0]}, has no `tomllib` to read it, "
                            "which Python 3.11 brings")
    try:
        return path, tomllib.loads(data.decode("utf-8")), ""
    except (ValueError, RecursionError) as e:
        return path, None, f"it does not read as TOML ({' '.join(str(e).split())[:120]})"


def _framework_scripts(framework: Path) -> set[str]:
    """The names of the framework's scripts, which a command of the framework runs."""
    return {f.name for f in framework.glob("skills/*/scripts/*.py")} \
        | {f.name for f in framework.glob("hooks/*.py")}


def _takes_framework(pattern: object, scripts: set[str]) -> bool:
    """Whether a rule's `pattern`, a prefix of a command's words, each a word or a list of the
    words it takes, takes a command of the framework as the skills run it, `python3 <path of a
    script> ...`: an interpreter, Python's options, then the framework's script -- or nothing
    after the interpreter, a prefix that takes every Python command, the framework's among them
    --, or the script run by its own path."""
    if not isinstance(pattern, (list, tuple)) or not pattern:
        return False
    words = [[w] if isinstance(w, str) else [x for x in w if isinstance(x, str)]
             if isinstance(w, (list, tuple)) else [] for w in pattern]
    if any(PurePosixPath(w).name in scripts for w in words[0]):
        return True                     # the script run by its own path
    if not any(PYTHON_NAME.fullmatch(PurePosixPath(w).name) for w in words[0]):
        return False
    for alternatives in words[1:]:
        if any(PurePosixPath(w).name in scripts for w in alternatives):
            return True
        if not alternatives or not all(w in PYTHON_FLAGS for w in alternatives):
            return False
    return True


def _allow_rules(folder: Path, scripts: set[str]) -> tuple[list[str], list[str]]:
    """Each rule of Codex's `rules/*.rules` that runs a command of the framework outside the
    sandbox without asking -- `prefix_rule` with `decision = "allow"`, or with no decision, read
    so, the side that warns -- by its literal text, never run: what it takes, and the files that
    do not read."""
    import ast
    found, unread = [], []
    try:
        files = sorted(f for f in folder.glob("*.rules") if f.is_file())
    except OSError:
        files = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
            tree = ast.parse(text, filename=str(f))
        except (OSError, UnicodeError, SyntaxError, ValueError, RecursionError) as e:
            unread.append(f"{f} ({type(e).__name__})")
            continue
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "prefix_rule"):
                continue
            given = {k.arg: k.value for k in node.keywords if k.arg}
            written = given.get("pattern", node.args[0] if node.args else None)
            try:
                decision = ast.literal_eval(given["decision"]) if "decision" in given else None
                pattern = ast.literal_eval(written) if written is not None else None
            except (ValueError, TypeError, SyntaxError, RecursionError):
                unread.append(f"{f}:{node.lineno} (a rule that is no literal)")
                continue
            if decision not in (None, "allow") or not _takes_framework(pattern, scripts):
                continue
            words = " ".join(w if isinstance(w, str) else "|".join(map(str, w))
                             for w in pattern)
            found.append(f"{f}:{node.lineno}, `{words[:160]}`"
                         + ("" if decision else ", with no `decision`, read as `allow`"))
    return found, unread


def _doctor_codex(line, framework: Path, pin: str, where: str, ours: set[Path], h) -> None:
    """What this machine has of Codex for the framework (references/workstation.md, *Codex*)."""
    env = os.environ
    path, config, why = _codex_config(env)
    no_toml = config is None and "tomllib" in why
    if no_toml:
        line(False, f"{why}: Codex's configuration, {path}, is not read here -- the plugin "
             "enabled, the approvals, the sandbox, `set` --, and from Codex `exchange.py code` "
             "refuses to launch where the file is there. In Codex, Python 3.11 or later")
    elif config is None:
        line(False, f"Codex's configuration, {path}: {why}. Nothing of it is read here, and from "
             "Codex `exchange.py code` refuses to launch until it reads")
    elif not path.is_file():
        say(f"note  no {path}: Codex's defaults, and none of what references/workstation.md "
            "sets there once")
    say(f"note  Codex's configuration is read from {path}: a key a project's `.codex/"
        "config.toml`, a profile of Codex's or `-c` on its command line sets is not read here")
    table = config if isinstance(config, dict) else None

    def get(*keys: str) -> object:
        here: object = table
        for key in keys:
            here = here.get(key) if isinstance(here, dict) else None
        return here

    # The session: its record of the start and the guard's mark, which say whether the hooks
    # are trusted and run -- `[hooks.state]` does not. Read through the profile, `hooks/
    # harness.py`: a copy of the scripts without it reads neither, says so and goes on, never a
    # traceback (4.23.0) -- there the commands that write refuse in Codex (`validate.py`,
    # `guard_mark_refusal`).
    thread = (env.get("CODEX_THREAD_ID") or "").strip() or None
    record, ran = None, False
    if h is None:
        line(False, f"the profile of the harness, hooks/harness.py, does not load from "
             f"{v.FRAMEWORK}: this session's start and the guard's mark are not read, and in "
             "Codex the framework's commands that write refuse until it loads -- a whole copy "
             "of the plugin, `codex plugin add` again")
    elif thread is None:
        line(False, "no CODEX_THREAD_ID in this command's environment, the id Codex gives the "
             "commands of its sessions: no session whose start and guard can be read, and in "
             "Codex the framework's commands that write refuse. A command the person runs "
             "themselves goes in a normal terminal, without the declaration of Codex")
    else:
        why_mark = h.mark_refusal(env, "`work.py open`")
        age = h.mark_age(thread)
        record = _record_lines(line, h, "codex", thread, ours, why_mark is None)
        ran = record is not None or (age is not None
                                     and -h.MARK_SKEW <= age <= h.MARK_WINDOW)
        fresh = f", {max(0, int(age))} seconds ago" if age is not None else ""
        if why_mark is None:
            line(True, f"the framework's guard ran in this session in the last "
                 f"{h.MARK_WINDOW // 60} minutes (its mark{fresh}): the commands that write run")
        else:
            line(False, f"the framework's guard has left no mark in this session in the last "
                 f"{h.MARK_WINDOW // 60} minutes"
                 + (f" (the last{fresh})" if age is not None else "")
                 + ": its hooks did not run on this command -- "
                 + ("they ran at its start, so the plugin was updated since and Codex 0.179.0 "
                    "fails them until they are trusted again -- " if record else "")
                 + "and the framework's commands that write refuse. Ask the person to close this "
                 "session of Codex, open a new one and choose «Review hooks» at its start, "
                 f"{TRUST_ONLY} -- `/hooks` in a session already open does not trust them again "
                 "(Codex 0.179.0) --; where it started with them trusted and nothing was updated "
                 "since, the next command the model runs leaves the mark")
    _version_line(line, record, framework, pin, where)
    if table is not None:
        plugins = get("plugins")
        listed = {k: x for k, x in plugins.items() if isinstance(k, str)
                  and k.startswith("framework-data-ai@")} if isinstance(plugins, dict) else {}
        enabled = sorted(k for k, x in listed.items()
                         if isinstance(x, dict) and x.get("enabled") is True)
        # Not in the file, where its hooks ran in this session: enabled where this does not read
        # -- a project's configuration, a profile, `-c` --, said, and no `todo`. One the file
        # turns off is off for the person's next sessions.
        elsewhere = ran and not listed
        line(bool(enabled), f"the plugin is enabled in {path}: {', '.join(enabled)}" if enabled
             else (f"the plugin is in {path}, not enabled: {', '.join(sorted(listed))}"
                   if listed else f"the plugin is not in {path}") + (
                 "" if enabled else ", and its hooks ran in this session: enabled where this "
                 "does not read -- for a project, which holds only in the projects Codex trusts, "
                 "by a profile or by `-c` --; for the person, `codex plugin add "
                 "framework-data-ai@<marketplace>`" if elsewhere else ": `codex plugin add "
                 "framework-data-ai@<marketplace>`, for the person -- enabled for a project it "
                 "holds only in the projects Codex trusts"), needed=not elsewhere)
        state = get("hooks", "state")
        trusted = sorted(k for k, x in state.items() if isinstance(k, str)
                         and k.startswith("framework-data-ai@") and isinstance(x, dict)
                         and x.get("trusted_hash")) if isinstance(state, dict) else []
        say(f"note  {path} records the trust of {len(trusted)} hook(s) of the framework "
            "(`[hooks.state]`): it proves nothing -- Codex 0.179.0 shows them «Trusted» while it "
            "fails them after an update of the plugin --; the start's record and the guard's "
            "mark say whether they run")
        omit = get("features", "omit_skill_descriptions")
        line(omit is False, "`[features] omit_skill_descriptions = false` "
             + ("is set" if omit is False else "is not set") + ": recommended from Codex 0.176, "
             "which otherwise gives the model the skills by their names alone -- 0.150.1 gives "
             "the descriptions without it", needed=False)
        policy, box = get("approval_policy"), get("sandbox_mode")
        line(policy == "on-request", _key_said("approval_policy", policy)
             + ": `\"on-request\"` is recommended -- the commands that leave the sandbox, the "
             "launch and `critic.py` among them, go out on the person's yes; with `\"never\"` "
             "nothing does", needed=False)
        line(box == "workspace-write", _key_said("sandbox_mode", box)
             + ": `\"workspace-write\"` is recommended"
             + (" -- `danger-full-access` leaves every command of the session with the person's "
                "whole access" if box == "danger-full-access" else ""), needed=False)
        reviewer = get("approvals_reviewer")
        person = reviewer is None or reviewer == "user"
        said = _key_said("approvals_reviewer", reviewer)
        line(person, f"the approvals of the way out of the sandbox are the person's ({said})"
             if person else f"{said} in {path} hands the approval of the way out of the sandbox "
             "to an automatic reviewer, whose yes is never the person's: `exchange.py code` "
             "refuses to launch from Codex, and `critic.py` would go out on it. Set "
             "`approvals_reviewer = \"user\"`, or take the key out")
        given = get("shell_environment_policy", "set")
        given = given if isinstance(given, dict) else {}
        hooks_root = _folder(record.get("plugin_root")) if record else None
        root_of = hooks_root or framework
        named = _folder(given.get("CLAUDE_PLUGIN_ROOT"))
        whose = ("the copy whose hooks ran at this session's start" if hooks_root else
                 "the copy this command runs from")
        line(named == root_of, (f"`shell_environment_policy.set` gives the commands "
                                f"`CLAUDE_PLUGIN_ROOT` = {named}, {whose}") if named == root_of
             else ("`shell_environment_policy.set` gives the commands no `CLAUDE_PLUGIN_ROOT`"
                   if named is None else
                   f"`shell_environment_policy.set` gives the commands `CLAUDE_PLUGIN_ROOT` = "
                   f"{named}, and {whose} is {root_of} -- after an update, the copy of the "
                   "version before, whose scripts would run, or, where `codex plugin add` took "
                   "its folder away, no script --")
             + ("" if named == root_of else
                f": set it to {root_of}, under `[shell_environment_policy]` of {path}, for the "
                "next sessions -- the skills' commands name the framework by it"))
        name = h.DECLARATION if h is not None else "FRAMEWORK_DATA_AI_HARNESS"
        declared = given.get(name) == "codex"
        line(declared, f"`shell_environment_policy.set` "
             + ("declares" if declared else "does not declare")
             + f" the harness, `{name} = \"codex\"`: recommended beside Codex's own "
             "sign, `CODEX_THREAD_ID`, which Codex does not document", needed=False)
        if hooks_root is not None and hooks_root != framework.resolve():
            say(f"note  this command runs from {framework}, and the hooks of this session from "
                f"{hooks_root}: two copies of the framework")
    # The rules, by their text: what runs outside the sandbox without asking.
    found, unread = _allow_rules(_codex_home(env) / "rules", _framework_scripts(framework))
    line(not found, "no rule `allow` in Codex's rules takes a command of the framework"
         if not found else "a rule `allow` in Codex's rules takes a command of the framework, "
         "and runs it outside the sandbox without asking the person: " + "; ".join(found)
         + ". Take it out: a command leaves the sandbox on the person's yes alone, never by "
         "`allow`, nor by «don't ask again», which writes one")
    if unread:
        say("note  Codex's rules not read here, to be read by hand for a rule `allow`: "
            + "; ".join(unread))
    # The review (the owner's D2, A): the subagent where the person refuses the way out too, and
    # told them before its pass (after the review of the final diff, 4.23.0).
    never = isinstance(table, dict) and get("approval_policy") == "never"
    say("note  the review in Codex: `critic.py` runs the critic in a read-only sandbox of its "
        "own, out of the session's on the person's yes; where the person refuses that way out, "
        "where none can be approved -- under `codex exec`, or with `approval_policy = "
        "\"never\"`" + (", as here" if never else "") + " --, or where Codex refuses an option "
        "that keeps the critic apart, the critic is Codex's subagent, read only by its "
        "instructions alone and held to the tree's fingerprint: less apart than in Claude Code, "
        "and the session tells the person so before its pass. Under `codex exec` the state "
        "folder is not written either, so the witness does not hold the review: a pass rests on "
        "the session's word alone")


# PI (4.23.0). pi's folder, `PI_CODING_AGENT_DIR` -- `~/.pi/agent` without it --, and the packages
# in its `settings.json`, a checkout read in place written relative to that folder (gate G-6), or
# a git source: never its `auth.json`.
PI_GIT_SOURCE = re.compile(r"git:[A-Za-z0-9][\w.-]*/[\w.-]+/framework-data-ai(?:\.git)?(?:@\S+)?")


def _pi_folder(env) -> Path:
    given = (env.get("PI_CODING_AGENT_DIR") or "").strip()
    return Path(given).expanduser() if given else Path.home() / ".pi" / "agent"


def _pi_package(folder: Path, roots: set[Path]) -> tuple[str | None, str]:
    """The framework among pi's packages: how `settings.json` names it, and what that is -- a
    folder read in place, resolved against pi's folder, or a git source --; None and why where
    none is the framework."""
    settings = folder / "settings.json"
    try:
        data = json.loads(settings.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, f"there is no {settings}"
    except (OSError, UnicodeError, ValueError) as e:
        return None, f"{settings} does not read ({type(e).__name__})"
    packages = data.get("packages") if isinstance(data, dict) else None
    named = []
    for entry in packages if isinstance(packages, list) else ():
        source = entry.get("source") if isinstance(entry, dict) else entry
        if not isinstance(source, str) or not source.strip():
            continue
        source = source.strip()
        if PI_GIT_SOURCE.fullmatch(source):
            return source, "from git"
        if ":" in source.split("/")[0]:
            continue                     # `npm:`, and any other kind of source pi has
        try:
            place = (folder / Path(source).expanduser()).resolve()
        except (OSError, RuntimeError, ValueError):
            continue
        if place in roots or _plugin_name(place) == "framework-data-ai":
            return source, f"read in place from {place}"
        named.append(source)
    return None, (f"{settings} lists no package of the framework"
                  + (f" among {len(named)}" if named else ""))


def _plugin_name(root: Path) -> str:
    try:
        data = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return ""
    return str(data.get("name") or "") if isinstance(data, dict) else ""


def _doctor_pi(line, framework: Path, pin: str, where: str, ours: set[Path], h) -> None:
    """What this machine has of pi for the framework (references/workstation.md, *pi*)."""
    env = os.environ
    session = (env.get("PI_SESSION_ID") or "").strip() or None
    record = None
    if session is None:
        line(False, "no PI_SESSION_ID in this command's environment, which pi gives each Bash "
             "command of its sessions: no session whose record of its start can be read here, "
             "and whether the framework's extension runs is not told")
    else:
        record = _record_lines(line, h, "pi", session, ours, None)
    roots = {framework.resolve()}
    if record and _folder(record.get("plugin_root")):
        roots.add(_folder(record.get("plugin_root")))
    folder = _pi_folder(env)
    source, said = _pi_package(folder, roots)
    line(source is not None, f"pi's packages hold the framework, `{source}`, {said}"
         if source else f"{said}: `pi install git:github.com/<owner>/framework-data-ai@v<N>`, "
         "or `pi install <a checkout of its own at a tag>`, for the person")
    _version_line(line, record, framework, pin, where, "extension")
    say("note  pi has no sandbox around what it runs: a command writes wherever the system lets "
        "it and reaches the network; the guard judges the file tools alone")


def _doctor_consult(p: Project, line) -> None:
    """The teams of `consult`, from the plugin's 4.24.0: where the main line declares
    `.framework/consult.yaml`, one line for each team -- whether this machine said where the
    team's site is (`consult.py setup`), whether the team's commands are confirmed here as the
    main line has them (`consult.py trust`), and when `consult.py poll` last read its site, from
    `poll.json`, each time held to the pattern the to-do holds it to. Files alone: no command of
    the site runs, which `poll` alone does, for the to-do (the owner's answer D1 B of 22/12)."""
    if not TR.at_main(p.root, ".framework/consult.yaml", p.base):
        return
    C = T.consult_module()
    try:
        teams = C.teams_config(p.root)
    except C.Refusal as e:
        say(f"note  `.framework/consult.yaml` of the main line is not read here: {e}")
        return
    set_up = "not set up on this machine, `consult.py setup`"
    if C.local_path(p.root).is_file():
        try:
            C.local_config(p.root)
            set_up = None
        except C.Refusal as e:
            set_up = f"its setup on this machine does not read: {e}"
    confirmed = TR.trusted(p.root).get("consult") or {}
    last = C.last_reading(p.root) or {}
    if last.get("format") != C.POLL_FORMAT:
        last = {}
    for name in sorted(teams):
        sha, given = C.team_sha(teams[name]), confirmed.get(name)
        # When its site last answered: the latest time of a round of the team, or of its
        # proposals for a product, that the last reading did read; else that reading's own time.
        answered = [e.get("at") for key in ("rounds", "proposals") for e in last.get(key) or []
                    if isinstance(e, dict) and e.get("team") == name
                    and e.get("state") in ("ready", "not ready", "read")
                    and isinstance(e.get("at"), str) and T.READ_AT.fullmatch(e["at"])]
        read = last.get("read") if isinstance(last.get("read"), str) \
            and T.READ_AT.fullmatch(last["read"]) else None
        # Said as the to-do says a time: `2026-12-22T10:14:03+01:00` as `2026-12-22 10:14`.
        when = (f"its site last read {max(answered)[:10]} {max(answered)[11:16]}" if answered
                else f"its site not read by the last reading, {read[:10]} {read[11:16]}" if read
                else "its site never read on this machine")
        line(set_up is None and given == sha,
             f"the team `{name}` of `.framework/consult.yaml`: "
             + ("set up on this machine" if set_up is None else set_up)
             + "; " + ("its commands confirmed as the main line has them" if given == sha else
                       "its commands changed since this machine confirmed them" if given else
                       "its commands not confirmed on this machine")
             + ("" if given == sha else ", `consult.py show`, then `trust` once the person has "
                "read them")
             + f"; {when} (`consult.py poll`, which the to-do's step runs). Read from the files: "
             "no command of the site runs here", needed=False)


def cmd_doctor(p: Project, args) -> int:
    """What this machine has of what `references/workstation.md` asks: read only and offline.

    It says what the files declare, not what a session has: the settings an organisation
    manages and a plugin loaded with `--plugin-dir` are out of its sight, and it says so. `todo`
    is what the framework needs; `note` is what it recommends, or only tells. Exit 1 when there
    is a `todo`.

    From the plugin's 4.23.0 it says the harness it runs in, how it was told and what its profile
    lacks (`hooks/harness.py`), and reads that harness's own files: Claude Code's as before, and
    as before in a harness the framework does not recognise, a terminal among them; in Codex its
    `config.toml`, its rules and, for this session, the record of its start and the guard's mark,
    never `codex plugin list`; in pi the packages of its `settings.json` and the record. A read: it
    never refuses for want of the guard's mark.
    """
    todo: list[str] = []

    def line(ok: bool, text: str, needed: bool = True) -> None:
        say(f"{'ok  ' if ok else 'todo' if needed else 'note'}  {text}")
        if not ok and needed:
            todo.append(text)

    pin, where = pinned(p)
    # From 4.13.0 the code session is launched from the documentation session, and a join
    # merges the code of a thread on GitHub with `gh`: the CLI, `gh` and the exchange are asked.
    code_on = v.rules_hold({"framework_version": pin}, T.LINK_SINCE)
    if not p.declares_work:
        say(f"note  no {B.WORK}: the lines of the branches, the claims and the joins are not read")
    if not pin:
        say(f"note  the project pins no version in framework.yaml {where}: nothing to compare the "
            "plugin with")
    framework = Path(__file__).resolve().parents[3]
    top = Path(git(p.root, "rev-parse", "--show-toplevel").stdout.strip())
    say("Read only and offline: what the files of this machine declare.")
    # This documentation's folder, in this checkout and in each worktree of its repository: the
    # project a session of it starts in -- below the repository's top, where it sits in a folder.
    try:
        inside = p.root.resolve().relative_to(top.resolve())
    except ValueError:
        inside = Path()
    repo_folders = {(Path(l[len("worktree "):]) / inside).resolve() for l in
                    git(top, "worktree", "list", "--porcelain").stdout.splitlines()
                    if l.startswith("worktree ")} | {p.root.resolve()}

    # The harness (the plugin's 4.23.0): which one this command runs in, how it was told, and
    # what its profile lacks; then the plugin as that harness holds it -- Codex's and pi's own
    # files, Claude Code's for Claude Code and for a harness the framework does not recognise, a
    # terminal among them, which reads the machine as before.
    h = _harness()
    reading, profile = _reading(os.environ, h)
    if profile is None:
        say(f"note  the profile of the harness, hooks/harness.py, does not load from "
            f"{v.FRAMEWORK}: the files read below are "
            + ("Codex's, by its sign or its declaration" if reading == "codex"
               else "Claude Code's"))
    else:
        say(f"note  the harness: {profile.nome}, told by {'; '.join(profile.come)}; its profile "
            + (f"lacks {', '.join(profile.manca)}" if profile.manca else "lacks nothing")
            + " (hooks/harness.py)"
            + (" -- a harness the framework does not recognise: no code session is launched "
               "and no critic runs from it, and the files read below are Claude Code's"
               if reading == "claude-code" and profile.nome == "sconosciuto" else
               " -- with Codex's sign: the files read below are Codex's"
               if reading == "codex" and profile.nome != "codex" else ""))
    if reading == "codex":
        _doctor_codex(line, framework, pin, where, repo_folders, h)
    elif reading == "pi":
        _doctor_pi(line, framework, pin, where, repo_folders, h)

    # The plugin, as Claude Code lists it, where its files are read.
    if reading == "claude-code":
        try:
            r = subprocess.run(["claude", "plugin", "details", "framework-data-ai"],
                               capture_output=True, text=True, timeout=60)
            shown = r.stdout if r.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            shown = ""
        version = re.search(r"^framework-data-ai\s+(\S+)", shown, re.M)
        hooks = re.search(r"^\s*Hooks\s*\((\d+)\)", shown, re.M)
        if version is None:
            line(False, "`claude plugin details framework-data-ai` gave no version: Claude Code "
                 "is not on the PATH, or the plugin is not installed. Install it at the version "
                 f"the project pins{', ' + pin if pin else ''}, or a later one: the latest release "
                 "best.")
        else:
            have, want = _semver(version.group(1)), _semver(pin)
            older = bool(have and want and have < want)
            # From 4.12.0 a newer plugin is fine: what is pinned is the least it must know.
            line(bool(have and want and have >= want), f"the plugin installed is "
                 f"{version.group(1)}, and the project pins {pin or 'no version'} {where}"
                 + (": older, so its skills and validator do not know what the project declares"
                    if older else ": newer, which reads what the project declares"
                    if have and want and have > want else ""), needed=older)
            n = int(hooks.group(1)) if hooks else 0
            line(n >= 2, f"the plugin brings {n} hook(s)" + (
                ": the write guard and the one at the start of a session, the versions and the "
                "to-do" if n >= 2 else ", and the write guard and the one at the start of a "
                "session, the versions and the to-do, are two"),
                needed=bool(want and want >= SINCE_HOOKS))
        say("      A plugin loaded with `--plugin-dir` replaces the one installed for that "
            "session alone, and is not seen here; the folder this command runs from is.")
    # The framework this command runs from, which is the plugin the documentation session reads
    # and the one `exchange.py code` gives the code session with `--plugin-dir` (4.16.1): the
    # folder where the framework is developed changes under a session, and under a launch.
    developed = plugin_folder(framework)
    line(developed is None, f"the framework is read from {framework}"
         + (f", a git checkout with {developed}: a folder where the framework is developed, "
            "whose every edit reaches the sessions that read it, and the code session "
            "`exchange.py code` launches with it, in the middle of a run. Install the plugin "
            "from a release's tag, in a checkout of its own (references/workstation.md)"
            if developed else ""), needed=False)
    # The roles of the main line as the last fetch left it, this checkout's where it does not
    # read: whoever may run a join is asked what a join needs.
    main = main_roles(p)
    roles = main or p.work
    additive = roles.get("mode") == "additive"
    who = (args.who or "").strip()
    # Whoever holds `join`, as the main line's roles give it -- this checkout's, with its pin,
    # where the main line's `work.yaml` does not read --: what a join needs is asked of them.
    pin = B.project_at(p.root, p.base) if main else v._project_quietly(p.root)
    decides = bool(who) and B.can(roles, delegated(p), who, "join", v.roles_read(pin))
    # From `v.PRODUCT_ROLES_SINCE` pinned there, `join` held on a product is a join to run too.
    if who and not decides and main and v.product_roles_read(pin):
        decides = bool(B.products_with(roles, who, "join", v.roles_read(pin),
                                       B.product_dirs(p.root, p.base)))
    if code_on:
        claude = shutil.which("claude")
        if reading == "pi":
            # From pi no code session is launched (the plugin's 4.23.0): what the launch needs
            # is Claude Code's and Codex's to ask, and here only told.
            say("note  no code session is launched from pi, which has no sandbox around what it "
                "runs: `exchange.py code` refuses here, and launches from Claude Code or Codex, "
                "with `claude`, the command line of Claude Code, "
                + (f"on the PATH ({claude})" if claude else "not on the PATH") + " for them")
        else:
            line(bool(claude), "`claude`, the command line of Claude Code, is "
                 + (f"on the PATH ({claude})" if claude else "not on the PATH")
                 + ": the code session is launched with it, from the documentation session"
                 + ("" if claude else " -- the desktop app or an editor's extension alone does "
                    "not bring it: install the command line"))
        # From the plugin's 4.22.2 the code session runs only under the Bash sandbox, which on
        # Linux and WSL2 needs two programs: without them it does not start.
        if sys.platform.startswith("linux") and reading != "pi":
            lacking = [package for program, package in (("bwrap", "bubblewrap"), ("socat", "socat"))
                       if shutil.which(program) is None]
            line(not lacking, ("bubblewrap and socat are on the PATH" if not lacking else
                               f"{' and '.join(lacking)} not on the PATH")
                 + ": from the plugin's 4.22.2 the code session runs only under the Bash sandbox, "
                 "which on Linux and WSL2 needs them" + (" -- install bubblewrap and socat"
                                                         if lacking else ""))
        gh = gh_binary()
        line(bool(gh), "`gh`, GitHub's command line, is " + (
             (f"the one {GH_VAR} names ({gh})" if os.environ.get(GH_VAR) else
              f"on the PATH ({gh})") if gh else "not on the PATH") + ": a join merges with it the code of a thread whose merge "
             "request is on GitHub, and reads where the code of a hotfix was merged"
             + ("" if additive else ", in the additive mode"),
             needed=additive and decides)
        config_dir = Path(os.environ.get("GH_CONFIG_DIR") or Path(
            os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "gh")
        try:
            hosts = v.read_yaml((config_dir / "hosts.yml").read_text(encoding="utf-8"))
        except (OSError, UnicodeError, v.yaml.YAMLError):
            hosts = None
        access = sorted(map(str, hosts)) if isinstance(hosts, dict) else []
        access += [f"a token in {k}" for k in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN")
                   if os.environ.get(k)]
        line(bool(access), ("`gh` declares an access to " + ", ".join(access) if access else
                            f"`gh` declares no access ({config_dir / 'hosts.yml'}, GH_TOKEN): "
                            "`gh auth login`")
             + ". Whether it holds, `gh` says when the join uses it: this reads no network",
             needed=additive and decides)
        if additive:
            method = roles.get("merge_method")
            say(f"note  `merge_method: {method}` in {B.WORK}: the way a join merges the code"
                if method else f"note  no `merge_method` in {B.WORK}: a join merges the code the "
                "one way its repository admits, or asks whoever runs the join once")

    # The tracker (4.18.0): what the main line declares, whether its address is one the framework
    # sends a key to, and whether this machine holds the key. No network: whether the tracker
    # answers, each command says when it tells it.
    declared = TR.at_main(p.root, B.WORK, p.base).get("tracker") if p.declares_work else None
    tracker_host = None
    if declared is not None:
        if not TR.holds(TR.at_main(p.root, "framework.yaml", p.base).get("framework_version")):
            say(f"note  `tracker` in {B.WORK} on the main line is read from {v.TRACKER_SINCE} "
                "pinned: until the project declares it, nothing is told to it")
        else:
            url = declared.get("url") if isinstance(declared, dict) else None
            why = TR.valid_url(url) if url else "it gives no `url`"
            has_key = bool(os.environ.get(TR.ENV_KEY, "").strip())
            confirmed = TR.trusted(p.root).get("tracker_url") == str(url) if url else False
            line(why is None and has_key and confirmed,
                 f"the tracker of {B.WORK}: " + (f"its address refused, {why}" if why else
                                                 f"{url}")
                 + ("" if why else "; " + ("confirmed on this machine" if confirmed else
                                           "not confirmed on this machine, `work.py tracker "
                                           "trust` once the person has seen it"))
                 + ("; " + (f"{TR.ENV_KEY} is set" if has_key else
                            f"{TR.ENV_KEY} is not set, so the commands tell it nothing"))
                 + ". Under the Bash sandbox the commands reach it only where the person's "
                 "settings let its host through, which the framework does not set "
                 "(references/workstation.md)", needed=False)
            tracker_host = urlsplit(str(url)).hostname if url and not why else None
    # The teams of `consult` (the plugin's 4.24.0), in every harness, offline.
    _doctor_consult(p, line)
    # The settings files: the sandbox and the bypass mode, recommended and not required.
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    found: dict[str, tuple[object, Path]] = {}
    excluded: dict[str, Path] = {}       # a list, which every settings file adds to
    domains: set[str] = set()            # `sandbox.network.allowedDomains`, every file's
    keyed: list[Path] = []               # the settings whose `env` holds the tracker's key
    for f in (config / "settings.json", top / ".claude" / "settings.json",
              top / ".claude" / "settings.local.json"):      # later ones win, as in Claude Code
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        env_block = data.get("env") if isinstance(data, dict) else None
        if isinstance(env_block, dict) and str(env_block.get(TR.ENV_KEY) or "").strip():
            keyed.append(f)
        box = data.get("sandbox") if isinstance(data, dict) else None
        perms = data.get("permissions") if isinstance(data, dict) else None
        for key, holder, field in (("sandbox", box, "enabled"),
                                   ("fallback", box, "allowUnsandboxedCommands"),
                                   ("unavailable", box, "failIfUnavailable"),
                                   ("bypass", perms, "disableBypassPermissionsMode")):
            if isinstance(holder, dict) and field in holder:
                found[key] = (holder[field], f)
        net = box.get("network") if isinstance(box, dict) else None
        if isinstance(net, dict) and isinstance(net.get("allowedDomains"), list):
            domains |= {str(d).strip().lower() for d in net["allowedDomains"]}
        if isinstance(box, dict) and isinstance(box.get("excludedCommands"), list):
            for e in box["excludedCommands"]:
                # Held where a thread's worktree sees it too, when a file other than the local
                # one holds it: the local one is not in a thread's worktree.
                if str(e) not in excluded or excluded[str(e)].name == "settings.local.json":
                    excluded[str(e)] = f

    # The tracker's key in the `env` of the person's settings or the documentation's (4.18.0):
    # every session that loads the file gets it. From the plugin's 4.22.2 the code session loads
    # neither, and the launch drops the variable from its environment.
    if keyed:
        line(False, f"{TR.ENV_KEY} is set in the `env` of {', '.join(map(str, keyed))}: keep it "
             "in the shell profile. A settings file hands it to every session that loads it and to "
             "each command those sessions run, and one of a repository goes with the repository; "
             "the code session, from the plugin's 4.22.2, loads neither the person's settings nor "
             "the documentation's, and the launch drops the variable from its environment")

    # Claude Code's sandbox and bypass mode, where its files are read: in Codex and in pi
    # the session runs under its own harness's (the plugin's 4.23.0).
    if reading == "claude-code":
        def where(key: str) -> str:
            if key not in found:
                return ""
            local = found[key][1].name == "settings.local.json"
            return (f" ({found[key][1]}"
                    + (", which a thread's worktree does not have" if local else "") + ")")
        line(found.get("sandbox", (None,))[0] is True, "the Bash sandbox is "
             + ("declared" if found.get("sandbox", (None,))[0] is True else "not declared")
             + f" in the settings files{where('sandbox')}: recommended, see "
             "references/workstation.md", needed=False)
        line(found.get("fallback", (None,))[0] is False, "commands outside the sandbox are "
             + ("refused" if found.get("fallback", (None,))[0] is False else "not refused")
             + f"{where('fallback')}: `sandbox.allowUnsandboxedCommands: false` is recommended",
             needed=False)
        line(found.get("unavailable", (None,))[0] is True, "a session whose sandbox cannot start "
             + ("stops" if found.get("unavailable", (None,))[0] is True else "runs Bash with none")
             + f"{where('unavailable')}: `sandbox.failIfUnavailable: true` is recommended",
             needed=False)
        out_of_box = [e for e in SANDBOX_EXCLUDED if e in excluded]
        both = " and ".join(f"`{e}`" for e in SANDBOX_EXCLUDED)
        whole = len(out_of_box) == len(SANDBOX_EXCLUDED)
        local_only = bool(out_of_box) and all(excluded[e].name == "settings.local.json"
                                              for e in out_of_box)
        held_in = ", ".join(sorted({str(excluded[e]) for e in out_of_box}))
        if whole:
            said = (f"the reservation leaves the sandbox: {both} are in `sandbox.excludedCommands` "
                    f"({held_in}" + (", which a thread's worktree does not have" if local_only
                                      else "") + ")")
        else:
            said = (("the reservation stays in the sandbox, where `reserve` and `renumber` are "
                     "then lines to paste" if found.get("sandbox", (None,))[0] is True else
                     "with no sandbox declared, `reserve` and `renumber` run as any command")
                    + f": {both} in `sandbox.excludedCommands` are recommended"
                    + (f", and only `{out_of_box[0]}` is there ({held_in})" if out_of_box else ""))
        line(whole, said, needed=False)
        if code_on:
            if CODE_EXCLUDED in excluded:
                held = excluded[CODE_EXCLUDED]
                said = (f"the launch of the code session leaves the sandbox: `{CODE_EXCLUDED}` is "
                        f"in `sandbox.excludedCommands` ({held}"
                        + (", which a thread's worktree does not have"
                           if held.name == "settings.local.json" else "") + ")")
            elif found.get("sandbox", (None,))[0] is True:
                # From the plugin's 4.23.0 the line the skill gives the person to paste declares
                # the harness: a terminal carries no harness's sign, and where it has none `code`
                # launches nothing (`hooks/harness.py`).
                said = ("the launch of the code session stays in the sandbox, which does not let "
                        "it write the code session's worktree: each call of `code` is then a line "
                        "to paste in a terminal, which begins "
                        "`FRAMEWORK_DATA_AI_HARNESS=claude-code python3 ...` -- a terminal carries "
                        f"no harness's sign --; `{CODE_EXCLUDED}` in `sandbox.excludedCommands` "
                        "is recommended")
            else:
                said = ("the launch of the code session runs as any command, with no sandbox "
                        f"declared: `{CODE_EXCLUDED}` in `sandbox.excludedCommands` is "
                        "recommended")
            line(CODE_EXCLUDED in excluded, said, needed=False)
        # `consult` (4.18.0): where the main line declares the commands of a team outside the
        # project, whether its calls leave the sandbox; and the tracker's host among those the
        # sandbox reaches.
        if found.get("sandbox", (None,))[0] is True:
            if TR.at_main(p.root, ".framework/consult.yaml", p.base):
                line(CONSULT_EXCLUDED in excluded,
                     ("the steps of `consult` leave the sandbox: " if CONSULT_EXCLUDED in excluded
                      else "the steps of `consult` stay in the sandbox, where each is a line to "
                           "paste: ")
                     + f"`{CONSULT_EXCLUDED}` in `sandbox.excludedCommands` is recommended where "
                     "the project uses `consult`, with the whole access of the person to its "
                     "commands",
                     needed=False)
            if tracker_host:
                ok = tracker_host.lower() in domains or any(
                    d.startswith("*.") and tracker_host.lower().endswith(d[1:]) for d in domains)
                line(ok, f"the tracker's host, {tracker_host}, is "
                     + ("among" if ok else "not among")
                     + " `sandbox.network.allowedDomains`: recommended, or the commands under the "
                     "sandbox tell the tracker nothing", needed=False)
        line(found.get("bypass", (None,))[0] == "disable", "the mode that skips the permissions "
             "is " + ("disabled" if found.get("bypass", (None,))[0] == "disable" else
                      "not disabled")
             + f"{where('bypass')}: `permissions.disableBypassPermissionsMode: disable` is "
             "recommended", needed=False)
        say("      The settings an organisation manages are not read here.")

    # The folders: one project per parent folder, and the exchange beside the repositories.
    parent = top.parent
    ours = {Path(l[len("worktree "):]).resolve() for l in
            git(top, "worktree", "list", "--porcelain").stdout.splitlines()
            if l.startswith("worktree ")}
    beside = sorted(d for d in parent.iterdir()
                    if d.is_dir() and (d / ".git").exists() and d.resolve() not in ours)
    others = [d.name for d in beside if (d / ".framework").is_dir()]
    line(not others, f"one project in {parent}" if not others else
         f"another project with .framework/ in {parent}: {', '.join(others)}. One project per "
         "parent folder: two would share the exchange")
    say(f"note  repositories beside it: {', '.join(d.name for d in beside if d.name not in others) or 'none'}")
    try:
        sessions = v.read_yaml((p.root / ".framework" / "sessions.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, UnicodeError, v.yaml.YAMLError):
        sessions = {}
    declared = sessions.get("exchange") if isinstance(sessions, dict) else None
    if not declared:
        # A fact of the project, committed and the same on every machine: in the additive mode
        # a join changes it, so it is a `todo` only for whoever may run one; outside it, from
        # 4.13.0, for whoever implements.
        line(False, "the project declares no exchange in .framework/sessions.yaml: every project "
             "has `_scambio` beside the repositories, and declaring it turns on its discipline "
             "-- the brief written there, the delivery taken from there, `exchange.py`, the "
             "checks of the validator. " + (
                 "From 4.13.0 it is a requirement to implement: the code session is launched "
                 "on its brief there, and delivers there. " if code_on else "") + (
                 "In the additive mode it is declared at a join, `exchange: ../_scambio`, by "
                 "whoever holds `join`" + (": yours to do" if decides else
                                                     ", not from this machine" if who else
                                                     ": `--who` says whether that is you")
                 if additive else "Declare it, `exchange: ../_scambio`." if code_on else
                 "Declaring it is optional."),
             needed=(additive and decides) or (not additive and code_on))
        here = parent / "_scambio"
        say(f"note  `_scambio` {'is' if here.is_dir() else 'is not'} beside the repositories on "
            f"this machine ({here})")
    else:
        place = (p.root / str(declared)).resolve()
        line(place.is_dir(), f"the exchange {declared} is {place}"
             + ("" if place.is_dir() else ", which this machine does not have: create it"))
        line(place == parent / "_scambio", "the exchange is `_scambio` beside the repositories"
             if place == parent / "_scambio" else "the exchange is not `_scambio` beside the "
             "repositories: code sessions, which read no sessions.yaml, do not know it",
             needed=False)

    # The tools.
    pins = {}
    try:
        for row in (framework / "constraints.txt").read_text(encoding="utf-8").splitlines():
            name, _, value = row.split(";")[0].strip().partition("==")
            if value:
                pins[name.lower()] = value.strip()
    except OSError:
        pass
    say(f"note  Python {sys.version.split()[0]}, at {sys.executable}")
    # PyYAML, jsonschema and git it needed to start at all: without them it stopped before
    # this, saying which. Their versions are what is left to tell.
    for name in ("pyyaml", "jsonschema"):
        try:
            have = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            have = "?"
        line(have == pins.get(name, have), f"{name} {have}" + (
            "" if have == pins.get(name, have) else f", and constraints.txt pins {pins[name]}"),
            needed=False)
    say(f"note  {git(p.root, '--version', check=False).stdout.strip()}")

    # The name.
    people = B.names(p.work.get("people"))
    if args.who:
        line(not people or args.who.strip() in people, f"`{args.who.strip()}` is "
             + ("" if not people or args.who.strip() in people else "not ")
             + f"among the people of {B.WORK}")
    else:
        say(f"note  the names `--who` takes: {', '.join(sorted(people)) or 'any, no people declared'}")

    # Only where the project declares `work.yaml`: elsewhere a pull request lands a branch.
    if p.declares_work:
        # The workflow of the branches, as the pinned version has it: this checkout's copy against
        # this checkout's pin, which a join moves together. A checkout behind its main line is
        # brought forward with a pull, not by copying the workflow again.
        own = str(v.load_project(p.root).get("framework_version") or "")
        flows = top / ".github" / "workflows"
        branches, request = flows / "branches.yml", flows / "pull-request.yml"
        if request.is_file():
            line(False, "pull-request.yml is in .github/workflows/" + (
                ", beside branches.yml: copy one or the other" if branches.is_file() else
                ", and it has no `main` job: a project with work.yaml copies ci/branches.yml in its "
                "place"))
        import migrate as M                  # the framework's history, read as `migrate.py` reads it
        sha, why = M.commit_declaring(own, framework) if own else (None, "the project pins no version")
        if not branches.is_file():
            line(False, "no .github/workflows/branches.yml: nothing sees what reaches the main line "
                 "outside a pull request or a join")
        else:
            copy = branches.read_text(encoding="utf-8")
            shown = git(framework, "show", f"{sha}:ci/branches.yml", check=False) if sha else None
            if shown is None or shown.returncode:
                line(False, f"branches.yml cannot be compared with the one of {own or 'the pin'}: "
                     f"{why or 'that version has no ci/branches.yml'}", needed=False)
            elif any(name in copy for name in PLACEHOLDERS):
                line(False, "branches.yml still has OWNER/framework-data-ai or COMMIT_OR_TAG: fill them")
            else:
                same = _filled_copy(shown.stdout, copy)
                line(same, f"branches.yml is the one of {own}, its placeholders filled" if same else
                     f"branches.yml differs from the one of {own}: copy ci/branches.yml again and "
                     "fill its placeholders -- in the additive mode by whoever holds "
                     "`administer`, as all under .github/")
        # The workflow of the tags and the work branches, beside it, where this checkout shows that
        # the pinned version has one -- from 4.12.0 --, compared the same way. Where it has none, or
        # the pin's commit cannot be read here -- which the line above says, when branches.yml is
        # there --, nothing is said of it.
        shipped = git(framework, "show", f"{sha}:ci/refs.yml", check=False) if sha else None
        if shipped is not None and not shipped.returncode:
            refs = flows / "refs.yml"
            if not refs.is_file():
                line(False, "no .github/workflows/refs.yml: nothing sees a reservation deleted or "
                     "moved, a delegation moved, a work branch pushed with force or -- in a copy "
                     "from 4.16.0 -- the saved tip of a join abandoned deleted or moved")
            elif any(name in refs.read_text(encoding="utf-8") for name in PLACEHOLDERS):
                line(False, "refs.yml still has OWNER/framework-data-ai or COMMIT_OR_TAG: fill them")
            else:
                same = _filled_copy(shipped.stdout, refs.read_text(encoding="utf-8"))
                line(same, f"refs.yml is the one of {own}, its placeholders filled" if same else
                     f"refs.yml differs from the one of {own}: copy ci/refs.yml again and fill its "
                     "placeholders -- in the additive mode by whoever holds `administer`, as all "
                     "under .github/")
    return 1 if todo else 0


# What each command does, what it writes and what comes after, in its `--help` (4.20.0): read
# there, never in this source. At most ten lines each, one starting `Writes:` and one `Then:`.
COMMANDS_SAID = {
    "open": """\
Takes a piece of work for one person: claims its elements -- in the additive mode the thread the
to-do computes, whole, with --thread -- and opens its branch. Refuses what another person holds.
Writes: the claim tags and the branch, in one atomic push to the remote; a worktree beside the
clone, <clone>--<branch>, unless --no-worktree.
Then: work in the worktree; `reserve` each new number before writing it; `check`, commit, push;
`release` gives the work up.""",
    "meetings": """\
At a join, offline: one card for each place where two of the threads it merged meet -- effects on
one section, a state two threads changed, elements created from the same one. It decides nothing.
Writes: the cards, in --out outside the repository or, from 4.16.0 pinned on the join's branch,
in _filoni/ricongiungimento-<n>/incontri/ of the join's copy; nothing else.
Then: put each place where two texts differ to whoever runs the join, and give the cards to the
join's review.""",
    "renumber": """\
Gives an identifier this branch created -- one the main line created too, or one written with no
reservation -- the next number, reserved, and rewrites it where the branch names it.
Writes: the reservation's tag, pushed; the files renamed and rewritten, the views regenerated, and
one commit on this branch, not pushed.
Then: push the branch as any push, and say what it could not change, which it lists.""",
    "reserve": """\
Reserves the next numbers of an identifier family for this branch, after a fetch; --product for a
family numbered per product.
Writes: one reservation tag for each number, pushed to the remote; no file.
Then: write the numbers it prints, on this branch alone: one reserved and not used stays burned.""",
    "list": """\
Fetches, then lists the work branches: their claims and reservations, what each changes, how far
each is from the main line; from 4.16.0 pinned, the joins open with their areas and locks.
Writes: nothing in the files; the fetch updates this clone's branches of the remote, claims,
reservations and delegations, and takes away those the remote no longer holds.
Then: in the additive mode `todo.py` for the threads to take; `open`, `sync` or `join` as it
shows.""",
    "check": """\
Offline: regenerates the views, runs the validator with --base, and says what is new against the
main line as the last fetch left it, with this branch's row of `list`.
Writes: the views, in the working tree of a work branch; no commit, no push.
Then: fix what it reports that is yours, commit and push -- fetch first where it says the last
fetch is old. Exit 1 on an error of the validator.""",
    "release": """\
Removes claims, never reservations, and a join's lock whose branch is not on the remote; with
--theirs another person's claim, with them -- from 4.14.0, in the additive mode, by `join`.
Writes: the claim tags, deleted on the remote and here; the branch and its worktree stay.
Then: the elements are free again for `open`, in the to-do and in `list`.""",
    "sync": """\
Brings this work branch up to date: its own commits pushed from another clone, then the main
line, merged in, never rebased; settles views, attestation blocks and lines both sides only added.
Writes: the merge, committed on this branch and pushed, unless --no-push; a conflict it does not
settle is left in the files, with its markers.
Then: settle what it left, `git add`, and `sync --continue`.""",
    "delegate": """\
In the additive mode, by whoever holds `administer`: lets a person write, implement, decide and
join, as an admin does, until the delegation is revoked.
Writes: the tag delega/<name>, pushed to the remote; no file.
Then: `revoke` takes it back.""",
    "join": """\
In the additive mode: opens a join on the threads ready -- those named, or all whose areas are
free --, asks the forge about the code of those with a change, and merges them one by one into
the join's branch. --effects, --finish, --merge, --close, --abandon, --corrections, --drop-act,
--drop and --from are its later steps.
Writes: the join's branch, its number and its locks, pushed; its worktree; the main line only
with --merge.
Then: from 4.22.0 pinned `--effects`, which writes the effects; `meetings`, the rehearsal
(`check` in the join's worktree), the review, `--corrections`, `--finish`, and `--merge` on the
yes of whoever holds `join`.""",
    "revoke": """\
Takes a delegation back, by whoever holds `administer`, or gives one's own up.
Writes: the tag delega/<name>, deleted on the remote.
Then: nothing: the person keeps what the roles of .framework/work.yaml give.""",
    "tracker": """\
From 4.18.0, where the main line declares a tracker: tells it what `contribute` did and no
command knows -- pending, reserved, ready, join-review -- or confirms its address, trust.
Writes: nothing in the repository; it sends to the address this clone confirmed, and `trust`
records that address in the clone's own folder.
Then: go on with the work: the tracker never stops it, and the exit is 0.""",
    "doctor": """\
Read only and offline: what this machine has of what references/workstation.md asks -- the
harness and its profile, the tools, the plugin and its settings -- as the files declare them.
Writes: nothing.
Then: install or fix each `todo` line, the framework's needs; a `note` is a recommendation.
Exit 1 when there is a `todo`.""",
    "status": """\
Where things stand, read only and with nothing fetched, one line each: the reviews of this
session from the witness's log -- a reviser running and for how long, the critic's passes
finished --, the code sessions launched and their state, the join open on this checkout and its
step. `--session` names the session; else the id the harness gives -- CLAUDE_CODE_SESSION_ID,
CODEX_THREAD_ID, PI_SESSION_ID --; else the newest log, never in Codex.
Writes: nothing.
Then: answer the person with it; a review running is waited for, not relaunched, but one
with no end recorded in a session that is not waiting on it is owed again.""",
}

# ─────────────────────────────────────────────────────────────────────────────
# `status`, from the plugin's 4.20.0: where things stand, read only.

def _witness():
    """The witness of the review, `hooks/witness.py`, loaded from this checkout of the plugin: the
    reader of its log, so that what `status` says of a review is what the hooks wrote."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("framework_witness",
                                                  v.FRAMEWORK / "hooks" / "witness.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _minutes(since: str, now: datetime) -> str:
    """How long ago `since`, an hour the witness or `exchange.py` wrote, in minutes; `?` for one
    that does not read."""
    try:
        then = datetime.fromisoformat(str(since))
    except ValueError:
        return "?"
    if then.tzinfo is None:
        then = then.astimezone()
    return str(max(0, int((now - then).total_seconds() // 60)))


def _session_log(W, given: str | None) -> tuple[str | None, Path | None, str]:
    """The session whose reviews `status` reads, its log and how it was found: `--session`; else
    the id the harness gives the commands of the session, as its profile reads it (the plugin's
    4.23.0, `hooks/harness.py`) -- `CODEX_THREAD_ID` in Codex, `PI_SESSION_ID` in pi, and
    elsewhere Claude Code's, `CLAUDE_CODE_SESSION_ID` or `CLAUDE_SESSION_ID` --; else the newest
    log of the witness, said as such, but in Codex, where it says the log is not found (decision 2
    of 19/12): the newest may be another session's, and Codex gives its commands their own id.
    One harness's id is never read in another's: a session started from a shell of another
    harness inherits that one's."""
    env = os.environ
    h = _harness()
    profile = h.detect(env) if h is not None else None
    codex = _in_codex(env, profile)
    if profile is not None and profile.nome == "pi":
        tries = ("PI_SESSION_ID",)
    elif codex:
        tries = ("CODEX_THREAD_ID",)
    else:
        tries = ("CLAUDE_CODE_SESSION_ID", "CLAUDE_SESSION_ID")
    for value, how in ((given, "--session"), *((env.get(n), n) for n in tries)):
        if value and value.strip():
            return value.strip(), W.log_path(value.strip()), how
    if codex:
        return None, None, ("in Codex, with no CODEX_THREAD_ID, the id Codex gives the commands of "
                            "a session: the log of this session is not found, and the newest "
                            "log, which may be another session's, is not read")
    folder = W.state_folder() / "revisioni"
    try:
        logs = sorted((f for f in folder.iterdir() if f.suffix == ".jsonl" and f.is_file()),
                      key=lambda f: f.stat().st_mtime)
    except OSError:
        logs = []
    if not logs:
        return None, None, "no session id in the environment, and no log of the witness"
    return logs[-1].stem, logs[-1], ("no session id in the environment: the newest log of the "
                                     "witness, which may be another session's")


def _status_reviews(given: str | None, now: datetime) -> list[str]:
    """The reviews of this session, from the log of the witness: each reviser and critic running,
    for how long, and with how many passes of the critic finished for it; then what finished."""
    W = _witness()
    session, path, how = _session_log(W, given)
    head = f"reviews of this session ({session or 'none'}, {how})"
    if path is None:
        return [f"{head}: " + ("its id is not a name the witness writes a log under."
                               if session else "nothing to read.")]
    if not path.is_file():
        return [f"{head}: none recorded -- no log of the witness at {path}; "
                + ("`critic.py` writes one at its first pass, where the state folder can be "
                   "written -- not under `codex exec`." if how in ("CODEX_THREAD_ID",
                                                                    "PI_SESSION_ID") else
                   "it writes one from the plugin's 4.19.0, in a session where its hooks run.")]
    log = W.Log(W.read(path))
    lines: list[str] = []
    # The revisers whose launch line is written, by their agent: a pass a reviser launched carries
    # it as `by`. A reviser in the foreground has none until it ends: the passes of a reviser no
    # launch line names, launched since its start, are its.
    known = {x.get("agent") for x in log.launches.values() if x.get("kind") == "reviser"}
    orphan = [x for x in log.launches.values() if x.get("kind") in W.PASSES
              and x.get("by_type") == W.REVISER and x.get("by") not in known]
    running = []
    for use, start in log.starts.items():
        done = log.launches.get(use)
        if done is None:
            running.append((start, None))
        elif done.get("status") == "async_launched" and not log.finished(done):
            running.append((start, done))
    # A launch with no start line: from the plugin's 4.23.0 a `critic.py`'s too, running until
    # its end, good or not (`Log.pending`).
    for use, done in log.launches.items():
        if use not in log.starts and log.pending(done):
            running.append((done, done))
    for start, done in sorted(running, key=lambda x: str(x[0].get("t"))):
        kind = start.get("kind")
        what = {"fallback": "the critic's fallback",
                "subagent": "the critic as Codex's subagent"}.get(kind, str(kind))
        if (done or {}).get("via"):
            what += f" ({done['via']})"
        line = (f"{what} running for {_minutes(start.get('t'), now)} minutes (since "
                f"{start.get('t')}"
                + ("" if start.get("by") == "session" else f", launched by {start.get('by')}")
                + ")")
        if kind == "reviser":
            agent = (done or {}).get("agent")
            passes = log.passes(agent) if agent else [
                x for x in orphan if log.finished(x) and str(x.get("t")) >= str(start.get("t"))]
            line += f", critic passes finished: {len(passes)}"
        if done is None:
            # A start with no launch line: in the foreground, the launch's end is written when
            # the tool returns, and a session waiting on it runs no command. A start the session
            # that launched it is no longer waiting on was refused at the prompt, interrupted or
            # failed before it began: said, so that nobody waits on a review that does not run.
            line += (" -- no end recorded: running only if the session that launched it is "
                     "still waiting on it; otherwise it was refused or interrupted, and the "
                     "review is owed again")
        lines.append(line)
    revisers = [x for x in log.launches.values() if x.get("kind") == "reviser"
                and log.finished(x)]
    alone = [x for x in log.passes("session")]
    lines.append(f"finished: {len(revisers)} reviser(s), with "
                 f"{sum(len(log.passes(x.get('agent') or '')) for x in revisers)} critic "
                 f"pass(es) between them; {len(alone)} pass(es) of the critic launched by the "
                 "session itself"
                 + (f", {sub} of them by Codex's subagent, read only as declared"
                    if (sub := sum(x.get("kind") == "subagent" for x in alone)) else ""))
    # A `critic.py` that ended with no report (4.23.0): no pass, and nothing to wait for.
    ended = [x for x in log.launches.values() if log.ended(x)]
    if ended:
        lines.append(f"ended with no report: {len(ended)} pass(es) of the critic -- "
                     + "; ".join(f"{x.get('via') or x.get('kind')} {x.get('agent')}, "
                                 f"{log.failed[x['agent']].get('why')}" for x in ended)
                     + " --, which are no review: the review they were for is owed again, "
                     "where no pass finished after them")
    return [f"{head}: {x}" for x in lines]


def _status_code(p: Project, now: datetime) -> list[str]:
    """The code sessions launched from this documentation on this machine, each from the state
    `exchange.py code` keeps in the person's state folder (`stato.json`), read and never run on:
    whether a process runs is `exchange.py code <ID> --status`'s."""
    _, place = v.load_exchange(p.root)
    if place is None:
        return [f"code sessions: no exchange declared in {v.SESSIONS}."]
    W = _witness()
    copies = W.state_folder() / "brief"
    rows: list[str] = []
    closed = 0
    try:
        places = sorted(copies.iterdir())
    except OSError:
        places = []
    for folder in places:
        try:
            state = json.loads((folder / "stato.json").read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            continue
        if not isinstance(state, dict):
            continue
        ident, where = state.get("elemento"), Path(str(state.get("cartella") or ""))
        if not isinstance(ident, str) or where != place / v._exchange.INCOMING / ident \
                or folder.name != hashlib.sha256(str(where).encode("utf-8")).hexdigest()[:16]:
            continue
        if state.get("tolta"):
            closed += 1
            continue
        launch = state.get("lancio") if isinstance(state.get("lancio"), dict) else None
        runs = [r for r in (launch or {}).get("tranche") or [] if isinstance(r, dict)]
        if launch is None:
            what = (f"brief reviewed, kept since {state['rivisto'].get('quando')}, not launched"
                    if isinstance(state.get("rivisto"), dict) else "nothing launched")
        elif not runs:
            what = f"prepared since {launch.get('inizio')}, not launched"
        elif not runs[-1].get("fine"):
            what = (f"run {len(runs)} started {_minutes(runs[-1].get('inizio'), now)} minutes ago "
                    f"({runs[-1].get('inizio')}) and not ended in its state: running, or stopped "
                    f"and not read yet -- `exchange.py code {ident} --status` says which")
        else:
            what = (f"stopped on `{runs[-1].get('fermata')}` at {runs[-1].get('fine')}, run "
                    f"{len(runs)}")
        drafts = (folder / "bozze")
        count = len([f for f in drafts.iterdir() if f.is_file()]) if drafts.is_dir() else 0
        alarm = state.get("allarme")
        rows.append(f"code session {ident}: {what}"
                    + (f"; ALARM since {alarm.get('quando')}" if isinstance(alarm, dict) else "")
                    + (f"; {count} draft(s) kept" if count else ""))
    if closed:
        rows.append(f"code sessions: {closed} launch(es) closed, their copies removed")
    return rows or ["code sessions: none launched from this documentation on this machine."]


def _status_join(p: Project) -> list[str]:
    """The join open on this checkout, as the last fetch left the locks, and the step it is at:
    landed, finished, or merging its threads; the joins open elsewhere in one line."""
    if not p.declares_work or main_roles(p).get("mode") != "additive":
        return ["join: not in the additive mode, as the main line here says."]
    joins = _open_joins(p)
    here = p.branch()
    join = joins.get(here)
    if join is None:
        if here.startswith(p.prefix + B.JOIN):
            return [f"join: this checkout is on {here}, and no lock names it as the last fetch "
                    "left them -- landed and closed, abandoned, or not fetched since."]
        others = "; ".join(f"{B.JOIN}{j.number if j.number is not None else '?'} on "
                           + ", ".join(sorted(j.areas)) for j in joins.values())
        return [f"join: none on this checkout ({here})"
                + (f"; open, as the last fetch left the locks: {others}" if others else
                   "; none open, as the last fetch left the locks") + "."]
    local = git(p.root, "rev-parse", "--verify", "-q", f"refs/heads/{here}",
                check=False).stdout.strip()
    remote = git(p.root, "rev-parse", "--verify", "-q", f"refs/remotes/{p.remote}/{here}",
                 check=False).stdout.strip()
    ahead = git(p.root, "rev-list", "--count", f"{remote}..{local}",
                check=False).stdout.strip() if local and remote else ""
    flag = join.flag()
    if _join_landed(p, here):
        step = f"landed on {p.base}: `join{flag} --close` lets its locks go"
    elif _finished(p, "HEAD") and _signed_tip(p, "HEAD"):
        step = (f"finished and signed (step 6): `join{flag} --merge` lands it, on the person's "
                "yes")
    else:
        merged = sorted({n for n, _ in _joined(p, "HEAD")})
        step = (f"open, {len(merged)} thread(s) merged"
                + (f" ({', '.join(merged)})" if merged else "")
                + ", not finished: steps 1 to 5, then `--finish`")
    return [f"join {here}{flag}, holding " + ", ".join(sorted(join.areas)) + f": {step}"
            + (f"; {ahead} commit(s) not pushed" if ahead and ahead != "0" else "") + "."]


def cmd_status(p: Project, args) -> int:
    """Where things stand, one line for each item, read only: no fetch, no network, nothing
    written. The reviews of this session, from the witness's log (`_status_reviews`); the code
    sessions launched, from their state (`_status_code`); the join open on this checkout and its
    step (`_status_join`). A part that cannot be read says so in its line, and the others go on."""
    now = datetime.now().astimezone()
    out: dict[str, list[str]] = {}
    for key, part in (("reviews", lambda: _status_reviews(args.session, now)),
                      ("code", lambda: _status_code(p, now)),
                      ("join", lambda: _status_join(p))):
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                out[key] = part()
        except SystemExit as e:
            said = err.getvalue().strip().removeprefix("framework-data-ai: ")
            out[key] = [f"{key}: not read -- {said or e.code}"]
        except Exception as e:  # noqa: BLE001 -- a part that does not read is said, not fatal
            out[key] = [f"{key}: not read -- {type(e).__name__}: {e}"]
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    print(f"Where things stand, {now.strftime('%Y-%m-%d %H:%M')} -- read only, nothing fetched:")
    for lines in out.values():
        for line in lines:
            print(f"- {line}")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description="Documentation written on branches")
    ap.add_argument("--root", default=".", type=Path, help="the documentation repository")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--main", default="main", help="the main line the branches land on")
    ap.add_argument("--retries", type=int, default=5,
                    help="attempts for a fetch or push whose answer is lost (not refused)")
    ap.add_argument("--pause", type=float, default=20.0, help="seconds between attempts")
    sub = ap.add_subparsers(dest="command", required=True)

    o = sub.add_parser("open", help="claim elements and open a branch and a worktree for them")
    o.add_argument("ids", nargs="*", help="the elements this work decides or closes: OD-042, "
                                          "or atlas:RSK-012 for a family numbered per product")
    o.add_argument("--who", required=True)
    o.add_argument("--branch", help="the name after the prefix: od-042; in the additive mode, with "
                                    "no element, it becomes parcheggio-<name>; not with --thread, "
                                    "whose branch is named after the thread")
    o.add_argument("--thread", help="in the additive mode: the thread the to-do computes, taken "
                                    "whole")
    o.add_argument("--no-worktree", action="store_true")

    mt = sub.add_parser("meetings", help="at a join, offline: one card for each place two of "
                                         "the threads merged meet, written in --out or, from "
                                         "4.16.0 pinned on the join's branch, in the join's "
                                         "folder")
    mt.add_argument("--out", type=Path,
                    help="where the cards go, outside the repository: the session's scratchpad; "
                         "from 4.16.0 pinned on the join's branch, when not given, "
                         "_filoni/ricongiungimento-<n>/incontri/ of the join's copy, required "
                         "below")

    rn = sub.add_parser("renumber", help="give an identifier this branch created the next "
                                         "number, reserved, and rewrite it where the branch "
                                         "names it")
    rn.add_argument("ident", help="as `DEC-012`, or `atlas:RSK-012` for a family numbered per "
                                  "product")
    rn.add_argument("--who", required=True)

    r = sub.add_parser("reserve", help="reserve the next numbers of an identifier family")
    r.add_argument("prefix")
    r.add_argument("--who", required=True)
    r.add_argument("--count", type=int, default=1)
    r.add_argument("--product", help="for a family numbered per product (RSK, INC, SIG, ANA): "
                                      "the product, or `platform` / `repository` where the "
                                      "register is filed outside one")

    ls = sub.add_parser("list", help="the work branches, their claims and what they change")
    ls.add_argument("--json", action="store_true")
    ls.add_argument("--stale-days", type=int, default=7)

    ck = sub.add_parser("check", help="offline: the views regenerated, the validator with --base, "
                                      "what is new against the main line, this branch's row")
    ck.add_argument("--json", action="store_true")

    rl = sub.add_parser("release", help="remove claims, never reservations, and a join's lock "
                                        "whose branch is not on the remote; from 4.14.0, in the "
                                        "additive mode, an open decision only with the entries "
                                        "it is decided with that its branch holds")
    rl.add_argument("ids", nargs="+")
    rl.add_argument("--who", required=True)
    rl.add_argument("--theirs", action="store_true",
                    help="release a claim somebody else made, with them; from 4.14.0, in the "
                         "additive mode, by whoever holds `join`")

    s = sub.add_parser("sync", help="bring this work branch up to date: its own remote commits, "
                                     "then the main line")
    s.add_argument("--continue", dest="cont", action="store_true")
    s.add_argument("--no-push", action="store_true")
    s.add_argument("--who", help="from 4.16.0 pinned on the branch, on a join's branch: who runs "
                                 "the join, holding `join`, asked with --no-push too")

    d = sub.add_parser("delegate", help="let a person write, implement, decide and join, until "
                                        "revoked")
    d.add_argument("--to", required=True, help="the person, among the people")
    d.add_argument("--who", required=True, help="who gives it, holding `administer`")
    j = sub.add_parser("join", help="in the additive mode: land the threads that are ready")
    j.add_argument("threads", nargs="*", help="the threads to merge; all those ready if none")
    j.add_argument("--who", required=True, help="who runs it, holding `join`")
    j.add_argument("--no-threads", action="store_true",
                   help="a join with no thread: for work.yaml, an adoption, the policy, annotations, "
                        "a release, approvals; from 4.20.0, with --widen configurazione, for "
                        "what is under .framework/ and .github/ beside the joins of the products")
    step = j.add_mutually_exclusive_group()
    step.add_argument("--finish", action="store_true", help="drop _filoni, commit with the trailer, push")
    step.add_argument("--merge", action="store_true", help="merge the join into the main line, push, close")
    step.add_argument("--close", action="store_true", help="release what a join landed")
    step.add_argument("--abandon", action="store_true",
                      help="drop a join that did not land; from 4.16.0 pinned on its tip, kept in "
                           "salvataggio/ricongiungimento-<n> on the remote, for --from")
    step.add_argument("--effects", action="store_true",
                      help="from 4.22.0 pinned on the join's branch, local, no push: write the "
                           "effects of the threads merged, and those waiting of the join's areas, "
                           "with their text, byte for byte, one commit for each thread, those "
                           "waiting on an act in its cascade; nothing written on two that meet, an "
                           "anchor not there or an effect described; run again, what is left")
    j.add_argument("--take", action="append", metavar="TARGET=THREAD",
                   help="with --effects: where effects of two sources meet, the one written -- "
                        "`<path>#<anchor>=<thread>`, or `=in-attesa` for the one waiting from an "
                        "earlier join; repeated, one for each target")
    step.add_argument("--corrections", action="store_true",
                      help="from 4.16.0 pinned on the join's branch, local, no push: commit the "
                           "review's corrections in the join's copy, one commit for each act, "
                           "thread or set of them whose lines they change, the rest apart and "
                           "the review's log last")
    step.add_argument("--drop-act", action="append", metavar="ID",
                      help="from 4.16.0 pinned on the join's branch, local, no push: take an act "
                           "off, its cascade and its corrections reverted in one commit with a "
                           "parking line under `# §3` of products/<p>/OPEN.md where they write "
                           "the one product <p>, else of the root's OPEN.md, where there is one; "
                           "repeated for acts that share a commit; a conflict is "
                           "never settled, and the act stays")
    j.add_argument("--from", dest="resume", type=int, metavar="N",
                   help="from 4.16.0 pinned on the tip kept: resume the join abandoned whose tip "
                        "salvataggio/ricongiungimento-<N> keeps, as a join of its own, from where "
                        "it started, its signatures left; with --drop-act, without that act; a "
                        "commit that does not apply as it was stops it, and nothing is opened")
    j.add_argument("--drop", action="append", metavar="THREAD",
                   help="from 4.16.0 pinned on the join's branch: leave out a thread the open join "
                        "merged -- the join built again without it from where it started, its "
                        "merge, the cascades of its acts, the corrections of it and the acts of "
                        "decision left, then abandoned, kept in salvataggio/, and opened again as "
                        "a resume with a new review; repeated for threads tied together; with "
                        "--drop-act, without that act too; a commit that does not apply as it was "
                        "stops it, and nothing changes")
    j.add_argument("--without", action="append", metavar="THREAD",
                   help="with --from: the join abandoned resumed without that thread, as --drop "
                        "leaves it out of the join that is open")
    j.add_argument("--join", dest="which", type=int, metavar="N",
                   help="from 4.16.0 pinned on the main line: the open join ricongiungimento-<N> "
                        "a step works on, where several are open; else the join of the copy "
                        "--root is on, or the only one open")
    j.add_argument("--widen", action="append", metavar="AREA",
                   help="from 4.16.0 pinned on the main line: an area the join holds beyond its "
                        "threads' forecast -- prodotto:<folder>, piattaforma, radice, tutto, "
                        "codice:<repository-id>, and from 4.20.0 configurazione: .framework/ and "
                        ".github/ but work.yaml and the root's policy --, with --no-threads at "
                        "the opening, with "
                        "threads, or alone for the open join, which takes its lock; repeated for "
                        "more")
    j.add_argument("--review", choices=tuple(REVIEWS),
                   help="with --finish: the review the join had, `full`, or `one-pass` in a "
                        "lightning join for a hotfix; written as `Revisione:` beside its signature")
    j.add_argument("--merge-method", choices=B.MERGE_METHODS,
                   help="from 4.13.0, the answer to step 1 where work.yaml says no merge_method "
                        "the code's repository admits, and it admits more than one")
    j.add_argument("--merged", action="append", default=[], metavar="THREAD",
                   help="from 4.13.0, on a forge join does not call: the thread's code is merged "
                        "at its delivery's commit")
    j.add_argument("--merged-elsewhere", action="append", default=[], metavar="THREAD",
                   help="from 4.13.0, on a forge join does not call: the thread's code is merged "
                        "at another head")
    j.add_argument("--out", type=Path,
                   help="from 4.13.0, where the diff of the commits a merge request brought after "
                        "its delivery goes, outside the repository: the session's scratchpad; a "
                        "new temporary folder where not given")
    rv = sub.add_parser("revoke", help="take a delegation back, or give one's own up")
    rv.add_argument("--to", required=True, help="the person holding it")
    rv.add_argument("--who", required=True, help="who holds `administer`, or the delegate")
    tk = sub.add_parser("tracker", help="from 4.18.0, where the main line declares a tracker: "
                                        "what contribute tells it and no command knows")
    tk.add_argument("action", choices=("pending", "reserved", "ready", "join-review", "trust"),
                    help="pending: the reservations asked for you, as JSON; reserved: one done "
                         "(--ok) or refused (--error); ready: a thread pushed and ready; "
                         "join-review: a join's review starting; trust: the address the main "
                         "line declares confirmed on this machine, once the person has seen it")
    tk.add_argument("--thread", help="the thread, as the to-do names it")
    tk.add_argument("--ok", action="store_true", help="with reserved: the branch was opened")
    tk.add_argument("--branch", help="with reserved --ok: the branch; the thread's if not given")
    tk.add_argument("--error", help="with reserved: why it was not, in plain words")
    tk.add_argument("--board", help="with reserved: the board the reservation came from")
    tk.add_argument("--product", action="append", metavar="FOLDER",
                    help="a product whose board follows a thread of the root or the platform "
                         "this clone did not take; repeated for more")
    tk.add_argument("--join", dest="which", type=int, metavar="N",
                    help="with join-review: which open join")
    tk.add_argument("--who", help="with pending: the person you work for, whose reservations "
                                  "alone are given; with join-review: who runs the join")
    d = sub.add_parser("doctor", help="what this machine has of what references/workstation.md "
                                      "asks; read only and offline")
    d.add_argument("--who", help="the name you work under, to check it is among the people")
    st = sub.add_parser("status", help="from 4.20.0, read only, nothing fetched: where things "
                                       "stand, one line each -- the reviews of this session from "
                                       "the witness's log, the code sessions launched, the join "
                                       "on this checkout and its step")
    st.add_argument("--session", help="the session whose reviews are read; else the id the "
                                      "harness gives -- CLAUDE_CODE_SESSION_ID, CODEX_THREAD_ID, "
                                      "PI_SESSION_ID --, else, never in Codex, the newest log of "
                                      "the witness")
    st.add_argument("--json", action="store_true")
    # Each command's `--help` says what it does, what it writes and what comes after, as written.
    for name, command in sub.choices.items():
        command.description = COMMANDS_SAID[name]
        command.formatter_class = argparse.RawDescriptionHelpFormatter

    args = ap.parse_args()
    # In Codex a command that writes wants the guard's mark of its session (the plugin's 4.23.0,
    # `hooks/harness.py`), before it writes anything, its temporary folders swept included.
    if args.command not in WRITES_NOTHING:
        v.refuse_without_guard_mark(f"`work.py {args.command}`")
    # The framework's temporary folders an interrupted command left, a day old, each worktree
    # they held removed by git; never the diffs a join leaves for its review (4.16.1). By the
    # commands that write already: `doctor`, `list`, `check` and `status` only read.
    if args.command not in READ_ONLY:
        v._temporary.sweep()
    p = Project(args, need_work=args.command not in ("doctor", "status"))
    return {"open": cmd_open, "reserve": cmd_reserve, "renumber": cmd_renumber,
            "meetings": cmd_meetings,
            "list": cmd_list, "check": cmd_check,
            "release": cmd_release, "sync": cmd_sync, "delegate": cmd_delegate,
            "revoke": cmd_revoke, "join": cmd_join, "tracker": cmd_tracker,
            "doctor": cmd_doctor, "status": cmd_status}[args.command](p, args)


if __name__ == "__main__":
    sys.exit(main())
