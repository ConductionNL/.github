---
name: or-register-import-version-gate-and-force-corruption
description: "Re-importing an app's OR register JSON is gated by the APP version, not the register/schema versions; force via configurations#import corrupts the register→schema linkage"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6b2f7b38-1419-4a99-93f6-6482a110b578
  hub: ops-incidents
  visibility: public
---

Getting edited `{app}_register.json` schema changes to land in a LIVE OpenRegister instance is version-gated and full of traps (learned deploying larpingapp character-player-picker, 2026-07-08):

**The gate is the APP version, not the register/schema version.** `SettingsLoadService::loadSettings` passes `version = appManager->getAppVersion() + '+frag.<fragmentSignature>'` to `ConfigurationService::importFromApp(force:false)`. `ImportHandler` compares that against the stored `oc_openregister_configurations.version` row; when `newVersion <= existingVersion` it **skips all schemas/registers** (only re-imports seedData). So bumping `info.version` in the register JSON or per-schema `version` does NOTHING on its own — you must bump the **app** `appinfo/info.xml` `<version>` (the InitializeRegister repair only runs on app upgrade anyway). Per-schema `version` gates each schema *after* the app-version gate passes, so bump the changed schema's `version` too (e.g. character 1.3.0→1.4.0).

**Trigger the repair:** `occ config:app:set <app> installed_version --value=<older>` then `occ upgrade` (occ upgrade alone says "No upgrade required" when only an app changed and installed_version already matches). Then `docker restart nextcloud` to un-stick the app/schema registry cache.

**force:false still mis-merges** existing schemas: it updated character's properties but DROPPED its `configuration` (linkedTypes + x-openregister-lifecycle) and never touched a second schema (player). Top-level schema keys `x-openregister-references` / `-calculations` / `-lifecycle` are stored INSIDE the DB `configuration` column (no dedicated columns).

**DO NOT force via `POST /api/configurations/import` (force=true).** It cleanly re-applies one schema's annotations BUT re-links the register to only the subset of schemas it processed — it dropped character/player/ability/skill from `oc_openregister_registers.schemas`, breaking the register. Recovery = direct DB `UPDATE oc_openregister_registers SET schemas='[...all ids...]'` and `jsonb_set` the missing schema property. Auth for that endpoint: `occ user:add-app-password admin` → Basic auth (bypasses CSRF); session-cookie + requesttoken curl flow is flaky.

**Verdict:** live schema-change deploys to a shared OR instance are fragile — prefer an isolated instance [[no-deploy-to-shared-dev-instance]]. When you must: bump app version + schema versions, `occ upgrade`, restart; verify the live schema via `psql oc_openregister_schemas`. Related: [[or-register-import-via-repair-step]] [[or-app-register-config-and-magic-tables]] [[or-register-import-union-merge]]. Player/character OBJECTS live in per-schema magic tables, not `oc_openregister_objects` — read them via `GET /api/objects/{register}/{schema}?_search=`.
