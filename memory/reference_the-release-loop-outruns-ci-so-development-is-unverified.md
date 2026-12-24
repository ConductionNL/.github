---
name: the-release-loop-outruns-ci-so-development-is-unverified
description: "69% of fleet development push runs are CANCELLED — release merges arrive every 8–12 min while Code Quality takes 14–23, so most commits never get a verdict."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-20T21:09:09.977Z
  hub: hub_ci-run-state
  visibility: public
---

# THE RELEASE LOOP OUTRUNS CI — 69% OF `development` RUNS ARE CANCELLED

Measured 2026-08-20 over the last ≤15 **completed** `Code Quality` push runs per
app on `development` (18 apps):

```
runs=200   cancelled=139 (69%)   success=55   failure=6
```

Worst: opencatalogi 12/13, decidesk 12/13, softwarecatalog / larpingapp /
zaakafhandelapp / procest / pipelinq 10/11, docudesk & scholiq 9/10, hermiq 8/9.
Best: **nldesign 1/14** and launchpad 2/15 — the apps not in the release loop.

Tracking issue: **ConductionNL/.github#526**.

## Mechanism — read, not inferred

```yaml
concurrency:
  group: quality-${{ github.ref }}
  cancel-in-progress: true
```

Keyed on the **branch**, so any new push to `development` cancels the in-flight
run. That rule is CORRECT — once commit N+1 exists, verifying N matters less.

The defect is **cadence**:

- an automated release cycle pushes `chore(release): …-unstable.<ts> [skip ci]`
  then merges a `release/vX` PR — **every 8–12 minutes**, on many repos at once;
- a `Code Quality` run takes **14–23 minutes** (30–42 jobs, PHPUnit matrix,
  Playwright).

Run time > interval ⇒ even the newest commit's run is cancelled. The branch only
converges during a lull, which is exactly what the 55 successes are.

## 🔑 The lesson

**A cancelled run is not a failure — but it is not a pass either. It is NO
VERDICT, and it renders identically to "nothing wrong" in any summary that
counts failures.** Two thirds of what lands on `development` is unverified.

This generalises a note I had recorded as app-specific
([[scholiq-development-push-runs-are-always-cancelled]]): it was never about
scholiq, it is the fleet's merge cadence.

⚠️ **It also defeats the drift sweep** ([[fleet-gate-drift-routine]], #523): a
`workflow_dispatch` run on `development` shares the
`quality-refs/heads/development` group, so a Friday sweep would be cancelled by
the next release merge. Provisioning `FLEET_DISPATCH_TOKEN` is necessary but
**not sufficient** — pair it with a group keyed by event:
`group: quality-${{ github.ref }}-${{ github.event_name }}`.

## When measuring fleet health

Count **three** outcomes, never two. `[cancelled]` must be reported separately
and loudly; folding it into "not failed" is how 139 missing verdicts read as
green. See [[in-progress-is-not-green]] for the same error in the time domain.
