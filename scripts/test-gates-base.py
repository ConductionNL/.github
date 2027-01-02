#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for the base the `hydra-gates` job's "Resolve the diff base and the scope" step picks.

Extracts the shipped `run:` script of step id `base` and runs it for pull
requests. Only a real release promotion is judged against the branch it is
promoted from; a hotfix into main or beta is judged against its own target
(ConductionNL/.github#1439).
"""
import os, subprocess, sys, tempfile
import yaml

wf = sys.argv[1] if len(sys.argv) > 1 else ".github/workflows/quality.yml"
steps = yaml.safe_load(open(wf))["jobs"]["hydra-gates"]["steps"]
script = next(s["run"] for s in steps if s.get("id") == "base")


def run(head, base):
    """Returns (base, scope) the step writes for a pull request from head into base."""
    d = tempfile.mkdtemp()
    app = os.path.join(d, "app")
    os.makedirs(app)
    g = lambda *a: subprocess.run(["git", "-C", app, *a], check=True, capture_output=True, text=True)
    g("init", "-q")
    g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c")
    for b in ("main", "beta", "development"):
        g("update-ref", "refs/remotes/origin/" + b, "HEAD")
    out = os.path.join(d, "out")
    body = script.replace("${{ github.event_name }}", "pull_request").replace("${{ github.base_ref }}", base)
    env = dict(os.environ, PR_HEAD_REF=head, BASE_REF=base, RUN_SCOPE="diff", DIFF_BASE="", DIFF_BASE_NAME="",
               EVENT_BEFORE="", GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=os.devnull)
    subprocess.run(["bash", "-c", body], cwd=d, env=env, capture_output=True, text=True)
    kv = dict(l.split("=", 1) for l in open(out).read().splitlines() if "=" in l)
    return kv.get("base"), kv.get("scope")


CASES = [
    ("hotfix/agenda-tab-headers", "main", "origin/main"),
    ("hotfix/beta-docs", "beta", "origin/beta"),
    ("beta", "main", "origin/beta"),
    ("release/beta-to-main-2027-01", "main", "origin/beta"),
    ("development", "beta", "origin/development"),
    ("feature/12/thing", "main", "origin/main"),
]
bad = 0
for head, base, want in CASES:
    got, scope = run(head, base)
    ok = got == want and scope == "diff"
    bad += not ok
    print(("ok   " if ok else "FAIL ") + "%s -> %s: base %s (want %s)" % (head, base, got, want))
sys.exit(1 if bad else 0)
