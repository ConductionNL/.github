#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Run every "Apply server-env" step of quality.yml and prove it works.

The Newman and Playwright jobs take a `server-env` input (one NAME=value per
line). The step that applies it is extracted from the workflow and executed
under `bash -e`, so the check cannot drift from the shipped text:

  * valid lines                    -> exit 0, every line in $GITHUB_ENV, so
                                      later steps (occ, seed, php -S) see it
  * a value containing `=`         -> kept whole
  * a line that is not NAME=value  -> exit non-zero, error names the line,
                                      nothing written to $GITHUB_ENV
  * a lower-case name              -> refused the same way

Usage: assert-server-env-step.py .github/workflows/quality.yml
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

STEP_NAME = "Apply server-env"


def extract_bodies(path: Path) -> list[str]:
    lines = path.read_text().splitlines()
    bodies: list[str] = []
    i = 0
    while i < len(lines):
        if re.match(r"^\s*- name: " + re.escape(STEP_NAME) + r"\s*$", lines[i]):
            indent = len(lines[i]) - len(lines[i].lstrip())
            j = i + 1
            while j < len(lines) and not re.match(r"^\s*run: \|\s*$", lines[j]):
                j += 1
            run_indent = len(lines[j]) - len(lines[j].lstrip())
            body: list[str] = []
            j += 1
            while j < len(lines):
                line = lines[j]
                if line.strip() and len(line) - len(line.lstrip()) <= run_indent:
                    break
                body.append(line[run_indent + 2:] if line.strip() else "")
                j += 1
            bodies.append("\n".join(body) + "\n")
            i = j
        else:
            i += 1
    return bodies


def run(body: str, server_env: str) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "step.sh"
        script.write_text(body)
        env_file = Path(tmp) / "github_env"
        env_file.write_text("")
        env = dict(os.environ, SERVER_ENV=server_env, GITHUB_ENV=str(env_file))
        proc = subprocess.run(
            ["bash", "-e", str(script)], env=env, capture_output=True, text=True
        )
        return proc.returncode, proc.stderr + proc.stdout, env_file.read_text()


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    bodies = extract_bodies(Path(sys.argv[1]))
    if len(bodies) != 2:
        print(f"expected 2 '{STEP_NAME}' steps (Newman, Playwright), found {len(bodies)}")
        return 1
    failures: list[str] = []
    for n, body in enumerate(bodies, 1):
        rc, _, written = run(body, "FOO=bar\nOPENREGISTER_X=/a=b\n")
        if rc != 0 or written != "FOO=bar\nOPENREGISTER_X=/a=b\n":
            failures.append(f"step {n}: valid lines were not exported (rc={rc}, got {written!r})")
        for bad in ("not a pair", "foo=bar", "1A=x"):
            rc, out, written = run(body, f"GOOD=1\n{bad}\n")
            if rc == 0:
                failures.append(f"step {n}: {bad!r} was accepted")
            elif bad not in out:
                failures.append(f"step {n}: error does not name the line {bad!r}")
            if written:
                failures.append(f"step {n}: wrote to GITHUB_ENV despite bad line {bad!r}")
    for f in failures:
        print("FAIL", f)
    if not failures:
        print(f"ok: {len(bodies)} '{STEP_NAME}' steps behave")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
