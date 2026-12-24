---
name: a-merge-into-nc-vue-development-restarts-the-running-promotion-ci
description: "Every merge into nextcloud-vue development while a development-to-beta promotion PR is running its full CI restarts that CI, so promotions finish only when other sessions hold their nc-vue merges, and windows take new nc-vue work from a local pack instead."
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2 Nov 2026: the 24u5 promotion (#2044, about 65 checks, much of it queued on GitHub runners) restarted after #2042 and again after SIG's #2046 merged into development; each restart cost hours.
**How to apply:**
- While a promotion's CI runs, ask the other sessions (SIG) to hold nextcloud-vue development merges and approve their PRs to merge after it; hold your own spec-only PRs too.
- To get new nc-vue fixes onto :8080 meanwhile, have the integrator build a package file (pack-ncv-dev.sh) that the window builds against, and merge into development after the promotion.
- Merge the PR into development, then promote, then tell the others development is open again.

Related: [[nextcloud-vue-uses-beta-branch]] [[local-verify-then-admin-merge-when-ci-is-bottlenecked]]
