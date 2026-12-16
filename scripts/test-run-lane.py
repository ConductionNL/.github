"""Execute the run-lane decision, the PHPUnit sizing and the census, as shipped.

ADR-143 (Ruben, 16 Dec 2026: "PRs light, main full"). Three scripts in
quality.yml have to agree on what a pull request runs:

  * `route` / `lane` decides the lane: none, quick (draft), light (a pull
    request ready for review) or full (a push on main, master, beta,
    development, stable* or a tag, release, schedule, dispatch, or a pull
    request labelled `ci:full`).
  * `nextcloud-matrix` / `phpunit-matrix` sizes PHPUnit: ONE cell and the
    single `database` input, no install-only legs, on the light lane.
  * `report` / the test-tier census must read the light lane's skipped Newman,
    Playwright and journeydoc as DECLARED skips, and still demand PHPUnit.

Each is EXTRACTED FROM THE WORKFLOW and executed here, never copied.

Usage:
  python3 scripts/test-run-lane.py [.github/workflows/quality.yml]
  python3 scripts/test-run-lane.py --positive-control [workflow]

`--positive-control` sabotages the light lane on purpose (a ready pull request
answers full=true) and requires this suite to go red.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import yaml

BREAK = "--positive-control" in sys.argv
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
WF = _args[0] if _args else ".github/workflows/quality.yml"

_doc = yaml.safe_load(open(WF))


def step(job, step_id=None, step_name=None):
    for s in _doc["jobs"][job]["steps"]:
        if (step_id and s.get("id") == step_id) or (step_name and s.get("name") == step_name):
            return s
    raise SystemExit(f"step not found in job {job}: {step_id or step_name}")


def lane_script():
    src = step("route", step_id="lane")["run"]
    if BREAK:
        broken = src.replace("for the full matrix now.\" light false", "for the full matrix now.\" light true")
        assert broken != src, "positive control could not find its anchor"
        return broken
    return src


def read_outputs(path):
    out = {}
    if os.path.exists(path):
        for line in open(path):
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                out[k] = v
    return out


def run_lane(name, event, ref="", pr_state="false false", payload_draft="false",
             payload_label="false", base_ref="main", expect=None):
    d = tempfile.mkdtemp()
    try:
        bin_d = os.path.join(d, "bin")
        os.mkdir(bin_d)
        with open(os.path.join(bin_d, "gh"), "w") as fh:
            if pr_state is None:
                fh.write("#!/bin/sh\nexit 1\n")
            else:
                fh.write("#!/bin/sh\nprintf '%s\\n' '" + pr_state + "'\n")
        os.chmod(os.path.join(bin_d, "gh"), 0o755)
        env = dict(os.environ)
        env.update({
            "PATH": bin_d + os.pathsep + env.get("PATH", ""),
            "GITHUB_OUTPUT": os.path.join(d, "o"),
            "GITHUB_STEP_SUMMARY": os.path.join(d, "s"),
            "GITHUB_REPOSITORY": "ConductionNL/example",
            "GH_TOKEN": "x",
            "EVENT": event, "REF": ref, "PR_NUMBER": "7",
            "PR_DRAFT": payload_draft, "PR_FULL_LABEL": payload_label,
            "BASE_REF": base_ref if event.startswith("pull_request") else "",
        })
        r = subprocess.run(["bash", "-c", lane_script()], cwd=d, env=env,
                           capture_output=True, text=True)
        got = read_outputs(env["GITHUB_OUTPUT"])
        got = {k: got.get(k) for k in ("run", "heavy", "full")}
        ok = r.returncode == 0 and got == expect
        print(f"  {'PASS' if ok else 'FAIL'}  {name:58} {got}")
        if not ok:
            print(f"        want {expect}; rc={r.returncode} stderr={r.stderr[-400:]}")
        return ok
    finally:
        shutil.rmtree(d, ignore_errors=True)


def run_matrix(name, route_full, event, base_ref="", ref="", test_matrix="[]",
               extra_legs="[]", expect=None):
    d = tempfile.mkdtemp()
    try:
        env = dict(os.environ)
        env.update({
            "GITHUB_OUTPUT": os.path.join(d, "o"),
            "PHP_TEST_VERSIONS": '["8.2", "8.4", "8.3"]',
            "PHP_VERSION": "8.3",
            "BRANCHES": '["stable32", "stable33", "stable34"]',
            "SINGLE": "stable34",
            "FULL_MATRIX": "false",
            "REDUCE_BASES": '["development"]',
            "ROUTE_FULL": route_full,
            "DATABASE": "pgsql",
            "DATABASE_TEST_MATRIX": test_matrix,
            "EXTRA_LEGS": extra_legs,
            "EVENT_NAME": event, "BASE_REF": base_ref, "REF": ref,
        })
        src = step("nextcloud-matrix", step_id="phpunit-matrix")["run"]
        r = subprocess.run([sys.executable, "-c", src], cwd=d, env=env,
                           capture_output=True, text=True)
        out = read_outputs(env["GITHUB_OUTPUT"])
        got = {
            "php": json.loads(out.get("php-versions", "null")),
            "nc": json.loads(out.get("nextcloud-refs", "null")),
            "db": json.loads(out.get("databases", "null")),
            "legs": json.loads(out.get("extra-legs", "null")),
        }
        ok = r.returncode == 0 and got == expect
        print(f"  {'PASS' if ok else 'FAIL'}  {name:58} {got}")
        if not ok:
            print(f"        want {expect}; rc={r.returncode} {r.stdout[-400:]} {r.stderr[-400:]}")
        return ok
    finally:
        shutil.rmtree(d, ignore_errors=True)


def run_census(name, route_heavy, route_full, phpunit="success", newman="skipped",
               playwright="skipped", journeydoc="skipped", expect_rc=None):
    d = tempfile.mkdtemp()
    try:
        sum_f = os.path.join(d, "s")
        open(sum_f, "w").close()
        env = dict(os.environ)
        env.update({
            "GITHUB_STEP_SUMMARY": sum_f,
            "GITHUB_OUTPUT": os.path.join(d, "o"),
            "SECURITY_RESULT": "success",
            "PHPUNIT_ENABLED": "true", "PHPUNIT_RESULT": phpunit,
            "NEWMAN_ENABLED": "true", "NEWMAN_RESULT": newman,
            "PLAYWRIGHT_ENABLED": "true", "PLAYWRIGHT_RESULT": playwright,
            "PATH_FILTER_CODE": "true", "PATH_FILTER_REASON": "a reason",
            "E2E_TRIGGER": "true", "E2E_TRIGGER_REASON": "promotion path",
            "JOURNEYDOC_ENABLED": "true", "JOURNEYDOC_RESULT": journeydoc,
            "ROUTE_HEAVY": route_heavy, "ROUTE_FULL": route_full,
            "ROUTE_REASON": "#7 is ready for review.",
            "GH_TOKEN": "",
        })
        src = step("report", step_name="Gate — a test job that was ENABLED but never ran has no verdict")["run"]
        r = subprocess.run(["bash", "-c", src], cwd=d, env=env, capture_output=True, text=True)
        ok = r.returncode == expect_rc
        print(f"  {'PASS' if ok else 'FAIL'}  {name:58} rc={r.returncode} (want {expect_rc})")
        if not ok:
            print("        stdout:", r.stdout[-600:])
        return ok
    finally:
        shutil.rmtree(d, ignore_errors=True)


def expected_if(job):
    return str(_doc["jobs"][job].get("if", ""))


results = []
print("Run lane:")
L = lambda r, h, f: {"run": r, "heavy": h, "full": f}
results += [
    run_lane("ready pull request -> light", "pull_request", pr_state="false false", expect=L("true", "true", "false")),
    run_lane("ready pull_request_target -> light", "pull_request_target", pr_state="false false", expect=L("true", "true", "false")),
    run_lane("draft pull request -> quick", "pull_request", pr_state="true false", expect=L("true", "false", "false")),
    run_lane("draft with ci:full stays quick", "pull_request", pr_state="true true", expect=L("true", "false", "false")),
    run_lane("ready pull request into beta -> full (ADR-142)", "pull_request", base_ref="beta", expect=L("true", "true", "true")),
    run_lane("ready pull request into stable2.1 -> full (ADR-142)", "pull_request", base_ref="stable2.1", expect=L("true", "true", "true")),
    run_lane("draft pull request into beta stays quick", "pull_request", base_ref="beta", pr_state="true false", expect=L("true", "false", "false")),
    run_lane("ready pull request into development -> light", "pull_request", base_ref="development", expect=L("true", "true", "false")),
    run_lane("ready pull request labelled ci:full -> full", "pull_request", pr_state="false true", expect=L("true", "true", "true")),
    run_lane("lookup fails, payload ready -> light", "pull_request", pr_state=None, expect=L("true", "true", "false")),
    run_lane("lookup fails, payload ci:full -> full", "pull_request", pr_state=None, payload_label="true", expect=L("true", "true", "true")),
    run_lane("push on main -> full", "push", ref="refs/heads/main", expect=L("true", "true", "true")),
    run_lane("push on stable2.1 -> full", "push", ref="refs/heads/stable2.1", expect=L("true", "true", "true")),
    run_lane("push on beta -> full", "push", ref="refs/heads/beta", expect=L("true", "true", "true")),
    run_lane("push of a tag -> full", "push", ref="refs/tags/v1.2.3", expect=L("true", "true", "true")),
    run_lane("push on a work branch -> none", "push", ref="refs/heads/feature/x", expect=L("false", "false", "false")),
    run_lane("workflow_dispatch -> full", "workflow_dispatch", ref="refs/heads/feature/x", expect=L("true", "true", "true")),
    run_lane("schedule -> full", "schedule", ref="refs/heads/main", expect=L("true", "true", "true")),
    run_lane("release -> full", "release", ref="refs/tags/v1.2.3", expect=L("true", "true", "true")),
]

print("PHPUnit sizing:")
M = lambda php, nc, db, legs: {"php": php, "nc": nc, "db": db, "legs": legs}
LEGS = '[{"php-version": "8.3", "nextcloud-ref": "stable34", "database": "mariadb", "install-only": true}]'
results += [
    run_matrix("light PR into main: one cell, one db, no legs", "false", "pull_request", base_ref="main",
               test_matrix='["pgsql", "mysql"]', extra_legs=LEGS, expect=M(["8.4"], ["stable34"], ["pgsql"], [])),
    run_matrix("light lane sizing ignores the base", "false", "pull_request", base_ref="stable2.1",
               expect=M(["8.4"], ["stable34"], ["pgsql"], [])),
    run_matrix("push on main (full lane): reduced per ADR-142, all dbs", "true", "push", ref="refs/heads/main",
               test_matrix='["pgsql", "mysql"]', extra_legs=LEGS,
               expect=M(["8.4"], ["stable34"], ["pgsql", "mysql"], json.loads(LEGS))),
    run_matrix("push on stable2.1: full product", "true", "push", ref="refs/heads/stable2.1",
               expect=M(["8.2", "8.4", "8.3"], ["stable32", "stable33", "stable34"], ["pgsql"], [])),
    run_matrix("route output missing: no light lane", "", "pull_request", base_ref="beta",
               test_matrix='["pgsql", "mysql"]',
               expect=M(["8.2", "8.4", "8.3"], ["stable32", "stable33", "stable34"], ["pgsql", "mysql"], [])),
]

print("Census:")
results += [
    run_census("light lane: Newman/Playwright/journeydoc skipped is declared", "true", "false", expect_rc=0),
    run_census("light lane: PHPUnit skipped is still NO VERDICT", "true", "false", phpunit="skipped", expect_rc=1),
    run_census("full lane: Newman skipped is NO VERDICT", "true", "true", playwright="success", journeydoc="success", expect_rc=1),
    run_census("route missing: Newman skipped is NO VERDICT", "", "", playwright="success", journeydoc="success", expect_rc=1),
]

print("Job conditions:")
for job in ("newman", "playwright", "journeydoc-capture", "hydra-gates-axe"):
    ok = "needs.route.outputs.full != 'false'" in expected_if(job)
    print(f"  {'PASS' if ok else 'FAIL'}  {job + ' skips on the light lane':58}")
    results.append(ok)
for job in ("phpunit", "hydra-gates", "php-quality", "frontend-checks"):
    ok = "outputs.full" not in expected_if(job)
    print(f"  {'PASS' if ok else 'FAIL'}  {job + ' still runs on the light lane':58}")
    results.append(ok)

passed = sum(results)
total = len(results)
if BREAK:
    if passed == total:
        print("FAIL: the positive control did not fire; this suite is not reading the shipped script.")
        sys.exit(1)
    print(f"OK: the control fires, {total - passed} case(s) failed with a sabotaged light lane, so a clean pass is a verdict.")
    sys.exit(0)
print(f"{passed}/{total} passed")
sys.exit(0 if passed == total else 1)
