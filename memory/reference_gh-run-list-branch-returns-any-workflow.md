---
name: gh-run-list-branch-returns-any-workflow
description: gh run list --branch X --limit 1 returns the newest run of ANY workflow — reading it as the quality verdict mis-reported 4 of 17 apps as green
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T11:51:38.683Z
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---

**`gh run list --repo R --branch development --limit 1` returns the newest run of
*any* workflow** — Release, Sync to Beta, Dependabot, Triage. It is NOT the
quality verdict. Always pass `--workflow "Code Quality"`.

2026-08-11, building the 17-app fleet table, the unfiltered form reported:

| app | unfiltered verdict | actual Code Quality verdict |
|---|---|---|
| nldesign | ✅ success | ❌ failure |
| launchpad | ✅ success | ❌ failure |
| softwarecatalog | ✅ success | ❌ failure |
| decidesk | ✅ success | ❌ failure |
| pipelinq | ❌ `triage / Preflight (PROJECT_TOKEN)` | ❌ Hydra Gates |
| shillinq | (a `release / release` job) | Hydra Gates SUCCESS |
| opencatalogi | a run from **2026-07-26** | 2026-08-11 |

Four apps mis-reported green, and two whose *failing job names* came from an
unrelated workflow — a triage-token preflight read as if it were a quality gate.

**Why:** the branch filter is orthogonal to the workflow filter, and the fleet
repos run 4+ workflows per push. The newest run on the branch is usually
`Release` or `Sync to Beta`, which pass regardless of quality. Same family as
[[e2e-silently-targeted-shared-nextcloud-container]] — a selector that
matches more than you meant, returning a plausible answer for the wrong object.

**How to apply:**
- `gh run list --repo ConductionNL/<app> --branch development --workflow "Code Quality" --limit 1`
- Cross-check the returned `createdAt` against the branch tip. A run days older
  than the last push means the filter selected the wrong thing (opencatalogi
  returned a 16-day-old run).
- Then read **job** conclusions, not the run conclusion — `Quality Report` is a
  pure aggregator and must never be counted as independent debt.

## Companion trap: "ALL N APPLICABLE GATES PASSED" is not a verdict without the COVERAGE line

The same sweep found openregister and decidesk reporting
`RESULT: ALL 24 APPLICABLE GATES PASSED` / `ALL 25` — while every comparable app
ran **57–61 of 64**. The adjacent line is the one that matters:

```
[hydra-gates] COVERAGE: 24 of 64 declared gates reported a result
              (40 not applicable to this repo/diff; 24 of 24 applicable gates ran).
```

`not applicable to this repo/**diff**` — push scope. A green over 24 gates and a
green over 59 gates print nearly the same sentence. **Always quote the COVERAGE
line next to any "ALL PASSED".** See [[fleet-cicd-truthfulness-programme]].

## Two extraction traps in the gate logs themselves

- ⚠️ **`gh run view --job N --log` returned ZERO BYTES** and exited 0, so a grep
  for `FAIL` found nothing and looked like a clean gate log. Use
  `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs` instead. 🔑 the positive
  control (`wc -c`) is what caught it — an empty log greps exactly like a green one.
- ⚠️ `grep -E` with alternation over these logs **hangs on catastrophic
  backtracking** (single lines are megabytes). Use `grep -F`.
- Every `[gate-N] ... FAIL — n` line prints **twice**; non-timestamped
  verdict-shaped lines are workflow *script source* echoed into the log. Filter
  by requiring the `2026-...Z ` prefix, then dedupe.
