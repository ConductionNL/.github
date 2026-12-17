---
name: ncvue-chunked-esm-unconsumable
description: "nc-vue's chunked-ESM `module` entry (beta.168+) broke consumers two ways — missing leaflet images (fixed, beta.185) and async-chunk 404 under custom_apps (needs publicPath:'auto' in EVERY consumer)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6852ba40-298d-42fe-93cf-b0cde416470d
  hub: hub_build-deps-e2e
  visibility: public
---

When PR #159 moved `module` → `dist/esm/index.js` (chunked ESM, `preserveModules`), consumers broke two independent ways. Filed as nextcloud-vue **#164** (now closed).

**1. Hard build failure — missing leaflet images. ✅ FIXED (beta.185).**
`dist/esm/nextcloud-vue.css` carries leaflet's `url(images/*.png)`, but `copyLeafletImages` only wrote `dist/images/` → `Module not found: Can't resolve 'images/layers.png' in .../dist/esm`. postcss extracts **once per rollup output**, so the images must sit beside *every* emitted stylesheet. Fixed on beta (copies into both `dist/images/` and `dist/esm/images/`).

**2. Async chunks 404 under custom_apps. ⚠️ EVERY CONSUMER MUST FIX ITSELF.**
See [[openbuild-webpack-publicpath-custom-apps]]. `@nextcloud/webpack-vue-config` hardcodes `publicPath: /apps/<app>/js/`, but a custom_apps app is served from `/custom_apps/<app>/js/`. NC routes the wrong URL back into the app → HTML → *"MIME type ('text/html') is not executable"* → the component **silently never mounts** (blank page, no JS exception). Latent until an always-rendered component gets code-split — which the chunked ESM does to CnDetailPage / CnAdvancedFormDialog / CnActionButtons. Fix: `webpackConfig.output.publicPath = 'auto'` (openbuild PR #147). **Only openbuild has it — the rest of the fleet is still exposed on its next clean install.**

**Why it hid:** beta.167's tarball still shipped a *stale single-file* `dist/nextcloud-vue.esm.js` with `module` pointing at it, so apps pinned `^1.0.0-beta.167` kept silently resolving the old bundle. `npm install` now resolves that same range to beta.185 where the file is gone — **it breaks on the next CLEAN INSTALL, not on the next version bump.** If a fleet app suddenly won't build or renders blank, check the *installed* nc-vue version first, not the declared one.

**Verifying an unpublished nc-vue fix inside a consumer:** `npm pack` the worktree and untar it over `node_modules/@conduction/nextcloud-vue` — that reproduces real resolution exactly. Don't hand-patch `dist/` in place: webpack 5 treats `node_modules` as immutable (`snapshot.managedPaths`), so edits are ignored until you `rm -rf node_modules/.cache`.
