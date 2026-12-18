#!/usr/bin/env python3
"""Build a large project in the additive mode, invented, for timing the commands (gate G-V).

    python3 tests/timing/large_project.py <dest> [--documents 2000] [--products 4]
                                                 [--register-lines 10000] [--threads 40]

THE SIZES ARE ROUND AND INVENTED: parameters of this generator, not the measures of any project.
The defaults are the gate's -- 2,000 documents across 4 products, one open register of 10,000
lines, 40 threads, each with its branch on the remote, claimed and ready for a join. The selfcheck
builds a small one (`--documents 20 --products 2 --register-lines 200 --threads 3`) and times it,
so that this script and `measure.py` beside it do not rot; the timing itself is not a check.

WHAT IT BUILDS, under `<dest>`, which it empties first where it built it (`MARK`) and refuses
where it holds anything else:

    remote.git      the remote, a bare repository: no network
    docs            a clone of it, where `measure.py` runs the commands
    builder         the clone that claimed the threads and committed on their branches
    _scambio        the exchange both clones declare, empty

The documents: for each product `product.yaml`, `PBR.md`, `OPEN.md` and, one in ten documents,
living data contracts spread over the products; the root's `OPEN.md`, the union of the registers
written by `validate.py --emit-index`; and `decisions/`, a decision for each open decision the
registers hold as decided -- the rest of the documents. The first product's register is the long
one, exactly `--register-lines` lines: its decided entries, each in its map and under its heading,
then a padding paragraph for the lines a whole entry would overflow. Every thread is an open known
issue of one product, round robin, anchored on its own entry, so that each is a thread of its own,
claimed as `work.py open --thread` claims it -- the annotated tag `claim/<ID>` with `work.py`'s own
message, on the main line, and the branch named after the thread --, a commit on its branch writing
it `decided` and, from 4.22.0, its effect with the text `join --effects` writes -- the entry's
heading and body, and for the first product's threads its row, whose views the join regenerates --,
and one atomic push for all of them makes them ready. The long register has a parking lot, its
lines reworded one a day after the build, each in a commit of its own: a history for `git blame`. Not `open` itself, which
computes the whole to-do each time and made the build of the gate last hours; `measure.py` counts
the threads the to-do reads open, which says the claims read as `open`'s. Nothing here names a
real project, company or person.

Why `tests/` and not `evals/fixtures/generators/`: those build what a skill is evaluated on, by a
model, and `evals/fixtures/make.py` builds them all; this builds what a stopwatch reads, with
the framework's own commands, and none of it is a case for a model.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "audit" / "scripts"
# The version pinned, read from the registry, never written here as a number -- or the one from
# which `join --effects` writes the effects with their text, where the registry is still below it
# (4.22.0, before its note): the threads write their effects so, and the join is measured with
# them.
_version = lambda text, pattern: tuple(int(x) for x in re.search(pattern, text, re.M).group(1)
                                       .split("."))
VERSION = ".".join(str(x) for x in max(
    _version((ROOT / "schemas" / "artifact-types.yaml").read_text(encoding="utf-8"),
             r'^version:\s*["\']?([\d.]+)'),
    _version((SCRIPTS / "validate.py").read_text(encoding="utf-8"),
             r'^EFFECT_TEXT_SINCE = "([\d.]+)"')))
NAMES = ["alfa", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta"]
PEOPLE = ("Owner", "Junior")
# The mark of a `<dest>` this script built: only such a folder, or an empty one, is emptied.
MARK = ".large_project"
# Git in this build: its own identity, and none of the person's configuration.
ENV = {**os.environ, "GIT_AUTHOR_NAME": "builder", "GIT_AUTHOR_EMAIL": "builder@example.com",
       "GIT_COMMITTER_NAME": "builder", "GIT_COMMITTER_EMAIL": "builder@example.com",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
# Every stamp a little before the build, inside the window of staleness, one after another.
FIRST = datetime.combine(date.today() - timedelta(days=20), time(9, 0))


# The build is committed a day after the first stamp, after every one of them; then the parking
# lot of the long register is reworded a line a day, a commit each, read at its instant: a
# history for `git blame` to read line by line (`REG020`, a parking line older than its days).
BUILT = FIRST + timedelta(days=1)
PARKED, REWORDED = 24, 12


def stamp(n: int) -> str:
    return (FIRST + timedelta(minutes=n)).strftime("%Y-%m-%d %H:%M")


def dated(when: datetime) -> dict[str, str]:
    at = when.strftime("%Y-%m-%dT%H:%M:00")
    return {"GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at}


def fm(**kw) -> str:
    return "---\n" + "\n".join(f"{k}: {v}" for k, v in kw.items()) + "\n---\n\n"


def run(*args: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> str:
    r = subprocess.run(list(args), cwd=cwd, env={**ENV, **(env or {})}, capture_output=True,
                       text=True)
    if r.returncode:
        sys.exit(f"{' '.join(args[:4])} ... failed (exit {r.returncode}):\n{r.stdout[-2000:]}"
                 f"\n{r.stderr[-2000:]}")
    return r.stdout


def register(product: str, decided: list[tuple[str, str]], issues: list[str],
             lines: int | None = None, parking: bool = False) -> str:
    """An open register of one product: its decided entries, closed by their decisions, and the
    open known issues the threads take, each anchored on its own entry. With `lines`, padded to
    exactly that many lines; with `parking`, a parking lot of `PARKED` lines."""
    rows = []
    body = ["# Open decisions and known issues", "", "# §1 · Open known issues", ""]
    parked = ["# §3 · Parking lot", ""] + [f"- A parked idea {k}, kept for the measure."
                                            for k in range(1, PARKED + 1)] + [""]
    # The open issues spread among the decided ones, so that the commits of the threads, each on
    # its own entry, never touch neighbouring lines.
    step = max(1, len(decided) // (len(issues) + 1))
    order: list[tuple[str, str | None]] = []
    pending = list(issues)
    for i, (od, dec) in enumerate(decided):
        if pending and i and i % step == 0:
            order.append((pending.pop(0), None))
        order.append((od, dec))
    order += [(ki, None) for ki in pending]
    for ident, dec in order:
        if dec is None:
            rows += [f"  {ident}:", "    status: open", "    cost_to_reverse: low",
                     "    default_in_force: as it works today",
                     f"    affects: [products/{product}/OPEN.md#{ident}]"]
        else:
            rows += [f"  {ident}:", "    status: decided", "    cost_to_reverse: low",
                     "    default_in_force: as it works today", f"    closed_by: {dec}"]
    for ki in issues:
        body += [f"### {ki} · A known issue of {product}", "",
                 f"- **Issue:** {ki} behaves otherwise than its contract says.", ""]
    if parking:
        body += parked
    body += ["# §4 · Decided, moved out", ""]
    for od, dec in decided:
        body += [f"### {od} · A choice of {product}", "", f"Decided by {dec}.", ""]
    head = fm(schema="framework/open-register/v1", artifact_type="open-register",
              lifecycle="living", status="active", products=f"[{product}]", owners="[Owner]",
              created=stamp(0), last_review=stamp(1), entries="\n" + "\n".join(rows))
    text = head + "\n".join(body) + "\n"
    if lines is not None:
        have = text.count("\n")
        if have > lines:
            sys.exit(f"the register of {product} takes {have} lines, over {lines}")
        if have < lines:
            pad = ["# Notes", ""] if lines - have >= 3 else []
            pad += ["A line of the register, kept for the measure."] * (lines - have - len(pad))
            text += "\n".join(pad) + "\n"
    return text


def build(dest: Path, documents: int, products: int, register_lines: int, threads: int) -> dict:
    if not 1 <= products <= len(NAMES):
        sys.exit(f"--products between 1 and {len(NAMES)}")
    names = NAMES[:products]
    base = 3 * products + 1                     # manifest, brief, register; the root's register
    contracts = documents // 10
    decisions = documents - base - contracts
    if decisions < 0:
        sys.exit(f"--documents {documents}: at least {base + contracts} for {products} products")
    if dest.exists():
        if not dest.is_dir() or (any(dest.iterdir()) and not (dest / MARK).is_file()):
            sys.exit(f"{dest}: not a folder this script built (no {MARK} in it), and not empty: "
                     "nothing was removed. Give a free path, or one it built.")
        shutil.rmtree(dest)
    seed = dest / "seed"
    seed.mkdir(parents=True)
    (dest / MARK).write_text("built by tests/timing/large_project.py, emptied by it\n",
                             encoding="utf-8")
    for folder in ("in-arrivo", "integrati"):
        (dest / "_scambio" / folder).mkdir(parents=True)
    files: dict[str, str] = {
        "framework.yaml": f"framework_version: {VERSION}\n",
        ".framework/work.yaml": f"mode: additive\npeople: [{', '.join(PEOPLE)}]\n"
                                f"admins: [{PEOPLE[0]}]\n",
        # The exchange beside the clones, as on a machine where sessions hand each other work.
        ".framework/sessions.yaml": "exchange: ../_scambio\n",
        "OPEN.md": fm(schema="framework/open-register/v1", artifact_type="open-register",
                      lifecycle="living", status="active", products=f"[{', '.join(names)}]",
                      owners="[Owner]", created=stamp(0), last_review=stamp(2))
        + "# Open decisions and known issues\n\n# §3 · Parking lot\n\n- Nothing qualified yet.\n\n"
          "# §5 · Everything open, by product\n\n<!-- generated: open-union -->\n"
          "<!-- /generated -->\n",
    }
    n = 3
    for p in names:
        files[f"products/{p}/product.yaml"] = (
            f"schema: framework/product-manifest/v1\nartifact_type: product-manifest\n"
            f"lifecycle: living\nstatus: active\nproducts: [{p}]\nname: {p.capitalize()}\n"
            f"one_liner: An invented product, for the measure.\nowners: [Owner]\n"
            f"created: {stamp(0)}\nlast_review: {stamp(n)}\nstage:\n  block: C\n  phase: RUN\n")
        files[f"products/{p}/PBR.md"] = fm(
            schema="framework/product-brief/v1", artifact_type="product-brief",
            lifecycle="living", status="active", products=f"[{p}]", owners="[Owner]",
            created=stamp(0), last_review=stamp(n + 1)) + (
            f"# {p.capitalize()} · product brief\n\n{p.capitalize()} is invented, for the "
            "measure of the commands.\n")
        n += 2
    for i in range(1, contracts + 1):
        p = names[(i - 1) % products]
        files[f"products/{p}/contracts/DC-{i:03d}-contract-{i:03d}.md"] = fm(
            schema="framework/data-contract/v1", artifact_type="data-contract",
            lifecycle="living", status="active", id=f"DC-{i:03d}", version="1.0.0",
            products=f"[{p}]", consumers=f"[{p}]", owners="[Owner]", created=stamp(0),
            last_review=stamp(n), classification="internal") + (
            f"# DC-{i:03d} · Data contract: dataset {i}\n\n## Schema\n\n"
            "| Field | Type | Nullable | Key | PII | Semantics |\n|---|---|---|---|---|---|\n"
            "| id | string | no | PK | no | the row |\n\n## Guarantees\n\n"
            "| Guarantee | Value | How it is verified |\n|---|---|---|\n"
            "| Freshness | one day | a scheduled check |\n")
        n += 1
    # The open known issues, one for each thread, round robin over the products.
    issues: dict[str, list[str]] = {p: [] for p in names}
    for t in range(1, threads + 1):
        issues[names[(t - 1) % products]].append(f"KI-{t:04d}")
    # The decided entries: the first product's as many as its register holds in its lines,
    # the rest round robin over the others -- or all its own, with one product.
    per_entry, first = 9, names[0]
    room = register_lines - len(register(first, [], issues[first], parking=True).splitlines())
    own = max(0, min(decisions, room // per_entry)) if products > 1 else decisions
    decided: dict[str, list[tuple[str, str]]] = {p: [] for p in names}
    for d in range(1, decisions + 1):
        p = first if d <= own else names[1 + (d - own - 1) % (products - 1)]
        decided[p].append((f"OD-{d:04d}", f"DEC-{d:04d}"))
        files[f"decisions/DEC-{d:04d}-choice-{d:04d}.md"] = fm(
            schema="framework/decision-record/v1", artifact_type="decision-record",
            lifecycle="immutable", status="accepted", id=f"DEC-{d:04d}", scope="product",
            products=f"[{p}]", owners="[Owner]", approvers="[Owner]",
            created=(FIRST.date() - timedelta(days=1)).isoformat(),
            derives_from=f"[OD-{d:04d}]", leaves_open="[]") + (
            f"# DEC-{d:04d} · A choice of {p}\n\nThe choice {d}, invented for the measure.\n")
    for p in names:
        files[f"products/{p}/OPEN.md"] = register(
            p, decided[p], issues[p], register_lines if p == first else None, parking=p == first)
    for rel, text in files.items():
        path = seed / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    run(sys.executable, str(SCRIPTS / "validate.py"), "--root", str(seed), "--emit-index",
        "--json")
    run("git", "init", "-q", "-b", "main", cwd=seed)
    run("git", "add", "-A", cwd=seed)
    run("git", "commit", "-q", "-m", "the project, invented for the measure", cwd=seed,
        env=dated(BUILT))
    # The parking lot of the long register reworded, a line a day, each commit read at its
    # instant -- `last_review` moved with it --, so that no reading is owed.
    long = seed / "products" / first / "OPEN.md"
    for k in range(1, min(REWORDED, PARKED) + 1):
        when = BUILT + timedelta(days=k)
        text = long.read_text(encoding="utf-8")
        line = f"- A parked idea {k}, kept for the measure.\n"
        if text.count(line) != 1:
            break
        text = re.sub(r"^last_review: .*$", f"last_review: {when.strftime('%Y-%m-%d %H:%M')}",
                      text.replace(line, f"- A parked idea {k}, reworded on day {k}.\n"), count=1,
                      flags=re.M)
        long.write_text(text, encoding="utf-8")
        run("git", "commit", "-q", "-am", f"parking: idea {k} reworded", cwd=seed,
            env=dated(when))
    remote = dest / "remote.git"
    run("git", "init", "-q", "--bare", "-b", "main", str(remote))
    run("git", "push", "-q", str(remote), "main", cwd=seed)
    shutil.rmtree(seed)
    builder = dest / "builder"
    run("git", "clone", "-q", str(remote), str(builder))
    sys.path.insert(0, str(SCRIPTS))
    import work as W            # noqa: E402  (its claim's message, written as `open` writes it)
    for t in range(1, threads + 1):
        p, ki = names[(t - 1) % products], f"KI-{t:04d}"
        branch = f"work/{p}-ki-{t:04d}"
        run("git", "tag", "-a", f"claim/{ki}", "-m", W.message(PEOPLE[0], branch, f"claim {ki}"),
            "origin/main", cwd=builder)
        run("git", "checkout", "-q", "-b", branch, "origin/main", cwd=builder)
        reg = builder / "products" / p / "OPEN.md"
        text = reg.read_text(encoding="utf-8")
        old = f"  {ki}:\n    status: open\n"
        if text.count(old) != 1:
            sys.exit(f"{ki} not found once in {reg}")
        reg.write_text(text.replace(old, f"  {ki}:\n    status: decided\n"), encoding="utf-8")
        # What the living documents will say, as an effect with its text, which `join --effects`
        # writes: the entry's heading and body, and for the first product's threads its row too,
        # changed, whose views the join regenerates. In every product one thread in two -- by
        # round, so that the long register has both -- writes the heading and the body as two
        # passages of the whole register (4.22.0, after the gate G-E1), each looked for in its
        # ten thousand lines and held against the other threads' by the lines it holds.
        effects = builder / "_filoni" / branch[len("work/"):] / "effetti.md"
        effects.parent.mkdir(parents=True)
        row = ("- Campi:\n  ```yaml\n  status: decided\n  cost_to_reverse: medium\n"
               "  default_in_force: as it works today\n"
               f"  affects: [products/{p}/OPEN.md#{ki}]\n  ```\n") if p == names[0] else ""
        if ((t - 1) // products) % 2 == 0:
            effects.write_text(
                f"# Effetti\n\n## products/{p}/OPEN.md#{ki}\n- Da: {ki}\n- Tipo: sostituisce\n"
                f"- Testo:\n  ```markdown\n  ### {ki} · A known issue of {p}, fixed\n\n"
                f"  - **Issue:** {ki} behaved otherwise than its contract says; fixed.\n  ```\n"
                f"{row}- Perché: the thread closes it.\n", encoding="utf-8")
        else:
            said = lambda before, after: (
                f"## products/{p}/OPEN.md\n- Da: {ki}\n- Tipo: sostituisce\n"
                f"- Prima:\n  ```markdown\n  {before}\n  ```\n"
                f"- Testo:\n  ```markdown\n  {after}\n  ```\n- Perché: the thread closes it.\n\n")
            effects.write_text(
                "# Effetti\n\n"
                + said(f"### {ki} · A known issue of {p}", f"### {ki} · A known issue of {p}, fixed")
                + said(f"- **Issue:** {ki} behaves otherwise than its contract says.",
                       f"- **Issue:** {ki} behaved otherwise than its contract says; fixed.")
                + (f"## products/{p}/OPEN.md#{ki}\n- Da: {ki}\n- Tipo: sostituisce\n{row}"
                   "- Perché: the thread closes it.\n" if row else ""), encoding="utf-8")
        run("git", "add", "-A", cwd=builder)
        run("git", "commit", "-q", "-m", f"{ki} decided", cwd=builder)
        run("git", "checkout", "-q", "main", cwd=builder)
    if threads:
        run("git", "push", "-q", "--atomic", "origin", "refs/heads/work/*:refs/heads/work/*",
            "refs/tags/claim/*:refs/tags/claim/*", cwd=builder)
    run("git", "clone", "-q", str(remote), str(dest / "docs"))
    return {"documents": documents, "products": products, "contracts": contracts,
            "decisions": decisions, "register": f"products/{first}/OPEN.md",
            "register_lines": len((dest / "docs" / "products" / first / "OPEN.md")
                                  .read_text(encoding="utf-8").splitlines()),
            "threads": threads, "docs": str(dest / "docs")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dest", type=Path, help="free, empty or built by this script: emptied, "
                                            "then built")
    ap.add_argument("--documents", type=int, default=2000)
    ap.add_argument("--products", type=int, default=4)
    ap.add_argument("--register-lines", type=int, default=10000)
    ap.add_argument("--threads", type=int, default=40)
    a = ap.parse_args()
    made = build(a.dest.resolve(), a.documents, a.products, a.register_lines, a.threads)
    print("\n".join(f"{k}: {v}" for k, v in made.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
