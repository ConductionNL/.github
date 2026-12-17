---
name: hydra-gates-validate-manifests-against-their-own-schema-copy
description: "Gates 22 and 53 validate an app manifest against the copy of app-manifest-v2.schema.json vendored in hydra-gates, not the app's installed nextcloud-vue; a library schema change without a version bump leaves that copy stale and turns every adopter red"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

2026-10-05: pipelinq#2149 switched its Modules page to the new typed `links` page from nextcloud-vue 2.61.0 and gate-53 went red: `/pages/96/type: must be equal to one of the allowed values`. The gate builds the effective manifest with the builder vendored in hydra-gates and checks it with `scripts/lib/check_manifest.js`, which reads `../schemas/` next to itself. That copy had no `links` type. Both schema files said version 2.42.0: the library had added a page type without bumping the schema's version, so the automatic schema-sync bot (ConductionNL/.github#816) could not see a change to refresh.

Resolution: copy the library's schema onto the sync PR, then validate every fleet app's development manifest under the old and the new copy before merging (19 apps: no app that passed under the old one failed under the new one; controls: the pipelinq PR fails old and passes new, a bogus page type fails both, a synthetic banner proves the stricter new rule bites). Afterwards nextcloud-vue got a hash ledger (`tests/schemas/app-manifest-v2.schema.hashes.json`, `npm run update:manifest-schema-hash`) that fails when the schema content changes without a new version.

**How to apply:** a gate-22/53 enum or property error right after adopting a new library feature is the stale vendored copy, not the app; fix it in .github, validated against the whole fleet. When editing the library schema, bump its version.

Related: [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]] [[a-new-manifest-page-type-must-land-in-three-places]]

Addendum (harvest 2026-10-26, session a2e60d1a): the vendored schema in ConductionNL/.github is refreshed by the workflow `hydra-gates-schema-sync.yml` ("Vendored manifest schema sync", id 362146180), which runs weekly on Mondays and can be dispatched by hand (`gh workflow run`). Between runs every app that adopts a new manifest key fails gates 22/53 (seen 2026-10-07 for `setup.steps[].loadAction`, 2026-10-08 for `views`, 2026-10-16 when the copy was five minors behind and dossiq went from 1 to 43 violations). Dispatch the sync, then check the sync PR only adds (validate all fleet manifests old vs new, plus a reverse-direction control) before merging. Apps also vendor their own `tests/schemas/app-manifest-v2.schema.json`; re-copy it from the installed nextcloud-vue after every bump or `check:manifest` / `validateManifestLag.spec.js` fail.

**11 Oct 2026 recurrence (dossiq #3504, #3602):** gate-22/53 failed on ONE root key, `look` ("/: must NOT have additional properties"), because the vendored hydra schema was 2.53.0; later 48 violations on `filter.assignedGroup: "@myGroups"` because the vendored copy was 2.72.0 and its sentinel-token pattern lacks `myGroups` (nextcloud-vue has accepted it since 2.74.0, #1424). development's own push run failed the same gates. The app-side proof: run the gate's own `check_manifest.js` from ConductionNL/.github main against the schema CI uses, and against nextcloud-vue's installed schema (0 errors). The fix is re-vendoring `hydra-gates/scripts/schemas/app-manifest-v2.schema.json` in ConductionNL/.github (as .github #833 did for 2.72.0), not weakening the manifest. Also: the ADR-112/114 chrome gate (`check_app_chrome.js`) wants Documentation, Store and Features in the footer (order 90, 92, 100) and Reports and Flows in the settings foldout; an agent that followed the stale vendored gate put Reports in the footer and got two findings (portaliq #1459).
