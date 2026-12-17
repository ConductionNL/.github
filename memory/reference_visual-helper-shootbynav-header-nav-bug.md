---
name: visual-helper-shootbynav-header-nav-bug
description: "GAP-5 _visual-helpers.ts shootByNav matches NC's top header app-menu (first <nav>) instead of the app sidebar → silently shoots the app root; fixed in petstore, fleet copies still broken"
metadata:
  node_type: memory
  type: reference
  originSessionId: 959611e3-074d-4242-a898-a33264dceec5
  hub: hub_tests-e2e-playwright
  visibility: public
---

2026-06-12: the GAP-5 visual-regression helper `tests/e2e/visual/_visual-helpers.ts` (copied verbatim into each app) has a latent bug in `shootByNav`: selector `'[id^="app-navigation"], .app-navigation, nav'` + `.first()` resolves to Nextcloud's TOP HEADER app-menu (the first `<nav>` in the DOM), which never contains the app's nav labels, so the link lookup fails and the helper's "fall back to a shot of wherever we land" produces a byte-identical copy of the app-root shot. Symptom: two baselines in `*-snapshots/` with the same md5.

**Fix (petstore PR #4, commit 20971a1):** prefer `#app-navigation-vue, [id^="app-navigation"], .app-navigation` and only fall back to bare `nav` when no sidebar is visible.

**Follow-up:** propagate to every app's copy of `_visual-helpers.ts` (all GAP-5 rollout apps); regenerate any baseline pairs that are byte-identical (md5-compare the snapshot dirs to find silently-wrong ones).

Related: [[coverage-enforcement-and-racing-prs]]
