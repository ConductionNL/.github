---
name: schema-icon-in-search-and-editor
description: "Schema MDI icon now renders in NC unified search results + is settable in the OpenBuild schema editor Configuration tab"
metadata:
  node_type: memory
  type: project
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_platform
  visibility: public
---

A schema's `icon` (an MDI name like `Dog`, stored PascalCase in `oc_openregister_schemas.icon`) now (a) renders next to its objects in NC top-bar search and (b) is settable in the OpenBuild schema editor. Built 2026-06-28.

## How the search icon renders (openregister PR#234, branch feat/unified-search-register-resolution)
- NC unified search (`SearchResult.vue`) only paints a result thumbnail from a **real URL** — an icon-class name or a `data:` URI passed as `icon` is dropped into the CSS class and not shown. So a same-origin SVG URL is required.
- `lib/Service/MdiIconRenderer.php` — curated map of `@mdi/js` path data (pet-store + common entity icons: dog/cat/account/tag/shape/cartoutline/stethoscope/clipboardpulse/...); `has()/svg()/dataUri()`; normalises "Dog"/"mdi-dog"/"mdiDog"→"dog". Long path lines wrapped in `// phpcs:disable Generic.Files.LineLength.MaxExceeded`.
- `lib/Controller/IconController.php` + route `GET /api/icon/mdi/{name}` (#[PublicPage], cacheable) → serves the glyph as `image/svg+xml`; unknown name → 404.
- `lib/Search/ObjectsProvider.php` — icon precedence: schema icon (URL via icon endpoint, passed as **thumbnailUrl**, rounded=false) > deep-link app icon class > `icon-openregister`. ALSO: `resolveSchemaName/resolveSchemaIcon/resolveRegisterName` now call `find(..., _multitenancy:false, _rbac:false)` — without this a result whose schema is in another org than the active one threw → subline showed the bare id (e.g. "· 4309" instead of "· Pet"). This fixed BOTH the icon and the name.
- phpstan baseline: added 4 ObjectsProvider entries for the env-independent `find()` named-arg pattern (RegisterMapper/SchemaMapper find ×_multitenancy/_rbac). Unit test `tests/Unit/Service/MdiIconRendererTest.php`.
- Pet-store schema icons set via API (PUT `/index.php/apps/openregister/api/schemas/{id}` body `{"icon":"Dog"}` — invalidates the request-scoped SchemaMapper cache; raw SQL UPDATE does NOT, but APCu clears on container restart). pet=Dog, owner=Account, category=Shape, tag=Tag, order=CartOutline, visit=Stethoscope, medicalRecord=ClipboardPulse.

## How the icon is set in the editor (nextcloud-vue PR#61 → beta)
- `src/components/CnSchemaFormDialog/CnSchemaConfigurationTab.vue` — added an "Icon (Material Design Icon name, e.g. Dog)" NcTextField bound via a `$set`-based `setIcon()` (so a missing `icon` key becomes reactive), next to the Searchable toggle. `icon: null` added to new-schema defaults in CnSchemaFormDialog.vue. Also fixed the stale toggle label "Searchable in SOLR" → "Searchable (appears in Nextcloud unified search)".
- The schema editor has NO MDI icon-PICKER (CnIconPicker only enumerates the fixed DASHBOARD_ICONS registry, which won't contain arbitrary MDI names) — a plain text field is the faithful control for a free MDI name.

## openbuild deploy (consumes nc-vue)
- openbuild webpack aliases `@conduction/nextcloud-vue` → local `../nextcloud-vue/src` IFF the local version satisfies the declared range (`^1.0.0-beta.138`; local is beta.141 → used). So rebuilding openbuild bundles local nc-vue edits.
- `npm run build` (≈2 min) → `js/openbuild-{main,builder,settings}.js` (js/ is **gitignored** — CI-built). openbuild is NOT bind-mounted: deploy via `docker cp js/. nextcloud:/var/www/html/custom_apps/openbuild/js/` + `chown -R 1000:1000` + bump `appinfo/info.xml <version>` (0.5.48→0.5.49) + `UPDATE oc_appconfig SET configvalue='0.5.49' WHERE appid='openbuild' AND configkey='installed_version'` + cache-bust. The openbuild info.xml bump was NOT committed (the nc-vue feature isn't published to npm yet — "stuck beta publish block" — so a repo bump would be premature; the bump is a local-demo deploy artifact).

[[nc-unified-search-magic-table-gap]] [[openbuild-edit-flows-ui]]
