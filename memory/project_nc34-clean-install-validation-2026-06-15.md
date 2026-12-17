---
name: nc34-clean-install-validation-2026-06-15
description: Clean NC34 install + beta apps + weather integration validation; 3 openconnector bugs found
metadata:
  node_type: memory
  type: project
  originSessionId: 57579ba7-dfdf-4969-906d-8f10aafbd07d
  hub: hub_programmes
  visibility: public
---

Validated the 3 Conduction apps on a **clean Nextcloud 34** install (brand-new `nextcloud:34.0.0-apache` container `nc34-test` + `nc34-db` postgres on `nc34-net`, port **8095**, admin/admin, NO bind mounts, apps from the App Store beta channel via `occ app:install <id> --allow-unstable`).

**RESULT: core flow works on NC34.** openregister 2.0.0-beta.2 + openconnector 0.3.0-beta.1 install + function; register import works; created a **Weather** register/schema (weather-observation w/ public RBAC publicatiedatum<=$now); built an OpenConnector source→mapping→sync pulling **Open-Meteo** (`api.open-meteo.com/v1/forecast?latitude=..,..,..&longitude=..,..,..&current_weather=true`, multi-location returns a ROOT ARRAY) → 3 distinct weather observations landed (Amsterdam/Rotterdam/Utrecht temps), all anonymously public-searchable via the OR RBAC rule.

**NC34 COMPAT:** openregister `<=34` + openconnector beta `<=34` already OK; **opencatalogi was `<=33`** → bumped dev→beta (max 33→34, CI publishing); openconnector DEV was stale at `<=32` (published beta was 34) so I also bumped it in the same fix.

**KEY: openconnector CRUD moved to OR objects (chain-C OR-cutover).** Source/mapping/sync are OR objects in the `openconnector` register (schemas: source, mapping=18, synchronization=20, rule). CRUD via `/api/objects/openconnector/{schema}` (OR API, basic auth works). The OLD `/api/sources` CRUD routes are REMOVED → return the SPA HTML (not a bug). Sync RUN still at `POST /apps/openconnector/api/synchronizations/{id}/run` (basic auth OK). resultsPosition for a root array = **`_root`** (NOT "body" — "body" Dot-paths into the array → 0 objects; my Part 4 tutorial's "body" for the pet-store root array is WRONG too). Mapping `cast: {field:"float"}` coerces Twig-string output to numbers.

**3 BUGS FOUND (lib/Service/SynchronizationService.php):**
1. **Register not bootstrapped on fresh install** — `occ maintenance:repair` is the workaround (runs `InitializeRegister` repair → ConfigurationService::importFromApp → creates the `openconnector` register + 16 schemas). Root cause: register-init is a `<post-migration>` repair step (doesn't run on plain `app:install`, only on upgrade/maintenance:repair) AND the parallel chain-B migration's importFromApp can't reach OR's ConfigurationService during install (class_exists bail, InitializeRegister:97). **NOT yet fixed** — needs architectural fix (defer init to a runtime IBootstrap/event hook where OR is loaded). Without it openconnector is non-functional out-of-box.
2. **originId not stringified** — `getOriginId()` returns `$objectDot->get(idPosition)` raw; a numeric idPosition (e.g. latitude) fails the contract's string-typed originId → whole sync fails. FIX: `if (is_scalar($originId)) $originId = (string)$originId;`. ✅ pushed openconnector dev→beta.
3. **findContract()->jsonSerialize() fatal** — in run(), `findContract` returns a plain ARRAY (OR ObjectService) but code calls `->jsonSerialize()` → fatal, crashes the run mid-processing (HTML 500, partial objects). FIX: handle object/array/null. ✅ pushed openconnector dev→beta.

Bugs 2+3+NC34 → openconnector dev `33414be..070eed6`, beta `2fb2f5e0..b73c9dc9` (semrel caller preserved). Validated in-container (docker cp edit + apache2ctl graceful) before applying to dev. Authority: merge to beta via development on all apps (user-granted).

Related: [[web-push-notifications-2026-06-15]] (earlier beta-publish pattern), [[opencatalogi-publishing-dcat-model]] (RBAC public-search + the woo tutorial series these apps support).
