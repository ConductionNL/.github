---
name: shillinq-nav-dashboard-fix-2026-06-12
description: shillinq nav dedupe + 11-cluster layout + financial dashboard — MERGED to development (PR
metadata:
  node_type: memory
  type: project
  originSessionId: 2a9663ea-0feb-414e-aa5d-83dc0a5fb74d
  hub: hub_programmes
  visibility: public
---

2026-06-12 DONE: shillinq nav (was 54 duplicated/iconless top-level entries) + dashboard fixed, clustered, and **MERGED to development via Codeberg PR #308** (merge 2b965244; commits da42f271 + cdf19e1a). nextcloud-vue useDataSource getter-form fix + GraphQL-name injection guard is on **origin/development** (9f442d06). Verified live at 0.8.0: 11 main groups, 0 dupes, 0 missing icons, live GraphQL dashboard counts.

**Reusable patterns introduced (consider for other fragment-manifest apps):**
- `src/menu-layout.json` = canonical nav layout (relocations `{sourceId: targetGroupId}` + removals), applied in main.js AFTER fragment merge-by-id. Fragments stay source of WHAT exists (ADR-037); layout file decides WHERE. Relocated groups dissolve (children union by id); chained targets must point at the FINAL group (a→b while b→c strands a's entry top-level).
- `src/icons.js` registers every MDI name used by menus; `registerIcons()` with NO args registers nothing (no default set in lib) — every consumer app needs the map or MDI menu icons render blank.
- Final shillinq layout: Dashboard, Bookkeeping, Banking & Treasury, Sales, Purchasing & Inventory, Belastingen, People & Projects, Public sector, Subsidies & Funds, Reporting & Compliance, External Connections (+ footer Documentation/Roadmap/Settings).

**FOLLOW-UPS:** (1) npm @conduction/nextcloud-vue still broken through beta.111 — CI-built consumers need a new beta release with the useDataSource fix (shillinq dev-container builds use the local-checkout webpack alias so they're fine). (2) Bookkeeping/Compliance child lists are ~35-53 entries — next UX pass could split within-group. (3) register 264 schema-membership drift was reconciled by API PUT (see [[ncvue-dashboard-statsblock-datasource-bug]]) — watch for recurrence after config re-imports.
