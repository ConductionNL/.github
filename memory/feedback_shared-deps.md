---
name: shared-deps
description: apexcharts/vue-apexcharts should come from @conduction/nextcloud-vue, not direct app deps; fortawesome is NOT in nextcloud-vue
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

`vue-apexcharts` and `apexcharts` are included in `@conduction/nextcloud-vue` — apps should NOT have them as direct dependencies. Remove from app package.json and rely on the shared package.

`@fortawesome/*` packages are NOT in `@conduction/nextcloud-vue` — apps that use FontAwesome icons still need these as direct deps. The `@fortawesome/free-solid-svg-icons` has a compound SPDX `(CC-BY-4.0 AND MIT)` that license checkers can't parse — needs `.license-overrides.json`.

**Why:** User flagged that we keep adding license overrides for apexcharts when the real fix is removing the redundant dependency.

**How to apply:** When fixing npm license issues, first check if the package is already in `@conduction/nextcloud-vue` before adding an override.
