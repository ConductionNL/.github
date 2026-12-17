---
name: pipelinq-detail-grid-and-rebuild-gotchas
description: "How to build communication-first grid detail pages in the pipelinq/nc-vue manifest, plus the rebuild + cache-bust traps that waste hours"
metadata:
  node_type: memory
  type: reference
  originSessionId: cac89e9f-23e1-435c-9c7e-4008f9279b30
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**Grid detail pages (CnDetailPage, comms-first pattern).** A `type:"detail"` page's `config` renders a 12-col body grid when given `widgets[]` + `layout[]` (same shape as dashboards). Widget types: `data` (CnObjectDataWidget — schema fields, `content:{columns,overrides}`), `related` (CnRelatedObjectsWidget), **`integration`** (`{type:"integration", integrationId}` → resolves the leaf's detail-page widget from the registry). Put **Email/Files/Calendar** on the main body as integration widgets (`integrationId: "email"|"files"|"calendar"`) and leave rarely-used leaves (deck/flow/time-tracker/xwiki/forms) as `sidebar.tabs`. `summaryAggregates` (KPI chips), `relatedCollections` (FK tables), and `bodyWidgets` (placement sections) still render around the grid. Implemented comms-first on Lead/Contact/Client/Request detail pages 2026-07-01 (pipelinq manifest.json, ~78 lines). No library change needed. `page.config` is free-form (not schema-validated), and pipelinq already had a working `type:"integration"` widget, so these keys validate. Fixes the old "no email on the lead" gap ([[pipelinq-entity-sidebar-email-tab-gap]]) better than a tab.

**Manifest fragments override manifest.json.** `main.js` does `buildManifest(bundledManifest, fragments, menuLayout)` where fragments = `src/manifest.d/*.json`. `mergePages` REPLACES a base page **wholesale by id**. So if a fragment defines a page id, edit it THERE, not in manifest.json. (Only rowRoute string refs to a page id in a fragment do NOT override it.)

**Rebuild + cache-bust traps (these cost hours):**
- manifest.json is **bundled** (`import bundledManifest from './manifest.json'`), so every edit needs `npm run build` (webpack). Served path = the bind mount `../pipelinq:/var/www/html/custom_apps/pipelinq` (marker-test to confirm).
- **A "fast" incremental webpack build can silently ship a STALE manifest** — one build only compiled the first page's edit. If results look half-applied, do a CLEAN rebuild (`rm -rf node_modules/.cache` then build; prod already sets `cache=false` but rebuild anyway).
- **Bumping info.xml `<version>` does NOT reliably change the JS `?v=` cache-buster** (it changed twice then stopped). Nextcloud serves `custom_apps/*.js` as immutable, so the browser keeps running the OLD bundle even after a correct rebuild. The RELIABLE fix in a Playwright/browser session: CDP `Network.clearBrowserCache` + `Network.setCacheDisabled({cacheDisabled:true})` then navigate (see [[openbuild-deploy-path-and-cachebust]] "hard-bust via CDP").
- **Verify the merged manifest, not just the DOM:** walk any `__vue__` up to `_provided.cnManifest` and check `pages.find(id).config.widgets.length` — this instantly distinguishes a stale bundle from a render bug.
- Bumping pipelinq's version triggers `occ upgrade` → a slow register re-import (2-4 min, and two concurrent `occ upgrade` livelock — kill both, run one). To skip it for a pure frontend change, set `installed_version` directly in `oc_appconfig` and `docker restart` (no upgrade gate since installed==info.xml). The manifest's `dependencies` (deck, timemanager, …) are enforced by the current nc-vue — a rebuild can surface a dep-missing gate if any is disabled; `occ app:enable` them.

Env: NC34, admin/admin, [[dev-container-topology]]. Don't disable openregister ([[openregister-disable-cascade-500]]).
