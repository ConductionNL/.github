#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for the release tier in quality.yml.

Runs the shipped `run:` script of the `changes` job's `tier` step per event:
a release runs the release tier; a schedule, a push, a manual run and a
pull request into main do not; a full-scope pull request (the beta and
stable* release path) keeps it. Then reads every heavy job and step and
asserts each one keys on `release_tier`, and that the census and the
PHPUnit database matrix do too, so a heavy leg cannot drift back onto the
scope.

--positive-control lets a scheduled run into the release tier and expects
the suite to FAIL.
"""
import os, subprocess, sys, tempfile
import yaml

args = [a for a in sys.argv[1:] if not a.startswith("--")]
control = "--positive-control" in sys.argv
wf = args[0] if args else ".github/workflows/quality.yml"
doc = yaml.safe_load(open(wf))
jobs = doc["jobs"]
script = next(s["run"] for s in jobs["changes"]["steps"] if s.get("id") == "tier")
if control:
    sab = "release) T=true;"
    assert sab in script, "positive control could not find the release arm"
    script = script.replace(sab, "release|schedule) T=true;")

fails = 0


def check(name, ok):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")


def tier(event, scope):
    out = os.path.join(tempfile.mkdtemp(), "out")
    env = dict(os.environ, EVENT=event, SCOPE=scope, GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=os.devnull)
    subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True)
    kv = dict(l.split("=", 1) for l in open(out).read().splitlines() if "=" in l)
    return kv.get("release_tier")


for event, scope, want in [
    ("release", "diff", "true"),        # a prerelease
    ("release", "full", "true"),        # a stable release
    ("schedule", "full", "false"),      # nightly
    ("push", "diff", "false"),          # push to main
    ("push", "full", "false"),          # push to stable*
    ("pull_request", "diff", "false"),  # pull request into main
    ("pull_request", "full", "true"),   # pull request into beta or stable*, as before
    ("workflow_dispatch", "full", "false"),  # a manual run: only a release event runs it
    ("workflow_dispatch", "diff", "false"),
]:
    got = tier(event, scope)
    check(f"{event:18} scope={scope:4} release_tier={got} (want {want})", got == want)

KEY = "needs.changes.outputs.release_tier != 'false'"
for job in ["frontend-build", "newman", "playwright", "journeydoc-capture", "hydra-gates-axe", "baseline-protection", "sbom"]:
    cond = str(jobs[job].get("if", ""))
    check(f"job {job} runs on the release tier only", KEY in cond and "outputs.scope != 'diff'" not in cond)
floor = next(s for s in jobs["hydra-gates"]["steps"] if s.get("name") == "Maintainability floor")
check("maintainability floor runs on the release tier only", KEY in str(floor.get("if", "")))
guards = [s for s in jobs["phpunit"]["steps"] if "coverage" in s.get("name", "").lower() and "enable-coverage-guard" in str(s.get("if", ""))]
check(f"{len(guards)} coverage-guard step(s) of PHPUnit run on the release tier only",
      bool(guards) and all(KEY in str(s.get("if", "")) for s in guards))
matrix = " ".join(str(v) for v in jobs["phpunit"]["strategy"]["matrix"].values())
check("PHPUnit database matrix is sqlite outside the release tier",
      "needs.changes.outputs.release_tier == 'false' && fromJSON('[\"sqlite\"]')" in matrix)
census = "\n".join(str(s.get("run", "")) for s in jobs["report"]["steps"])
check("Quality Report declares the release tier skip", 'TIER_REASON="release tier:' in census)

if control:
    if fails:
        print(f"OK: the control fires, {fails} case(s) failed with a nightly run in the release tier.")
        sys.exit(0)
    print("::error::Positive control did not fire.")
    sys.exit(1)
print("all cases passed" if not fails else f"{fails} case(s) failed")
sys.exit(1 if fails else 0)
