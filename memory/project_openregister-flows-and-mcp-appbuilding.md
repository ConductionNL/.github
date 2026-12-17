---
name: openregister-flows-and-mcp-appbuilding
description: "Two features built+verified live (uncommitted, network-blocked) — OpenRegister declarative flows (x-openregister-flows) + OpenBuild MCP app-building org-fix/allowlist"
metadata:
  node_type: memory
  type: project
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_programmes
  visibility: public
---

User asked (2026-06-27) for two ecosystem features, built via opsx-apply + tested via Playwright + documented in the pet-store tutorial. **Both BUILT and VERIFIED LIVE.** Code is live in bind-mounts but **NOT committed** (Codeberg/network was DOWN). Commit to branches + PR when network returns.

## Feature 1 — OpenRegister declarative flows (x-openregister-flows)
"Nextcloud Flow"-style business logic declared in the register/schema config, hooking the object lifecycle. Demo: new `pet` created → (a) a vet inspection **agenda task** in Calendar + (b) **email** to the vet. Built per ADR-031 (declarative-first), reusing existing OR services.

**New/changed files (in bind-mount `apps-extra/openregister`, LIVE):**
- NEW `lib/Service/Flow/FlowActionService.php` — reads `$schema->getConfiguration()['x-openregister-flows']`, filters by trigger (created/updated/deleted), renders `{{field}}` from object data, dispatches actions: `calendar-event` (→ `CalendarEventService::createEvent`) and `email` (→ `IMailer`). Never throws into save (logs + continues).
- NEW `lib/Listener/FlowActionListener.php` — handles ObjectCreatedEvent/ObjectUpdatedEvent/ObjectDeletedEvent → FlowActionService::run(object, trigger).
- `lib/AppInfo/Application.php` — registered FlowActionListener on the 3 events (near AnnotationNotificationListener ~line 1999) + `use ...Listener\FlowActionListener;`.
- `lib/Db/Schema.php` — added `'x-openregister-flows'` to `ANNOTATION_VOCABULARY` (~line 1909) so the config setter doesn't drop it. **Without this the config silently drops the key.**

**Flow config shape** (on a schema's `configuration`):
```json
"x-openregister-flows":[{"name":"...","trigger":"created","actions":[
  {"type":"calendar-event","summary":"Inspect new pet: {{name}}","description":"...","location":"...","offsetDays":1,"durationMinutes":30},
  {"type":"email","to":"vet@petstore.example","subject":"New pet: {{name}}","body":"..."}]}]
```
Pet schema **4309** has this flow applied (PATCH configuration). **Verified live:** creating a pet logged `Sending mail ... "New pet to inspect: Flowy" ` (templated; fails only on no-SMTP dev) AND created 2 calendar objects matching `%Inspect new pet%`. Test pets deleted (count back to 10).

## Feature 2 — OpenBuild MCP app-building (org-fix + allowlist)
Every tutorial action available via MCP so an AI can build apps conversationally. OpenBuild already had 8 MCP tools (createApp/upsertSchema/upsertPage/addWidget/upsertMenuItem/promoteVersion/listApps/getAppManifest). Fixes:

**Changed files (source `apps-extra/openbuild/lib/Mcp/`; served copy = `apps-extra/openregister/custom_apps/openbuild/lib/Mcp/` — openbuild is NOT bind-mounted, served via catch-all; sync via `docker cp` + chown 1000:1000):**
- `Handler/AbstractToolHandler.php` (3 calls), `Handler/ListAppsHandler.php`, `Handler/GetAppManifestHandler.php` — `searchObjectsBySlug('openbuild',...)` now passes `_rbac: true, _multitenancy: false` (openbuild is a system register; the org filter caused "register slug not found in caller organisation"). [[magicmapper-rbac-arg-bug]]
- `Handler/AddWidgetHandler.php` — replaced the bogus `ALLOWED_WIDGET_TYPES` (stat-counter/chart-bar/...) with the REAL OpenBuild types: header,label,text,image,divider,tile,stat,stats-block,delta,gauge,chart,object-list,table,data,related,files,metadata,integration,map.

**Verified live via MCP curl** (`POST /apps/openregister/api/mcp` JSON-RPC; initialize→tools/call): `listApps` returns pet-store; full chain createApp→upsertSchema→upsertPage(index+dashboard)→addWidget(stat/chart/object-list) all succeed. Created demo app `mcp-demo` (kept as proof). MCP endpoint = `/apps/openregister/api/mcp` (routes.php `mcp#`).

**Known related bug (NOT fixed):** `openbuild/lib/Service/AppOverrideService.php::findHybridApplication` (line ~580) has the SAME org bug for hybrid apps — same `_multitenancy: false` fix applies.

## Documentation
Tutorial `conduction-website/academy/2026-06-27-build-a-nextcloud-app-with-openbuild/index.mdx` gained **Step 10 (flows)** + **Step 11 (MCP/AI)** + `flow-calendar.png` screenshot; Outcomes/Test-yourself/frontmatter updated; renders at localhost:3200, committed in `cw-clone` branch `tutorial/openbuild-no-code` (amended). Standalone openregister-flows + openbuild-MCP docs pages = follow-up.

## COMMITTED + PR'd (Codeberg, 2026-06-27, after network restored)
- openregister **PR #230** `feat/declarative-flows` (Flow engine).
- openbuild **PR #88** `feat/mcp-app-building-orgfix` (MCP org-fix + widget allowlist).
- openbuild **PR #87** `docs/refresh-widget-screenshots` (widget screenshots, base=documentation).
- conduction-website **PR #24** updated (tutorial: fixed image imports + Step 10 Flows + Step 11 MCP; fast-forward c2abd6b — force-push is hook-blocked, use reset-to-remote-tip + descendant-commit).
Note: openbuild is NOT bind-mounted (served via catch-all `openregister/custom_apps/openbuild`); the live deploy was synced via `docker cp`. The bind-mount openregister IS live. Standalone openregister-flows + openbuild-MCP docs pages = follow-up. `AppOverrideService::findHybridApplication` still has the org bug (follow-up).
See [[petstore-demo-and-openbuild-tutorial]] for the broader program.
