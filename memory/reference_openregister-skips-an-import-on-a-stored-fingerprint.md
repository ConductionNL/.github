---
name: openregister-skips-an-import-on-a-stored-fingerprint
description: OpenRegister records `imported_config_<app>_version` and `_hash` in appconfig and fast-skips the register import when they match, so a second `occ upgrade` imports nothing even after the register file changed
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

Bumping a schema in a register JSON and running `occ upgrade` worked once, then silently stopped working. The file said `case` 1.14.0 with a new `assignedGroup`; the database stayed at 1.13.0 without it, and four e2e tests failed on a feature whose code was correct.

**Why.** The app's `InitializeSettings` repair step calls the import unforced, and OpenRegister fast-skips it on a fingerprint stored under the **openregister** app, not the consuming app:

```
occ config:app:get openregister imported_config_<app>_version
occ config:app:get openregister imported_config_<app>_hash
```

Lowering the consuming app's `installed_version` re-runs the repair step, but the import inside it still short-circuits on that fingerprint. The first upgrade of a session works because the fingerprint had not yet been written for that state.

**How to force it on a dev instance:**

```
occ config:app:delete openregister imported_config_<app>_version
occ config:app:delete openregister imported_config_<app>_hash
occ config:app:set <app> installed_version --value=<lower>
occ upgrade
```

**The better way, and the sanctioned one.** dossiq's `appinfo/routes.php` returns OpenRegister's standard route table, whose `settings#load` resolves to `SettingsController::load()` calling `loadConfiguration(force: true)` and merging the `register.d` fragments. One call, no upgrade, no fingerprint surgery (`tests/e2e/ci-seed.sh` documents it):

```
curl -sS -u admin:admin -H 'OCS-APIRequest: true' -H 'Content-Type: application/json' \
  -X POST '<base>/index.php/apps/<app>/api/settings/load' -d '{}'
```

The `OCS-APIRequest` header is required or the POST is refused as CSRF. Verified 2026-09-08: 200, "Configuration imported and auto-configured (103 schemas mapped)".

Then confirm in the database, never from the file: `select slug, version, (properties::jsonb ? '<prop>') from oc_openregister_schemas where slug = '<slug>'`. Related: [[a-new-schema-property-is-not-live-until-an-upgrade]], [[occ-upgrade-is-the-only-thing-that-runs-a-repair-step]].
