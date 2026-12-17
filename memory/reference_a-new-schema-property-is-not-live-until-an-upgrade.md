---
name: a-new-schema-property-is-not-live-until-an-upgrade
description: Adding a property to a register JSON changes nothing on a running instance; the import runs in a repair step at `occ upgrade`, so a filter on that property silently returns zero rows
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

The dossiq contact-moments change added `contactmoment.case` and a widget filtering `{"case": "@objectId"}`. All local checks were green and the tab rendered, but three e2e tests failed with zero rows. The object saved fine with `case` set; the filter just never matched.

The live schema was still **1.1.0 without the property** while the file said 1.2.0. `?case=<uuid>` returned 0, `?_filters[case]=<uuid>` and `?relatedCases=<uuid>` both returned 1: OpenRegister only honours a bare property filter for a property the STORED schema knows. The stored schema is written by the app's `InitializeSettings` repair step, which runs at `occ upgrade` and nowhere else, and an upgrade only happens when `appinfo/info.xml` `<version>` differs from `oc_appconfig`'s `installed_version`. A merge into a mounted dev checkout changes neither.

**How to apply.** After merging any register change, make the instance current before believing an e2e: `occ config:app:set <app> installed_version --value=<lower>` then `occ upgrade` (check `appstoreenabled` is false first, or the upgrade re-fetches the app and deletes `src/`). Then confirm with `select slug, version, (properties::jsonb ? '<prop>') from oc_openregister_schemas`. Related: [[occ-upgrade-is-the-only-thing-that-runs-a-repair-step]], [[occ-upgrade-refetches-the-app-and-deletes-src]].
