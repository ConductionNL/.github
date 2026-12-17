#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""
eval_runner.py — dry-run evaluator for individual hydra-gate skills.

Each hydra-gate-<name>/evals/evals.json declares scenarios that set up a
synthetic git working tree (via inline `setup.bash`) and assert the gate's
output. This runner walks one evals.json file, builds the fixture per
scenario, invokes `scripts/run-hydra-gates.sh --scope-to-diff --base main`
in the fixture, and grades the resulting `[gate-N] <name>: PASS|FAIL`
line against the scenario's `expected` field.

Outputs (alongside evals.json):
- grading.json — per-scenario pass/fail + the actual gate line observed
- timing.json — per-scenario wall-clock duration

The script writes both files even on failures (the failures land inside
the JSON). Exit code is the number of failed scenarios.

Usage:
    eval_runner.py <evals.json> [<evals.json> ...]

Or scan all gate skills:
    eval_runner.py --all
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
GATE_SCRIPT = REPO_ROOT / "scripts" / "run-hydra-gates.sh"


def _run_setup(setup_bash: str, cwd: Path) -> None:
    """Execute setup commands in the fixture cwd."""
    script = cwd / "_setup.sh"
    script.write_text("#!/bin/bash\nset -e\n" + setup_bash)
    script.chmod(0o755)
    subprocess.run(
        ["bash", str(script)],
        cwd=cwd,
        check=True,
        timeout=30,
    )


def _run_gate(gate_index: int, cwd: Path, base: str = "main") -> tuple[str, str]:
    """Run run-hydra-gates.sh and return (gate-line, full-stdout)."""
    proc = subprocess.run(
        ["bash", str(GATE_SCRIPT), "--scope-to-diff", "--base", base],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=60,
    )
    full = proc.stdout + proc.stderr
    needle = f"[gate-{gate_index}] "
    gate_line = next((ln for ln in full.splitlines() if ln.startswith(needle)), "")
    return gate_line, full


def run_one(evals_path: Path) -> tuple[int, dict]:
    """Run all scenarios for a single skill. Returns (failures, grading-dict)."""
    spec = json.loads(evals_path.read_text())
    gate_index = spec.get("gate_index")
    if gate_index is None:
        return 1, {"error": "evals.json missing 'gate_index' field"}
    grading = {
        "skill_name": spec.get("skill_name"),
        "gate_index": gate_index,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scenarios": [],
    }
    timing = {
        "skill_name": spec.get("skill_name"),
        "run_at": grading["run_at"],
        "scenarios": [],
    }
    failures = 0
    for scen in spec.get("evals", []):
        scen_id = scen.get("id", "?")
        setup_bash = scen.get("setup_bash")
        expected = scen.get("expected", {})  # {"status": "PASS" or "FAIL"}
        if not setup_bash:
            grading["scenarios"].append({"id": scen_id, "passed": False, "reason": "no setup_bash"})
            failures += 1
            continue
        with tempfile.TemporaryDirectory(prefix=f"gate-eval-{scen_id}-") as td:
            cwd = Path(td)
            t0 = time.monotonic()
            try:
                _run_setup(setup_bash, cwd)
                gate_line, full_output = _run_gate(gate_index, cwd)
            except Exception as exc:
                grading["scenarios"].append(
                    {"id": scen_id, "passed": False, "reason": f"setup/run error: {exc!r}"}
                )
                timing["scenarios"].append({"id": scen_id, "duration_s": round(time.monotonic() - t0, 3)})
                failures += 1
                continue
            elapsed = time.monotonic() - t0
            timing["scenarios"].append({"id": scen_id, "duration_s": round(elapsed, 3)})
            # Grade — check the gate line matches expected status
            expected_status = expected.get("status", "PASS")
            observed_status = "PASS" if ": PASS" in gate_line else ("FAIL" if ": FAIL" in gate_line else "MISSING")
            passed = observed_status == expected_status
            grading["scenarios"].append(
                {
                    "id": scen_id,
                    "expected_status": expected_status,
                    "observed_status": observed_status,
                    "observed_gate_line": gate_line,
                    "passed": passed,
                }
            )
            if not passed:
                failures += 1
    # baseline_score = fraction of scenarios passed
    n = len(grading["scenarios"]) or 1
    grading["baseline_score"] = round(1.0 - failures / n, 3)
    grading["pass_rate"] = grading["baseline_score"]
    # Persist
    out_dir = evals_path.parent
    (out_dir / "grading.json").write_text(json.dumps(grading, indent=2) + "\n")
    (out_dir / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")
    # Update last_validated in evals.json
    spec["last_validated"] = grading["run_at"][:10]
    spec["baseline_score"] = grading["baseline_score"]
    evals_path.write_text(json.dumps(spec, indent=2) + "\n")
    return failures, grading


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*", help="evals.json paths to run")
    parser.add_argument("--all", action="store_true", help="run all gate-skill evals.json files under .claude/skills/hydra-gate-*/")
    args = parser.parse_args()
    if args.all:
        skill_root = REPO_ROOT / ".claude" / "skills"
        args.paths = sorted(str(p) for p in skill_root.glob("hydra-gate-*/evals/evals.json"))
    if not args.paths:
        print("No evals.json paths given. Use --all or pass paths explicitly.", file=sys.stderr)
        return 2
    total_failures = 0
    for p in args.paths:
        path = Path(p)
        if not path.exists():
            print(f"  skip {p}: not found", file=sys.stderr)
            continue
        print(f"== {path.parent.parent.name} ==")
        failures, grading = run_one(path)
        total_failures += failures
        n = len(grading.get("scenarios", []))
        print(f"   {n - failures}/{n} scenarios passed  (baseline_score={grading.get('baseline_score', 0)})")
        for s in grading.get("scenarios", []):
            mark = "✓" if s.get("passed") else "✗"
            print(f"     {mark} {s.get('id')}: expected={s.get('expected_status')} observed={s.get('observed_status')}")
    return 0 if total_failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
