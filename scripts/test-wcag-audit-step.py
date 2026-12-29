#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V.
"""Prove the `wcag-audit-command` steps of quality.yml run when they should.

The input runs an app's own WCAG 2.1 AA audit inside the Playwright job and
uploads its report as the artefact `wcag-audit-report` (decidiq change
platform-accessibility-audit-report, task 5). Its acceptance criteria:

  * a caller without the input: nothing changes (both steps skipped);
  * a caller with the input on a release build (a published release, whose
    ref is the tag; not a push to main, which no longer runs the release
    tier, and not a manual dispatch, see the step's comment): the artefact
    holds tests/axe/report.json and docs/compliance/wcag-2.1-aa-audit.md;
  * the audit step can be true for a `release` event, the event that carries
    the release tier (.github#1330: it could not run on any event);
  * a release build without a report says so: the step after the upload
    warns, for every ref, when the audit was skipped or left a file missing.
  * the command exits non-zero: the artefact is still uploaded and the step
    reports the failure.

The `if:` expressions are read from the SHIPPED workflow and evaluated for each
case with a small evaluator for the operators they use, so a change to a guard
is tested, not a copy of it.

--positive-control breaks the guards on purpose and requires the suite to fail:
it drops the `!cancelled()` from the upload guard (the default `success()`
applies then) and points the audit step at refs/heads/main instead of a tag,
so a `release` event can no longer run it.

Usage:  test-wcag-audit-step.py [--positive-control] [workflow.yml]
"""

import re
import sys

import yaml

RUN = "Run the app's WCAG audit"
UPLOAD = "Upload the WCAG audit report"
WARN = "Say when the WCAG audit left no report"
TAG_GUARD = "startsWith(github.ref, 'refs/tags/')"
FILES = (
    "tests/axe/report.json",
    "docs/compliance/wcag-2.1-aa-audit.md",
)


def evaluate(expr, ctx, prior_failed):
    """Evaluate a GitHub Actions `if:` expression for one case.

    Supports what the two guards use: `inputs.x`, `matrix.x`, `github.x`,
    string literals, `==`, `!=`, `&&`, `||`, `!`, parentheses, `startsWith()`
    and `cancelled()`. A guard with no status function gets GitHub's implicit
    `success() &&`.
    """
    body = expr.strip()
    if body.startswith("${{") and body.endswith("}}"):
        body = body[3:-2].strip()
    has_status = re.search(r"\b(cancelled|always|success|failure)\(\)", body)
    py = body
    py = re.sub(r"'([^']*)'", lambda m: repr(m.group(1)), py)
    py = py.replace("&&", " and ").replace("||", " or ")
    py = re.sub(r"!(?!=)", " not ", py)
    py = re.sub(r"\b(inputs|matrix|github)\.([A-Za-z0-9_-]+)",
                lambda m: "ctx[%r][%r]" % (m.group(1), m.group(2)), py)
    py = py.replace("startsWith(", "starts_with(")
    scope = {
        "ctx": ctx,
        "starts_with": lambda s, p: str(s).startswith(p),
        "cancelled": lambda: False,
        "always": lambda: True,
        "success": lambda: not prior_failed,
        "failure": lambda: prior_failed,
    }
    result = bool(eval(py, {"__builtins__": {}}, scope))  # noqa: S307 - input is the shipped workflow
    if not has_status:
        result = result and not prior_failed
    return result


def case(command, ref, event, shard=1):
    return {
        "inputs": {"wcag-audit-command": command, "app-name": "decidiq"},
        "matrix": {"shard": shard},
        "github": {"ref": ref, "event_name": event},
    }


def main(argv):
    positive = "--positive-control" in argv
    paths = [a for a in argv if not a.startswith("--")]
    path = paths[0] if paths else ".github/workflows/quality.yml"
    doc = yaml.safe_load(open(path))
    on = doc.get("on", doc.get(True))
    inputs = on["workflow_call"]["inputs"]
    errors = []

    spec = inputs.get("wcag-audit-command")
    if spec is None:
        print("FAIL: input wcag-audit-command is not declared")
        return 1
    if spec.get("type") != "string" or spec.get("default") != "" or spec.get("required"):
        errors.append("wcag-audit-command must be an optional string defaulting to empty")

    steps = {s.get("name"): s for s in doc["jobs"]["playwright"]["steps"]}
    run, upload = steps.get(RUN), steps.get(UPLOAD)
    if run is None or upload is None:
        print("FAIL: the playwright job lacks the steps %r and %r" % (RUN, UPLOAD))
        return 1
    names = list(steps)
    if names.index(UPLOAD) != names.index(RUN) + 1:
        errors.append("the upload must directly follow the audit step")
    if "${WCAG_AUDIT_COMMAND}" not in run.get("run", "") or \
            run.get("env", {}).get("WCAG_AUDIT_COMMAND") != "${{ inputs.wcag-audit-command }}":
        errors.append("the command must reach the shell through the env, not be inlined into run:")
    w = upload.get("with", {})
    if w.get("name") != "wcag-audit-report":
        errors.append("the artefact must be named wcag-audit-report")
    for f in FILES:
        if f not in w.get("path", ""):
            errors.append("the artefact must hold %s" % f)
    if w.get("if-no-files-found") == "error":
        errors.append("a failed scan may leave no file; the upload must not error on that")

    upload_if = upload["if"]
    run_if = run["if"]
    if positive:
        upload_if = upload_if.replace("!cancelled() && ", "")
        run_if = run_if.replace(TAG_GUARD, "github.ref == 'refs/heads/main'")

    cases = [
        ("no input, tag", case("", "refs/tags/v1.0.0", "push"), False, False, False),
        ("no input, main", case("", "refs/heads/main", "push"), False, False, False),
        ("input, pull request", case("npm run a11y:audit", "refs/pull/1/merge", "pull_request"), False, False, False),
        ("input, development push", case("npm run a11y:audit", "refs/heads/development", "push"), False, False, False),
        ("input, tag", case("npm run a11y:audit", "refs/tags/v1.0.0", "push"), False, True, True),
        ("input, main push", case("npm run a11y:audit", "refs/heads/main", "push"), False, False, False),
        ("input, published release", case("npm run a11y:audit", "refs/tags/v1.2.0-dev.5", "release"), False, True, True),
        ("input, full-scope pull request", case("npm run a11y:audit", "refs/pull/7/merge", "pull_request"), False, False, False),
        ("input, dispatch", case("npm run a11y:audit", "refs/heads/development", "workflow_dispatch"), False, False, False),
        ("input, tag, shard 2", case("npm run a11y:audit", "refs/tags/v1.0.0", "push", 2), False, False, False),
        # An earlier step (the e2e suite) failed: the audit still runs.
        ("input, tag, suite red", case("npm run a11y:audit", "refs/tags/v1.0.0", "push"), True, True, True),
    ]
    for label, ctx, earlier_failed, want_run, want_upload in cases:
        got_run = evaluate(run_if, ctx, earlier_failed)
        # The upload sees the audit step's own outcome as well.
        got_upload = evaluate(upload_if, ctx, earlier_failed)
        if got_run != want_run:
            errors.append("%s: audit step runs=%s, want %s" % (label, got_run, want_run))
        if got_upload != want_upload:
            errors.append("%s: upload runs=%s, want %s" % (label, got_upload, want_upload))

    # The command exits non-zero: the upload must still run.
    warn = steps.get(WARN)
    if warn is None:
        errors.append("the playwright job lacks the step %r" % WARN)
    else:
        if names.index(WARN) != names.index(UPLOAD) + 1:
            errors.append("the no-report warning must directly follow the upload")
        if "refs/" in warn.get("if", ""):
            errors.append("the no-report warning must not depend on the ref, or a skipped audit stays silent")
        if warn.get("env", {}).get("OUTCOME") != "${{ steps.wcag-audit.outcome }}":
            errors.append("the no-report warning must read the audit step's outcome")
        if "::warning::" not in warn.get("run", "") or "GITHUB_STEP_SUMMARY" not in warn.get("run", ""):
            errors.append("the no-report warning must write a ::warning:: and the step summary")
        for ref, event in (("refs/heads/main", "push"), ("refs/tags/v1.0.0", "release")):
            if not evaluate(warn["if"], case("npm run a11y:audit", ref, event), True):
                errors.append("the no-report warning is skipped on %s %s" % (event, ref))
        if evaluate(warn["if"], case("", "refs/tags/v1.0.0", "release"), False):
            errors.append("the no-report warning runs for a caller without the input")

    failed = evaluate(upload_if, case("npm run a11y:audit", "refs/tags/v1.0.0", "push"), True)
    if not failed:
        errors.append("command failed: the upload is skipped, so the report of a red run is lost")

    if positive:
        if errors:
            print("positive control OK: the broken guards make the suite fail:")
            for e in errors:
                print("  " + e)
            return 0
        print("FAIL: the positive control did not make the suite fail")
        return 1
    if errors:
        for e in errors:
            print("FAIL: " + e)
        return 1
    print("OK: wcag-audit-command steps run on a published release, upload on a red audit and warn without a report")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
