---
name: nextcloud-vue-reaches-npm-10-to-16-minutes-after-the-main-merge
description: "A nextcloud-vue promotion to main reaches npm about 10 to 16 minutes after the merge; the publish happens in the 'Push on main' run, not the 'Release' run, so a finished Release run with no new npm version is not stuck."
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Measured on batches 4 to 6, 17 Oct 2026: batch 4 merged to main 06:42 UTC, Release run finished, npm still old because "Push on main" was still running; batch 5 visible on npm 10 min after the merge; batch 6 published as 2.96.0 at 09:53 UTC, but `npm view` lagged a few minutes more (16 min total).
**How to apply:** after a promotion, arm an `npm view @conduction/nextcloud-vue version` watch and only investigate after about 20 minutes; read the "Push on main" run first, then the Release log. Have the app bump PR ready so it lands the moment the version shows.

Related: [[nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases]] [[release-promotions-merge-on-tree-identity]]
