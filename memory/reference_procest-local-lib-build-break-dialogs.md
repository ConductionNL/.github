---
name: procest-local-lib-build-break-dialogs
description: "procest's default webpack build breaks on nc-vue local source (spawnDialog/@nextcloud/dialogs v3 vs v6); build with USE_LOCAL_LIB=false"
metadata:
  node_type: memory
  type: reference
  originSessionId: 13c65edd-e988-40d7-8874-89f945c2a9ce
  hub: hub_build-deps-e2e
  visibility: public
---

procest's webpack aliases `@conduction/nextcloud-vue` to the sibling `../nextcloud-vue/src` whenever that dir exists (`USE_LOCAL_LIB` default true). Since nc-vue added `useAppInstaller` → `@nextcloud/password-confirmation` (needs `@nextcloud/dialogs` v6's `spawnDialog`), the default `npm run build` now **fails**: procest pins `@nextcloud/dialogs` ^3.2.0 and force-aliases it to its own node_modules, so `spawnDialog` is not found and `procest-main.js` never emits (build "compiled with errors").

**Workaround to ship a procest-only change:** `USE_LOCAL_LIB=false npm run build` — uses the published lib dist (beta.162/164, no password-confirmation import), builds clean. procest's own files (manifest.json, src/) still bundle normally.

**Proper fix (APPLIED 2026-07-11):** procest `package.json` now pins `@nextcloud/dialogs` ^6.4.2 + adds `@nextcloud/password-confirmation` ^5.3.2 (matching nc-vue), installed into node_modules — the default `npm run build` (local nc-vue source) resolves `spawnDialog` again. Major v3→v6 bump; procest only uses stable `showError`/`showSuccess` so low risk. NOTE procest declares `@nextcloud/vue` ^8.39.0 yet runs Vue 2.7 (vue-demi-switch 2.7) and the app renders fine — pre-existing, don't touch. Same trap hits any consumer that local-aliases nc-vue AND still pins dialogs v3 (pipelinq, softwarecatalog still ^3.2.0). [[ncvue-fix-needs-every-consumer-rebuilt]] [[openregister-build-deps-legacy-peer]]

⚠️⚠️ **THE v6 BUMP ALONE IS NOT ENOUGH — it trades one build break for another.** dialogs v6 pulls in a **FilePicker chunk that imports node's `path`**, and webpack 5 no longer auto-polyfills node core modules → `Module not found: Can't resolve 'path'`, bundle never emits. You MUST also add:
```js
webpackConfig.resolve.fallback = { ...(webpackConfig.resolve.fallback || {}), path: false }
```
(Apps only use the toast APIs, so FilePicker never executes — an empty module is safe. Mirrors pipelinq's pre-existing `stream: false`.) procest escaped this only because its build happened to tree-shake the FilePicker chunk away; decidesk did not.

**HARD PROOF (decidesk, real local-nc-vue-source build, 2026-07-12):** pre-fix (dialogs 3.2.0) → EXIT 1, 2 errors, `spawnDialog` not found, no bundle. v6 + style alias only → spawnDialog fixed but `Can't resolve 'path'`, still no bundle. + `path:false` → **EXIT 0, 0 errors, bundle emitted.**

**FLEET ROLLOUT 2026-07-12.** An app breaks ONLY if it BOTH pins dialogs v3 (no `spawnDialog` — v5.3.8+ and v6 have it) AND force-aliases `@nextcloud/dialogs` to its own node_modules (`webpackConfig.resolve.alias['@nextcloud/dialogs']`). Apps without the forced alias resolve nc-vue's own v6 and are fine. 9 apps qualified → PRs opened to `development`, auto-merge armed: decidesk#125, doriath#59, hrmq#15, openbuild#144, pipelinq#369, planix#25, scholiq#58, shillinq#383, softwarecatalog#85. Already OK: docudesk, launchpad, openregister, opencatalogi, zaakafhandelapp, procest.

⚠️ The `style.css$` alias MUST be registered BEFORE the bare dialogs alias — enhanced-resolve applies the FIRST matching alias, and the bare key maps the package to its DIRECTORY, so `@nextcloud/dialogs/style.css` (imported by nc-vue `useAppInstaller.js:26`) would otherwise resolve to a non-existent root style.css.

**DON'T "fix" the apps that hardcode `useLocalLib = false`** (opencatalogi, pipelinq, shillinq). They were NOT disabled because of this dialogs bug (they predate it: 2026-06-26/07-05/07-06). They deliberately build against the PUBLISHED dist. The sibling `nextcloud-vue/` checkout is typically **STALE and on a WIP branch** (beta.141 on 2026-07-12) while apps declare beta.167–177 — so flipping useLocalLib on would silently build them against an OLDER lib = regression. openbuild has the right pattern: a version-satisfaction guard that auto-disables local-lib when the sibling is behind the declared range. Verify sibling version before ever re-enabling.

⚠️ App CI does NOT catch this: CI has no sibling `nextcloud-vue/` dir, so `useLocalLib` is false and CI builds against the PUBLISHED lib. Only a LOCAL dev build exercises the broken path. CI on these PRs only proves the v3→v6 bump doesn't regress app code (all 9 use just showError/showSuccess/showWarning — stable across v3→v6).

Note: full builds are ~80s normally but took 9–22 min on 2026-07-11 due to a TRANSIENT WSL load spike (avg 130–288) from stacking multiple webpack builds + the 7-session browser pool; load returned to ~3 once builds drained. Don't chase it; just avoid running several full production builds concurrently. WSL DNS also dropped mid-run (getent fails, curl HTTP 000) — transient, recovers in ~30s; retry rather than diagnose.
