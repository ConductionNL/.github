---
name: ncvue-related-geo-title-2026-07-11
description: "nc-vue Related-widget empty-states + Add-footer, duplicate-widget title fix, new CnObjectGeoWidget — all LIVE-VERIFIED, UNCOMMITTED"
metadata:
  node_type: memory
  type: project
  originSessionId: 5f4c7350-103d-4b93-b75a-4aae945e7641
  hub: hub_history
  visibility: public
---

Session 2026-07-11 (continued): three user-requested nc-vue detail-page improvements + a geo widget. All LIVE-VERIFIED on :8080 (cowboy cows detail page). **UNCOMMITTED** in nextcloud-vue (branch feat/index-list-folder-onto-beta), openbuild (development), openregister.

**1. Related widget (CnRelatedObjectsWidget) empty-state + Add footer.**
- Empty state now `NcEmptyContent` with an icon. Contextual label: single `includeGroups` source → "No files yet"/"No notes yet" (via `resolvedEmptyLabel`/`emptyIconName` computeds + `singleSourceKey`); unscoped/multi → "No relations yet". Verified: two widgets showed "No files yet"(paperclip) + "No notes yet"(comment).
- Add footer (`#footer` of CnWidgetWrapper, tabbed path only, `showAddFooter` prop default true): sole `files` source → direct "Add files" NcButton (uploads via `POST /api/objects/{r}/{s}/{id}/filesMultipart`, FormData `files[]`, `buildHeaders(null)`); else NcActions "Add" menu with Upload file + Add note (`POST .../notes {message}`) + emit `add` for other groups. New events: `add`, `file-uploaded`, `note-added`. Also hardened `safeObjectData` (prop can be null while loading → guarded resolvedId/Register/Schema).

**2. Duplicate-Related-widget title bug (the reported one).** `related` & `data` & `object-geo` register with `ownsTitle:true` → their title is edited in their config sub-form into `content.title`, and the generic chrome Title field is hidden (`hasTypeForm`). But CnDetailPage rendered `findWidget(item).title || content.title` — the SEED `def.title:'Related'` shadowed the edited `content.title`, so the first widget's title could never change. Fix = `widgetDisplayTitle(item)` computed in CnDetailPage: for `ownsTitle` types return `content.title || undefined` (content wins), else `def.title || content.title`. Used on the data + related + object-geo `:title` bindings. Verified: the two related widgets now show "Files"/"Notes" (their content.titles) instead of both stuck on "Related".

**3. NEW CnObjectGeoWidget** (+ CnObjectGeoWidgetForm) — view/edit an object's `@self.geo` on a Leaflet map. Renders CnMapWidget on CnWidgetWrapper chrome; click-to-place marker (uses CnMapWidget's existing `@click` → `{lat,lng}` + `L.circleMarker` so NO marker-png needed); footer Save/Cancel/Remove. Save = `PATCH /api/objects/{r}/{s}/{id}` body `{'@self':{geo:<Point|null>}}` — touches ONLY geo. Stored as GeoJSON Point `{type:'Point',coordinates:[lng,lat]}`; reads Point/Feature/FeatureCollection/{lat,lng}. Registered: builtInWidgets `object-geo`, dashboardRegistration (surfaces `['detail-page']`, `ownsTitle`), CnDetailPage `isGeoWidget`+branch+`onGeoSaved` (re-fetch), barrels. Default basemap = OSM `{s}.tile.openstreetmap.org` (the `{s}` subdomain form is REQUIRED — CSP allows `*.tile.openstreetmap.org` but NOT the bare host). Backend: **openregister/lib/Service/Object/SaveObject.php `setSelfMetadata()` now applies `@self.geo` → `setGeo`** on create+update (client-writable, null clears; served copy = same bind-mount dir). Verified end-to-end: OSM tiles paint, click→save→`{"type":"Point","coordinates":[5.1214,52.0907]}` persisted on the object.

**Build gotchas hit + fixed (see [[ncvue-vue-demi-defineComponent-crash]]):** the geo widget (first RETAINED CnMapWidget user in openbuild) surfaced (a) leaflet.css `url(images/*.png)` unresolvable in a consumer build → fixed with a rollup `writeBundle` plugin copying `leaflet/dist/images/*`→`dist/images/` (do NOT externalize leaflet.css — a bare top-level import broke the consumer build), and (b) a vue-demi `defineComponent is not a function` blank-app crash (vue-codemirror6) → fixed by pinning vue-demi to `lib/v2.7/index.mjs` in the `resolve-vue-demi-*` rollup plugin. Both changes are in nc-vue/rollup.config.js.

Tests/gates all green: 256 component tests (incl 9 new geo), eslint clean, check:docs 211/211, check:jsdoc 234/234. Deploy = nc-vue `npm run build` (rollup) → cp dist esm/cjs/css + dist/images/ into openbuild/node_modules → `USE_LOCAL_LIB=false npm run build` → tar js/ to container. Related: [[openbuild-deploy-path-and-cachebust]] (JS hard-cached max-age~6mo; a fresh browser SESSION or browser_close busts it, Cache-API clear does NOT).
