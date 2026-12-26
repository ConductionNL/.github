#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Prove the sharded coverage merge reports what an unsharded run reports.

WHY
---
With `phpunit-shards` above 1 no shard holds the whole suite, so the coverage
gate reads a clover report that the `phpunit-shards` job merges from each
shard's `--coverage-php` part. If that merge counted statements differently
from one unsharded run (a part dropped, a file no test loads left out), the
ratchet would trip on a floor measured unsharded, or pass with nothing behind
it.

This suite runs the SHIPPED programs, extracted from quality.yml, on a real
app (scripts/fixtures/coverage-merge) with a real coverage driver:

  * equal        the "Plan this shard" program splits the suite over two
                 shards, each shard writes its part as the shard step does,
                 and the "Merge the shards' coverage" program merges them with
                 the coverage driver switched off, as in that job. The merged
                 clover covers exactly the lines, and counts exactly the
                 statements and methods, of one unsharded run. The fixture's
                 Beta class has one branch per test file, so only both parts
                 together cover it, and Gamma is loaded by no test.
  * one-part     a merge of one shard's part only covers less, so `equal`
                 can tell a merge from a copy.
  * refusals     a missing part, a file that holds no coverage and no part at
                 all each exit 1 and write no report.
  * cache key    the `phpunit` and `phpunit-shards` jobs each write
                 COVERAGE_CACHE_KEY, the key of a commit's kept coverage. The
                 sharded job's must be the `phpunit` job's in its sharded
                 form, or a pull request never finds what a push kept.

--positive-control makes the merge keep the first part only and requires
`equal` to go red, with that merge exiting 0 and writing a report that covers
fewer statements than the unsharded run, so the comparison is shown to read
the merge and not a crash.

--driver names the coverage driver the parts are written with: xdebug, as the
shipped PHPUnit legs do (they pin Xdebug 3.5.3), or pcov. The suite measures
with that driver only, prints its name and version, and FAILS when php does
not load it, so a run never proves the merge with a driver the shards do not
use. --driver-version, when given, also fails the run unless php reports
exactly that driver version. It also needs composer. A coverage test that could not run is not a pass.

Usage:  test-phpunit-coverage-merge.py --driver xdebug|pcov [--driver-version X.Y.Z] [--positive-control] [workflow.yml]
Exit:   0 all assertions hold, 1 at least one failed or could not run, 2 bad arguments.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "scripts" / "fixtures" / "coverage-merge"
PLAN_STEP_ID = "phpunit-shard-plan"
MERGE_STEP_NAME = "Merge the shards' coverage"
SHARDS = 2
# Every other name the "Plan this shard" program reads, cleared so the caller's
# environment cannot steer it: no durations (the plan deals by count), the
# default phpunit.xml in and phpunit-shard.xml out, and an empty shard refused.
PLAN_ENV = {"DURATIONS_FILE": "", "DURATIONS_SHA256": "", "CONFIG": "", "OUT": "", "ALLOW_EMPTY": ""}
# Keep the first part only: the merge a dropped part would produce.
DROP = ("$merged->merge($part);", "// dropped")
# The part of the `phpunit` job's COVERAGE_CACHE_KEY that is `shards` when sharded.
CACHE_KEY_FLAVOUR = ("${{ (fromJSON(needs.changes.outputs.phpunit_shards || format('{0}', inputs.phpunit-shards)) > 1"
                     " && 'shards') || matrix.database }}")


def cache_key_failure(workflow: Path) -> str | None:
    """Why the two jobs' COVERAGE_CACHE_KEY disagree, or None when they agree."""
    jobs = (yaml.safe_load(workflow.read_text(encoding="utf-8")).get("jobs") or {})
    keys = {name: ((jobs.get(name) or {}).get("env") or {}).get("COVERAGE_CACHE_KEY") for name in ("phpunit", "phpunit-shards")}
    if not keys["phpunit"] or not keys["phpunit-shards"]:
        return f"a job has no COVERAGE_CACHE_KEY in its env: {keys}"
    if keys["phpunit"].count(CACHE_KEY_FLAVOUR) != 1:
        return f"the phpunit job's key no longer ends in the sharded/database part {CACHE_KEY_FLAVOUR!r}: {keys['phpunit']}"
    if keys["phpunit"].replace(CACHE_KEY_FLAVOUR, "shards") != keys["phpunit-shards"]:
        return f"phpunit-shards writes {keys['phpunit-shards']!r}, the phpunit job reads {keys['phpunit']!r} sharded"
    return None


def heredoc(workflow: Path, opener: str, closer: str, step_id: str | None = None, name: str | None = None) -> str:
    """Return the program inside the heredoc of the one step with this id or name."""
    data = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    steps = [
        step
        # A YAML-aliased steps list (phpunit-canary) is the same object; count it once.
        for job in {id(j.get("steps")): j for j in (data.get("jobs") or {}).values()}.values()
        for step in (job.get("steps") or [])
        if (step_id is not None and step.get("id") == step_id) or (name is not None and step.get("name") == name)
    ]
    if len(steps) != 1:
        raise SystemExit(f"FATAL: expected exactly one step {step_id or name!r} in {workflow}, found {len(steps)}.")
    run = steps[0].get("run") or ""
    if opener not in run:
        raise SystemExit(f"FATAL: step {step_id or name!r} no longer opens a {opener} heredoc.")
    lines = run.split(opener, 1)[1].split("\n", 1)[1].split("\n")
    if closer not in lines:
        raise SystemExit(f"FATAL: step {step_id or name!r} has no {closer} terminator in column 0.")
    return "\n".join(lines[: lines.index(closer)]).strip() + "\n"


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True, text=True)


# Per driver: the extension name `php -m` lists, and the ini flags that switch
# it on and the other driver off, so only the requested one measures.
DRIVERS = {
    "xdebug": ("xdebug", ["-d", "xdebug.mode=coverage", "-d", "pcov.enabled=0"]),
    "pcov": ("pcov", ["-d", "pcov.enabled=1", "-d", "xdebug.mode=off"]),
}


def driver_flags(driver: str, expected_version: str | None) -> list[str]:
    """The ini flags that measure with this driver, or exit when php does not load it at the expected version."""
    extension, flags = DRIVERS[driver]
    modules = run(["php", "-m"], Path.cwd()).stdout.lower().split()
    if extension not in modules:
        raise SystemExit(f"FATAL: php does not load {driver}, the driver this run was asked to measure with. "
                         "This suite cannot run.")
    version = run(["php", *flags, "-r", f"echo phpversion('{extension}');"], Path.cwd()).stdout.strip()
    print(f"Coverage driver: {driver} {version or '(version unknown)'}")
    if expected_version is not None and version != expected_version:
        raise SystemExit(f"FATAL: php loads {driver} {version or '(version unknown)'}, but this run was asked to measure "
                         f"with {driver} {expected_version}, the version the shipped PHPUnit legs pin. This suite cannot run.")
    return flags


# The merge job installs no coverage driver; switch off whatever this php has.
NO_DRIVER = ["-d", "pcov.enabled=0", "-d", "xdebug.mode=off"]


def clover(path: Path) -> dict:
    """Per file: the statement lines, the covered ones and the method counts; plus the project metrics."""
    root = ET.parse(path).getroot()
    files = {}
    for f in root.iter("file"):
        stmts = {int(l.get("num")) for l in f.iter("line") if l.get("type") == "stmt"}
        covered = {int(l.get("num")) for l in f.iter("line") if l.get("type") == "stmt" and int(l.get("count") or 0) > 0}
        m = f.find("metrics")
        files[Path(f.get("name")).name] = {
            "statements": stmts, "covered": covered,
            "methods": int(m.get("methods")), "coveredmethods": int(m.get("coveredmethods")),
        }
    project = root.find("project/metrics")
    totals = {k: int(project.get(k)) for k in ("statements", "coveredstatements", "methods", "coveredmethods")}
    return {"files": files, "totals": totals}


def assertions(plan: str, merge: str, tmp: Path, driver: str, driver_version: str | None) -> tuple[dict[str, str], dict]:
    """Return {case: failure} for every case that does not hold, and how the all-parts merge ended."""
    failures: dict[str, str] = {}

    def check(case: str, ok: bool, detail: str) -> None:
        if not ok:
            failures[case] = detail

    on = driver_flags(driver, driver_version)
    app = tmp / "app"
    shutil.copytree(FIXTURE, app, ignore=shutil.ignore_patterns("vendor"))
    installed = run(["composer", "install", "--no-progress", "--no-interaction", "--prefer-dist"], app)
    if installed.returncode != 0:
        raise SystemExit(f"FATAL: composer install failed in the fixture app:\n{installed.stderr}")
    (tmp / "plan.py").write_text(plan, encoding="utf-8")
    (tmp / "merge.php").write_text(merge, encoding="utf-8")

    full = run(["php", *on, "vendor/bin/phpunit", "-c", "phpunit.xml", "--coverage-clover", str(tmp / "full.xml")], app)
    if full.returncode != 0:
        raise SystemExit(f"FATAL: the unsharded fixture run failed:\n{full.stdout}{full.stderr}")

    parts = []
    for shard in range(1, SHARDS + 1):
        planned = run([sys.executable, str(tmp / "plan.py")], app, {**PLAN_ENV, "SHARD": str(shard), "SHARDS": str(SHARDS)})
        if planned.returncode != 0:
            raise SystemExit(f"FATAL: the plan failed for shard {shard}:\n{planned.stdout}{planned.stderr}")
        part = tmp / "coverage" / f"head-{shard}.cov"
        part.parent.mkdir(exist_ok=True)
        ran = run(["php", *on, "vendor/bin/phpunit", "-c", "phpunit-shard.xml", "--coverage-php", str(part)], app)
        if ran.returncode != 0 or not part.is_file():
            raise SystemExit(f"FATAL: shard {shard} did not write its part:\n{ran.stdout}{ran.stderr}")
        parts.append(str(part))

    want = clover(tmp / "full.xml")

    merged = tmp / "merged.xml"
    proc = run(["php", *NO_DRIVER, str(tmp / "merge.php"), str(merged), *parts], app)
    got = clover(merged) if proc.returncode == 0 and merged.is_file() else None
    merge_run = {"exit": proc.returncode, "report": merged.is_file(), "got": got, "want": want,
                 "log": proc.stdout + proc.stderr}
    check("equal", got == want,
          f"the merge of {SHARDS} parts differs from the unsharded run\nwant {want}\ngot  {got}\n{proc.stdout}{proc.stderr}")

    one = tmp / "one-part.xml"
    proc = run(["php", *NO_DRIVER, str(tmp / "merge.php"), str(one), parts[0]], app)
    got = clover(one) if proc.returncode == 0 and one.is_file() else None
    check("one-part", got is not None and got["totals"]["coveredstatements"] < want["totals"]["coveredstatements"],
          f"one shard's part should cover less than the whole suite: want fewer than "
          f"{want['totals']['coveredstatements']} covered statements, got {got and got['totals']}\n{proc.stderr}")

    not_coverage = tmp / "not-coverage.php"
    not_coverage.write_text("<?php\nreturn 1;\n", encoding="utf-8")
    for case, args in (("refuses-missing-part", [parts[0], str(tmp / "absent.cov")]),
                       ("refuses-non-coverage", [parts[0], str(not_coverage)]),
                       ("refuses-no-parts", [])):
        out = tmp / f"{case}.xml"
        proc = run(["php", *NO_DRIVER, str(tmp / "merge.php"), str(out), *args], app)
        check(case, proc.returncode == 1 and not out.exists(),
              f"want exit 1 and no report, got exit {proc.returncode}, report written: {out.exists()}\n{proc.stderr}")

    return failures, merge_run


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow", nargs="?", default=str(ROOT / ".github" / "workflows" / "quality.yml"))
    ap.add_argument("--driver", required=True, choices=sorted(DRIVERS),
                    help="the coverage driver to measure with; the run fails when php does not load it")
    ap.add_argument("--driver-version", default=None,
                    help="the exact driver version to measure with, e.g. 3.5.3; the run fails when php loads another")
    ap.add_argument("--positive-control", action="store_true")
    args = ap.parse_args()

    workflow = Path(args.workflow)
    plan = heredoc(workflow, "<<'PYEOF'", "PYEOF", step_id=PLAN_STEP_ID)
    merge = heredoc(workflow, "<<'PHPEOF'", "PHPEOF", name=MERGE_STEP_NAME)
    key_failure = cache_key_failure(workflow)
    if key_failure is not None:
        print(f"::error::cache key: {key_failure}")
        return 1

    with tempfile.TemporaryDirectory() as raw:
        if args.positive_control:
            if merge.count(DROP[0]) != 1:
                print(f"::error::the anchor {DROP[0]!r} is not in the merge program exactly once.")
                return 1
            failures, dropped = assertions(plan, merge.replace(*DROP), Path(raw), args.driver, args.driver_version)
            if "equal" not in failures:
                print("::error::a merge that keeps only the first part left case 'equal' green. This suite is not reading the merge.")
                return 1
            # 'equal' also goes red when the merge crashes. Only a merge that
            # ran, wrote a report and covered less shows the comparison reads it.
            if dropped["exit"] != 0 or not dropped["report"] or dropped["got"] is None:
                print(f"::error::the merge that keeps only the first part did not run cleanly (exit {dropped['exit']}, "
                      f"report written: {dropped['report']}), so 'equal' went red for a crash, not for the dropped part."
                      f"\n{dropped['log']}")
                return 1
            got_covered = dropped["got"]["totals"]["coveredstatements"]
            want_covered = dropped["want"]["totals"]["coveredstatements"]
            if got_covered >= want_covered:
                print(f"::error::the merge that keeps only the first part covers {got_covered} statements, not fewer than "
                      f"the unsharded run's {want_covered}, so 'equal' did not go red for the dropped part.")
                return 1
            print(f"OK ({args.driver}): a merge that drops a part exits 0, covers {got_covered} of the unsharded "
                  f"run's {want_covered} statements, and turns 'equal' red.")
            return 0
        failures, _ = assertions(plan, merge, Path(raw), args.driver, args.driver_version)

    for case, failure in failures.items():
        print(f"::error::{case}: {failure}")
    if failures:
        return 1
    print(f"OK ({args.driver}): {SHARDS} shards' coverage parts, written with {args.driver} and merged by the shipped program without a coverage driver, report the same "
          "covered lines, statements and methods as one unsharded run; one part alone covers less, and a missing part, "
          "a file without coverage and no part at all are refused.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
