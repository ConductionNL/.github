---
name: e2e-suites-that-never-run-in-ci-rot-silently
description: "thematiq's Playwright job is SKIPPED on push to development, so its 508-test suite rotted (about 2/3 red on the first live run, 24 Nov 2026): restricted token sets 403 without a licence confirmation, admin panels hidden behind #hash, a CSS check missing core's paint. launchpad's suite is 2,421 tests, about 13 h serial on :8076."
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-e2e-playwright
  visibility: public
---

Found 24 Nov 2026 by the done-lane live pass (thematiq, launchpad on http://localhost:8076).

1. **A suite CI never runs is not green, it is unmeasured.** thematiq's `Code Quality` run on development shows `E2E Tests (Playwright) skipped`. The first live run of 508 tests failed roughly two in three.
2. **Three causes covered most of thematiq's reds:**
   - restricted token sets (amsterdam, rijkshuisstijl, vng, utrecht...) answer `403 restricted_set_not_confirmed` until an admin confirms the licence. Fixed in thematiq #2007: global setup confirms the unconfirmed ones and teardown withdraws exactly those.
   - the admin page shows one panel at a time (`section[data-thematiq-panel]`, opened by `#hash`); a spec that goes to `/settings/admin/theming` and looks for a panel's anchor finds it hidden. Open `#email`, `#fonts`, `#log`, `#gallery`, `#groups`, `#brands`, `#own-sets`, `#contrast` first (#2006).
   - `tests/css/check-action-colour-unset.mjs` renders sets without Nextcloud's own CSS; since #1344 thematiq only sets variables, so it needs a core-paint sheet (#2003).
3. **launchpad: 2,421 tests in 261 files, about 3 per minute serial on :8076 under load**, so a full run is a night, not an hour. Plan a subset (the changes' own specs) or shards.
4. Symfony `linkToRoute` drops a trailing default parameter: launchpad's `/admin/{tab}` with default `general` links to `/apps/launchpad/admin` (#1841 tests accept both).

**How to apply:** before a live pass, read the app's last CI run for a skipped e2e job; budget the run time from the test count; fix by cause, not by test.

Related: [[launchpad-demo-stack-8076-measuring-traps]]
