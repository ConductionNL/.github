---
name: pages-editor-datasources-refresh-2026-07-12
description: "Pages-editor Register/Schema dropdown went stale (Barn case) — CnAppRoot provide() runs once. Fixed with dataSourcesLoader + stable reactive holder; nc-vue beta.182 published, openbuild rebuilt + live-verified 2026-07-12."
metadata:
  node_type: memory
  type: project
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_programmes
  visibility: public
---

**Symptom (2026-07-12):** a `Barn` schema, correctly linked to register `openbuild-cowboy-production`, did not appear in the pages editor's Schema dropdown. Every backend path returned it (registers list, `/registers/{id}/schemas`, `GET /api/schemas/{id}` — all 200). A reload fixed it.

**Root cause:** `CnAppRoot.provide()` runs **once**, and `cnDataSources` was provided as a **plain value** taken from the `dataSources` prop — a snapshot the host built at app boot. Nothing created after boot could ever appear. OpenBuild's own comment already named it: *"Awaited before mount so the value is fully populated when CnAppRoot's provide() captures it (provide runs once, non-reactively)."*

**Fix (shipped + live-verified):**
- **nc-vue** — new `dataSourcesLoader` prop (`async () => ({registers})`), feeding a **stable reactive holder** `dataSourcesState {value, loading, error, hasLoader}` provided BY REFERENCE and mutated in place (identity never changes → the one-shot provide still sees updates). Same trick as the existing `cnIndexSidebarConfig`. Provided `cnRefreshDataSources()` de-dupes concurrent refreshes and keeps the last good list on failure. Both `CnEditPagesModal` + `CnPageConfigModal` call it from `mounted()` (both are `v-if`-mounted → mount == open). Selects show loading; errors render an NcNoteCard + Retry instead of an empty dropdown. Legacy `dataSources`/`cnDataSources` untouched; descendants resolve `holder.value ?? snapshot`.
- **openbuild** — passes `:data-sources-loader` from **both** builder.js and BuilderHost.vue (BuilderHost's bespoke duplicate loader deleted; both now share `useRegisterPicker`).

**Perf win (big):** `fetchDataSources()` used to fan schema requests over **every register on the instance** (`fetchRegisters()` sorts to hoist the app's own but never filters) → **74 API calls at every app boot** on this instance, for a list only read inside an editor modal most users never open. Now: **0 calls at boot**, and 2 on modal open (bounded `registerScope()` = per-version register + page-referenced + dataRegisters).

**Also fixed en route:** [[openbuild-webpack-publicpath-custom-apps]] (async chunks 404→HTML→blank dashboard); 5 pre-existing nc-vue doc gaps (check:docs 205/211→211/211); CnFormPage JSDoc 89%→100%; openbuild vitest stub missing icon adapters (27→6 failures).

**Status: ✅ MERGED + RELEASED + LIVE-VERIFIED (2026-07-12).**
- nc-vue **#167 → `beta`** (merge 34cf45de); openbuild **#148 → `development`** (merge 08850813).
- npm **`@conduction/nextcloud-vue@1.0.0-beta.187`** is the release that actually contains this (see the race below). openbuild pins `^1.0.0-beta.187`.
- Live-verified twice (pre- and post-merge): created schemas with the app already open → they appeared in the Schema dropdown with **no reload**. Boot register/schema requests measured at **0** (was 74). Test schemas deleted; the cowboy register is back to its original three.
- OpenSpec change `pages-editor-datasources-refresh` (capability `pages-editor-data-sources`) validates strict, all 16 tasks ticked — **not archived yet**.

⚠️ **PUBLISH RACE — the trap to remember.** A parallel session was publishing betas from `beta` all afternoon. My beta.182 was cut from a base *older* than `beta` HEAD (so it was a content regression vs 181), and 185/186 were cut from commits *before* my merge (so they lacked `dataSourcesLoader`). A caret pin of `^182` resolves to **186**, where CnAppRoot has no loader prop → Vue ignores the unknown prop → the pages editor silently degrades to **free-text** register/schema fields. **Always: merge first → publish from the merged HEAD → verify the tarball actually contains your symbol (`npm pack` + grep the dist) → only then pin the consumer.** Don't trust the version number alone.

Also removed a **`node_modules` symlink** accidentally committed onto `beta` (8cf37bb) pointing at an absolute path on one machine — it slipped past `.gitignore` because the pattern was `node_modules/`, and a trailing slash matches only *directories* while a symlink is a file. Slash dropped.

**✅ openbuild test suite now FULLY GREEN — 1172 pass / 0 fail** (was 27 failures; PR **#150** → development, merge d6f27d39). All six survivors were real drift, not flaky tests:

1. **manifest↔registry drift (2)** — one root cause: **two competing registration paths**. `AppDeleteDialogSlot` was hand-injected into `App.vue`'s `customComponents` (bypassing `registry.js`) on the now-stale grounds that "CnAppRoot's validator throws on any kind it doesn't know" — it accepts a **`modal`** kind, and slot components resolve **kind-agnostically** (ADR-036). Registered it properly (new `modal()` factory) and deleted the App.vue special case; `flatRegistry` already unwraps registry entries into customComponents, so wiring is unchanged. Separately, `audit-trail` had been **dead** since VirtualAppDetail's audit tab was normalised to nc-vue's built-in (that tab declares no `component`) — removed. Virtual apps unaffected: they use `runtimeRegistry.js`, which never had it.
2. **`onIconError` (1)** — impl reads the LITERAL src via `getAttribute` to guard an infinite reload loop when the fallback icon itself 404s; the test passed a bare `{src}` stub with no `getAttribute`. Drive it with a real `<img>`.
3. **Step4Review icon previews (3)** — the wizard moved off Blob/File uploads to icon-picker **values** (`payload.iconValue`/`iconDarkValue` → `resolveAppIcon`); tests still built Blobs + stubbed `URL.createObjectURL`, which the component no longer calls.

**Lesson:** a long-red test is usually the code telling you two things drifted apart. Both "unused registry entry" and "unregistered referenced component" pointed at the same dual-registration seam. Live-verified the registry change (custom delete dialog still mounts, `kind:"modal"`, 0 console errors, nothing deleted) — a registry edit changes runtime wiring, so unit-green is not enough.
