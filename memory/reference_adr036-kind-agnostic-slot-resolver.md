---
name: adr036-kind-agnostic-slot-resolver
description: "Post-nextcloud-vue#459, CnPageRenderer's slot/actions/section name resolution accepts ANY kind from the v2 registry; only page.component + page.sidebarComponent still require kind:\"page\""
metadata:
  node_type: memory
  type: reference
  originSessionId: d9cf1ace-0c9d-4b1f-b991-bd5c112fa3e0
  hub: hub_platform
  visibility: public
---

ADR-036 introduced the v2 kind-tagged `registry` prop on `CnAppRoot`, replacing the deprecated flat `customComponents` map. Initial implementation in [nextcloud-vue#458](https://github.com/ConductionNL/nextcloud-vue/pull/458) restricted ALL registry lookups to `kind:"page"` — which broke consumer apps that referenced widget/action/section names from slot keys after dropping `customComponents.js`.

[nextcloud-vue#459](https://github.com/ConductionNL/nextcloud-vue/pull/459) (merged 2026-05-27) split the discriminator behaviour:

- **Page dispatch** — `page.component` (`type:"custom"` pages) and `page.sidebarComponent` still pass `requireKind: 'page'` to `resolveCustomComponent`. kind:"widget"/etc entries fall through to legacy `customComponents`.
- **Slot overrides** — `page.slots[*]`, `page.headerComponent`, `page.actionsComponent`, `page.config.sections[*].component` call `resolveCustomComponent(name)` with NO kind hint. Any registry entry with a `component` field resolves.

## Why this matters for fleet migrations

Apps that adopted ADR-036 cleanly (just `kind:"page"` entries — openregister, openbuilt, scholiq) work fine with either #458 or #459. Apps that had non-page slot-override references (larpingapp's `DashboardKpi` widget keys, `DashboardActions` actionsComponent, `GameSettingsSection` section.component) REQUIRED #459 — dropping `customComponents.js` before it landed would have silently rendered nothing for those slots.

## How to apply

When migrating an app to ADR-036:
1. Inspect the manifest for `slots[*]`, `actionsComponent`, `headerComponent`, `sidebarComponent`, `sections[*].component`, `sidebarTabs[*].component` references.
2. Move all of them to `src/registry.js` with semantic kinds (`widget` / `actions` / `section` / `form-field` / `cell-renderer`).
3. Only `kind:"page"` entries dispatch as pages; other kinds resolve via slot lookup.
4. The deprecation warning fires ONLY when `customComponents` is non-empty AND manifest is v2 — keeping a non-empty `customComponents.js` for non-page entries is NOT a workaround; it still triggers the warning.

## Related

- [[nc-immutable-cache-bust]] — always bump info.xml version when changing the bundle, else browsers keep the old code.
