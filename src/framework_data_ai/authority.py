"""Opt-in contribution checks against caller-trusted Git history; no network or execution.

The policy is `.framework/contribution-policy.json`, read at the trusted base and compared with
the approved tip, and, for each change the request cites, its product's
`products/<p>/contribution-policy.json` where either commit holds one: read, validated, compared
the same way, and merged with the root's as every reader merges it (`branches.merge_policy`). A
product's file another change's request does not cite does not count, so that a policy changed
for one product does not invalidate a request of another. This profile runs only with the
runtime of the version pinned, so it has no version constant.
"""
from functools import partial
from pathlib import Path
import json
import re
import sys

import jsonschema
import yaml

from .artifacts import (Artifact, RULES_FOLDER, as_list, document_selected, load_scan,
                        locate_sections, split_front_matter)
from .artifacts import unique_pairs as _unique_pairs
from .branches import DOUBLED, merge_policy, product_folders, product_policy, repository_product
from .git_snapshot import GitSnapshot, ancestor, commit, relative, MAX_FILE, MAX_TOTAL, git
from .memory.models import FRAMEWORK, canonical, digest, validate, _read_contract
from .memory.operational_io import read_json
from .references import ReferenceIndex, canonical_repo
from .snapshots import bounded_metadata
from .workspace import MemoryInputError
from .evidence import verify_receipts

POLICY = ".framework/contribution-policy.json"
SECTIONS = ("what-changes", "what-must-not-change", "how-we-know-it-worked")
OBLIGES = {"data": "data-contract", "architecture": "architecture", "risk-compliance": "risk-register"}


def mapping(data):
    # Reuse the duplicate-key rejecting SafeLoader, plus the existing expansion bound.
    result = bounded_metadata(_read_contract(data))
    if not isinstance(result, dict):
        raise MemoryInputError("source must contain a mapping")
    return result


# The forges that do not tell the capitals of an address apart: there `Org/Repo` and `org/repo`
# are one repository. On any other host -- a server of one's own, where the two may be two
# folders -- an address is compared with its capitals, as before.
CASELESS_FORGES = frozenset({"github.com", "gitlab.com", "bitbucket.org"})


def same_repository(observed, approved) -> bool:
    """Whether the address the controller observed is the one the policy approves: one
    repository however its address is written -- with or without `.git` at the end, by any of
    the three forms `canonical_repo` reads as one, the host in any capitals --, and on the
    forges of `CASELESS_FORGES` without regard to the capitals of the rest (4.20.0). Compared
    to the letter up to 4.19.x, a policy that wrote `.git` refused every contribution with the
    words of a binding outside the policy."""
    if not (isinstance(observed, str) and isinstance(approved, str)):
        return False
    a, b = canonical_repo(observed), canonical_repo(approved)
    if a.partition("/")[0] in CASELESS_FORGES:
        a, b = a.casefold(), b.casefold()
    return a == b


def artifact(tree, path):
    text = tree.read(path).decode("utf-8").replace("\r\n", "\n")
    # The split is the one every reader has (`artifacts.split_front_matter`, 4.20.0); the
    # mapping is read by the loader that refuses a key written twice, as before.
    raw, body, error = split_front_matter(text)
    if error is None:
        return Artifact(Path(path), path, mapping(raw.encode()), body)
    if text.startswith("---\n"):
        raise MemoryInputError("unclosed artifact metadata")
    if re.search(r"^schema:", text, re.M):
        # Up to 4.19.x this profile alone read such a file as a bare YAML artifact, whatever
        # came before the line; the validator reads it as no artifact (`FM001`). Refused, not
        # passed over: what was read as a document does not become one nobody reads.
        raise MemoryInputError("artifact metadata does not open with `schema:`")
    return None


def artifacts(tree, project, policy, registry, *, include_generated=False):
    # `regole/` at the root is plain text, not a document (4.20.0), as the validator reads it; and
    # from 4.23.0 `AGENTS.override.md` at any depth, as the validator reads it from that pin: read
    # here as a document, one carrying `AGENTS.md`'s front matter was one more control plane, and
    # one with a line `schema:` stopped every gate. It is guarded as rules (`claude_files`), and a
    # change to it is judged against the mandate's paths as any changed path is. And from 4.24.0
    # `CLAUDE.md` at the root, as the validator reads it from 4.22.0 pinned (`CLAUDE_IMPORT_SINCE`):
    # read here as a document, one with a line `schema:` stopped every gate (`AUT001`), for a file
    # the validator selects as none. Guarded as rules all the same (`claude_files`); below the root
    # a `CLAUDE.md` is read as the validator reads it, a document.
    base = load_scan(registry, project)
    scan = {**base, "skip_root": frozenset({RULES_FOLDER}),
            "skip_root_files": frozenset({"CLAUDE.md"}),
            "skip_files": {*base["skip_files"], HARNESS_OVERRIDE}}
    result, blocked, size = [], set(), 0
    for path in sorted(tree.entries):
        if not document_selected(Path(path), scan):
            continue
        if any(path == p or path.startswith(p + "/") for p in policy["exclude"]):
            blocked.add(path)
            continue
        data = tree.read(path)
        size += len(data)
        if size > MAX_TOTAL:
            raise MemoryInputError("selected documentary sources exceed the byte bound")
        art = artifact(tree, path)
        generated = (art and include_generated and art.meta.get("classification") is None
                     and registry["types"].get(art.type, {}).get("generated") is True)
        if art and (art.meta.get("classification") in policy["classifications"] or generated):
            art.ids = set(re.findall(r"\b((?:%s)-\d{3,})\b" % "|".join(registry["id_prefixes"]), art.body))
            result.append(art)
        elif art:
            blocked.add(path)
    return result, blocked


def normative(art):
    # The whole immutable body is retained, not only the three headings: a new paragraph
    # outside a marker can change a mandate too. Exempt: the closure metadata, and on a change
    # what withdrew it and its forecast (4.10.0). `affects` authorizes nothing -- paths,
    # obligations and tests are the policy's -- and is written or corrected while the change is
    # approved; exempt in every state, because a change is compared with itself across states,
    # and `BR006` says it moving where or when it may not. `depends_on`, from 4.15.0, for the same
    # reason: what the mandate waits for orders the work and authorizes nothing, and it is
    # written or corrected in place while the change is approved, as `affects` is.
    mutable = ({"status", "verified_by", "withdrawn_by", "affects", "depends_on"}
               if art.type == "change-contract" else {"status"})
    return canonical(dict(meta={k: v for k, v in art.meta.items() if k not in mutable},
                          body=art.body))


def product_policies(before, tip, index, ids):
    """The files of the products of the changes `ids` names, by folder, and the paths of those
    changes: each `products/<p>/contribution-policy.json` a cited change's product has at the
    trusted base or at the approved tip -- the same at both, or the policy changed on the
    approved branch --, validated by its contract. Another product's file is not read."""
    folders, cited = set(), set()
    for cid in ids:
        found = index.artifact(cid, kind="change-contract")
        parts = found.target.artifact.rel.split("/") if found.target else []
        if len(parts) >= 4 and parts[0] == "products" and parts[2] == "changes":
            folders.add(parts[1])
            cited.add(found.target.artifact.rel)
    files = {}
    for folder in sorted(folders):
        path = f"products/{folder}/contribution-policy.json"
        old, new = before.entries.get(path), tip.entries.get(path)
        if old is None and new is None:
            continue
        if old != new:
            raise MemoryInputError("selected policy has changed on the approved branch")
        data = json.loads(before.read(path), object_pairs_hook=unique_pairs)
        validate("contribution-product-policy", data)
        files[folder] = data
    return files, cited


def manifests(tree):
    """The products' manifests a tree holds, `products/<p>/product.yaml`, whether the
    classifications select them or not: a name becomes its folder whatever the filter keeps. One
    that does not read is left out, and its name stays as it is."""
    out = []
    for path in sorted(tree.entries):
        parts = path.split("/")
        if len(parts) != 3 or parts[0] != "products" or parts[2] != "product.yaml":
            continue
        try:
            art = artifact(tree, path)
        except (MemoryInputError, ValueError, TypeError, RecursionError, yaml.YAMLError):
            continue
        if art is not None:
            out.append(art)
    return out


def other_products(files, arts, cited):
    """A repository of another product named by the block of a cited change its product's file
    holds: legitimate -- a product's mandate may change another's code --, said in the
    limitations and not a finding, which would stop the gate. Of another product where `<q>` of
    `repository:product:<q>:…`, read as a folder as the areas read it, gives another folder."""
    out = []
    for folder, data in sorted(files.items()):
        for key, block in sorted(data["mandates"].items()):
            if key not in cited or not key.startswith(f"products/{folder}/changes/"):
                continue
            named = list(block["repositories"]) + [r for r in block["paths"] if r != "documents"]
            for rid in sorted(set(named)):
                name = repository_product(rid)
                if name and product_folders(name, arts) - {folder}:
                    out.append(f"the block of {key}, in products/{folder}/contribution-policy.json, "
                               f"names {rid}, a repository of another product: authorized by "
                               "that product's mandate, reviewed as such")
    return out


def permits(path, prefixes):
    return any(path == prefix or path.startswith(prefix + "/") for prefix in prefixes)


def runtime(project, requested_pin, framework_root=FRAMEWORK):
    """One clean-runtime check shared by contribution and release verification."""
    root = Path(framework_root)
    registry = mapping((root / "schemas/artifact-types.yaml").read_bytes())
    pin = project.get("framework_commit")
    commit(root, pin)
    if project.get("framework_version") != registry["version"] or requested_pin != pin:
        raise MemoryInputError("runtime and adopted framework pin/version disagree")
    rules = GitSnapshot.open(root, pin)
    if git(root, "rev-parse", "HEAD").decode().strip() != pin:
        raise MemoryInputError("runtime checkout does not match the adopted pin")
    paths = {"skills/audit/scripts/validate.py", "skills/audit/checks.yaml",
             "schemas/artifact-types.yaml", "schemas/memory-contracts.yaml"}
    paths.update(p.relative_to(root).as_posix() for p in (root / "src/framework_data_ai").rglob("*.py"))
    paths.update(p.relative_to(root).as_posix() for p in (root / "schemas").rglob("*.json"))
    # Check the union too: removing an optional runtime module must not hide its absence.
    paths.update(p for p in rules.entries if (p.startswith("src/framework_data_ai/") and p.endswith(".py"))
                 or (p.startswith("schemas/") and p.endswith(".json")))
    for path in paths:
        if rules.read(path) != (root / path).read_bytes():
            raise MemoryInputError("runtime source bytes differ from the pinned commit")
    return registry, rules


def project_rules(snapshot):
    """The project's rules moved out of `AGENTS.md` (4.20.0): every file under `regole/` at the
    root, path to bytes, in order of path. They are rules as `AGENTS.md` is, so a change to one on
    the approved branch stops the gate as a change to `AGENTS.md` does, and the receipt hashes
    them; out of the documents they are, as the validator reads them, they would be out of every
    guard otherwise. A project with no such folder gives nothing, and its receipt is as before."""
    prefix = RULES_FOLDER + "/"
    return {path: snapshot.read(path) for path in sorted(snapshot.entries) if path.startswith(prefix)}


# Claude Code's instruction files a project commits (4.22.0): Claude Code reads them, and
# `AGENTS.md` only through them (`AG003`), so they are rules as `AGENTS.md` is. Out of the scan,
# as `CLAUDE.md` at the root is for the validator from 4.22.0 and for this profile from 4.24.0, and
# `.claude/` always was, they would be out of every guard: a change to one on the approved branch
# stops a gate, and the receipt hashes them.
# From 4.23.0 the file Codex and pi read in the place of a folder's `AGENTS.md` too (`AG004`), out
# of the scan from that version at any depth: at the root here, and in any other folder by its name
# (`HARNESS_OVERRIDE`), since those two read it in any folder that has one. No version constant, as
# nowhere in this profile: it runs only with the runtime of the version pinned (`runtime`), so that
# a project below 4.23.0 is read by the code of its own pin. A repository with none hashes as
# before.
HARNESS_OVERRIDE = "AGENTS.override.md"
CLAUDE_FILES = ("CLAUDE.md", ".claude/CLAUDE.md", HARNESS_OVERRIDE)


def claude_files(snapshot):
    """Path to (mode, bytes) of each of `CLAUDE_FILES` the snapshot has, in order, then of each
    `HARNESS_OVERRIDE` below the root, in order of path: a link -- to `AGENTS.md`, say -- is its
    target's path, read as git stores it, and counts as a file does."""
    found = {}
    deeper = sorted(p for p in snapshot.entries if p.endswith("/" + HARNESS_OVERRIDE))
    for path in (*CLAUDE_FILES, *deeper):
        entry = snapshot.entries.get(path)
        if entry:
            found[path] = (entry[0], git(snapshot.root, "cat-file", "blob", entry[2], limit=MAX_FILE))
    return found


def claude_hash(files):
    """One hash for the files of `claude_files`, each with its path and mode."""
    return digest(canonical([[path, mode, digest(data)] for path, (mode, data) in files.items()]))


def rules_hash(files):
    """One hash for the files of `project_rules`, each with its path: a file renamed or moved
    changes it as a byte changed does."""
    return digest(canonical([[path, digest(data)] for path, data in files.items()]))


def skill_hash(rules, core):
    """One hash for a skill whole, read at the pinned commit. From 4.20.0 a long skill is a core,
    `SKILL.md`, and the files of its steps in `references/` beside it: a rule moved to a step file
    is still a rule of the skill. The hash covers the core and then every file under that folder,
    in order of name, each with its path, so that a line moved from one file to the next, or a
    file renamed, changes it as a byte changed does. A skill with no such file hashes as its
    core alone, as before."""
    folder = core.rsplit("/", 1)[0] + "/references/"
    steps = sorted(path for path in rules.entries if path.startswith(folder))
    if not steps:
        return digest(rules.read(core))
    return digest(canonical([[path, digest(rules.read(path))] for path in (core, *steps)]))


def evaluate(control, text, api, *, framework_root=FRAMEWORK):
    report = api.Report({})
    # Explicit strict profile: project/PR severity overrides cannot disable these gates.
    report.config = {code: {"level": "error"} for code in
                     ("AUT001", "AUT002", "AUT003", "AUT004", "AUT005", "AUT006",
                      "EVI001", "EVI002", "EVI003", "FM001", "FM002")}
    details = dict(profile="strict-contribution", authorization="not-verified",
                   review_required=True, deployment="not-assessed", checks="bounded-structural-and-receipt-checks")
    limits = []
    try:
        validate("contribution-input", control)
        docs = control["documents"]
        ancestor(Path(docs["root"]), docs["commit"], docs["approved_tip"])
        before = GitSnapshot.open(docs["root"], docs["commit"])
        after = GitSnapshot.open(docs["root"], docs["proposed"])
        ancestor(before.root, before.revision, after.revision)
        tip = GitSnapshot.open(docs["root"], docs["approved_tip"])
        if before.changed(after):
            ancestor(before.root, tip.revision, after.revision)
        policy = json.loads(before.read(POLICY), object_pairs_hook=unique_pairs)
        validate("contribution-policy", policy)
        policy_hash = digest(canonical(policy))
        current_policy = json.loads(tip.read(POLICY), object_pairs_hook=unique_pairs)
        if policy != current_policy:
            raise MemoryInputError("selected policy has changed on the approved branch")
        if not same_repository(docs["repository"], policy["document_repository"]):
            raise MemoryInputError("document repository differs from the approved policy")
        project = mapping(before.read("framework.yaml"))
        moved = project_rules(before)
        claude = claude_files(before)
        if (project != mapping(tip.read("framework.yaml"))
                or before.read("AGENTS.md") != tip.read("AGENTS.md")
                or moved != project_rules(tip) or claude != claude_files(tip)):
            raise MemoryInputError("selected rules have changed on the approved branch")
        registry, rules = runtime(project, control["framework_commit"], framework_root)
        pin = rules.revision
        rule_hashes = {p: digest(rules.read(p)) for p in
                       ("FRAMEWORK.md", "references/preamble.md", "references/routing-table.md",
                        "references/operational-memory.md", "references/contributions.md")}
        # The same key as before the skill was divided: its value now covers the step files too.
        rule_hashes["skills/audit/SKILL.md"] = skill_hash(rules, "skills/audit/SKILL.md")
        rule_hashes["AGENTS.md"] = digest(before.read("AGENTS.md"))
        if moved:
            rule_hashes[RULES_FOLDER + "/"] = rules_hash(moved)
        if claude:
            rule_hashes["CLAUDE.md"] = claude_hash(claude)
        base_arts, base_blocked = artifacts(before, project, policy, registry)
        head_arts, head_blocked = artifacts(after, project, policy, registry)
        tip_arts, _ = artifacts(tip, project, policy, registry)
        current = {a.rel: a for a in tip_arts}
        index = ReferenceIndex(base_arts, registry, document_repository=docs["repository"])
        by_path, proposed = {a.rel: a for a in base_arts}, {a.rel: a for a in head_arts}
        document = dict(repository=docs["repository"], commit=docs["commit"])
        details.update(document=document, approved_tip=docs["approved_tip"], proposed=docs["proposed"],
                       policy_hash=policy_hash, rules=rule_hashes, framework_commit=pin)
        changes = {"documents": before.changed(after)}
        code_set = {}
        for rid, observed in control["repositories"].items():
            if rid not in policy["repositories"] or not same_repository(
                    observed["repository"], policy["repositories"][rid]):
                raise MemoryInputError("code repository binding is outside the approved policy")
            owner, key = rid.removeprefix("repository:").rsplit(":", 1)
            declarations = index.repositories.get((owner, key), [])
            if len(declarations) != 1:
                raise MemoryInputError("code binding is missing or ambiguous in approved manifests")
            declared = declarations[0].artifact.meta["code"][key]
            remote = declared.get("url") if isinstance(declared, dict) else declared
            current_manifest = current.get(declarations[0].artifact.rel)
            if not current_manifest or current_manifest.meta.get("code") != declarations[0].artifact.meta.get("code"):
                raise MemoryInputError("repository bindings changed on the approved branch")
            if canonical_repo(remote) != canonical_repo(observed["repository"]):
                raise MemoryInputError("observed repository differs from its approved manifest")
            old = GitSnapshot.open(observed["root"], observed["base"])
            new = GitSnapshot.open(observed["root"], observed["head"])
            ancestor(old.root, old.revision, new.revision)
            changes[rid] = old.changed(new)
            if any(entry and entry[0] not in ("100644", "100755")
                   for path in changes[rid] for entry in (old.entries.get(path), new.entries.get(path))):
                report.add("AUT004", rid, "changed code links/submodules require separate assessment")
            code_set[rid] = dict(repository=observed["repository"], commit=observed["head"])
        # Recompute every changed path from immutable objects; never trust --changed-files.
        co_located = any(canonical_repo(row["repository"]) == canonical_repo(docs["repository"])
                         and row["base"] == before.revision and row["head"] == after.revision
                         for row in control["repositories"].values())
        for path in changes["documents"]:
            if any(entry and entry[0] not in ("100644", "100755")
                   for entry in (before.entries.get(path), after.entries.get(path))):
                report.add("AUT004", "documentary scope", "changed links/submodules require separate assessment")
            if (Path(path).suffix not in (".md", ".yaml", ".yml") and path != POLICY
                    and product_policy(path) is None and not co_located):
                report.add("AUT004", "documentary scope", "non-documentary files require an explicit matching code observation")
        blocked = base_blocked | head_blocked
        if blocked.intersection(changes["documents"]):
            report.add("AUT004", "documentary scope", "changed sources outside the authorized filter remain unassessed")
        details.update(changes={**changes, "documents": [p for p in changes["documents"] if p not in blocked]},
                       code_set=code_set)
        said = api.asserted(text)
        ids = sorted(set(api.CHG_IN_TEXT.findall(said)))
        exempt = api.NO_CHG.search(said)
        if not ids:
            review = control.get("exception_review")
            request_hash = digest(canonical(dict(document=document, proposed=docs["proposed"],
                                                 code_set=code_set, reason=exempt.group(1) if exempt else "")))
            if (not exempt or not review or review["request_hash"] != request_hash
                    or review["reviewer"].casefold() == control["author"].casefold()
                    or review["reviewer"] not in policy["exception_reviewers"]):
                report.add("AUT006", "pull request", "no-chg requires a reason and independent CI-verified review of this exact request")
            else:
                details["exception"] = dict(reason=exempt.group(1), reviewer=review["reviewer"])
            # Exceptions retain evidence requirements; they do not turn a code run into
            # a documentary typo. Scope is review-owned, not silently inferred here.
            required = set(policy["exception_tests"])
            if control["repositories"] and not required:
                report.add("EVI003", "evidence", "a code exception has no mandatory test binding")
        else:
            required, allowed, required_repositories = set(), {}, set()
            files, cited = product_policies(before, tip, index, ids)
            merged, problems = merge_policy(policy, files)
            twice = {key for _, key, why in problems if why == DOUBLED}
            if files:
                # The hash of the files read together; with the root's alone, as before, so
                # that the receipts of a project that does not split do not change.
                policy_hash = digest(canonical(dict(policy=policy, products=files)))
                details["policy_hash"] = policy_hash
                limits += other_products(files, manifests(before), cited)
            for cid in ids:
                found = index.artifact(cid, kind="change-contract")
                change = found.target.artifact if found.target else None
                if not change or change.meta.get("status") not in api.AUTHORIZED_FOR_A_PR:
                    report.add("AUT002", cid, "CHG is absent, ambiguous or not approved in the trusted base")
                    continue
                latest = current.get(change.rel)
                if (not latest or normative(latest) != normative(change)
                        or latest.meta.get("status") not in api.AUTHORIZED_FOR_A_PR):
                    report.add("AUT002", cid, "selected mandate was revoked or changed on the approved branch")
                head = proposed.get(change.rel)
                api.check_front_matter(change, registry, report)
                if head:
                    api.check_front_matter(head, registry, report)
                if (not head or normative(change) != normative(head)
                        or head.meta.get("status") not in api.AUTHORIZED_FOR_A_PR
                        or api.AUTHORIZED_FOR_A_PR.index(head.meta["status"]) <
                           api.AUTHORIZED_FOR_A_PR.index(change.meta["status"])):
                    report.add("AUT003", cid, "approved mandate was removed or changed by the contribution")
                spans = locate_sections(change.body)
                for marker in SECTIONS:
                    matches = [s for s in spans if s.marker == marker]
                    if len(matches) != 1 or not any(l.strip() for l in change.body.splitlines()[
                            matches[0].heading_line:matches[0].end_line]):
                        report.add("AUT002", cid, "approved mandate has a missing or ambiguous normative section")
                classified = index.artifact(change.meta.get("icg"), kind="impact-classification")
                icg = classified.target.artifact if classified.target else None
                if not icg or icg.meta.get("status") != "accepted":
                    report.add("AUT002", cid, "accepted classification is unavailable in the trusted base")
                    continue
                latest_icg = current.get(icg.rel)
                api.check_front_matter(icg, registry, report)
                if not latest_icg or normative(latest_icg) != normative(icg) or latest_icg.meta.get("status") != "accepted":
                    report.add("AUT002", cid, "selected classification is no longer accepted on the approved branch")
                lookup = index.impacts_for(change, icg)
                if lookup.problems or not lookup.matched:
                    report.add("AUT002", cid, "candidate classification does not resolve in its approved scope")
                if "architecture" in lookup.impacts:
                    decisions = [index.artifact(ref, kind="decision-record").target
                                 for ref in as_list(change.meta.get("derives_from"))]
                    if not any(d and d.artifact.meta.get("status") == "accepted" for d in decisions):
                        report.add("AUT002", cid, "architecture mandate lacks an accepted decision in the trusted base")
                if change.rel in twice:
                    report.add("AUT004", cid, "mandate bound twice, in the root's policy and in its product's; scope is not inferred")
                    continue
                binding = merged["mandates"].get(change.rel)
                if not binding:
                    report.add("AUT004", cid, "no approved machine-readable path/obligation/test binding; scope is not inferred")
                    continue
                required.update(binding["tests"])
                required_repositories.update(binding["repositories"])
                for rid, paths in binding["paths"].items():
                    allowed.setdefault(rid, set()).update(relative(p) for p in paths)
                obligations = binding["obligations"]
                for impact in sorted(set(lookup.impacts) & OBLIGES.keys()):
                    wanted = OBLIGES[impact]
                    matching = [o for o in obligations if o["impact"] == impact]
                    if not matching:
                        report.add("AUT005", cid, "impact has no approved binding to its relevant artifact")
                    for obligation in matching:
                        path = relative(obligation["path"])
                        old, new = by_path.get(path), proposed.get(path)
                        if new:
                            api.check_front_matter(new, registry, report)
                        if (not new or new.type != wanted or path not in changes["documents"]
                                or (old and old.type != wanted)):
                            report.add("AUT005", path, "the specifically bound artifact was not updated")
                        elif impact == "data":
                            previous = api.semver(old.meta.get("version")) if old else (0, 0, 0)
                            new_version = api.semver(new.meta.get("version"))
                            if previous is None or new_version is None or new_version <= previous:
                                report.add("AUT005", path, "the affected data contract has no increasing semantic version")
                if binding["repositories"] and not binding["tests"]:
                    report.add("EVI003", cid, "code mandate has no mandatory execution tests")
            if set(control["repositories"]) != required_repositories:
                report.add("AUT004", "repositories", "observed code set omits a required repository or includes an unbound one")
            for rid, paths in changes.items():
                for path in paths:
                    if rid == "documents" and path in blocked:
                        continue
                    if not permits(path, allowed.get(rid, ())):
                        report.add("AUT004", path, "changed path is outside the approved machine-readable scope")
        for path in changes["documents"]:
            old, new = by_path.get(path), proposed.get(path)
            if old and old.meta.get("lifecycle") == "immutable" and (not new or normative(old) != normative(new)):
                report.add("AUT003", path, "historical immutable content changed; create a superseding artifact")
        if not required <= policy["tests"].keys():
            raise MemoryInputError("mandatory tests are missing from the approved policy")
        details["evidence"] = verify_receipts(control["receipts"], policy["tests"], required,
                                             set(control["selected_tests"]), code_set, document, policy_hash, report)
        if ids and not any(f.code.startswith(("AUT", "FM")) for f in report.findings):
            details["authorization"] = "verified-against-caller-trusted-base"
    except (MemoryInputError, OSError, ValueError, TypeError, KeyError, RecursionError, yaml.YAMLError, jsonschema.ValidationError):
        # Do not print source bodies, checkout paths, or arbitrary exception strings.
        report.add("AUT001", "trusted inputs", "required authority, policy, history, source or receipt is unavailable/invalid")
        details["authorization"] = "not-verified"
    return dict(schema="framework-memory/contribution-report/v1", **details,
                gate="failed" if report.findings else "passed", findings=[f.as_json() for f in report.findings],
                limitations=["caller must authenticate repository identities, approved tips, runtime and receipt witnesses",
                             "path scope and artifact updates do not prove semantic preservation or complete impact",
                             "human review and repository protections remain required; no merge or deployment was performed",
                             *limits])


unique_pairs = partial(_unique_pairs, error=MemoryInputError, said="duplicate JSON key")


UNAVAILABLE = ('{"profile":"strict-contribution","gate":"unavailable",'
               '"authorization":"not-verified","review_required":true}')


def main(args, api):
    if (args.emit_index or args.check or args.list_checks or args.stale_days is not None
            or args.changed_files or args.pr_text is not None or not args.trust_input or not args.pr_text_file):
        # An invocation that is wrong is exit 2 with the JSON every answer of this profile is,
        # as `references/contributions.md` says; up to 4.19.x it was exit 1, a gate that
        # failed, with no JSON.
        print("strict-contribution requires --trust-input and --pr-text-file; no writes or caller path list",
              file=sys.stderr)
        print(UNAVAILABLE)
        return 2
    try:
        control = read_json(args.trust_input)
        if str(args.pr_text_file) == "-":
            raise MemoryInputError("strict PR metadata requires a bounded regular file")
        from .memory.framework_sources import local_bytes
        text = local_bytes(args.pr_text_file.absolute().parent, args.pr_text_file.name).decode("utf-8")
        result = evaluate(control, text, api)
        validate("contribution-report", result)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, yaml.YAMLError, jsonschema.ValidationError):
        print(UNAVAILABLE)
        return 2
    print(canonical(result).decode(), end="")
    return 0 if result["gate"] == "passed" else 1
