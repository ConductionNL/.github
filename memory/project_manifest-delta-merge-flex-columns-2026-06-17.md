---
name: manifest-delta-merge-flex-columns-2026-06-17
description: "nc-vue manifest delta-merge engine + flexible per-slot grid columns; foundation for OpenBuilt baseRef+delta. Specs in 3 repos, nc-vue code IMPLEMENTED+green, uncommitted."
metadata:
  node_type: memory
  type: project
  originSessionId: 77504af6-b8b7-4825-b015-4f55c149cbb5
  hub: hub_programmes
  visibility: public
---

Grid/manifest investigation → "full loop" build. Every fleet app ships `src/manifest.json` (12/15 checked; mydash/planix/opentalk intentionally have none — mydash dashboards come from API, planix old, opentalk is an ExApp). nc-vue renders it on a responsive 12→6→1 CSS grid; OpenBuilt overrides by deep-merging a whole-manifest blob (arrays REPLACE). Root blocker for granular override: v2 `widgetEntry` had NO stable identity.

**Three OpenSpec changes authored (all `openspec validate` clean):**
- nc-vue `manifest-delta-merge-and-flex-columns` (proposal/design/specs/tasks) — the foundation.
- openbuild `app-delta-override` — stores `baseRef + manifestDelta` on `ApplicationVersion.manifest` (NOT Application, per their ADR-002), server-side PHP port of mergeManifestDelta in ManifestResolverService; legacy blob apps (no baseRef) unchanged. Depends on nc-vue landing first.
- hydra ADR-036 `## Amendment 2026-06-17` — relaxes Decision 2 (per-page columns) + Decision 8 (delta as 3rd merge mode). ADR-036 status still "Proposed".

**nc-vue code IMPLEMENTED + verified (2975/2975 tests pass, check:docs utilities 61/61 + composables 20/20, check:jsdoc baseline green) — UNCOMMITTED on branch `appnav-footer-no-scroll`:**
- New pure utils: `src/utils/mergeManifestDelta.js` (keyed merge: pages by id, widgets by NEW optional `widgetEntry.id`, menu by id; `{$op:"remove"}` delete; `__order` is an OBJECT map `{widgets:[ids]}` not a bare array — disambiguates parents with 2 keyed arrays; orphan removes skipped→`orphanedDeltaPaths`), `diffManifest.js` (round-trips; id-less arrays → whole-array replace+warn), `resolveSlotColumns.js` (prop→page.config.slotColumns→default 12/sidebar 1). Barrel exports only the 3 functions (constants stay file-local to keep docs surface small).
- Merge semantics: bare-new-key=APPEND (addition); bare existing-key=PATCH(merge); `$op:remove` of missing key=ORPHAN. stripOp keeps `__order` for recursion (mergeValue consumes it, never copies to output); stripMarkers used only on appends.
- Schema: `widgetEntry.id` optional kebab + kept additionalProperties:false; `gridWidth` max 12→24 (real bound is post-check `gx+gw<=resolveSlotColumns`).
- validateManifest.js: bound now resolveSlotColumns-based; +widget-id uniqueness; +slotColumns shape check; +reserved-marker ($op/__order) rejection in non-delta manifests (skips `props` subtree).
- Loaders: opt-in `options.mergeStrategy:'delta'` in useAppManifest + useRuntimeManifest (defaults UNCHANGED: v1 deep-merge, v2 full-replace); both return `orphanedDeltaPaths` ref.
- CnWidgetGrid: `columns` prop (default null) + `cnSlotColumns` inject; CnPageRenderer provides `cnSlotColumns` via a getter in provide() (`const self=this`) reading currentPage.config.slotColumns.
- Removed dead SLOT_COLUMNS/getGridColumns from CnWidgetGrid (now in resolveSlotColumns.js).

**Pre-existing failure FIXED in same batch** (per always-fix-preexisting): CnDetailPage `sidebarActive` ignored the `hasTabs` opt-in in the object branch because the `sidebar` prop default is `{enabled:false}` (object, intentional — avoids deprecation warn) not boolean false. Fix: explicit `show:false` suppresses; otherwise non-empty `sidebarTabs` activates past default `{enabled:false}`. (tests/components/CnDetailPageSidebarTabs.spec.js was red on clean branch.)

**Edit-tool gotcha this session:** validateManifest.js uses TAB indentation; multiline Edit old_strings kept failing on leading-whitespace mismatch — fix is single-line mid-line substring anchors (no leading ws to match).

**NOT DONE / follow-ups:** nothing committed (review nc-vue diff first). hydra gate-19 (@e2e) will want `@e2e exclude` reasons on the new spec scenarios at PR time (they're unit-tested, not browser e2e). Pre-existing check:docs prop-mention debt in CnIndexPage/CnActionsBar (search/view-toggle props) left untouched — unrelated. See [[dashboard-clip-and-nesting-fleet-audit-2026-06-14]] for CnDashboardPage context.
