---
name: a-new-manifest-page-type-must-land-in-three-places
description: "A new app-manifest page type needs the nc-vue schema, the nc-vue component map AND hydra-gates' own canonical schema; fixing one leaves gate-22 failing apps for conforming to the standard."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

ADR-112's `type: "reports"` was added to `@conduction/nextcloud-vue` — schema
enum, `CnReportsPage`, and `defaultPageTypes` — and released as 2.28.0. dossiq
bumped to it and `npm run check:manifest` passed. **gate-22 still failed the PR.**

gate-22 deliberately does NOT use the app's schema. It validates against
`hydra-gates/scripts/schemas/app-manifest-v2.schema.json`, vendored in
`ConductionNL/.github`, precisely so an app cannot turn the gate green by
shipping a weaker checker. The cost is that a new type must land there too.

So the app conformed to the standard and the gate failed it for that. The file
header already records the identical episode for `type: "roadmap"`.

🔑 **A new page type has THREE homes, and they are in two repos:**
1. `nextcloud-vue` `src/schemas/app-manifest-v2.schema.json` — the app's own `check:manifest`
2. `nextcloud-vue` `src/components/CnPageRenderer/pageTypes.js` + the component — the runtime
3. `.github` `hydra-gates/scripts/schemas/app-manifest-v2.schema.json` — gate-22 and gate-53

🔑 **The app's green is not the fleet's green.** `check:manifest` passing means
only that the app's *pinned* nc-vue accepts it.
🔑 Verify a schema fix by running the checker against a real manifest before and
after; the before-failure is what proves the enum was the only thing missing.
⚠️ A published version number is not evidence — unpack the tarball and grep
`dist/`, not just `src/` →
[[a-newer-version-number-is-not-evidence-the-fix-is-in-it]].

Related: [[fixing-one-instance-of-a-defect-class]], [[hub_blast-radius]].
