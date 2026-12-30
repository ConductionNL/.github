#!/usr/bin/env python3
"""Self-check: quality.yml's Hydra Gates diff base for a pull request.

A pull request into `main` is judged against `origin/main`, so a one-line fix
is scoped to its own diff. Only a branch that promotes a release (`beta` or
`development` as the head, or `release/beta-to-main-*`) is judged against the
branch it promotes from. A `hotfix/*` branch into `main` carries only its fix
and is not a promotion (decidiq#3628, 30 Dec 2026: a one-line docblock change
was scoped to 4,856 files against origin/beta).

This runs the shipping `Resolve the diff base and the scope` step itself, read
out of .github/workflows/quality.yml, in a throwaway checkout that has
origin/main, origin/beta and origin/development. It exits non-zero when a
pull_request run takes a base other than the one expected.

Usage: python3 scripts/test-hydra-gates-base.py   (from the repo root)
"""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile

import yaml

WORKFLOW = pathlib.Path(".github/workflows/quality.yml")
STEP_ID = "base"

# (head ref, target branch, expected base)
CASES = [
    ("hotfix/roster-keyset-shape", "main", "origin/main"),
    ("feature/1425/hydra-gates-pr-base", "main", "origin/main"),
    ("feature/1425/hydra-gates-pr-base", "development", "origin/development"),
    ("hotfix/beta-fix", "beta", "origin/beta"),
    ("beta", "main", "origin/beta"),
    ("release/beta-to-main-2026-12-30", "main", "origin/beta"),
    ("development", "beta", "origin/development"),
]


def step_run() -> str:
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    found = {}
    for job in (data.get("jobs") or {}).values():
        for step in job.get("steps") or []:
            if step.get("id") == STEP_ID:
                found[id(step)] = step
    if len(found) != 1:
        raise SystemExit(f"expected one step with id '{STEP_ID}', found {len(found)}")
    run = next(iter(found.values())).get("run")
    if not run:
        raise SystemExit(f"step '{STEP_ID}' has no run body")
    return run


def git(cwd: str, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


def make_checkout(root: str) -> None:
    app = os.path.join(root, "app")
    os.makedirs(app)
    git(app, "init", "-q")
    git(app, "-c", "user.name=t", "-c", "user.email=t@example.com",
        "commit", "-q", "--allow-empty", "-m", "base")
    sha = git(app, "rev-parse", "HEAD")
    for branch in ("main", "beta", "development"):
        git(app, "update-ref", f"refs/remotes/origin/{branch}", sha)


def main() -> int:
    run = step_run()
    failures = 0
    for head, target, expected in CASES:
        with tempfile.TemporaryDirectory() as root:
            make_checkout(root)
            script = run.replace("${{ github.event_name }}", "pull_request").replace(
                "${{ github.base_ref }}", target
            )
            out = os.path.join(root, "out")
            env = {
                **os.environ,
                "PR_HEAD_REF": head,
                "BASE_REF": target,
                "RUN_SCOPE": "diff",
                "DIFF_BASE": "",
                "DIFF_BASE_NAME": "",
                "EVENT_BEFORE": "",
                "GITHUB_OUTPUT": out,
                "GITHUB_STEP_SUMMARY": os.path.join(root, "summary"),
            }
            proc = subprocess.run(
                ["bash", "-c", script], cwd=root, env=env, capture_output=True, text=True
            )
            if proc.returncode != 0:
                print(f"FAIL {head} -> {target}: step exited {proc.returncode}\n{proc.stderr}")
                failures += 1
                continue
            outputs = dict(
                line.split("=", 1) for line in pathlib.Path(out).read_text().splitlines() if "=" in line
            )
            got = outputs.get("base")
            if got != expected:
                print(f"FAIL {head} -> {target}: base {got!r}, expected {expected!r}")
                failures += 1
            else:
                print(f"ok   {head} -> {target}: base {got}")
    if failures:
        print(f"{failures} case(s) took the wrong base")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
