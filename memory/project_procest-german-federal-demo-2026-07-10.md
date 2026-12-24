---
name: procest-german-federal-demo-2026-07-10
description: "Procest curated into an English German-federal (Bundesverwaltung) demo — 4 case types, map, dashboard/nav/UX fixes, feature sweep"
metadata:
  node_type: memory
  type: project
  originSessionId: fe12e849-7c7d-4c4b-95b3-58a555ebb39c
  hub: hub_programmes
  visibility: public
---

Repurposed procest's demo for a **German federal-government** audience (2026-07-09/10). All LOCAL commits on procest branch `feat/cases-folder-nav` + nextcloud-vue `feat/index-list-folder-onto-beta` (not pushed).

**Data curation (live register + seed):** 4 English case types — Building Permit, Grant Application, Citizen Complaint, Freedom of Information Request — with English statuses + 10 English example cases (Berlin geo: 8 Points + 2 Polygons). New seed fragment `lib/Settings/register.d/46-demo-cases-english.json`; Dutch seeders parked under disabled keys (`bezwaar_seed_data.json` `_caseTypes_disabled`, `45-deelzaak-seed.json` `_objects_disabled`). ⚠️ Disabling the shared Dutch seeders affects ALL procest clean-envs — gate behind a profile if procest still ships to Dutch municipalities.

**UX/nav/dashboard fixes:** Cases nav de-duped; Cases defaults to List view; Workflow board merges columns by status NAME (statuses are per-caseType) + resolves drop to the case's own-workflow status id; My Work filter sidebar; dashboard chart `mergeByLabel`; Case Types index page added (menu was routing to empty Settings shell); Tenants columns fixed (were stale name/oin/… → displayName/legalName/…). Translated all page/widget titles + the manifest `setup` onboarding wizard + TermijnDashboard SFC.

**Map:** Cases→Map view (CnIndexPage) renders points AND polygon areas — enhanced `resolveRowGeometry` to pass through full geometry, default OSM basemap via `mapLayers`. Standalone /map page (CasesOnMapView) fixed: build markers client-side from the case `geometry` JSON-string field (OR's server-side maps-overview does NOT surface the string-typed geometry — its GeoFeatureCollectionBuilder.coerceGeometry rejects non-array + the `visible:false` geometry field is stripped from findAll rows). Also gave it center + OSM layers.

**Key gotchas:** [[ncvue-cnmapwidget-barrel-and-lazy-chunk]]; case `geometry` is a JSON-encoded STRING (schema type string); [[or-status-lifecycle-guard-null-transition]]; [[browser-pool-shares-one-chrome]] (parallel test agents collide — test sequentially).

**Tutorials** (procest docs site, `docs/user-guide/user/`): added `03-handle-a-case.md` + `04-see-cases-on-the-map.md` (were missing), refreshed `01-first-launch.md`; 4 hero screenshots.

**Deferred follow-ups — DONE (2026-07-10):** case-detail UUIDs fixed in `CnRelatedObjectsWidget.toObjectRow` (skip uuid-shaped `@self.name`, widen fallback incl. Dutch onderwerp/naam/titel); 5 more Dutch schema titles renamed live (Proposal/Objection/Appeal/Fee calculation/Advice request — derive schema id from a sample object's `@self.schema`, PUT `/api/schemas/{id}`); Dutch admin data translated via token-replace (voorstel onderwerp, bezwaaradviescommissie, automaticAction — its `config` field is object-typed on read but schema wants string, so stringify before PUT). Tutorial screenshots 02/04 added.

**Irreducible remainder:** parafeerroute objects are RBAC folder-locked (`folder_access_denied` on PUT); LHS-recommendation enum values (gering/goedwillend) risky to change; partner schema slug ≠ 'partner'; one voorstel "Welstandsadvies…" outside the token map. All behind Settings, non-core.
