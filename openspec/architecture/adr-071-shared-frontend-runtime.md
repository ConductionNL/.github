# ADR-071: The Shared Frontend Runtime Lives in @conduction/nextcloud-vue

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

The frontend sweep (22 apps) found the plumbing layer — not components —
is the biggest source of copy-fork drift:

- **No shared HTTP client.** ~150+ hand-set `requesttoken` headers across
  the fleet using **three different CSRF idioms**; scholiq alone has 31 view
  files with raw inline `fetch()`; openregister 154 raw fetches,
  softwarecatalog 109, zaakafhandelapp 116; at least three private JSON
  wrappers (procest `taskApi`, pipelinq `exportApi`, larpingapp `graphql.js`)
  plus softwarecatalog's `orClient.js` re-implementing nc-vue transport.
- **A hand-rolled "generic OR object store" exists in 6 apps in 4 variants**
  (`src/store/modules/object.js`): live in scholiq/shillinq/planix (bypassing
  the lib's `createObjectStore`), dead-but-present in hermiq/petstore/
  portaliq; openbuild (77 ln) and doriath (85 ln) wrote parallel generic
  stores. ADR-026 governs the migration; the enabler is that the lib store
  was historically incomplete.
- **Boot boilerplate**: ~100 lines of near-identical Vue+Router+Pinia+
  registerIcons+buildManifest main.js in every Tier-4 app (~700 duplicated
  lines fleet-wide), plus six `initializeStores()` glue variants and two
  `pinia.js` variants.
- **The ADR-037 manifest-fragment merge is implemented twice** in app-land:
  `launchpad/src/utils/mergeManifestFragments.js` vs
  `shillinq/src/utils/mergeFragmentIntoManifest.js` (the lazy variant) —
  core manifest semantics forked outside the library that defines them.
- **Utility forks everywhere**: `getTheme.js` ×4 apps, `getValidISOstring`
  ×2, `formatBytes` inline in ~27 files, blob-download inline in 16+ files,
  CSV builders in ≥8 files (doriath `utils/csv.js`, decidesk memberImport,
  procest caseExportHelpers…), ~30 ad-hoc `Intl.NumberFormat`/date sites,
  `dashboardData.js` fetch-memoiser written twice under the same filename
  (pipelinq 295 ln, decidesk 114 ln).

## Decision

nc-vue (@conduction/nextcloud-vue) owns the frontend runtime. It ships, and
apps MUST consume instead of hand-rolling:

1. **`cnFetch` / `cnFetchJson`** — one HTTP client: baseURL resolution, the
   single blessed CSRF/requesttoken idiom, JSON envelope handling (ADR-050),
   error normalisation. Raw `fetch()` with a hand-set requesttoken in app
   code is review-blocking once shipped.
2. **`createObjectStore`** (exists) is the only generic OR object store.
   The six app-local `store/modules/object.js` variants and the openbuild/
   doriath parallels are deleted (dead copies immediately; live ones per
   ADR-026 migration).
3. **`bootstrapCnApp()`** — one boot helper (Vue app creation, router from
   manifest, Pinia, icon registration, fragment merge, store init). Target:
   an app's main.js is ~15 lines of configuration.
4. **Manifest-fragment merging is library code** — seeded from shillinq's
   lazy variant; the two app-land implementations are deleted.
5. **A util barrel**: date/currency/filesize formatters, ISO-string
   validation, CSV build + blob download, theme detection,
   `useDashboardData()` memoised fetch composable.
6. Existing lib capabilities are used before building: `CnMassImportDialog`
   / `CnMassExportDialog` (hand-rolled import wizards exist in 5 apps and
   export dialogs in 3 despite the lib versions), declarative
   `stats-block`/`chart` widgets (KPI SFC sprawl: scholiq 13, shillinq's BBV
   set + mixin, hermiq 4, petstore ChartByFieldWidget).

## Known violations at HEAD (2026-07-26)

Listed per app in the sweep report (`FLEET-DRIFT-SWEEP-2026-07-26.md`):
raw-fetch fleets (scholiq, zaakafhandelapp, openregister, softwarecatalog),
object-store variants ×8, fragment-merge ×2, dashboardData ×2, util forks
above; docudesk's parallel `Dd*` design system (DdPagination, DdDataTable,
DdIndexPage, DdCardGrid, DdSearchBar…) is the largest single-app frontend
drift and migrates onto lib built-ins.

## Consequences

- CSRF handling, envelope parsing, and boot fixes ship once; NC34-class
  breakages (e.g. the `OC.Notification` removal) get one fix point.
- The lib takes on public-API discipline for these utilities; absorption
  wave sequenced with ADR-072's component pipeline.

## Related
ADR-004 (frontend), ADR-026 (store migration), ADR-036/037 (manifest v2 +
fragments), ADR-050 (envelope), ADR-061 (bundle/boot hygiene), ADR-072
(component absorption), ADR-073 (Vue 3 line).
