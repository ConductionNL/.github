---
name: scholiq-env-and-or-gotchas
description: OpenRegister register-import / schema-slug / seed-data conventions + scholiq env gotchas learned fixing the import
metadata:
  node_type: memory
  type: reference
  originSessionId: fecf0ec3-15e1-4607-bac8-4e6ccb9b2234
  hub: or-gotchas
  visibility: public
---

Learned fixing scholiq's register import (2026-06-14, see [[scholiq-activation-and-fixes-2026-06-14]]). Reusable across Conduction apps.

**OR register import (ConfigurationService::importFromApp → ImportHandler::importFromJson)** is OpenAPI 3.0.0 and its validators reject, per-schema (catches + skips, logs "[ImportHandler] Failed to create schema"):
- **Union/nullable types**: `"type": ["string","null"]` (JSON-Schema/3.1) → REJECTED ("Invalid type 'Array'"). Use `"type":"string","nullable":true`. scholiq had 163 of these → only 1/36 schemas imported until fixed.
- **calculatedChange notification triggers**: `condition`/`previously` MUST be operator maps `{"lte":30}`, not scalar+value (NotificationAnnotationValidator).
- **x-openregister-widgets**: type MUST be in [kpi,chart,table,stats,sparkline,tile] + needs dataSource; custom types (task-list, etc.) rejected. scholiq's were for a non-OR renderer → removed.
- One bad fragment only skips THAT schema; but a top-level error (e.g. Regulation.slug not matching `^[A-Z0-9_-]+$`) aborts the WHOLE import.

**OR object-endpoint slug resolution**: `/api/objects/{register}/{schema}` resolves {schema} by `lower(slug)==lower(param)` (SchemaMapper::find — matches slug/uuid/id, NOT title). So frontend queries by schema NAME only work when `lower(slug)==lower(name)`. Fleet convention (procest): **schema slug == schema name** (e.g. statusRecord→slug statusRecord). scholiq had kebab slugs (attendance-flag) ≠ PascalCase names → multi-word index pages + dashboard widgets 404'd. FIX I used: point frontend at the kebab slugs (manifest config.schema PascalCase→kebab for 19 schemas; KpiCard widgets schema prop→kebab; ScholiqNotificationSettings filter normalises lower+dehyphen). Index pages (CnIndexPage/objectStore) AND hardcoded widget fetches both hit this.

**OR seed data**: mechanism is `components.objects[]` in the register JSON: each `{ "@self":{register,schema(SLUG),slug}, ...fields }`, relations via `@ref:<slug>` (resolved to UUID before validation). `x-openregister-seed` is only STORED (Db/Schema.php), NOT processed — scholiq's were empty `[]` placeholders. lifecycle fields are engine-managed: a seed object's `lifecycle` value is dropped (defaults to the lifecycle `initial` state, e.g. Enrolment→pending); can't seed a non-initial state. tenant_id needs uuid format.

**Env**: running NC env = compose project `openregister`, file `apps-extra/openregister/docker-compose.yml` (NOT `.github/`). `openregister-postgres`/`nextcloud` started outside compose → `docker compose up` tries to recreate deps & conflicts; use `docker start nextcloud` / `--no-deps`. Trigger register re-import: `occ upgrade` (runs InitializeSettings repair → loadConfiguration force) or POST `/apps/scholiq/api/settings/load`.

**Dev JS cache GOTCHA**: scholiq SPA script loads as `/custom_apps/scholiq/js/scholiq-main.js` with NO `?v=` cache-buster → browser serves STALE bundle even after version bump + occ upgrade. A given Playwright MCP browser session caches build #1 forever. To verify a rebuild, use the OTHER browser (browser-2, fresh cache) or curl the served file with `Cache-Control: no-store`.
