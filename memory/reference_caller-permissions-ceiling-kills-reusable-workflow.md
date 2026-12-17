---
name: caller-permissions-ceiling-kills-reusable-workflow
description: "A `permissions:` block on a workflow that CALLS a reusable workflow is a ceiling, not a request — too narrow and the run dies at startup with ZERO jobs, so the PR reads as green."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-08-03T12:39:31.230Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

**A caller's `permissions:` block caps what the CALLED reusable workflow may
hold.** If any job inside `ConductionNL/.github/.github/workflows/quality.yml`
declares a permission the caller omitted, GitHub rejects the whole run at
**startup**.

🔑🔥 **A startup failure produces ZERO jobs, so `gh pr checks` lists NOTHING for
that workflow and the PR reads as green.** A dead gate and a passing gate are
indistinguishable from the outside — same as
[[fleet-ci-dead-two-months-wrong-org-ref]], different cause.

2026-08-03, hermiq: a "least privilege" commit set `contents: read`. That
silently disabled the ENTIRE quality pipeline — phpcs, PHPUnit ×6 matrix legs,
psalm, phpstan, phpmd, eslint — on every branch **including development**, and
nothing went red. 9 phpcs errors reached `development` in the window. My own PR
showed 5 passing checks and looked fine.

**The shared pipeline needs `contents: write` + `actions: write`** because
several jobs COMMIT BACK: `update-baseline` (coverage baseline),
`features-extract` (features.json), `journeydoc-capture` (also `actions: write`),
plus `enable-sbom: true` commits the SBOM.

```yaml
permissions:
  contents: write
  actions: write
  issues: write
  pull-requests: write
```

🔑 **Detection:** `gh run list --workflow "Code Quality"` shows
`conclusion: startup_failure`. It never appears in `gh pr checks`.

🔑🔥 **Verification after any permissions change: assert the run PRODUCES JOBS,
not that it stopped failing.**
`gh api repos/<org>/<repo>/actions/runs/<id>/jobs --jq '.total_count'` must be
non-zero. Healthy hermiq = **29 jobs**. Compare job COUNT across the suspect
commit — 29 → 0 is the whole diagnosis.

Related: [[hydra-gate-runner-set-u-abort-reads-as-green]].
