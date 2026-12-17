---
name: a-coverage-guard-on-a-branch-behind-development-counts-the-drift
description: "The new-statement coverage guard in the PHPUnit pgsql cell measures against the merge base, so a branch behind development is charged for development's own new code; merge development first"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-scope-and-baselines
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

learniq #1843 (8 Oct 2026): all tests passed but the coverage guard failed twice. The PR had 122 new statements; because the branch was behind, the guard counted 569. After merging `development` into the branch the same guard passed with no other change.

**How to apply:** before adding tests for a coverage-guard red, check whether the branch is behind and merge development first; only then treat the uncovered count as the PR's own.

Related: [[the-coverage-guard-judges-changed-files-against-a-100-percent-base]]
