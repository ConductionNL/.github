---
name: swc-sbom-stale-config-and-magic-drop-and-e2e-gotchas
description: "SBOM #385 live-e2e — 2 green-but-dead defects (stale voorzieningen_config, provenance on wrong schema→magic mapper drops it) + 4 softwarecatalog e2e-harness gotchas"
metadata:
  node_type: memory
  type: reference
  originSessionId: ab58fbf8-f5c5-4558-b5a1-288fb89e3b64
  modified: 2026-07-25T18:56:10.400Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

softwarecatalog #385 SBOM import live-tested on 8080 (2026-07-25) → **2 real defects only live surfaced**, both green-but-dead. Commits f6bca7b, 12f0128 on development. See [[swc-register-changes-need-forced-import]].

**Defect 1 — `voorzieningen_config` goes STALE after a schema is added to the register (2nd occurrence).** `SettingsService::getSchemaIdForObjectType()` reads the app-config `voorzieningen_config[<type>_schema]`; that map is (re)written ONLY by `configureVoorzieningen()`, which runs on `autoConfigureAfterImport` / `performConsolidatedAutoConfigure`. A schema can be a MEMBER of register 11 yet UNMAPPED in the config if the config predates the schema's addition → resolver returns 0/null. Here `sbomComponent` (schema 5037) was in register 11 but `sbomComponent_schema` was absent → `resolveCoordinates()` got schema **0** → `saveObjects(...,schema:0)` threw "Schema not found" → controller's `catch (\RuntimeException)` reported a **misleading `404 moduleVersie not found`**. 🔑 This is the SAME class as ratings sc#407 (`beoordeeling` unmapped). Data-fix = POST `/api/settings/consolidated-auto-configure {force:true}`; durable-fix = bump register `info.version` so a normal upgrade re-runs configureVoorzieningen fleet-wide.

**Defect 2 — provenance props authored on the WRONG schema → magic mapper SILENTLY DROPS them.** `recordProvenance()` writes sbomLastImportedAt/sbomFormat/sbomFileName/sbomComponents onto the **moduleVersie**; `getStatus()` reads them back from it. But those 4 props were defined on the **organisatie** schema in `softwarecatalogus_register.json`, so the moduleVersie magic table (`oc_openregister_table_11_52`) had no such columns. 🔥 The OR magic mapper stores ONE physical column per declared schema property and **drops any undeclared key with NO error** → provenance writes vanished, status endpoint forever "never imported". Fix = move the 4 props to moduleVersie + version bump so the columns get provisioned. Guard added: `SbomRegisterShapeTest` (asserts props on moduleVersie, NOT organisatie, optional, sbomComponent in register). 🔑 A prop silently-dropped by the magic mapper is invisible until you diff `information_schema.columns` of `oc_openregister_table_<reg>_<schema>` against the schema's JSON properties.

**softwarecatalog e2e harness gotchas (all fixed in tests/e2e, commit 12f0128):**
- NC answers an unauthenticated API request `401` **without** a `WWW-Authenticate` challenge → Playwright's reactive `httpCredentials` never sends the header (curl `-u` works, the test gets 401). Fix: `httpCredentials:{...,send:'always'}` in newApiContext.
- Detail-page **Components/History tabs live in a right-hand sidebar that mounts COLLAPSED** → tab is in the DOM but `visible:false`, so `.click()` waits forever. Must click the "Open sidebar" button first.
- The first-run **"Welcome to Software Catalog" walkthrough** renders `.cn-walkthrough__dim--full`, a full-screen overlay that swallows every nav/tab click. `dismissSupportDialog` did NOT cover it; added `dismissWalkthrough`.
- In-app router is **hash-mode**: a bare `/apps/softwarecatalog/moduleversies/:id` path boots the SPA with empty hash → falls back to Dashboard; deep links MUST use `#/...`.
- Nav entries can sit inside a **collapsed parent submenu** ("Reports & Compliance" → "Compliance matrix") — expand via the "Open menu" toggle before clicking the child (fixed navClickTo, commit 8add861).

Run PHP shape tests standalone (host PHP too old; the running instance's `OC_App::loadApps()` chokes on OpenBuild WIP): `docker exec -w /var/www/html/custom_apps/softwarecatalog nextcloud php vendor/bin/phpunit --no-configuration --bootstrap vendor/autoload.php tests/Unit/Service/SbomRegisterShapeTest.php`.
