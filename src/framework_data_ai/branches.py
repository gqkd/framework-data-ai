"""Documentation written on branches: what one tree declares, closes and changes against another.

Read by `validate.py --base` for the `BR` checks and by `skills/audit/scripts/work.py`, which
claims elements, reserves identifiers and brings a branch up to date. Both have to agree on
what "this branch created DEC-042" means -- declared here and by no common ancestor, `shared` --
so what a tree declares and what its ancestors share have one home, here.

A TREE IS READ FROM GIT OBJECTS, NOT FROM A CHECKOUT. The other side of a comparison -- the
main line, the point a branch left it -- is a commit, and a second checkout of it would be a
worktree somebody has to remove. The tree's blobs under the project's own directory are read by
the same discovery the validator uses on the working tree, each document as it would read it
from a temporary directory (`snapshot`), so an artifact means the same thing on both sides.

NOTHING HERE WRITES TO THE REPOSITORY, fetches or pushes. Those are `work.py`'s, and they are
the person's to approve.

FROM 4.16.0, TWO READINGS MORE HAVE THEIR HOME HERE. The contribution policy, split between the
root's `.framework/contribution-policy.json` and each `products/<p>/contribution-policy.json`
(`policy_at`, `merge_policy`): the to-do, `work.py`, the validator and the strict profile read
one block in one place, and none of them reads what it would have to guess. And the areas a
set of changes writes -- a product's folder, the platform, the root, a code repository, from
4.20.0 the configuration, or everything (`areas_of`, `path_areas`) --, read at both trees, which the roles by product and the
locks of the joins compare: the roles by product read them from 4.16.0 pinned (`product_table`,
`can` with its areas), and whoever reads them says the pin. The locks themselves are named here
too, one for each area (`lock_name`, `lock_area`), and an area a person writes read
(`read_area`).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import yaml

from . import pin as _pin
from . import strict_yaml
from . import temporary

from .artifacts import (Artifact, artifact_of, as_list, as_map, document_selected, id_pattern,
                        parse_front_matter, text_of, unique_pairs)
from .references import ReferenceIndex, canonical_repo
from .references import product_dirs as _declared_dirs

# Where a project says that its documentation is written on branches. Its presence is the
# switch: `BR003` asks for reservations only where it exists, and `work.py` refuses to work
# without it. A new file rather than a key in `.framework/sessions.yaml`, because the keys of
# that file are closed and a validator that predates a key stops on it -- every validator a
# project has pinned, and the one `migrate.py` rebuilds out of the history.
WORK = ".framework/work.yaml"

# The keys this version reads. Unlike `sessions.yaml`, an unknown key is a warning and not a
# stop, so that the next version can add one without stopping this one. `mode: additive` is the
# switch of the additive mode; `admins` and `deputies` say who runs its joins, `rereading`
# whether a join waits for an attested reading, `thresholds` when the to-do suggests a join,
# from 4.13.0 `merge_method` how a join merges on the forge the code of a thread it brings in,
# and from 4.14.0 pinned `roles`, who may do what, in place of `admins` and `deputies` (`ROLES`,
# below); from 4.16.0 pinned `product_roles`, the roles each product gives on its folder alone
# (`ROLES BY PRODUCT`, below); from 4.18.0 pinned `tracker`, the board the commands tell what they
# did (`tracker.py`). Only `mode`, `admins` and `tracker` mean anything without the mode -- a
# project outside it has waits and a plan to tell --: the rest is read under it.
WORK_KEYS = {"branch_prefix", "people", "mode", "admins", "deputies", "rereading", "thresholds",
             "merge_method", "roles", "product_roles", "tracker"}
# The keys of `tracker`: its address, and nothing else -- not the name of the variable that holds
# the key, which is the framework's (`tracker.ENV_KEY`).
TRACKER_KEYS = {"url"}

# ROLES, WHERE THE PROJECT PINS 4.14.0 OR LATER, OR NO VERSION THAT READS (`validate.ROLES_SINCE`).
# What a person may do on the framework is one of five actions, by the moment it is done at:
# `write`, bringing information in and working a thread or a parking branch; `implement`, taking
# the thread of a mandate or the parking branch of a hotfix, whose code a session is launched
# for; `decide`, closing a question -- a `DEC` accepted, an `OD` closed, a `KI` closed without a
# repair --; `join`, running a join and what is written there, approvals and withdrawals of a
# `CHG`, a release, a claim of somebody else released; `administer`, `work.yaml` itself, the
# delegations, an adoption, the annotations, what is under `.github/` -- a join changing it is
# reported by a copy of `ci/branches.yml` from 4.16.0 or later. Whoever runs a join decides
# the directions of the product, so `join` brings `decide` with it; the others are apart. A
# role is a free name, the people who hold it and the actions it can take, and a person holding
# several has their union.
# Every person of `people`, whatever role, rereads and attests, leaves their own thread and
# deletes their own parking branch: nothing a command refuses.
#
# This module does not read the version pinned: whoever calls it says whether `roles` is read
# (`read_roles`), from the pin of the same commit whose `work.yaml` it hands over, as it hands
# over the roles -- so that a branch that pins the version and writes the roles does not
# authorize itself.
#
# ROLES BY PRODUCT, WHERE THE PROJECT PINS 4.16.0 OR LATER, OR NO VERSION THAT READS
# (`validate.PRODUCT_ROLES_SINCE`). `product_roles` gives, for each folder of `products/`, the
# roles a person holds on that product alone: `<folder>: {<role>: [people]}`. A role takes the
# actions of the role of the same name in `roles`, where `roles` is read and written, and
# otherwise those of the built-in one; never `administer`, which is the repository's. An action
# taken on a set of areas (`AREA_*`, below) is held by product only where every area is
# `prodotto:<f>` and the person holds it on each `<f>`: the root, the platform, a code repository
# not of a product, everything -- and no area at all, which reads as everything -- want the role
# held for the repository. What does not read gives nothing, so that a doubt closes: a key that
# is not a folder of `products/` at the commit whose `work.yaml` is read (`by_product`, which
# the caller reads with `product_dirs` where the pin reads the key, and leaves empty
# otherwise), a role neither `roles` nor the framework knows, people that are not a list. A
# delegation stays of the repository. The commands check the areas -- the forecast at the
# opening of a join, its true diff at `--finish` and `--merge`, a thread's elements, a hotfix's
# change -- and the validator says what does not read (`WK003`); a landing says its areas in its
# merge (`AREA_LINE`), which the validator reads of who landed it, and the main-line job reads
# them again on the true diff.
ACTIONS = ("write", "implement", "decide", "join", "administer")
# The four roles the framework brings, in the order of the matrix. Where `roles` is not read --
# not written, or a pin below the version that reads it -- the keys of before are read as three
# of them: `admins` as `admin`, `deputies` as `product-owner`, every other person as
# `developer`, which can what a contributor could; nobody is a `contributor`, the role that
# holds `decide` without `join`.
BUILT_IN = {"admin": ACTIONS,
            "product-owner": ("write", "implement", "decide", "join"),
            "contributor": ("write", "implement", "decide"),
            "developer": ("write", "implement")}
# What a delegation (`work.py delegate`) gives until it is revoked: everything but `administer`,
# as "decides as an admin" gave before.
DELEGATION = ("write", "implement", "decide", "join")
# The keys of one role.
ROLE_KEYS = ("people", "can")
# The values of `merge_method`, as the forge names its three ways to merge a merge request.
MERGE_METHODS = ("merge", "squash", "rebase")

# What `thresholds:` holds, and the value where the project gives none: low, so that joins come
# often and each touches few documents, and a thread stays small.
THRESHOLDS = {"items_per_thread": 5, "effects_per_section": 3, "ready_days": 3, "od_affects": 3,
              "unread_days": 15}

# Refs: a claim on an element, and a reserved number. Tags because a push of a tag that
# exists already is rejected, on every host, without a paid plan: the one atomic operation
# with a central answer that git offers for nothing. Annotated, so that each carries who made
# it, when, and for which branch, and so that after a push whose answer was lost the tag
# object on the remote can be compared with the one made here.
CLAIM_REF = "refs/tags/claim/"
RESERVED_REF = "refs/tags/id/"
# From 4.16.0, the tip of a join abandoned, kept: `salvataggio/ricongiungimento-<n>`, annotated,
# which `work.py join --abandon` pushes with the join's branch and claim deleted, and `join
# --from <n>` resumes. Never deleted by a command, as a reservation is not.
SAVED_REF = "refs/tags/salvataggio/"
# The branch of a join, after the prefix: where living documents are rewritten, and the one
# branch the additive check does not read.
JOIN = "ricongiungimento-"
# The line of a join's merge message that names the thread it merged and at which commit:
# `BR003` on the branch of a join accepts the reservations made for those threads, and
# `work.py join --close` deletes those branches at those commits and no later.
JOINED = "joined: "
# The trailer of the commit that finishes a join, read by the main-line job and by `join`.
JOIN_TRAILER = "Ricongiungimento-di"
# From 4.13.0, the line of a join's merge message, and of the commit that finishes it, that names
# the thread or the parking branch of a hotfix, the change whose code it brings, the merge
# request, the commit its delivery named, and how the join takes it: `merge`, `squash` or `rebase`, merged by
# `join --merge` before the documentation lands; `merged`, merged on the forge at that commit
# already; `merged-elsewhere`, merged there at another head, which follows where `gh` read it.
MERGE_REQUEST = "merge-request: "
# From 4.16.0 pinned on the main line, or no version that reads, the line `join --merge` writes in
# the merge that lands a join, one for each area of its true diff as the roles read them
# (`role_areas`), `area: tutto` where it writes none; `validate.read_joins` reads them, so that a
# landing signed by whoever holds `join` by product on every one of them is a join's. Text, as the
# trailer is: a line written by hand is believed by every reader of `read_joins`, and only the
# main-line job, which reads the areas of the true diff (`validate.py --landing`), says otherwise.
AREA_LINE = "area: "
# From 4.16.0, the line of the commit `join: resumes ricongiungimento-<n>` that `work.py join
# --from <n>` makes on the branch of the join that resumes another: the join resumed and the tip
# its tag saved. `BR003` and `work.py renumber` read the reservations of that join as this one's.
RESUMES = "resumes: "


def landing(subject: str) -> str | None:
    """What a merge says it merges, where it is the landing of a join: "Merge <branch> into
    <main>" from `join --merge`, "Merge branch '<branch>'" from git for a merge by hand. Not a
    merge inside a join ("Join <branch>: merge <thread>"), and not one into a join's branch -- a
    `sync`, "Merge <main> (<sha>) into <branch>", or git's "Merge remote-tracking branch
    'origin/main' into <branch>" -- where the branch comes after "into". None otherwise."""
    merged = subject.partition(" into ")[0]
    return merged if merged.startswith("Merge ") and re.search(rf"{re.escape(JOIN)}\d+", merged) \
        else None
# A parking branch, after the prefix: a thread without elements, for what belongs to no thread --
# new information, a new entry, a line in `LOG`, parking lines --, checked as a thread is.
PARKING = "parcheggio-"
# A delegation: who holds the actions of `DELEGATION` until it is revoked, named by a slug of
# the name, since a ref carries no spaces and the names in `people` do. The whole name is in the message.
DELEGATION_REF = "refs/tags/delega/"


class BranchError(RuntimeError):
    """A tree or a ref that cannot be read. Never a guess about what it would have said."""


class _Sink:
    """Discovery reports malformed documents; the other side of a comparison is not checked."""

    def add(self, code: str, path: str, message: str) -> None:
        pass


ENV = {**os.environ, "LC_ALL": "C", "LANG": "C", "GIT_TERMINAL_PROMPT": "0"}


def git(root: Path, *args: str, binary: bool = False, stdin: bytes | None = None) -> str | bytes:
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=300,
                           env=ENV, input=stdin)
    except (OSError, subprocess.SubprocessError) as e:
        raise BranchError(f"git {' '.join(args[:3])}: {e}") from e
    if r.returncode:
        tail = r.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or ["failed"]
        raise BranchError(f"git {' '.join(args[:3])}: {tail[0]}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


# WHAT A JOIN'S BRANCH CARRIES IS WHAT `join` WROTE ON ITS LINE (4.16.0, A3). The lines that say
# which threads a join merged (`joined:`), which code it brings (`merge-request:`) and who signed
# it (the trailer) are text, and a thread can write them as well as `join`: in a merge of its own,
# or in a commit with the name of whoever holds `join`. Read from every commit of a range -- the
# threads' commits included, and with several joins what a `sync` brings of another one's landing
# -- they made a thread merge a thread it never merged, or read another join's signature as this
# one's. Read here from the line alone: from the tip along the first parent; at a merge whose
# message carries `joined:` lines, which only `join` makes, not down into its second parent, the
# thread, whose lines count only where they name that second parent; at any other merge -- a
# `sync` between two copies of the branch, the landing on the main line, a merge by hand -- down
# into its second parent too, by the same rule. The subject of a commit does not count: whoever
# settles a conflict may change it.
def walk_line(tip: str, parents, body) -> tuple[list[str], list[str]]:
    """The commits of a join's line from `tip`, in the order walked, and the merges `join` made
    among them. A pure function over a graph already read: `parents(c)` the parents of `c`, None
    where `c` is outside what was read (the base and below); `body(c)` its message, read for a
    merge only."""
    seen: set[str] = set()
    order: list[str] = []
    joins: list[str] = []
    todo = [tip]
    while todo:
        c = todo.pop(0)
        while c is not None and c not in seen:
            ps = parents(c)
            if ps is None:
                break
            seen.add(c)
            order.append(c)
            if len(ps) > 1:
                if any(line.startswith(JOINED) for line in body(c).splitlines()):
                    joins.append(c)
                else:
                    todo.append(ps[1])
            c = ps[0] if ps else None
    return order, joins


def marked_lines(body: str, mark: str, sizes: tuple[int, ...]) -> list[tuple[str, ...]]:
    return [tuple(parts) for parts in (line[len(mark):].split() for line in body.splitlines()
                                       if line.startswith(mark)) if len(parts) in sizes]


def landed_areas(body: str) -> frozenset | None:
    """The areas the `area:` lines of a landing's message say, each the rest of its line -- not
    split as `marked_lines` splits, since a folder's name may hold a space --; None where the
    message has none: a landing before 4.16.0, by hand, or by an older plugin, read as
    everything by who signed it -- and by `work.py`'s walk of the hotfixes to review as
    reviewing everything below 4.16.0 pinned on its first parent, nothing from it."""
    found = [line[len(AREA_LINE):] for line in body.splitlines() if line.startswith(AREA_LINE)]
    return frozenset(found) if found else None


@dataclass(frozen=True)
class JoinLine:
    """A join's line as `walk_line` reads it: its commits in order, the merges `join` made, the
    signed commits in order -- the most recent of the line first --, and what each says."""
    commits: tuple[str, ...]
    joins: tuple[str, ...]
    signed: tuple[str, ...]
    graph: dict

    def joined(self) -> list[tuple[str, str]]:
        """The threads the join merged, each with the commit it merged: the `joined:` lines of
        its merges that name the merge's own second parent."""
        out = []
        for m in self.joins:
            parents, _, body = self.graph[m]
            out += [(n, s) for n, s in marked_lines(body, JOINED, (2,)) if s == parents[1]]
        return out

    def merge_requests(self) -> list[tuple[str, ...]]:
        """The `merge-request:` lines of the join's merges, of those only whose `joined:` lines
        name the merge's own second parent, as `joined` reads them."""
        out = []
        for m in self.joins:
            parents, _, body = self.graph[m]
            if any(s == parents[1] for _, s in marked_lines(body, JOINED, (2,))):
                out += marked_lines(body, MERGE_REQUEST, (5, 6))
        return out

    def signature(self) -> str | None:
        """The last signature on the line, the commit `join --finish` made; None before it."""
        return self.signed[0] if self.signed else None

    def signed_joined(self) -> list[tuple[str, str]]:
        """The `joined:` lines of the last signature: what `--finish` wrote it merged."""
        sha = self.signature()
        return [(n, s) for n, s in marked_lines(self.graph[sha][2], JOINED, (2,))] if sha else []

    def signed_merge_requests(self) -> list[tuple[str, ...]]:
        """The `merge-request:` lines of the last signature, which `--merge` merges."""
        sha = self.signature()
        return marked_lines(self.graph[sha][2], MERGE_REQUEST, (5, 6)) if sha else []

    def resumed(self) -> list[tuple[str, str]]:
        """The joins this one resumes, each with the tip it resumed: the `resumes:` lines of the
        commits with one parent on the first-parent line from the tip -- where `join --from`
        writes them, and where a resume of a resume brings the first one's. Not as `walk_line`
        reads, which goes down the second parent of a merge that is not `join`'s: a line written
        in a thread, under a merge by hand or under a `sync` of the branch's own copy does not
        count."""
        out: list[tuple[str, str]] = []
        c = self.commits[0] if self.commits else None
        while c is not None and c in self.graph:
            parents, _, body = self.graph[c]
            if len(parents) == 1:
                out += [(n, s) for n, s in marked_lines(body, RESUMES, (2,))]
            c = parents[0] if parents else None
        return out


def read_graph(root: Path, tip: str, base: str | None = None) -> dict:
    """`tip ^base` read once: each commit with its parents, the join's trailer and its message, in
    the order of `git log`."""
    out = git(root, "log",
              f"--format=%H%x00%P%x00%(trailers:key={JOIN_TRAILER},valueonly)%x00%B%x1e",
              tip, *([f"^{base}"] if base else []), "--")
    graph: dict = {}
    for record in out.split("\x1e"):
        parts = record.strip("\n").split("\x00")
        if len(parts) == 4 and parts[0]:
            graph[parts[0]] = (parts[1].split(), parts[2].strip(), parts[3])
    return graph


def join_line(root: Path, tip: str, base: str | None = None) -> JoinLine:
    """The line of a join's branch at `tip`, above `base` where one is given (`walk_line`). One
    `git log`; a tip that does not resolve has an empty line, as the reads it replaces had."""
    try:
        sha = git(root, "rev-parse", "--verify", "-q", f"{tip}^{{commit}}").strip()
        graph = read_graph(root, sha, base)
    except BranchError:
        return JoinLine((), (), (), {})
    order, joins = walk_line(sha, lambda c: graph[c][0] if c in graph else None,
                             lambda c: graph[c][2])
    return JoinLine(tuple(order), tuple(joins), tuple(c for c in order if graph[c][1]), graph)


def resumed_joins(root: Path, tip: str, base: str, branch_prefix: str) -> set[str]:
    """The branches of the joins the join's branch at `tip` resumes (`JoinLine.resumed`, above
    `base`) whose tip is kept: `<branch_prefix>ricongiungimento-<k>` where
    `salvataggio/ricongiungimento-<k>` is an annotated tag in this clone. `BR003` and `work.py
    renumber` read a number reserved for one of them as reserved for this branch, from 4.16.0."""
    out: set[str] = set()
    for name, _ in join_line(root, tip, base).resumed():
        if not re.fullmatch(rf"{re.escape(JOIN)}\d+", name):
            continue
        try:
            kind = str(git(root, "cat-file", "-t", f"{SAVED_REF}{name}")).strip()
        except BranchError:
            continue
        if kind == "tag":
            out.add(f"{branch_prefix}{name}")
    return out


def prefix(root: Path) -> str:
    """Where the documentation sits inside its repository, `` when at the top."""
    return str(git(root, "rev-parse", "--show-prefix")).strip()


def resolve(root: Path, ref: str) -> str:
    return str(git(root, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}")).strip()


def names(value) -> set[str]:
    """The names `people`, `admins` or `deputies` holds: a list, or a mapping keyed by name."""
    if isinstance(value, dict):
        return {str(k) for k in value}
    if isinstance(value, list):
        return {str(n) for n in value}
    return set()


def slug(name: str) -> str:
    """A name as a ref can carry it."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def delegates(root: Path) -> set[str]:
    """Whoever the delegations this clone holds stand in, as `work.py delegate` named them."""
    listed = str(git(root, "for-each-ref", "--format=%(contents)%00", DELEGATION_REF.rstrip("/")))
    return {f["to"] for f in map(message_fields, listed.split("\0")) if f.get("to")}


def roles_written(work: dict | None, read_roles: bool) -> bool:
    """Whether the roles are those `roles` writes: read, and written as a mapping."""
    return read_roles and isinstance((work or {}).get("roles"), dict)


def role_table(work: dict | None, read_roles: bool) -> dict[str, tuple[set[str] | None, set[str]]]:
    """Each role, with the people who hold it and the actions it can take, `join` bringing
    `decide`. The roles `roles` writes, where it is read; otherwise the three built-in ones the
    keys of before give, whose `developer` holds None for its people: every person of `people`,
    or anybody where it names nobody (`actions_of`). What does not read -- a role that is not a mapping, an action this
    version does not know -- gives nothing: the validator says it (`WK001`, `WK002`)."""
    work = work or {}
    if roles_written(work, read_roles):
        out = {}
        for name, role in work["roles"].items():
            role = role if isinstance(role, dict) else {}
            can = {str(a) for a in as_list(role.get("can")) if str(a) in ACTIONS}
            out[str(name)] = (names(role.get("people")), can | ({"decide"} if "join" in can else set()))
        return out
    admins, deputies = names(work.get("admins")), names(work.get("deputies"))
    return {"admin": (admins, set(BUILT_IN["admin"])),
            "product-owner": (deputies - admins, set(BUILT_IN["product-owner"])),
            "developer": (None, set(BUILT_IN["developer"]))}


def product_table(work: dict | None, read_roles: bool,
                  by_product=frozenset()) -> dict[str, dict[str, tuple[set[str], set[str]]]]:
    """For each folder of `by_product` that `product_roles` names, each role with its people and
    the actions it takes there (`ROLES BY PRODUCT`, above): those of the role of the same name in
    `roles` where `roles` is read and written, the built-in one's otherwise, `join` bringing
    `decide`, never `administer`. A folder not in `by_product`, a value that is not a mapping, a
    role nobody declares and people that are not a list or a mapping give nothing. Empty with
    `by_product` empty: below the version that reads it."""
    work = work or {}
    written = work.get("product_roles")
    if not by_product or not isinstance(written, dict):
        return {}
    declared = work.get("roles") if roles_written(work, read_roles) else {}
    out: dict[str, dict[str, tuple[set[str], set[str]]]] = {}
    for folder, held in written.items():
        if str(folder) not in by_product or not isinstance(held, dict):
            continue
        rows: dict[str, tuple[set[str], set[str]]] = {}
        for name, people in held.items():
            name = str(name)
            if name in declared:
                role = declared[name] if isinstance(declared[name], dict) else {}
                can = {str(a) for a in as_list(role.get("can")) if str(a) in ACTIONS}
            elif name in BUILT_IN:
                can = set(BUILT_IN[name])
            else:
                continue
            can = (can | ({"decide"} if "join" in can else set())) - {"administer"}
            if isinstance(people, (list, dict)) and can:
                rows[name] = (names(people), can)
        if rows:
            out[str(folder)] = rows
    return out


def products_with(work: dict | None, person: str, action: str, read_roles: bool,
                  by_product=frozenset()) -> set[str]:
    """The folders of `products/` on which `person` holds `action` by a role by product."""
    return {folder for folder, rows in product_table(work, read_roles, by_product).items()
            if any(person in people and action in can for people, can in rows.values())}


def _on_products(work: dict | None, person: str, action: str, read_roles: bool,
                 areas, by_product) -> bool:
    """Whether `person` holds `action` by product on every one of `areas`: each a product's
    folder of `by_product` on which a role by product gives it. No area, or one that is not a
    product's, wants the repository."""
    if not by_product or not areas or action == "administer":
        return False
    folders = set()
    for area in areas:
        folder = str(area)[len(AREA_PRODUCT):] if str(area).startswith(AREA_PRODUCT) else None
        if folder is None or folder not in by_product:
            return False
        folders.add(folder)
    return folders <= products_with(work, person, action, read_roles, by_product)


def actions_of(work: dict | None, delegated: set[str], person: str, read_roles: bool,
               areas=None, by_product=frozenset()) -> set[str]:
    """What `person` may do: the union of the actions of the roles they hold, and of a
    delegation they hold -- for the repository. With `areas`, also what their roles by product
    give on every one of them (`ROLES BY PRODUCT`, above); `areas` None is an act of the
    repository."""
    work = work or {}
    out: set[str] = set()
    for people, can_do in role_table(work, read_roles).values():
        if people is None:
            # The built-in developer: every person of `people`, or anybody where `people` names
            # nobody -- as every command accepted anybody as `--who` there. An admin or a deputy
            # holds more, and this adds nothing to them.
            listed = names(work.get("people"))
            if not listed or person in listed:
                out |= can_do
        elif person in people:
            out |= can_do
    if person in delegated:
        out |= set(DELEGATION)
    if areas is not None:
        out |= {a for a in ACTIONS if a not in out
                and _on_products(work, person, a, read_roles, areas, by_product)}
    return out


def can(work: dict | None, delegated: set[str], person: str, action: str,
        read_roles: bool, areas=None, by_product=frozenset()) -> bool:
    """Whether `person` may take `action`: for the repository, or, with `areas`, by product on
    every one of them -- an empty set reads as everything, and wants the repository."""
    if action in actions_of(work, delegated, person, read_roles):
        return True
    return areas is not None and _on_products(work, person, action, read_roles, areas,
                                              by_product)


def holders(work: dict | None, delegated: set[str], action: str, read_roles: bool,
            areas=None, by_product=frozenset()) -> set[str]:
    """The people, by name, who may take `action`: whoever `people`, a role, a delegation or a
    role by product names and `can` gives it -- on `areas` where given, for the repository
    otherwise."""
    work = work or {}
    named = names(work.get("people")) | names(work.get("admins")) | names(work.get("deputies")) \
        | set(delegated)
    for people, _ in role_table(work, read_roles).values():
        named |= people or set()
    for rows in product_table(work, read_roles, by_product).values():
        for people, _ in rows.values():
            named |= people
    return {n for n in named if can(work, delegated, n, action, read_roles, areas, by_product)}


def product_holding(work: dict | None, action: str, read_roles: bool, areas,
                    by_product=frozenset()) -> str:
    """Who holds `action` on each of `areas` by product, as a refusal says it after `holding`:
    for each `prodotto:<f>`, the roles by product that take it there with their people, or "no
    role by product"; and the areas that want it held for the repository. Empty with no
    `by_product`, below the version that reads the roles by product, or no areas."""
    if not by_product or areas is None:
        return ""
    table = product_table(work, read_roles, by_product)
    rows, apart = [], []
    for area in sorted(areas) or [AREA_ALL]:
        folder = area[len(AREA_PRODUCT):] if area.startswith(AREA_PRODUCT) else None
        if folder is None or folder not in by_product:
            apart.append(f"`{area}`")
            continue
        held = [f"{name} ({', '.join(sorted(people))})"
                for name, (people, can_do) in sorted(table.get(folder, {}).items())
                if action in can_do and people]
        rows.append(f"on `{area}` by " + (" and ".join(held) if held else "no role by product"))
    if apart:
        rows.append(f"{' and '.join(apart)} {'want' if len(apart) > 1 else 'wants'} it held "
                    "for the repository")
    return "; ".join(rows)


def holding(work: dict | None, delegated: set[str], action: str, read_roles: bool,
            areas=None, by_product=frozenset()) -> str:
    """Who holds `action`, as a refusal or a finding says it: the roles that can take it, each
    with its people, and a delegation where it gives it -- and, where `roles` is not what is
    read, that the roles are the built-in ones read from `admins` and `deputies`. With `areas`
    and `by_product`, then who holds it on each area by product (`product_holding`)."""
    work = work or {}
    rows = []
    for name, (people, can_do) in role_table(work, read_roles).items():
        if action not in can_do:
            continue
        if people is None:
            rows.append(f"{name} (every other person)")
        elif people:
            rows.append(f"{name} ({', '.join(sorted(people))})")
    said = (f"`{action}` is held by the role{'s' if len(rows) > 1 else ''} "
            + (", ".join(rows[:-1]) + " and " + rows[-1] if len(rows) > 1 else rows[0])
            if rows else f"`{action}` is held by no role")
    if action in DELEGATION:
        said += (", and by a delegation" + (f" ({', '.join(sorted(delegated))})" if delegated
                                             else ", which whoever holds `administer` gives"))
    if not roles_written(work, read_roles):
        said += ("; the roles are the built-in ones, read from `admins` and `deputies`, as "
                 + ("`roles` is not read at the version pinned" if work.get("roles") is not None
                    else "`.framework/work.yaml` writes no `roles`"))
    by_area = product_holding(work, action, read_roles, areas, by_product)
    return said + (f"; {by_area}" if by_area else "")


def product_dirs(root: Path, ref: str) -> frozenset:
    """The folders of the first level of `products/`, under the documentation's folder, that
    hold a file at `ref`: the keys `product_roles` may give roles on, read at the commit whose
    `work.yaml` is read. Not `product_folders`, which turns a product's name into its folders,
    nor `references.product_dirs`, which reads the manifests of one tree's artifacts."""
    where = prefix(root)
    listing = str(git(root, "ls-tree", "-r", "-z", "--name-only", "--full-tree", ref, "--",
                      f"{where}products/"))
    out = set()
    for name in listing.split("\0"):
        parts = name[len(where):].split("/") if name.startswith(where) else []
        if len(parts) >= 3 and parts[0] == "products" and parts[1]:
            out.add(parts[1])
    return frozenset(out)


def role_areas(values, *trees) -> frozenset:
    """Areas as the roles read them: `codice:repository:product:<q>:…` becomes `prodotto:<f>`
    for each folder whose manifest declares `<q>` in any of `trees`, each the artifacts of one
    tree -- the code of a product's repository wants the role on that product --; a name no
    manifest declares stays `codice:`, which wants the repository, as every other area does.
    `work.py` hands the tree a join or a thread left the main line at alone, not its tip's: a
    manifest renamed on the branch does not give its folder a repository it did not have."""
    found = _folder_map(*trees)
    out: set[str] = set()
    for value in values:
        name = repository_product(str(value)[len(AREA_CODE):]) \
            if str(value).startswith(AREA_CODE) else None
        folders = found.get(name) if name else None
        out |= {AREA_PRODUCT + f for f in folders} if folders else {str(value)}
    return frozenset(out)


def roles_why(found: "Areas", *trees) -> "Areas":
    """`found` as the roles read it (`role_areas`), each area with what gave it: the merge
    requests of a `codice:` turned into a product's under that `prodotto:`, one no manifest
    declares under its own `codice:`. What `work.py` refuses on and `validate.py --landing`
    says, read alike. The callers hand the tree the join or the thread left the main line at
    alone, never the tip's: a manifest renamed on the branch to a product's name no folder
    declares there does not make that product's repository its own folder's, which would let
    `join` on the folder land its code."""
    why: dict[str, set] = {}
    for area, reasons in found.why.items():
        for new in role_areas({area}, *trees):
            why.setdefault(new, set()).update(reasons)
    return Areas(frozenset(why), {a: tuple(sorted(r)) for a, r in sorted(why.items())})


def circles(waits: dict[str, set[str]]) -> list[list[str]]:
    """The circles of a graph of waits, `what -> what it waits for`: each the sorted names that
    wait for one another, directly or through the others, and one name alone where it waits for
    itself; in the order of their first names, and none where nothing waits in a circle. A name
    waited for that is no key of `waits` is not followed: it waits for nothing here. One
    reading, for the validator (`REF009`) and for the to-do, which says a circle as one."""
    def reached(start: str) -> set[str]:
        seen: set[str] = set()
        stack = list(waits.get(start, ()))
        while stack:
            name = stack.pop()
            if name in seen or name not in waits:
                continue
            seen.add(name)
            stack.extend(waits[name])
        return seen
    reach = {name: reached(name) for name in waits}
    out: list[list[str]] = []
    placed: set[str] = set()
    for name in sorted(waits):
        if name in placed or name not in reach[name]:
            continue
        ring = sorted(other for other in reach[name] if name in reach[other])
        placed.update(ring)
        out.append(ring)
    return out


def work_at(root: Path, ref: str) -> dict:
    """`.framework/work.yaml` as `ref` holds it; empty where it does not, or does not parse."""
    return _yaml_at(root, ref, WORK)


def project_at(root: Path, ref: str) -> dict:
    """`framework.yaml` as `ref` holds it, the version it pins with it; empty where it does not,
    or does not parse -- a pin that does not read, which has the rules of the reader. Read by
    the one reader of the pin (`pin.read`, 4.20.0)."""
    return _pin.read(root, ref).project


def _yaml_at(root: Path, ref: str, rel: str) -> dict:
    try:
        text = str(git(root, "show", f"{ref}:{prefix(root)}{rel}"))
        data = strict_yaml.safe_load(text) or {}
    except (BranchError, yaml.YAMLError):
        return {}
    return data if isinstance(data, dict) else {}


def merge_base(root: Path, a: str, b: str) -> str:
    return str(git(root, "merge-base", a, b)).strip()


def merge_bases(root: Path, a: str, b: str) -> list[str]:
    """Every best common ancestor, not the one git would pick. Two branches that have both
    merged the main line since they parted have two, and comparing with either alone counts
    what the other one holds as created on both sides."""
    return str(git(root, "merge-base", "--all", a, b)).split()


def base_views(root: Path, a: str, b: str, registry: dict,
               scan: dict) -> tuple[list[str], list["View"]]:
    """Every common ancestor of `a` and `b`, and what each holds (`view_at`)."""
    bases = merge_bases(root, a, b)
    return bases, [view_at(root, base, registry, scan) for base in bases]


# THE VIEW OF A COMMIT, READ ONCE A PROCESS (4.22.1). `work.py` keeps the views it reads by commit
# (`Project.view`), and the validator it runs in its own process read the same commits again --
# the main line's tip and the common base, for every thread a join checks with `--base` --, each
# a tree of two thousand documents on the project of `tests/timing/`. Kept here by the commit, a
# full sha, whose tree never changes; by the folder of the documentation in the repository
# (`prefix`), which is what a root changes of what `snapshot` reads -- the temporary worktree of
# each thread's check is another root on the same folder --; and by what the scan and the
# registry say, compared by their content. The views are shared, as `Project.view` shares them:
# nobody writes into one, and the `path` of their artifacts is the temporary directory of the
# read, gone, never opened again. The last few kept.
VIEWS_KEPT = 8
_VIEWS: dict[tuple, "View"] = {}
_SHA = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")


def _content(value) -> bytes | None:
    """A key for what a scan or a registry says, whoever read it, or None where it is not one:
    its JSON with the keys sorted, which two readings of one file give alike."""
    try:
        text = json.dumps(value, sort_keys=True, default=repr, ensure_ascii=False)
    except (TypeError, ValueError, RecursionError):
        return None
    return hashlib.blake2b(text.encode("utf-8", "surrogatepass"), digest_size=20).digest()


def view_at(root: Path, sha: str, registry: dict, scan: dict) -> "View":
    """What the commit `sha` holds, `View.of(snapshot(root, sha, ...))`, read once a process
    where `sha` is a full one (`_VIEWS`); `BranchError` as `snapshot` raises it."""
    rules = (_content(scan), _content(registry))
    if not _SHA.fullmatch(sha) or None in rules:
        return View.of(snapshot(root, sha, registry, scan), registry)
    where = prefix(root)
    key = (where, sha, *rules)
    view = _VIEWS.pop(key, None)
    if view is None:
        view = View.of(snapshot(root, sha, registry, scan, where=where), registry)
    _VIEWS[key] = view                   # the newest last
    while len(_VIEWS) > VIEWS_KEPT:
        del _VIEWS[next(iter(_VIEWS))]
    return view


def declared_by(views: list["View"]) -> set[tuple[str, str]]:
    """What any of the common ancestors declares: what neither side created."""
    return set().union(*(view.ids() for view in views))


def shared(root: Path, a: str, b: str, registry: dict, scan: dict) -> set[tuple[str, str]]:
    """What any common ancestor of `a` and `b` declares: what neither of them created."""
    return declared_by(base_views(root, a, b, registry, scan)[1])


def snapshot(root: Path, ref: str, registry: dict, scan: dict,
             report=None, *, where: str | None = None) -> list[Artifact]:
    """The artifacts of the documentation as `ref` holds it, with paths relative to the root.

    Read from the tree and its blobs, not with `git archive`, which honours `export-ignore`:
    a path a project keeps out of its archives would be missing from this side and look
    created on the other. Links and submodules are not followed. `rel` is what the working
    tree's artifacts carry, so the two sides compare by `rel`. The `path` of each points into a
    temporary directory that is gone when this returns: product directories are compared as
    paths and never opened again. What discovery finds wrong goes to `report` where one is
    given, as the digest asks to say a front matter that does not parse, and nowhere otherwise.

    READ IN MEMORY (4.20.0, gate G-V). The blobs were written into that directory and read back
    by `discover`: on the gate's project, 2,000 documents written, listed, read and removed
    again for each of the 41 trees the to-do reads. They are read now from what `git cat-file`
    gives, as `discover` would read them there, with no file written: the same files -- the
    regular blobs, none with `..` in its name, those under the documentation's folder --, the
    same paths in that directory, which is made and removed as before so that the `path` of each
    artifact is what it was, the same selection (`document_selected`) and order (the paths
    sorted), the same text (`text_of`, `read_text`'s decoding) and the same reading of each
    (`artifact_of`), whose front matter is parsed once a process (`parse_front_matter`). Only
    the documents selected are asked of `cat-file`, each blob once. What a folder on the disk
    could not hold as git does -- two names one file system folds into one, a name it refuses
    -- is read as git holds it, where the write stopped the reading or lost a file. `where`, the
    root's `prefix` where the caller has it."""
    where = prefix(root) if where is None else where
    listing = git(root, "ls-tree", "-r", "-z", "--full-tree", ref, *([where] if where else []),
                  binary=True)
    blobs = []
    for row in listing.split(b"\0"):
        if not row:
            continue
        head, _, name = row.partition(b"\t")
        mode, kind, oid = head.decode("ascii").split()
        if kind == "blob" and mode in ("100644", "100755"):
            blobs.append((name.decode("utf-8", "replace"), oid))
    with tempfile.TemporaryDirectory(prefix=temporary.prefix("snapshot")) as tmp:
        top = Path(tmp) / where if where else Path(tmp)
        # Where each blob would have been written, the last of one path kept as a second write
        # would have kept it, and which of those `discover` would have found under `top`.
        placed: dict[Path, str] = {}
        for name, oid in blobs:
            if ".." in Path(name).parts:
                continue
            placed[Path(tmp) / name] = oid
        found: list[tuple[Path, Path, str]] = []
        for target, oid in placed.items():
            try:
                relative = target.relative_to(top)
            except ValueError:
                continue
            if not relative.parts:            # a file where the folder is: no folder to read
                return []
            found.append((target, relative, oid))
        if where and not found:               # the folder was never made
            return []
        chosen = sorted(((target, relative, oid) for target, relative, oid in found
                         if document_selected(relative, scan)), key=lambda x: x[0])
        wanted = list(dict.fromkeys(oid for _, _, oid in chosen))
        contents: dict[str, bytes] = {}
        if wanted:
            data = git(root, "cat-file", "--batch", binary=True,
                       stdin=b"".join(f"{oid}\n".encode() for oid in wanted))
            at = 0
            for oid in wanted:
                end = data.index(b"\n", at)
                size = int(data[at:end].split()[2])
                contents[oid] = data[end + 1:end + 1 + size]
                at = end + 1 + size + 1
        sink = report if report is not None else _Sink()
        id_re = id_pattern(registry)
        artifacts = []
        for target, relative, oid in chosen:
            art = artifact_of(target, str(relative), text_of(contents[oid]), id_re, sink)
            if art is not None:
                artifacts.append(art)
        return artifacts


@dataclass(frozen=True)
class View:
    """What one tree declares and closes, read once."""
    arts: tuple[Artifact, ...]
    declared: dict[tuple[str, str], tuple[str, ...]]   # (scope, id) -> the files declaring it
    entries: dict[str, dict]                          # OD/KI -> its row in `entries:`
    decisions: dict[str, Artifact]                     # path of a decision -> the decision

    @classmethod
    def of(cls, arts: list[Artifact], registry: dict,
           index: ReferenceIndex | None = None) -> "View":
        """`index`, the one the caller built on these same `arts` with this registry and the
        default repository, in the same pass over them (4.22.1): the validator's, built once a run
        of its checks, where each `View.of` built its own again."""
        if (index is None or index.document_repository != "local"
                or len(index.artifacts) != len(arts)
                or any(x is not y for x, y in zip(index.artifacts, arts))):
            index = ReferenceIndex(arts, registry)
        local = index.local_prefixes
        declared: dict[tuple[str, str], list[str]] = {}
        for ident, targets in index.declarations.items():
            for t in targets:
                # A register's body names entries it does not declare -- a parking line citing
                # an entry of another register -- and the index counts them. For `OD` and `KI`
                # the map is where the declaration is, and it is read below.
                if t.key is not None and t.artifact.type == "open-register":
                    continue
                # Per product only for the families the catalog numbers per product; every
                # other identifier is one sequence across the repository, and a `DEC-042` in
                # one product collides with a `DEC-042` anywhere.
                scope = t.identity.scope if ident.split("-", 1)[0] in local else "*"
                declared.setdefault((scope, ident), []).append(t.artifact.rel.replace("\\", "/"))
        entries: dict[str, dict] = {}
        for a in arts:
            if a.type != "open-register":
                continue
            for key, row in as_map(a.meta.get("entries")).items():
                if isinstance(key, str) and isinstance(row, dict):
                    entries[key] = row
                    # The map is where an entry is declared, and the body may never name it:
                    # the index reads bodies, so the keys are added here. One sequence across
                    # the registers, which is what `REG007` holds them to.
                    rel = a.rel.replace("\\", "/")
                    if rel not in declared.setdefault(("*", key), []):
                        declared[("*", key)].append(rel)
        # By path and not by number: two files carrying one `DEC` number are two decisions,
        # and the case that matters most -- two people deciding one entry, each with the next
        # free number -- is exactly that.
        decisions = {a.rel.replace("\\", "/"): a for a in arts if a.type == "decision-record"}
        return cls(tuple(arts), {k: tuple(sorted(v)) for k, v in declared.items()},
                   entries, decisions)

    def ids(self) -> set[tuple[str, str]]:
        return set(self.declared)

    def closers(self, entry: str) -> set[str]:
        """The decisions this tree says close `entry`: its `closed_by`, and every `accepted`
        decision whose `derives_from` names it. Two sources, read together: `REG005` is the
        check that they agree, and a branch can meet either one first."""
        out = {c for c in as_list(self.entries.get(entry, {}).get("closed_by")) if isinstance(c, str)}
        for dec in self.decisions.values():
            if (dec.meta.get("status") == "accepted" and isinstance(dec.id, str)
                    and entry in as_list(dec.meta.get("derives_from"))):
                out.add(dec.id)
        return out

    def closed(self, entry: str) -> bool:
        """Decided or superseded by its row, or closed by a decision. `parked` is not closed:
        set aside is not answered, and a branch that answers it decides nothing twice."""
        row = self.entries.get(entry)
        if row is not None and row.get("status") in ("decided", "superseded"):
            return True
        return bool(self.closers(entry))


def touched(head: View, before: View) -> dict[str, list[str]]:
    """The open entries a tree changes against another, with what it did to each.

    An entry whose row changed in any field, and an entry a new decision derives from. The
    body of a register is not compared: where the row did not move, a branch that only wrote
    options under an entry is not seen here, and the claim is what makes that work visible.
    """
    out: dict[str, list[str]] = {}
    for key, row in head.entries.items():
        old = before.entries.get(key)
        if old is None:
            out.setdefault(key, []).append("added")
        elif old != row:
            what = "status " + str(row.get("status")) if old.get("status") != row.get("status") else "row changed"
            out.setdefault(key, []).append(what)
    for rel, dec in head.decisions.items():
        if rel in before.decisions:
            continue
        for ref in as_list(dec.meta.get("derives_from")):
            if isinstance(ref, str) and ref in head.entries:
                out.setdefault(ref, []).append(f"{dec.id or rel} derives from it")
    return out


def message_fields(text: str) -> dict:
    """`who`, `branch`, `when` and `to` out of the message `work.py` writes into a claim, a
    reservation or a delegation."""
    out = {}
    for line in text.splitlines():
        key, sep, value = line.partition(": ")
        if sep and key in ("who", "branch", "when", "to"):
            out[key] = value.strip()
    return out


# THE CONTRIBUTION POLICY, SPLIT BY PRODUCT (4.16.0, S1). `.framework/contribution-policy.json`
# holds the repository's keys -- `document_repository`, `classifications`, `exclude`,
# `repositories`, `tests`, `exception_*` -- and, optional, `mandates`; from 4.16.0 pinned
# (`validate.POLICY_SPLIT_SINCE`) a product's `products/<p>/contribution-policy.json` holds
# `schema` and `mandates` too, the blocks of the changes of `products/<p>/changes/` alone. The
# reader is one, here: the to-do, `join` and the validator read a block where it is, and none of
# them reads what it could only guess at -- a block in the file of a product that is not its
# change's, a key in the root and in its product's file, a key a product's file does not hold,
# a product's file that does not read. Each is a problem, which `work.py` refuses at `join
# --finish` and `--merge` and the validator says (`CHG006`); unread, a block closes, since its
# thread waits and the strict profile gives `AUT004` -- `AUT001` where the file of a cited
# change's product holds another key or does not read, since it validates that file whole. The
# pin is said by whoever calls, from the commit whose policy is read, as for the roles.
POLICY = ".framework/contribution-policy.json"
PRODUCT_POLICY = "contribution-policy.json"
# What a product's file holds; any other key is a problem, and its blocks are read all the same.
PRODUCT_POLICY_KEYS = ("schema", "mandates")
# Why a block, a key or a file is not read: the third member of each problem.
MISPLACED = "a block of a change that is not of this product's `changes/`"
DOUBLED = "a block written in `.framework/contribution-policy.json` too"
EXTRA = "a key a product's policy does not hold: it holds `schema` and `mandates` alone"
UNREADABLE = "the file does not read as a JSON object whose `mandates` is a mapping"


def product_policy(path: str) -> str | None:
    """The folder of a `products/<p>/contribution-policy.json`, relative to the documentation's
    folder; None for any other path."""
    parts = str(path).replace("\\", "/").split("/")
    if len(parts) == 3 and parts[0] == "products" and parts[2] == PRODUCT_POLICY \
            and parts[1] not in ("", ".", ".."):
        return parts[1]
    return None


def _change_folder(key) -> str | None:
    """The product's folder of a block's key in the place of a change,
    `products/<p>/changes/<file>`; None for any other key -- one in a folder under `changes/`,
    or with an empty, `.` or `..` segment, which would bind another product's change."""
    parts = str(key).split("/")
    if (len(parts) == 4 and parts[0] == "products" and parts[2] == "changes"
            and not {parts[1], parts[3]} & {"", ".", ".."} and "\\" not in str(key)):
        return parts[1]
    return None


def read_json(text: str):
    """JSON whose objects carry each key once: a key written twice is a file that does not read,
    as the strict profile reads the policy (`artifacts.unique_pairs`)."""
    return json.loads(text, object_pairs_hook=unique_pairs)


def merge_policy(root: dict, files: dict) -> tuple[dict, list[tuple[str, str, str]]]:
    """The contribution policy as its readers read it: the keys of the root's, `mandates` made
    of the root's blocks and of each product's file's blocks that are of one of its changes.
    `files` gives, by folder, the product's file read, or None where it does not read. Pure.

    What is not read is a problem, `(file, key, why)`: a block of a change of another product,
    or of none, in a product's file -- its key not `products/<p>/changes/<file>` of that
    product, a folder under `changes/` and a `.` or `..` segment included -- (`MISPLACED`); a
    key written in the root and in its
    product's file, read from neither, since no reader can choose between two copies, said on
    the product's file (`DOUBLED`); a key of a product's file other than `schema` and
    `mandates` (`EXTRA`), whose blocks are read all the same; a product's file that does not
    read (`UNREADABLE`), with no key."""
    root = root if isinstance(root, dict) else {}
    own = root.get("mandates") if isinstance(root.get("mandates"), dict) else {}
    problems: list[tuple[str, str, str]] = []
    taken: dict = {}
    for folder in sorted(files):
        rel = f"products/{folder}/{PRODUCT_POLICY}"
        data = files[folder]
        if not isinstance(data, dict) or not isinstance(data.get("mandates", {}), dict):
            problems.append((rel, "", UNREADABLE))
            continue
        problems += [(rel, str(key), EXTRA) for key in sorted(map(str, data))
                     if key not in PRODUCT_POLICY_KEYS]
        for key, block in (data.get("mandates") or {}).items():
            if _change_folder(key) != folder:
                problems.append((rel, str(key), MISPLACED))
            elif key in own:
                problems.append((rel, str(key), DOUBLED))
            else:
                taken[key] = block
    doubled = {key for _, key, why in problems if why == DOUBLED}
    mandates = {key: block for key, block in own.items() if key not in doubled}
    mandates.update(taken)
    return {**root, "mandates": mandates}, problems


def policy_at(root: Path, ref: str, split: bool) -> tuple[dict, list[tuple[str, str, str]]]:
    """The contribution policy `ref` holds, and what of it is not read (`merge_policy`): the
    root's, `{}` where it does not read, and with `split` -- the pin of `ref` at
    `validate.POLICY_SPLIT_SINCE` or later, as whoever calls reads it -- each
    `products/<p>/contribution-policy.json` too. Without `split` the root's as it reads, and no
    problem."""
    try:
        where = prefix(root)
    except BranchError:
        return {}, []
    try:
        data = json.loads(str(git(root, "show", f"{ref}:{where}{POLICY}")) or "{}")
    except (BranchError, ValueError):
        data = {}
    policy = data if isinstance(data, dict) else {}
    if not split:
        return policy, []
    files: dict = {}
    try:
        listing = str(git(root, "ls-tree", "-r", "-z", "--name-only", "--full-tree", ref, "--",
                          f"{where}products"))
    except BranchError:
        listing = ""
    for name in listing.split("\0"):
        folder = product_policy(name[len(where):]) if name and name.startswith(where) else None
        if folder is None:
            continue
        try:
            files[folder] = read_json(str(git(root, "show", f"{ref}:{name}")))
        except (BranchError, ValueError):
            files[folder] = None
    return merge_policy(policy, files)


# THE AREAS A JOIN WRITES (4.16.0, §2): what a set of changes touches, in the namespace of the
# locks -- a product, the platform, the root, a code repository, or everything; and from 4.20.0
# pinned the configuration, `configurazione`, what is under `.framework/` and `.github/` but
# `work.yaml`, the root's annotations and the root's policy, which every area reads and which stay everything, as
# `framework.yaml` does (`CONFIG_AREA_SINCE` in `validate.py`; `config`, said by whoever calls,
# below which the table of 4.16.0, everything, holds: a caller that says nothing reads it). Read from
# 4.16.0 pinned by the roles by product (`product_table`, `can` with its areas), and by the locks
# of the joins after them, each by its own pin, as `read_roles` is said by whoever calls. A
# PRODUCT IS ITS FOLDER, `products/<p>/`, never the name its manifest declares: the two may
# differ, and the rule of the paths knows the folder alone. A name read in a field -- a
# `products:`, the `<q>` of `repository:product:<q>:…` -- becomes the folder of the manifest
# that declares it, read at both trees (`product_folders`): a name two manifests declare gives
# both folders, one no manifest declares stays as it is. The roles convert the code of a
# repository on the tree a join left the main line at alone (`role_areas`, whose caller hands
# that tree), so that a manifest renamed on the branch does not give its folder a repository.
# WHERE IN DOUBT, WIDER: an area wider than the truth costs a lock or a signature more, a
# narrower one lets land who should not -- so a decision gives its fields' areas wherever it is
# filed, and a file Claude Code loads by name what its sessions reach (`BOUND_TYPES`,
# `CLAUDE_FOLDER`).
AREA_PRODUCT = "prodotto:"        # followed by the product's folder
AREA_PLATFORM = "piattaforma"
AREA_ROOT = "radice"
AREA_ALL = "tutto"
AREA_CONFIG = "configurazione"    # from 4.20.0 pinned: `.framework/` and `.github/`, as above
AREA_CODE = "codice:"             # followed by the repository's id, `repository:product:q:app`
# The table a reader of the areas reads, by the pin it is said, passed as `config`: 0 (or False)
# the table of 4.16.0; 1 (or True), from 4.20.0 pinned, the configuration an area of its own; 2,
# from 4.22.0 pinned (`validate.EFFECT_TEXT_SINCE`, `validate.area_table`), the effects a join left
# waiting in `_in-attesa/<area>/` the area their folder names (`pending_folder`), not the root's; 3,
# from 4.23.0 pinned (`validate.HARNESS_FILES_SINCE`), what Codex and pi load by name the areas
# `.claude` and `CLAUDE.md` have (`HARNESS_FOLDERS`, `HARNESS_TEXTS`).
TABLE_CONFIG, TABLE_PENDING, TABLE_HARNESS = 1, 2, 3

# The value of `products:` that says every product, including those that do not exist yet; and
# the one that says none, an entry whose subject is the repository itself. Defined here and
# taken by `validate.py` by the same names, which says what each means; `schemas/generate.py`
# keeps its own.
ALL_PRODUCTS = "all"
NO_PRODUCTS = "none"
# A region a generator writes inside a document somebody else writes: its markers are the
# boundary and the permission. Defined here, taken by `validate.py`; `schemas/generate.py`
# reads the same shape.
REGION = re.compile(r"(?P<open><!-- generated: (?P<name>[a-z-]+) -->\n)"
                    r".*?"
                    r"(?P<close>\n<!-- /generated -->)", re.S)
# The region of the root's `OPEN.md` the validator rewrites at every open entry of any register:
# read from the paths alone, almost every join would write the root.
OPEN_UNION = "open-union"
# The types whose fields give their areas wherever they are filed: a decision and the six
# documents of an initiative, which the readers take by their type on any path (`View.decisions`,
# `closers`), their `products:` summed with the path's. Held by the selfcheck to the types the
# registry files under `decisions/DEC-` and `initiatives/`.
BOUND_TYPES = frozenset({"decision-record", "problem-statement", "hypothesis", "evidence-brief",
                         "competitor-comparison", "data-feasibility", "solution-design"})
# What Claude Code loads by name from a checkout: a folder `.claude` and a `.mcp.json`, at any
# depth, run commands -- a hook, a server -- in the sessions of every product, and give
# everything, as `.github/` does; a `CLAUDE.md` or `CLAUDE.local.md` is read as the free part of
# the root's `AGENTS.md`, the root, summed with its path's -- under `products/<p>/` the product
# too. Compared case-blind, as a case-blind file system loads them.
CLAUDE_FOLDER = ".claude"
CLAUDE_CONFIG = ".mcp.json"
CLAUDE_TEXTS = ("claude.md", "claude.local.md")
# What Codex and pi load by name from a checkout, from 4.23.0 pinned (`TABLE_HARNESS`): a folder
# `.codex`, `.agents` or `.pi`, at any depth, runs commands -- a hook, a rule that lets a command
# out, an extension, a skill -- in the sessions of every product, and gives everything, as
# `.claude` does; an `AGENTS.override.md`, read in the place of its folder's `AGENTS.md`, the
# root, summed with its path's, as `CLAUDE.md`. Compared case-blind, as those are. Below, each is
# read by its path alone, as before.
HARNESS_FOLDERS = frozenset({".codex", ".agents", ".pi"})
HARNESS_TEXTS = ("agents.override.md",)
# A merge request on GitHub, the one forge `join` calls: its link names the host, the repository
# and the number. Taken by `work.py`.
GITHUB_PR = re.compile(r"https://([^/\s]+)/([^/\s]+)/([^/\s]+)/pull/(\d+)/?")
# A repository's id, as the contract of the policy writes it (`repository-id`,
# `schemas/memory-contracts.yaml`): of a product by its name, or of the platform.
REPOSITORY_ID = re.compile(r"repository:(?:product:[a-z0-9][a-z0-9-]*|platform):[a-z][a-z0-9._-]*")
# The line above a heading of `templates/AGENTS.md` that makes the section the framework's, and
# the fence of a code block: copied from `migrate.py`, which loads on purpose the modules of the
# framework it adopts, and held to it by the selfcheck.
SECTION_MARK = re.compile(r"^<!--\s*framework-section:\s*([a-z][a-z0-9-]*)"
                          r"((?:\s+requires=[a-z-]+)*)\s*-->\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")


def repo_key(url: str) -> str:
    """A repository as `canonical_repo` writes it, and on github.com its owner and name in lower
    case too, as GitHub reads them."""
    key = canonical_repo(url)
    return key.lower() if key.split("/", 1)[0] == "github.com" else key


def _sections(text: str) -> list[dict]:
    """The `## ` sections of a Markdown file, as `migrate.sections` reads them: each with its
    framework id or None, and the lines it spans, from its marker where the line above its
    heading is one. The front matter and fenced code are not read for headings."""
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break
    out: list[dict] = []
    fence = None
    for n in range(i, len(lines)):
        line = lines[n]
        f = _FENCE.match(line)
        if f and (fence is None or f.group(1) == fence):
            fence = None if fence else f.group(1)
            continue
        if fence or not line.startswith("## "):
            continue
        mark = SECTION_MARK.match(lines[n - 1].strip()) if n > i else None
        begin = n - 1 if mark else n
        if out:
            out[-1]["end"] = begin
        out.append({"id": mark.group(1) if mark else None, "start": begin, "end": len(lines)})
    for s in out:
        body = lines[s["start"]:s["end"]]
        while body and not body[-1].strip():
            body.pop()
        s["text"] = "\n".join(body)
    return out


def framework_sections(text: str) -> dict[str, str]:
    """The framework's sections of an `AGENTS.md`, by id, each with its text; two with one id
    are one entry, their texts in order."""
    out: dict[str, str] = {}
    for s in _sections(text):
        if s["id"]:
            out[s["id"]] = out[s["id"]] + "\n" + s["text"] if s["id"] in out else s["text"]
    return out


def _outside_sections(text: str) -> str:
    """An `AGENTS.md` without the framework's sections: what the project writes."""
    lines = text.split("\n")
    inside: set[int] = set()
    for s in _sections(text):
        if s["id"]:
            inside.update(range(s["start"], s["end"]))
    return "\n".join(line for n, line in enumerate(lines) if n not in inside)


def _without_union(text: str) -> str:
    """The root's `OPEN.md` with the `open-union` region emptied, its markers kept."""
    return REGION.sub(lambda m: m.group("open") + m.group("close")
                      if m.group("name") == OPEN_UNION else m.group(0), text)


@dataclass
class Side:
    """One tree, read: `files`, the paths of its files under the documentation's folder,
    relative to it, as `git ls-tree -r` lists them; `arts`, its artifacts as `snapshot` gives
    them; `read(rel)`, the text of a file, None where it does not read."""
    files: frozenset
    arts: tuple
    read: Callable[[str], "str | None"]
    _by_rel: dict = field(default_factory=dict, init=False, repr=False)
    _alone: object = field(default=None, init=False, repr=False)

    def __post_init__(self) -> None:
        self.files = frozenset(self.files)
        self.arts = tuple(self.arts)
        self._by_rel = {a.rel.replace("\\", "/"): a for a in self.arts}

    def art(self, rel: str) -> Artifact | None:
        return self._by_rel.get(rel)

    def alone(self) -> "_Both":
        """What the rules read on this tree alone (`_Both`), read once: the to-do asks it for
        every element of every thread."""
        if self._alone is None:
            self._alone = _Both(self)
        return self._alone


def side_at(root: Path, ref: str, arts) -> Side:
    """The tree of `ref` under the documentation's folder, with the artifacts the caller read
    of it (`snapshot`); a file read when asked, once."""
    where = prefix(root)
    listing = str(git(root, "ls-tree", "-r", "-z", "--name-only", "--full-tree", ref,
                      *(["--", where] if where else [])))
    files = frozenset(n[len(where):] for n in listing.split("\0") if n and n.startswith(where))
    read: dict[str, str | None] = {}

    def text(rel: str) -> str | None:
        if rel not in read:
            try:
                read[rel] = str(git(root, "show", f"{ref}:{where}{rel}")) if rel in files else None
            except BranchError:
                read[rel] = None
        return read[rel]
    return Side(files, tuple(arts), text)


@dataclass(frozen=True)
class Areas:
    """The areas of a set of changes, `values`, and, by area, the paths or the links of the
    merge requests that gave it (`why`), for whoever says which area stops what."""
    values: frozenset
    why: dict


def product_folders(name: str, *trees) -> set[str]:
    """The folders of `products/` whose manifest declares the product `name`, in any of `trees`,
    each the artifacts of one tree: both where two declare it, and `name` itself where none
    does -- a name nobody declares stays a product, so that what it binds is not lost. The
    conversion every reader of an area from a name makes: a `products:` field, the `<q>` of a
    `repository:product:<q>:…`."""
    found = _folder_map(*trees).get(str(name))
    return set(found) if found else {str(name)}


def _folder_map(*trees) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for arts in trees:
        for name, rel in _declared_dirs(list(arts)).values():
            parts = rel.replace("\\", "/").split("/")
            if len(parts) >= 2 and parts[0] == "products" and parts[1]:
                out.setdefault(str(name), set()).add(parts[1])
    return out


class _Both:
    """What the rules read at both trees at once: every product -- the first-level folders of
    `products/` holding a file in either tree --, the folders each name gives, and the
    repositories each address is declared as, by `repo_key`."""

    def __init__(self, *sides: Side):
        self.every = {f.split("/")[1] for s in sides for f in s.files
                      if f.startswith("products/") and f.count("/") >= 2 and f.split("/")[1]}
        self.names = _folder_map(*(s.arts for s in sides))
        self.declared: dict[str, set[str]] = {}
        for s in sides:
            try:
                data = json.loads(s.read(POLICY) or "{}")
            except ValueError:
                data = {}
            repos = data.get("repositories") if isinstance(data, dict) else None
            for rid, url in (repos.items() if isinstance(repos, dict) else ()):
                if isinstance(url, str) and url.strip():
                    self.declared.setdefault(repo_key(url), set()).add(str(rid))
            for a in s.arts:
                if a.type not in ("product-manifest", "platform-architecture"):
                    continue
                owners = (["platform"] if a.type == "platform-architecture" else
                          [f"product:{n}" for n in as_list(a.meta.get("products"))
                           if isinstance(n, str)])
                for key, value in as_map(a.meta.get("code")).items():
                    url = value.get("url") if isinstance(value, dict) else value
                    if isinstance(key, str) and isinstance(url, str) and url.strip():
                        for owner in owners:
                            self.declared.setdefault(repo_key(url), set()).add(
                                f"repository:{owner}:{key}")

    def folders(self, name: str) -> set[str]:
        return set(self.names.get(str(name)) or {str(name)})

    def products(self, names) -> set[str]:
        return {AREA_PRODUCT + f for n in names for f in self.folders(n)}


def _bound(art: Artifact | None, both: _Both) -> set[str]:
    """A decision's or an initiative's areas, by its fields: `scope: platform`, `[all]` or no
    `products:` every product and the platform -- silence binds every product, as `binds`
    reads it --; `[none]` the root; a list the folders of its names; the readings summed. A
    file that does not read as an artifact is silent, and so is a `products:` that does not read
    as names (`FM002`: a mapping, a list in the list, a number), whose names are summed."""
    meta = art.meta if art is not None else {}
    given = as_list(meta.get("products"))
    named = [n for n in given if isinstance(n, str)]
    out: set[str] = set()
    if meta.get("scope") == "platform" or ALL_PRODUCTS in named or not named \
            or len(named) != len(given):
        out |= {AREA_PRODUCT + f for f in both.every} | {AREA_PLATFORM}
    if NO_PRODUCTS in named:
        out.add(AREA_ROOT)
    return out | both.products(n for n in named if n not in (ALL_PRODUCTS, NO_PRODUCTS))


class _Fields:
    """Fields read as an artifact's front matter, for `_bound`."""

    def __init__(self, meta: dict):
        self.meta = meta


def products_areas(products, side: Side) -> frozenset:
    """The areas a `products:` field binds on one tree, as `_bound` reads a decision's and
    `validate.binds` an entry's: a list the folders of its names, `[all]` or silence every product
    and the platform, `[none]` the root. The to-do reads with it an entry of the root's or the
    platform's register."""
    return frozenset(_bound(_Fields({"products": products}), side.alone()))


def repository_product(rid) -> str | None:
    """The product's name of a `repository:product:<name>:<key>`; None for the platform's, or an
    id that does not read as a repository's."""
    if not isinstance(rid, str) or not REPOSITORY_ID.fullmatch(rid):
        return None
    family, _, rest = rid[len("repository:"):].partition(":")
    return rest.partition(":")[0] if family == "product" else None


def _repository(rid, both: _Both) -> set[str]:
    """The area of a repository a block names: its product's folders, the platform; everything
    for an id that does not read as one, which closes."""
    if not isinstance(rid, str) or not REPOSITORY_ID.fullmatch(rid):
        return {AREA_ALL}
    name = repository_product(rid)
    return both.products([name]) if name else {AREA_PLATFORM}


def _mandates(text: str | None) -> dict:
    """The blocks of a policy file as written, out of place too; none where it does not read."""
    try:
        data = json.loads(text) if text is not None else {}
    except ValueError:
        return {}
    blocks = data.get("mandates") if isinstance(data, dict) else None
    return blocks if isinstance(blocks, dict) else {}


def _block(key, block, side: Side, both: _Both, config: bool = False) -> set[str]:
    """A block's areas on one tree: the product of its key -- `products/<q>/changes/…` its
    folder, any other key the root --, the repositories it names in `repositories` and as keys
    of `paths`, and the areas of the files each prefix of `paths.documents` covers in that tree,
    a policy file covered by its path alone, so that the reading ends; a prefix that covers
    nothing by its own path, read as the file of its name and as a folder, both of which it
    authorizes. A key with an empty, `.` or `..` segment, which may walk to any folder, gives
    everything."""
    parts = str(key).replace("\\", "/").split("/")
    out = ({AREA_ALL} if {"", ".", ".."} & set(parts) else
           {AREA_PRODUCT + parts[1]} if len(parts) >= 4 and parts[0] == "products"
           and parts[2] == "changes" else {AREA_ROOT})
    block = block if isinstance(block, dict) else {}
    paths = block.get("paths") if isinstance(block.get("paths"), dict) else {}
    for rid in [*as_list(block.get("repositories")), *(k for k in paths if k != "documents")]:
        out |= _repository(rid, both)
    for given in as_list(paths.get("documents")):
        start = str(given).rstrip("/")
        covered = [f for f in side.files if f == start or f.startswith(start + "/")]
        for rel in covered or [start, start + "/-"]:
            out |= _one(rel, side, both, blocks=False, config=config)
    return out


# THE ROWS OF A PRODUCT'S `STACK.md` AND `COMMITMENTS.md` (4.16.0, S6, D-3 a): a row there binds
# the products its field names, `used_by` or `products`, as a decision binds those of its
# `products:`, and the folder does not replace the field. So such a file is compared at both
# trees as a policy file is: its path gives `prodotto:<p>`, and each row added, taken off or
# changed gives the folders of the names in its field at each tree that holds it -- `[all]` every
# product, an empty field and `[none]` nothing. A file that is at a tree and does not read there
# -- its front matter, or its map written as something else -- gives every product, as `[all]`,
# the most a row of it could give: in doubt the area is wider, as for a decision that does not
# read; its rows at the other tree count as well. A file that is not at a tree holds no row
# there. The root's two files stay the root by their path. No pin is read, as for `areas_of`.
ROW_FILES = {"STACK.md": ("stack", "used_by"), "COMMITMENTS.md": ("commitments", "products")}


def row_file(rel: str) -> tuple[str, str] | None:
    """The map and the field of a product's `STACK.md` or `COMMITMENTS.md`, its path relative
    to the documentation's folder; None for any other path, the root's two among them."""
    parts = str(rel).replace("\\", "/").split("/")
    if len(parts) == 3 and parts[0] == "products" and parts[1] not in ("", ".", "..") \
            and parts[2] in ROW_FILES:
        return ROW_FILES[parts[2]]
    return None


def _rows(text: str | None, key: str) -> dict | None:
    """The rows of the map `key` in a file's front matter, as written; none where the file is
    not there or holds no `key`, and None where it is there and does not read -- its front
    matter, or `key` written as something else than a map."""
    if text is None:
        return {}
    meta = parse_front_matter(text.replace("\r\n", "\n"))[0]
    rows = meta.get(key) if isinstance(meta, dict) else None
    if not isinstance(meta, dict) or (rows is not None and not isinstance(rows, dict)):
        return None
    return rows or {}


def _held(side: Side, rel: str, key: str) -> dict | None:
    """`_rows` of a file on one tree: None too where the tree lists it and its text does not
    read."""
    text = side.read(rel)
    if text is None:
        return None if rel in side.files else {}
    return _rows(text, key)


def _row(row, field_name: str, both: _Both) -> set[str]:
    """The areas a row binds by its field: the folders of its names, every product for
    `[all]`, nothing for an empty field or `[none]`."""
    named = [str(n) for n in as_list(row.get(field_name) if isinstance(row, dict) else None)
             if n is not None]
    out = {AREA_PRODUCT + f for f in both.every} if ALL_PRODUCTS in named else set()
    return out | both.products(n for n in named if n not in (ALL_PRODUCTS, NO_PRODUCTS))


def _one(rel: str, side: Side, both: _Both, blocks: bool = True,
         config: bool = False) -> set[str]:
    """The areas of a path, relative to the documentation's folder, on one tree: what holds on
    any path, then the table of §2 (`_by_path`), summed. A folder `.claude` or a `.mcp.json` at
    any depth everything; a `CLAUDE.md` or `CLAUDE.local.md` the root; from `TABLE_HARNESS` a
    folder `.codex`, `.agents` or `.pi` at any depth everything, an `AGENTS.override.md` the root;
    a decision or a document of an initiative, by its type, the areas of its fields (`_bound`).
    `config`, the table by the pin (`TABLE_CONFIG` and after)."""
    folded = [s.casefold() for s in rel.split("/")]
    harness = int(config) >= TABLE_HARNESS
    if CLAUDE_FOLDER in folded or folded[-1] == CLAUDE_CONFIG \
            or (harness and not HARNESS_FOLDERS.isdisjoint(folded)):
        return {AREA_ALL}
    art = side.art(rel)
    out = _bound(art, both) if art is not None and art.type in BOUND_TYPES else set()
    if folded[-1] in CLAUDE_TEXTS or (harness and folded[-1] in HARNESS_TEXTS):
        out.add(AREA_ROOT)
    return out | _by_path(rel, side, both, blocks, config)


def _by_path(rel: str, side: Side, both: _Both, blocks: bool = True,
             config: bool = False) -> set[str]:
    """The table of §2, by the path alone. A policy file, with `blocks`, with the areas of every
    block it holds; a product's `STACK.md` or `COMMITMENTS.md`, with `blocks`, with those of every
    row it holds. With `config`, from 4.20.0 pinned, what is under `.framework/` and `.github/` the
    configuration, but `work.yaml` and the root's annotations, which stay everything as
    `framework.yaml` and the root's policy do."""
    parts = rel.split("/")
    rows = row_file(rel)
    if rows is not None:
        out = {AREA_PRODUCT + parts[1]}
        held = _held(side, rel, rows[0]) if blocks else {}
        if held is None:
            out |= {AREA_PRODUCT + f for f in both.every}
        for row in (held or {}).values():
            out |= _row(row, rows[1], both)
        return out
    if parts[0] == PENDING and len(parts) > 1 and int(config) >= TABLE_PENDING:
        return {pending_area(rel)}
    if rel in ("decisions/INDEX.md", "TRACEABILITY.md") or (parts[0] == "_filoni" and len(parts) > 1) \
            or (len(parts) == 3 and parts[0] == "products" and parts[2] == "product.index.yaml"):
        return set()
    folder = product_policy(rel)
    if rel == POLICY or folder is not None:
        out = {AREA_ALL} if folder is None else {AREA_PRODUCT + folder}
        for key, block in (_mandates(side.read(rel)).items() if blocks else ()):
            out |= _block(key, block, side, both, config)
        return out
    if len(parts) >= 3 and parts[0] == "products" and parts[1]:
        return {AREA_PRODUCT + parts[1]}
    if len(parts) >= 4 and parts[0] == "_meta" and parts[1] == "corpus" and parts[2]:
        return {AREA_PRODUCT + parts[2]}
    if len(parts) >= 2 and parts[0] == "platform":
        return {AREA_PLATFORM}
    if is_decision(rel) or (len(parts) >= 2 and parts[0] == "initiatives"):
        return _bound(side.art(rel), both)
    if rel in ("framework.yaml", WORK, ANNOTATIONS):
        # The root's annotations accept or refuse a finding in the documents of every
        # product: a rule of the documents, everything at every version.
        return {AREA_ALL}
    if len(parts) >= 2 and parts[0] in (".framework", ".github"):
        return {AREA_CONFIG} if config else {AREA_ALL}
    if rel == "AGENTS.md" and framework_sections(side.read(rel) or ""):
        return {AREA_ROOT, AREA_ALL}
    return {AREA_ROOT}


# THE EFFECTS A JOIN LEFT WAITING (4.22.0), one file for each area, `_in-attesa/<area>/effetti.md`,
# the area by the name of its lock under `ricongiungimento/` -- `prodotto/<folder>`,
# `piattaforma`, `radice` --, `tutto` for every area: no `:` in a path, which a checkout on
# Windows cannot hold. From 4.22.0 pinned the file is of the area its folder names, so that a
# join by area writes it within its locks and two joins side by side never write the same one;
# a folder that names no area is everything, wider where in doubt.
PENDING = "_in-attesa"


def pending_folder(area: str) -> str | None:
    """`_in-attesa/<...>` for the effects waiting on `area`, or None for an area with no folder:
    a code repository's, or one whose lock is no name of ref."""
    if area == AREA_ALL:
        return f"{PENDING}/{AREA_ALL}"
    name = lock_name(area) if not str(area).startswith(AREA_CODE) else None
    return f"{PENDING}/{name[len(JOIN_LOCK) + 1:]}" if name and name != JOIN_LOCK else None


def pending_area(rel: str) -> str:
    """The area a path under `_in-attesa/` is of: `pending_folder` turned back, `tutto` for a
    folder that names none."""
    parts = str(rel).replace("\\", "/").split("/")
    if len(parts) >= 3 and parts[1] == "prodotto" and parts[2] and len(parts) >= 4:
        return lock_area(f"{LOCK_PRODUCT}{parts[2]}") or AREA_ALL
    if len(parts) >= 3 and parts[1] in (AREA_PLATFORM, AREA_ROOT, AREA_CONFIG):
        return parts[1]
    return AREA_ALL


def is_decision(rel: str) -> bool:
    """A decision's path in the table of §2: `decisions/DEC-*.md`, in the folder and not below."""
    parts = rel.split("/")
    return (len(parts) == 2 and parts[0] == "decisions" and parts[1].startswith("DEC-")
            and parts[1].endswith(".md"))


def path_areas(rel: str, side: Side, config: bool = False) -> frozenset:
    """The areas of a path, relative to the documentation's folder, on one tree -- a forecast,
    where there is no diff yet: the root's `OPEN.md` the root, the root's `AGENTS.md` the root and
    everything where it has the framework's sections, a policy file its path and all its
    blocks, a product's `STACK.md` or `COMMITMENTS.md` its path and the names of all its rows,
    the most that `areas` would give them; any other path as `areas` reads it, a file Claude
    Code loads and a decision anywhere included. `config`, as `areas`."""
    return frozenset(_one(rel, side, side.alone(), config=config))


def _compared(rel: str, before: Side, after: Side, both: _Both,
              config: bool = False) -> set[str]:
    """The areas of a path changed between two trees: read at each tree where it is, and
    summed. Four files are compared, and count only where the part that gives the area
    changed: the root's `OPEN.md` without its `open-union` region; the root's `AGENTS.md`, the
    framework's sections (everything) apart from the rest (the root); a policy file, its path
    and the blocks added, taken off or changed, each at the tree that holds it; a product's
    `STACK.md` or `COMMITMENTS.md`, its path and the names of the rows added, taken off or
    changed, each at the tree that holds it."""
    if rel == "OPEN.md":
        old, new = before.read(rel), after.read(rel)
        same = old is not None and new is not None and _without_union(old) == _without_union(new)
        return set() if same else {AREA_ROOT}
    if rel == "AGENTS.md":
        old, new = before.read(rel), after.read(rel)
        out = set()
        if framework_sections(old or "") != framework_sections(new or ""):
            out.add(AREA_ALL)
        # Changed where neither part did -- a section of the framework moved among the free
        # ones -- the file is the root's still: a changed path never gives nothing.
        if old is None or new is None or _outside_sections(old) != _outside_sections(new) \
                or (not out and old != new):
            out.add(AREA_ROOT)
        return out
    if rel == POLICY or product_policy(rel) is not None:
        out = _one(rel, after, both, blocks=False, config=config)
        old, new = _mandates(before.read(rel)), _mandates(after.read(rel))
        for key in old.keys() | new.keys():
            if key in old and key in new and old[key] == new[key]:
                continue
            if key in old:
                out |= _block(key, old[key], before, both, config)
            if key in new:
                out |= _block(key, new[key], after, both, config)
        return out
    rows = row_file(rel)
    if rows is not None:
        out = _one(rel, after, both, blocks=False, config=config)
        old, new = (_held(s, rel, rows[0]) for s in (before, after))
        if old is None or new is None:
            out |= {AREA_PRODUCT + f for f in both.every}
        old, new = old or {}, new or {}
        for key in old.keys() | new.keys():
            if key in old and key in new and old[key] == new[key]:
                continue
            for side_rows in (old, new):
                if key in side_rows:
                    out |= _row(side_rows[key], rows[1], both)
        return out
    out: set[str] = set()
    for side in [s for s in (before, after) if rel in s.files] or [after]:
        out |= _one(rel, side, both, config=config)
    return out


def areas(paths, before: Side, after: Side, requests=(), where: str = "",
          config: bool = False) -> Areas:
    """The areas of the changes between two trees: of each path changed, as `changed` gives it
    -- relative to the top of the repository, `where` the documentation's folder in it --, read
    at both trees and summed, a path outside the folder everything; and of each merge request
    the join merges (`requests`, `merge-request:` lines read as `marked_lines` reads them),
    `codice:<id>` for each id that declares its repository at either tree -- the root policy's
    `repositories`, the `code:` of a manifest or of the platform's architecture -- and
    everything for a repository nobody declares, or a link that is not GitHub's. A request
    merged on the forge already takes no turn and gives nothing. Pure; nothing for no change
    but views and `_filoni/`. `config`, from 4.20.0 pinned on the main line the caller reads
    (`CONFIG_AREA_SINCE`): what is under `.framework/` and `.github/` the configuration, but
    `work.yaml` and the root's annotations; below, and where the caller says nothing, everything, as in 4.16.0."""
    both = _Both(before, after)
    found: dict[str, set[str]] = {}

    def add(values: set[str], reason: str) -> None:
        for value in values:
            found.setdefault(value, set()).add(reason)
    for path in paths:
        if where and not path.startswith(where):
            add({AREA_ALL}, path)
        else:
            add(_compared(path[len(where):], before, after, both, config), path)
    for line in requests:
        if len(line) < 5 or line[4] not in MERGE_METHODS:
            continue
        m = GITHUB_PR.fullmatch(line[2])
        ids = both.declared.get(repo_key(f"https://{m.group(1)}/{m.group(2)}/{m.group(3)}"),
                                set()) if m else set()
        add({AREA_CODE + i for i in ids} or {AREA_ALL}, line[2])
    return Areas(frozenset(found), {a: tuple(sorted(r)) for a, r in sorted(found.items())})


def changed(root: Path, base: str, tip: str) -> list[str]:
    """The paths that differ between two commits, relative to the top of the repository, each
    name as it is and a move under its two names, whatever the configuration says of renames,
    of relative paths (`diff.relative`, which would drop what lies outside the documentation's
    folder) and of submodules (`diff.ignoreSubmodules`, `.gitmodules`), which would hide a
    gitlink."""
    out = str(git(root, "diff", "--name-only", "--no-renames", "--no-ext-diff", "--no-relative",
                  "--ignore-submodules=none", "-z", base, tip, "--"))
    return [n for n in out.split("\0") if n]


def areas_of(root: Path, base: str, tip: str, base_arts, tip_arts, requests=(),
             paths=None, config: bool = False) -> Areas:
    """The areas a join writes from `base`, its common base with the main line, to `tip`, on
    the true diff (`changed`) where no `paths` are given: `areas` on the two trees, read with the
    artifacts the caller has of each. No pin is read: whoever calls says which version reads
    them, `config` among it (`areas`)."""
    where = prefix(root)
    before, after = side_at(root, base, base_arts), side_at(root, tip, tip_arts)
    return areas(changed(root, base, tip) if paths is None else paths, before, after, requests,
                 where, config)


# WHERE AN ANNOTATION IS READ (4.16.0, S2): the root's `.framework/expected-findings.yaml`, and,
# from `ANNOTATIONS_SPLIT_SINCE` pinned, `products/<p>/expected-findings.yaml`, whose area is
# `p`'s (§2): it rules on the findings of a path under `products/<p>/` and of a decision of `p`
# alone, so that a join that holds `p` alone changes how the findings of `p` alone are judged.
# The root's covers every path still, and holds `require_all`. Taken by `validate.py` by the
# same names; `migrate.py`, which reads them in the project it adopts, keeps its own.
ANNOTATIONS = ".framework/expected-findings.yaml"
PRODUCT_ANNOTATIONS = "expected-findings.yaml"


def annotation_home(path: str, side: Side) -> str:
    """The file a product's annotation on `path`, relative to the documentation's folder, is
    read from: the file of `p` for a path under `products/<p>/` -- the folder itself among them,
    `products/<p>/`, as `XP003` names it -- and for a decision whose areas on `side` are `p`'s
    alone (`path_areas`, its `products:` read as folders); the root's for the rest: an
    initiative and `_meta/corpus/<p>/` among them, as S2 reads them, a decision of several
    products, of every one, of none or of the platform, and one that does not read, which binds
    every product. The same rule moves a row to its file."""
    rel = str(path).replace("\\", "/")
    parts = rel.split("/")
    if len(parts) >= 3 and parts[0] == "products" and parts[1] not in ("", ".", ".."):
        return f"products/{parts[1]}/{PRODUCT_ANNOTATIONS}"
    found = path_areas(rel, side) if is_decision(rel) else frozenset()
    if len(found) == 1:
        (area,) = found
        folder = area[len(AREA_PRODUCT):]
        if area.startswith(AREA_PRODUCT) and folder not in ("", ".", "..") and "/" not in folder:
            return f"products/{folder}/{PRODUCT_ANNOTATIONS}"
    return ANNOTATIONS


def disk_side(root: Path, arts) -> Side:
    """The working tree as a `Side`, for `annotation_home` on the disk: `arts` as `discover`
    gives them, and their paths as `files` -- enough, since a decision of every product binds
    the platform too and is never one product's --; a file read when asked, None where it is
    not a file under `root` or does not read."""
    def text(rel: str) -> str | None:
        parts = Path(rel).parts
        if not parts or Path(rel).is_absolute() or ".." in parts:
            return None
        try:
            return (root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return None
    return Side(frozenset(str(a.rel).replace("\\", "/") for a in arts), tuple(arts), text)


# THE LOCKS OF THE JOINS (4.16.0, P1): a tag under `claim/` for each area a join holds, made at
# the commit of its reservation, `id/ricongiungimento-<n>`, where it started, with its branch in
# the message, and pushed atomically with the branch that opens it. `ricongiungimento` alone, the
# single lock every join took before, holds every area, known or not -- one born on the join's
# branch among them --; each other is one area's: `ricongiungimento/prodotto/<folder>`,
# `.../piattaforma`, `.../radice`, `.../codice/<repository-id>` with each `:` a `/`, and from
# 4.20.0 `.../configurazione` -- under `ricongiungimento/` as the others, so that a plugin that
# does not know it, and takes the single lock for what it writes, is refused by git. The two forms
# keep each other out on the remote by a rule of git's refs: a tag and a tag under its name are
# never both there, so a push of one beside the other is refused whole, and in a clone `git tag`
# refuses to make it ("cannot lock ref"). Read by `work.py` (`_open_joins`) from 4.16.0 pinned on
# the main line at the opening, `v.AREA_LOCKS_SINCE`; whoever reads one says the pin. A claim on
# an element -- `claim/OD-001`, `claim/<product>/RSK-001` -- is never a lock.
JOIN_LOCK = "ricongiungimento"
LOCK_PRODUCT = f"{JOIN_LOCK}/prodotto/"
LOCK_PLATFORM = f"{JOIN_LOCK}/piattaforma"
LOCK_ROOT = f"{JOIN_LOCK}/radice"
LOCK_CONFIG = f"{JOIN_LOCK}/configurazione"
LOCK_CODE = f"{JOIN_LOCK}/codice/"
_REF_NAMES: dict[str, bool] = {}


def _ref_name(name: str) -> bool:
    """Whether `claim/<name>` is a tag git accepts (`git check-ref-format`), asked once a name."""
    if name not in _REF_NAMES:
        r = subprocess.run(["git", "check-ref-format", f"{CLAIM_REF}{name}"],
                           capture_output=True, env=ENV)
        _REF_NAMES[name] = r.returncode == 0
    return _REF_NAMES[name]


def lock_name(area) -> str | None:
    """The lock of `area`, its name under `claim/`: `ricongiungimento` for everything, one of the
    five kinds for each other area. None where the name is not a ref git accepts -- a folder or a
    repository's id the schema admits and a ref does not, `a..b`, `x.lock`, a space -- or the
    area is no area: such an area is everything, which the single lock alone holds."""
    area = str(area)
    if area == AREA_ALL:
        return JOIN_LOCK
    if area == AREA_PLATFORM:
        return LOCK_PLATFORM
    if area == AREA_ROOT:
        return LOCK_ROOT
    if area == AREA_CONFIG:
        return LOCK_CONFIG
    if area.startswith(AREA_PRODUCT):
        folder = area[len(AREA_PRODUCT):]
        name = LOCK_PRODUCT + folder if folder and "/" not in folder else None
    elif area.startswith(AREA_CODE):
        rid = area[len(AREA_CODE):]
        # Back by `lock_area` only where the id holds no `/`, which a repository's id never does.
        name = LOCK_CODE + rid.replace(":", "/") if rid and "/" not in rid else None
    else:
        return None
    return name if name is not None and _ref_name(name) else None


def lock_area(name) -> str | None:
    """The area a lock holds, `lock_name` turned back: `tutto` for the single lock; None for a
    claim that is not a lock -- of an element, or under `ricongiungimento/` of no kind."""
    name = str(name)
    if name == JOIN_LOCK:
        return AREA_ALL
    if name == LOCK_PLATFORM:
        return AREA_PLATFORM
    if name == LOCK_ROOT:
        return AREA_ROOT
    if name == LOCK_CONFIG:
        return AREA_CONFIG
    if name.startswith(LOCK_PRODUCT):
        folder = name[len(LOCK_PRODUCT):]
        return AREA_PRODUCT + folder if folder and "/" not in folder else None
    if name.startswith(LOCK_CODE):
        rid = name[len(LOCK_CODE):]
        return AREA_CODE + rid.replace("/", ":") if rid else None
    return None


def read_area(text) -> str | None:
    """An area as a person writes it, `--widen <area>`: `prodotto:<folder>` -- or a product's
    name, which the caller turns into its folder (`product_folders`) --, `piattaforma`, `radice`,
    `configurazione`, `tutto`, or `codice:<repository-id>` as the policy's contract writes the id
    (`REPOSITORY_ID`). None for anything else. Its shape alone: whether it is a ref is
    `lock_name`'s, whether the main line has the folder and pins the version of `configurazione`
    the caller's."""
    t = str(text).strip()
    if t in (AREA_PLATFORM, AREA_ROOT, AREA_CONFIG, AREA_ALL):
        return t
    if t.startswith(AREA_PRODUCT):
        folder = t[len(AREA_PRODUCT):]
        return t if folder.strip() and "/" not in folder and folder not in (".", "..") else None
    if t.startswith(AREA_CODE):
        return t if REPOSITORY_ID.fullmatch(t[len(AREA_CODE):]) else None
    return None


@dataclass(eq=False)
class Join:
    """A join open, as the locks the last fetch brought say it (`open_joins`): its branch, its
    number -- None where the `branch:` of its locks is not a join's, which holds and is never
    chosen --, its locks by name, each with its message, who opened it and since when -- the
    reservation `id/ricongiungimento-<n>`'s, or the oldest lock's where it has none --, and
    whether its branch is on the remote (`remote`): one that is not, left by a race (`work.py`'s
    `_join_abandon`), holds its areas until `join --abandon --join <n>` takes its locks off."""
    branch: str
    number: int | None
    locks: dict
    who: str
    when: str
    remote: bool

    @property
    def single(self) -> bool:
        """It holds the single lock, every area: a join of before 4.16.0, or one opened with
        nothing declared, or what writes the configuration -- from 4.20.0 pinned, what every area
        reads alone: `framework.yaml`, `work.yaml`, the root's policy, the framework's sections
        of `AGENTS.md`."""
        return JOIN_LOCK in self.locks

    @property
    def areas(self) -> frozenset:
        return frozenset({AREA_ALL}) if self.single else \
            frozenset(a for a in map(lock_area, self.locks) if a)

    def holds(self, area: str) -> bool:
        """Whether it holds `area`: every one with the single lock; else the area's own lock, and
        never everything nor an area with no name of ref."""
        name = lock_name(area)
        return self.single or (name is not None and name != JOIN_LOCK and name in self.locks)

    def flag(self) -> str:
        return f" --join {self.number}" if self.number is not None else ""

    def said(self) -> str:
        return (f"{self.branch}" + (f" (`--join {self.number}`)" if self.number is not None else "")
                + f", by {self.who} since {self.when}, holding "
                + (f"every area (`{CLAIM_REF[len('refs/tags/'):]}{JOIN_LOCK}`)" if self.single
                   else ", ".join(f"`{a}`" for a in sorted(self.areas)) or "nothing")
                + ("" if self.remote else " -- its branch is not on the remote"))


def open_joins(claims: dict, reserved: dict, on_remote, branch_prefix: str) -> dict[str, Join]:
    """The joins open, by branch, from the claims and the reservations as the last fetch left
    them, each `{name under claim/ or id/: the fields of its message}` (`message_fields`): every
    lock (`lock_area`), grouped by the `branch:` of its message; `on_remote`, the branches the
    remote has. Its number is read from the branch, `<branch_prefix>ricongiungimento-<n>`, and
    who opened it and since when from the reservation of that number, or the oldest lock where
    there is none. Both forms are read whatever the pin: a join opened by a plugin before 4.16.0
    holds the single lock, every area. Pure: `work.py`'s `list` and steps, the to-do and the
    digest name the same person for the same join."""
    groups: dict[str, dict] = {}
    for name, c in claims.items():
        if lock_area(name) is not None:
            groups.setdefault(str(c.get("branch", "")), {})[name] = c
    remote = set(on_remote)
    out: dict[str, Join] = {}
    for branch, locks in sorted(groups.items()):
        short = branch[len(branch_prefix):] if branch.startswith(branch_prefix) else ""
        m = re.fullmatch(rf"{re.escape(JOIN)}(\d+)", short)
        mark = reserved.get(short) if m else None
        first = mark or min(locks.values(), key=lambda c: str(c.get("when", "")))
        out[branch] = Join(branch, int(m.group(1)) if m else None, dict(sorted(locks.items())),
                           str(first.get("who", "?")), str(first.get("when", "?")),
                           branch in remote)
    return out
