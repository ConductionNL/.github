---
name: parallel-nextcloud-vue-prs-conflict-on-changelog-and-the-shared-e2e-harness
description: "Parallel nextcloud-vue library lanes kept re-conflicting because every PR wrote CHANGELOG.md and added a block to the same e2e harness file; dropping CHANGELOG entries and giving each lane its own test page stopped the loop."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Screens round 6 (10 to 17 Oct 2026), five to seven library lanes each opening small nextcloud-vue PRs through a merge queue. Every merge left the waiting PRs CONFLICTING: first on CHANGELOG.md (every PR edited the same lines), later on the shared Playwright harness (App.vue component list / harness page) that every widget PR extended. Each merge cost every other lane a "merge development in" round and a fresh CI run.
What stopped it:
- No CHANGELOG.md entries in nextcloud-vue PRs (no check requires them; written into ABSTRACT.md). Send back any PR that adds one.
- Each lane gets its own e2e test page instead of extending the shared harness file (L5, then L4, did this and left the conflict loop).
- When several PRs already conflict on the same file, build one merge train instead of re-merging each ([[land-many-prs-with-a-merge-train]]), and pause the merge queue until the train lands.
- Telling lanes "wait for my merged before reporting the next PR" does not work: a lane cannot sit waiting, it ends its turn. Let it stack branches and report the top one.
**How to apply:** put these three rules in every nextcloud-vue lane brief before the first PR is opened.

Related: [[land-many-prs-with-a-merge-train]] [[reserved-schema-numbers-go-stale-with-parallel-lanes]] [[screens-board-look-round6]]
