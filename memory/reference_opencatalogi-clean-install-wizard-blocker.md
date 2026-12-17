---
name: opencatalogi-clean-install-wizard-blocker
description: Clean app-store OpenCatalogi install is unusable — broken setup wizard + no auto-register-setup; rescue via GET /api/settings/load
metadata:
  node_type: memory
  type: reference
  originSessionId: 91b02e74-2f1f-423b-8278-9c1fa359fa06
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

A CLEAN app-store install of `openregister` + `opencatalogi` (verified 2026-07-02 with openregister 2.0.0-beta.9 + opencatalogi 1.1.0-beta.4 on NC34) does NOT come up working:

1. **Registers/schemas are not auto-created.** OpenCatalogi's repair step `lib/Repair/InitializeSettings.php` (early-returns if OpenRegister isn't installed; OR is NOT declared as a dependency in `appinfo/info.xml`) does not complete the import even when OR is installed first. Result: `occ openregister:resolver:list opencatalogi` = "No resolver-shaped config keys set"; UI console spams `Invalid configuration for object type: catalog/listing/organization/...`.

2. **The setup wizard is broken ONLY in the published app-store beta (`1.1.0-beta.4`), NOT in `development`.** The beta's DEPLOYED `routes.php` lacks the `setup#status/config/action` routes the JS calls → GET 404 / POST **405**; the wizard hard-stops on step 2 ("Request failed with status code 405") and can't be completed or dismissed → whole UI blocked. **The `development` source (v0.7.42) is FIXED** — it has the ADR-042 setup contract (6-step wizard, `setup#status` → 200, a step-2 "Run" button = `POST /api/setup/action/reload-settings`). VERIFIED 2026-07-02 on a truly-clean source install: enable OR → enable OC (registers NOT auto-created) → wizard "Run" → `{"success":true}` → all resolver keys wired. So the real fix for clean-install-from-store = **publish a fresh app-store beta from `development`** (the app-store betas 1.1.0-beta.4 / openregister 2.0.0-beta.9 predate the fix despite higher version numbers).

**RESCUE (headless, any build with settings#load route):** `curl -u admin:admin -H OCS-APIRequest:true http://HOST/index.php/apps/opencatalogi/api/settings/load` → imports `lib/Settings/publication_register.json`, creates publication register + 9 schemas, wires resolver keys, auto-creates a default "Publications" catalog. Equivalent CLI: `occ maintenance:repair` (runs the InitializeSettings repair step). `occ app:enable`/`app:install` does NOT trigger the `<post-migration>` repair step, so clean installs land unconfigured until the wizard Run / settings/load / maintenance:repair.

**Gotcha:** `loadSettings(force:false)` no-ops the resolver-key wiring if the registers already exist. So deleting only the resolver appconfig keys (leaving registers) can't be repaired by Run/settings/load — you must also drop the registers or use force. (This bit me as a test artifact.)

After rescue, creating a publication works (OR objects API `POST /apps/openregister/api/objects/1/1`). Publications are `publish=RBAC` gated ([[publish-is-rbac-not-self-published]]) so a new object won't show in the PUBLIC publications list until published.

Related: [[apphost-nav-route-infoxsd]] · [[opencatalogi-directory-outage-2026-07-02]] · [[or-app-register-config-and-magic-tables]]
