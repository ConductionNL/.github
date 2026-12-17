---
name: a-stale-vendored-gate-package-invents-failures-and-hides-one
description: "An app's vendored conduction/hydra-gates older than CI's fails gates that pass in CI and omits gates CI runs, so you chase failures that do not exist while the real one is unrunnable locally."
metadata:
  node_type: memory
  type: reference
  originSessionId: 7f52edaa-f610-4493-8e8f-48057a1330dd
  modified: 2026-09-03T12:12:33.455Z
  hub: hub_ci-stale-world
  visibility: public
---

Cost most of an afternoon on pipelinq 2026-09-03. The vendored package was
**v1.10.0**; CI ran newer. The local run therefore reported:

| gate | local | CI | truth |
|---|---|---|---|
| gate-22 manifest-validation | FAIL, 2 violations | PASS | stale schema rejecting `type: reports` / `type: flow`, both live on development |
| gate-53 effective-manifest-crossref | FAIL, same 2 | PASS | same stale schema |
| gate-55 detail-page-discipline | FAIL, 13 | PASS | v1.10 predates container widgets and read every `tabs` child as unplaced |
| gate-102 manifest-l10n-coverage | **absent** | FAIL | the ONE real failure, and it could not be run locally at all |

🔑 **The asymmetry is the danger.** A stale package invents failures you can
dismiss with effort, and silently omits the gate you actually broke. I derived
gate-102's 10 missing `nl.json` keys BY HAND because the checker did not exist
in my copy.

🔑 **Fix before diagnosing:** `composer update conduction/hydra-gates`, then
re-run. v1.11.0 turned "3 failing gates" into `ALL 79 APPLICABLE GATES GREEN`.

⚠️ **Even current is not enough.** gate-107 app-chrome landed on `.github`
**main** mid-session and ran in CI while neither v1.11.0 nor my 30-minute-old
`.github` clone had it — see [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]].
To run exactly what CI runs, `git fetch` a `.github` clone at main and invoke
`hydra-gates/scripts/run-hydra-gates.sh` from there.

🔑 **Before believing any gate verdict, confirm the two agree.** The runner
prints a COVERAGE line naming the gates it ran; a local run naming FEWER gates
than CI's is not a pass, it is an unfinished measurement.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[diff-scoped-gates-opened-19-of-77]].
