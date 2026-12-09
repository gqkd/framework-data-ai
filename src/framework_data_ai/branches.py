"""Documentation written on branches: what one tree declares, closes and changes against another.

Read by `validate.py --base` for the `BR` checks and by `skills/audit/scripts/work.py`, which
claims elements, reserves identifiers and brings a branch up to date. Both have to agree on
what "this branch created DEC-042" means -- declared here and by no common ancestor, `shared` --
so what a tree declares and what its ancestors share have one home, here.

A TREE IS READ FROM GIT OBJECTS, NOT FROM A CHECKOUT. The other side of a comparison -- the
main line, the point a branch left it -- is a commit, and a second checkout of it would be a
worktree somebody has to remove. The tree's blobs under the project's own directory are written
into a temporary directory and read by the same discovery the validator uses on the working
tree, so an artifact means the same thing on both sides.

NOTHING HERE WRITES TO THE REPOSITORY, fetches or pushes. Those are `work.py`'s, and they are
the person's to approve.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml

from .artifacts import Artifact, as_list, as_map, discover
from .references import ReferenceIndex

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
# below). Only `mode` and `admins` mean anything without the mode: the rest is read under it.
WORK_KEYS = {"branch_prefix", "people", "mode", "admins", "deputies", "rereading", "thresholds",
             "merge_method", "roles"}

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


def actions_of(work: dict | None, delegated: set[str], person: str, read_roles: bool) -> set[str]:
    """What `person` may do: the union of the actions of the roles they hold, and of a
    delegation they hold."""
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
    return out


def can(work: dict | None, delegated: set[str], person: str, action: str,
        read_roles: bool) -> bool:
    """Whether `person` may take `action`."""
    return action in actions_of(work, delegated, person, read_roles)


def holders(work: dict | None, delegated: set[str], action: str, read_roles: bool) -> set[str]:
    """The people, by name, who may take `action`: whoever `people`, a role or a delegation
    names and `actions_of` gives it."""
    work = work or {}
    named = names(work.get("people")) | names(work.get("admins")) | names(work.get("deputies")) \
        | set(delegated)
    for people, _ in role_table(work, read_roles).values():
        named |= people or set()
    return {n for n in named if can(work, delegated, n, action, read_roles)}


def deciders(work: dict | None, delegated: set[str], read_roles: bool = False) -> set[str]:
    """Who runs a join, and decides with it: the holders of `join`. Without `roles` -- not
    written, or not read below the version that reads it -- the admins, the deputies and
    whoever holds a delegation, as before."""
    return holders(work, delegated, "join", read_roles)


def holding(work: dict | None, delegated: set[str], action: str, read_roles: bool) -> str:
    """Who holds `action`, as a refusal or a finding says it: the roles that can take it, each
    with its people, and a delegation where it gives it -- and, where `roles` is not what is
    read, that the roles are the built-in ones read from `admins` and `deputies`."""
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
    return said


def work_at(root: Path, ref: str) -> dict:
    """`.framework/work.yaml` as `ref` holds it; empty where it does not, or does not parse."""
    return _yaml_at(root, ref, WORK)


def project_at(root: Path, ref: str) -> dict:
    """`framework.yaml` as `ref` holds it, the version it pins with it; empty where it does not,
    or does not parse -- a pin that does not read, which has the rules of the reader."""
    return _yaml_at(root, ref, "framework.yaml")


def _yaml_at(root: Path, ref: str, rel: str) -> dict:
    try:
        text = str(git(root, "show", f"{ref}:{prefix(root)}{rel}"))
        data = yaml.safe_load(text) or {}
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
    """Every common ancestor of `a` and `b`, and what each holds."""
    bases = merge_bases(root, a, b)
    return bases, [View.of(snapshot(root, base, registry, scan), registry) for base in bases]


def declared_by(views: list["View"]) -> set[tuple[str, str]]:
    """What any of the common ancestors declares: what neither side created."""
    return set().union(*(view.ids() for view in views))


def shared(root: Path, a: str, b: str, registry: dict, scan: dict) -> set[tuple[str, str]]:
    """What any common ancestor of `a` and `b` declares: what neither of them created."""
    return declared_by(base_views(root, a, b, registry, scan)[1])


def snapshot(root: Path, ref: str, registry: dict, scan: dict,
             report=None) -> list[Artifact]:
    """The artifacts of the documentation as `ref` holds it, with paths relative to the root.

    Read from the tree and its blobs, not with `git archive`, which honours `export-ignore`:
    a path a project keeps out of its archives would be missing from this side and look
    created on the other. Links and submodules are not followed. `rel` is what the working
    tree's artifacts carry, so the two sides compare by `rel`. The `path` of each points into a
    temporary directory that is gone when this returns: product directories are compared as
    paths and never opened again. What discovery finds wrong goes to `report` where one is
    given, as the digest asks to say a front matter that does not parse, and nowhere otherwise.
    """
    where = prefix(root)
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
    with tempfile.TemporaryDirectory() as tmp:
        if blobs:
            data = git(root, "cat-file", "--batch", binary=True,
                       stdin=b"".join(f"{oid}\n".encode() for _, oid in blobs))
            at = 0
            for name, oid in blobs:
                end = data.index(b"\n", at)
                size = int(data[at:end].split()[2])
                content = data[end + 1:end + 1 + size]
                at = end + 1 + size + 1
                target = Path(tmp) / name
                if ".." in Path(name).parts:
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        top = Path(tmp) / where if where else Path(tmp)
        if not top.is_dir():
            return []
        return discover(top, scan, registry, report if report is not None else _Sink(),
                        gitignore=False)


@dataclass(frozen=True)
class View:
    """What one tree declares and closes, read once."""
    arts: tuple[Artifact, ...]
    declared: dict[tuple[str, str], tuple[str, ...]]   # (scope, id) -> the files declaring it
    entries: dict[str, dict]                          # OD/KI -> its row in `entries:`
    decisions: dict[str, Artifact]                     # path of a decision -> the decision

    @classmethod
    def of(cls, arts: list[Artifact], registry: dict) -> "View":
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
