#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V.
"""Prove the Newman verdict blocks on the request budget where it should.

Story .github#1197 (decided by Ruben, 27 Dec 2026): the scheduled nightly run
on main must not turn red on `[budget]` assertions alone, because every app's
nightly shares the same slow runners. Pushes, pull requests and manual runs
keep the `newman-budget-blocking` input's setting. A functional failure fails
every run.

The test reads the SHIPPED `Run Newman tests` step of quality.yml: it evaluates
the step's NEWMAN_BUDGET_BLOCKING expression for each event and input value,
then runs the step's own verdict block (from `if [ "$FAIL" -ne 0 ]` to the end)
in bash against Newman JSON exports with only budget failures, and with a
functional failure. So a change to either the expression or the block is tested,
not a copy of it.

--positive-control drops the schedule condition from the expression and
requires the nightly budget-only case to fail.

Usage:  test-newman-budget-nightly.py [--positive-control] [workflow.yml]
"""

import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

STEP = "Run Newman tests"
VERDICT_START = 'if [ "$FAIL" -ne 0 ]; then'


def evaluate(expr, inputs, event):
    """Evaluate the `${{ ... }}` expression for one case, as GitHub would stringify it."""
    body = expr.strip()
    if not (body.startswith("${{") and body.endswith("}}")):
        raise ValueError("NEWMAN_BUDGET_BLOCKING is not an expression: %r" % expr)
    py = body[3:-2].strip()
    py = re.sub(r"'([^']*)'", lambda m: repr(m.group(1)), py)
    py = py.replace("&&", " and ").replace("||", " or ")
    py = re.sub(r"!(?!=)", " not ", py)
    py = re.sub(r"\binputs\.([A-Za-z0-9_-]+)", lambda m: "inputs[%r]" % m.group(1), py)
    py = re.sub(r"\bgithub\.event_name\b", "event", py)
    value = eval(py, {"__builtins__": {}}, {"inputs": inputs, "event": event})  # noqa: S307 - shipped workflow
    return "true" if value is True else "false" if value is False else str(value)


def export(budget, functional):
    """One Newman JSON export with the given failed assertions."""
    assertions = [{"assertion": "[budget] GET /objects under 100 ms", "error": {"message": "slow"}}] * budget
    assertions += [{"assertion": "status is 200", "error": {"message": "got 500"}}] * functional
    return {"run": {"executions": [{"assertions": assertions}], "stats": {}}}


def run_verdict(block, blocking, budget, functional):
    with tempfile.TemporaryDirectory() as tmp:
        exports = os.path.join(tmp, "newman-json")
        os.makedirs(exports)
        with open(os.path.join(exports, "1.json"), "w", encoding="utf-8") as fh:
            json.dump(export(budget, functional), fh)
        summary = os.path.join(tmp, "summary.md")
        env = dict(os.environ, RUNNER_TEMP=tmp, NEWMAN_BUDGET_BLOCKING=blocking, GITHUB_STEP_SUMMARY=summary)
        script = "FAIL=1\nRAN=1\nNOT_RUN=0\n" + block
        proc = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True, timeout=60)
        text = open(summary, encoding="utf-8").read() if os.path.exists(summary) else ""
        return proc.returncode, proc.stdout + proc.stderr, text


def main(argv):
    positive = "--positive-control" in argv
    paths = [a for a in argv if not a.startswith("--")]
    path = paths[0] if paths else ".github/workflows/quality.yml"
    doc = yaml.safe_load(open(path, encoding="utf-8"))
    step = None
    for job in doc["jobs"].values():
        for s in job.get("steps") or []:
            if s.get("name") == STEP:
                step = s
    if step is None:
        print("FAIL: no step named %r" % STEP)
        return 1
    expr = (step.get("env") or {}).get("NEWMAN_BUDGET_BLOCKING")
    if not expr:
        print("FAIL: the step does not set NEWMAN_BUDGET_BLOCKING")
        return 1
    if positive:
        expr = expr.replace(" && github.event_name != 'schedule'", "")
    run = step["run"]
    if run.count(VERDICT_START) != 1:
        print("FAIL: the verdict block (%r) is not in the step exactly once" % VERDICT_START)
        return 1
    block = run[run.index(VERDICT_START):]

    errors = []
    # (event, input, budget failures, functional failures, want job to fail)
    cases = [
        ("schedule", True, 3, 0, False),
        ("schedule", False, 3, 0, False),
        ("schedule", True, 3, 1, True),
        ("schedule", True, 0, 1, True),
        ("push", True, 3, 0, True),
        ("pull_request", True, 3, 0, True),
        ("workflow_dispatch", True, 3, 0, True),
        ("push", False, 3, 0, False),
        ("pull_request", False, 3, 1, True),
    ]
    for event, value, budget, functional, want_fail in cases:
        blocking = evaluate(expr, {"newman-budget-blocking": value}, event)
        code, log, summary = run_verdict(block, blocking, budget, functional)
        label = "%s, input %s, %d budget / %d functional" % (event, value, budget, functional)
        if (code != 0) != want_fail:
            errors.append("%s: job %s, want %s" % (label, "fails" if code else "passes", "fail" if want_fail else "pass"))
        if budget and "[budget] assertion" not in log:
            errors.append("%s: the log does not report the budget failures" % label)
        if budget and "[budget] assertions | %d" % budget not in summary:
            errors.append("%s: the step summary does not count the budget failures" % label)
        print("  %s  %s -> %s" % ("PASS" if not errors or not errors[-1].startswith(label) else "FAIL",
                                  label, "fails" if code else "passes"))

    if positive:
        if errors:
            print("positive control: OK, the test catches a nightly that blocks on the budget")
            return 0
        print("positive control: FAIL, the test passed without the schedule condition")
        return 1
    if errors:
        for e in errors:
            print("::error::" + e)
        return 1
    print("OK: %d cases; the nightly run warns on budget-only failures, every other run keeps the input, "
          "and a functional failure fails every run." % len(cases))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
