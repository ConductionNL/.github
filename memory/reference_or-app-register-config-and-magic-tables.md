---
name: or-app-register-config-and-magic-tables
description: "OpenRegister magic-table storage, the register-config-mismatch bug that empties app dashboards, and the 4K screenshot method"
metadata:
  node_type: memory
  type: reference
  originSessionId: 796c3122-73db-423f-8bcf-e62bf6367936
  hub: or-gotchas
  visibility: public
---

When an OR-backed app's dashboard/list shows empty but the data exists, suspect a **register-ID config mismatch**: the app config points at the wrong register while schemas+data live elsewhere.

- **Magic tables**: OR stores objects in per-register/schema tables `oc_openregister_table_<registerId>_<schemaId>` (NOT `oc_openregister_objects`, which is empty in this env). Business columns are the schema property names; system columns are underscore-prefixed (`_uuid`, `_owner`, `_organisation`, `_deleted`). Soft-delete sets `_deleted` (active rows: `_deleted IS NULL OR _deleted::text='null'`). Count seeded data via `docker exec openregister-postgres psql -U nextcloud -d nextcloud -t -c "SELECT count(*) FROM oc_openregister_table_16_60;"`.
- **The bug pattern**: pipelinq config had `register=1` (nonexistent) while its schemas (60–84) + data were under register **16** → dashboard XHRs `GET /apps/openregister/api/objects/1/60` all 404'd → empty dashboard, even though list views worked. Diagnose by capturing the failing network request (which register ID it hits) and comparing to where data lives. Fix: `occ config:app:set <app> register --value=<id>` + `apache2ctl graceful`. openbuild had NO register config (→ set 206). docudesk's `*_schema` keys held slugs but OR needs **numeric** schema IDs (`occ config:app:set docudesk publicationConsent_schema 11`, etc.).
- **REST seeding recipe**: `GET /index.php/apps/openregister/api/schemas/{id}` (inspect `properties`/`enum`/`required` — enum violations 400 with "should be one of: …"); `POST /index.php/apps/openregister/api/objects/{reg}/{schema}` (returns `{"id":"<uuid>"}`); `DELETE …/objects/{reg}/{schema}/{uuid}` (soft, 204). All calls need `-u admin:admin -H "OCS-APIRequest: true"`. The GET-list route returns HTML (don't rely on it) — count via psql instead. `client.type` enum=person/organization.
- **4K screenshot method** (presentation-grade): Playwright MCP can't set deviceScaleFactor, so set viewport 3840×2160 (`browser_resize`), then `document.body.style.zoom='2'` via `browser_evaluate`, then screenshot → true 3840×2160 with normal-sized, crisp UI. Disable the `nldesign` theming app first for clean NC default styling. Screenshots must save inside the workspace root (allowed-roots limit); copy out afterward.
- **Deep links 404 for some OR apps** (e.g. docudesk `/apps/docudesk/consent`) — navigate to the app root, then click the in-app router nav link instead of hard-navigating.

Recurring annoyance: bind-mounted dev apps (doriath, procest, mydash/launchpad) whose info.xml version > installed flip the whole instance into "Update needed" (503/login "Update needed", browser-upgrade disabled) — run `docker exec -u www-data nextcloud php occ upgrade` to clear; may need repeating. See [[dev-container-topology]] and [[app-served-paths]].
