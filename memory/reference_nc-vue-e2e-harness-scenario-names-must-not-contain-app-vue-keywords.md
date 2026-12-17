---
name: nc-vue-e2e-harness-scenario-names-must-not-contain-app-vue-keywords
description: "nextcloud-vue's e2e/harness/App.vue picks a harness with `search.includes('dash')` style checks, so a scenario named dash... or ...canvas... opens the wrong harness and the e2e fails for the wrong reason."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

In the Oct 2026 lanes two e2e runs failed because the scenario query name contained `dash` (opened dashboard-layout harness) or `canvas` (a different one). One was renamed `?l7=list-card-header`. Also, a harness page with `objects` + register still self-fetched because `objectsProvided` reads Vue 2's `$options.propsData`, so the slug was empty; mount it like a manifest page.
**How to apply:** use the per-lane harness page (`?l4=`, `?l7=`, `?l8=`, scenarios as files under e2e/harness/lN/) and avoid substrings that App.vue tests with `includes`; on a surprising e2e failure, check which harness actually mounted.
