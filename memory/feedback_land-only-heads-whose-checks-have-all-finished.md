---
name: land-only-heads-whose-checks-have-all-finished
description: "A READY mark on a head whose PHPUnit pgsql cell (coverage guard) or Newman is still running is not landable; both finish last and both caught defects after early landings (Oct 2026)"
metadata:
  type: feedback
  node_type: memory
  hub: hub_ci-run-state
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- 3 Oct 2026, integriq #2469 landed with gates pending; the coverage guard then failed by 0.18% and the tests came in separately (#2472).
- 4 Oct 2026, openregister #4298: a later PR's Newman run found a delete defect in it; the fix needed #4305.

**Why:** the pgsql PHPUnit cell carries the coverage guard and Newman is the only integration run; both finish last.
**How to apply:** land only when every check has finished, with Frontend Build and the pgsql cell green and the reds equal to the repo's inherited set. A lower PR in a stack is proven only once the PR above it has run Newman.

Related: [[a-commit-pushed-to-an-already-merged-pr-branch-lands-nowhere]]
