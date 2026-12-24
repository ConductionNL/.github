---
name: ncvue-dashboard-statsblock-datasource-bug
description: nextcloud-vue dashboard stats-block dataSource bugs — useDataSource getter-form fix now COMMITTED locally (2026-06-12); register-membership drift is the other silent-0 cause
metadata:
  node_type: memory
  type: reference
  originSessionId: 796c3122-73db-423f-8bcf-e62bf6367936
  hub: hub_platform
  visibility: public
---

v2-manifest dashboard `stats-block` widgets with `dataSource: {register, schema, aggregate:"count"}` render 0 with no GraphQL fired. Causes + state as of **2026-06-12**:

1. **`composables/useDataSource.js` getter-form bug — FIXED + COMMITTED** in the local `apps-extra/nextcloud-vue` checkout, `development` branch commit `9f442d06` (unwraps `() => props.dataSource` inside the `ds` computed; also implements the C2 GraphQL-Name injection guard whose 5 tests were failing pre-existing). **Published npm is still broken through 1.0.0-beta.111** — until a new beta ships, apps that build against node_modules keep the bug; apps that build against the local checkout (see below) are fixed on rebuild. NOT yet pushed to Codeberg.
2. **`CnWidgetGrid.vue` drops `widget.dataSource`** (page-level v2 slot-widgets path) — still unfixed; only matters for `widgets[]` slot entries, NOT for `type:"dashboard"` pages whose `config.widgets` go through CnDashboardPage → CnStatsBlockWidget.
3. **Register-membership drift makes counts silently 0 even with correct lib**: GraphQL exposes a field for EVERY schema globally, but counting only works when the schema id is in the register row's `schemas` array. Symptom: get-by-id works, magic table has rows, but REST list total=0 AND GraphQL totalCount=0. Diagnose: `SELECT schemas::text ~ '(^|[^0-9])<schemaId>([^0-9]|$)' FROM oc_openregister_registers WHERE id=<reg>`. Fix: GET /api/registers/<id>, append missing ids to `schemas`, PUT back. shillinq register 264 had 13 drifted schemas (incl. GLTransaction/Account) reconciled 2026-06-12.

**STALE-MEMORY CORRECTION**: the `apps-extra/nextcloud-vue` checkout is NOT the old beta.7 anymore — it is a current development checkout, and **shillinq's webpack `useLocalLib` alias DOES build against it** (`../nextcloud-vue/src`). Check `webpack.config.js` per app: if `../nextcloud-vue/src` exists the alias wins and node_modules is bypassed.

Verification gotcha: the Playwright MCP browser caches `custom_apps/<app>/js/*.js` (no `?v=` on that URL) across reloads — clear via CDP `Network.clearBrowserCache` before judging a rebuild "not deployed".

App-side prerequisite (unchanged): `dataSource.schema` must be the GraphQL field name = the schema **slug as stored** (shillinq uses PascalCase slugs like `GLTransaction`); hyphens are invalid GraphQL names. See [[or-app-register-config-and-magic-tables]].
