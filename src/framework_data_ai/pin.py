"""The version a project pins, read one way (4.20.0).

`framework.yaml` says in `framework_version` which version of the framework the project's
documents were written against, and every rule a version brought holds from that number: "from
4.16.0 pinned, or no version that reads". The file was opened, and the number read out of it,
in a dozen places -- the validator twice, `migrate.py`, the to-do, the digest, `work.py`, the
tracker's client, the reader of a branch --, each with its own answer to a file that is not
there, not text, not YAML, not a mapping, and to a value that is not three numbers. Two readers
that disagree on one of those read one repository by two sets of rules. Here it is read once:

- `read(root)` reads the file in the folder, `read(root, ref)` the file of that folder as a
  commit holds it. Both give a `Pin`: the mapping the file holds, what it says for
  `framework_version` as written, that as the triple `rules_hold` compares, and why the file did
  not read where it did not.
- `triple(value)` is the one reading of the value: a string of three numbers separated by dots,
  spaces around it left out, and nothing else. A number -- YAML reads `4` as an integer and
  `4.19` as a float --, a suffix (`4.19.0-rc1`), a `v` in front: no version that reads, which is
  every rule of the reader.

Nobody is stopped here. A file that does not read gives an empty mapping and says why in
`error`; the caller that has to stop -- the validator, on the file it reads first -- stops with
its own words, and the others go on with no version that reads.

Two readers stay outside, because they cannot import this: `hooks/session_start.py`, which runs
on the standard library alone before anything else is known to be readable, and the Python a
step of `ci/branches.yml` carries inline. A check in `tests/selfcheck.py` gives the three the
same files and asks the same answers.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from typing import NamedTuple

import yaml

from . import strict_yaml

FILE = "framework.yaml"
KEY = "framework_version"
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
TIMEOUT = 60


class Pin(NamedTuple):
    """What `framework.yaml` says. `project`: its mapping, empty where there is no file or it
    does not read. `value`: `framework_version` as YAML gave it, None where the file has none.
    `triple`: that as three numbers, None where it is not three numbers -- no version that
    reads. `error`: None, or a pair -- `encoding`, `yaml`, `mapping` or `file`, and the detail --
    where the file is there and does not read."""
    project: dict
    value: object
    triple: tuple[int, int, int] | None
    error: tuple[str, str] | None


def triple(value) -> tuple[int, int, int] | None:
    """`"1.2.3"` as a comparable triple, or None when it is not one.

    A string and never a number: YAML turns `2` into an int and `1.1` into a float, and comparing
    either with `"1.1.0"` is a crash or a silent False. A triple makes `1.10.0` sort after
    `1.9.0`, which the comparison of two strings gets backwards."""
    m = SEMVER.match(value.strip()) if isinstance(value, str) else None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def of_text(text: str | bytes) -> Pin:
    """The pin a `framework.yaml` with this content says."""
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeError as e:
            return Pin({}, None, None, ("encoding", str(e)))
    try:
        data = strict_yaml.safe_load(text) or {}
    except yaml.YAMLError as e:
        return Pin({}, None, None, ("yaml", str(e).strip()))
    if not isinstance(data, dict):
        return Pin({}, None, None, ("mapping", type(data).__name__))
    value = data.get(KEY)
    return Pin(data, value, triple(value), None)


def read(root: Path, ref: str | None = None) -> Pin:
    """The pin of the project in `root`: of its `framework.yaml` on disk, or, with `ref`, of the
    one that commit holds for the same folder. No file, or with `ref` no such commit, no such
    file in it or no repository: an empty pin with no error -- a project that pins nothing."""
    if ref is None:
        path = Path(root) / FILE
        if not path.exists():
            return Pin({}, None, None, None)
        try:
            return of_text(path.read_bytes())
        except OSError as e:
            return Pin({}, None, None, ("file", str(e)))
    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              timeout=TIMEOUT, env={**os.environ, "LC_ALL": "C", "LANG": "C",
                                                    "GIT_TERMINAL_PROMPT": "0"})
    try:
        # `<ref>:./<file>`: the file beside `root`, wherever `root` is in its repository. Where
        # git has no working tree to read `./` against -- a bare repository --, the folder as
        # git says it, which there is the top.
        r = git("show", f"{ref}:./{FILE}")
        if r.returncode:
            inside = git("rev-parse", "--show-prefix")
            if inside.returncode:
                return Pin({}, None, None, None)
            r = git("show", f"{ref}:{inside.stdout.decode('utf-8', 'replace').strip()}{FILE}")
    except (OSError, subprocess.SubprocessError):
        return Pin({}, None, None, None)
    return of_text(r.stdout) if r.returncode == 0 else Pin({}, None, None, None)
