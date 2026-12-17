---
name: a-required-check-can-stay-unposted-while-its-workflow-run-is-green
description: "On nextcloud-vue a required context 'quality / Quality Report' was never posted to the PR even though its Code Quality run was marked successful; the merge stays refused until the workflow is re-run."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

nextcloud-vue development requires three contexts: "quality / Quality Report", "Playwright (e2e)" and "Dist sideEffects (tree-shaking)". Admin rights do not skip them (ruleset).
1 Nov 2026, PR #2028 (batch 24u1): the Code Quality workflow finished green, but the merge was refused and GitHub said the required "quality / Quality Report" check had never been posted. Re-running the Code Quality workflow posted it, and the merge went through.
**How to apply:** when a merge is refused for a required check that "passed", compare the PR's check contexts with the required names; if the context is missing, re-run the workflow instead of waiting on it.

Related: [[a-reusable-workflows-check-context-is-prefixed-by-the-caller]] [[a-queued-check-is-absent-from-the-pr-rollup]]
