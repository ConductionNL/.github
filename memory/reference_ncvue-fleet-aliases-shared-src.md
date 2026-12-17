---
name: ncvue-fleet-aliases-shared-src
description: "All fleet apps webpack-alias @conduction/nextcloud-vue to the shared ../nextcloud-vue/src, so a src fix reaches every app on rebuild without a version bump; the published dist fails procest's webpack build."
metadata:
  node_type: memory
  type: reference
  originSessionId: 23ae303f-b878-4b20-a90c-7260446c2e8f
  hub: hub_build-deps-e2e
  visibility: public
---

Verified 2026-07-11 (CnMapWidget leaflet.css fix rollout): every local fleet app —
procest, openregister, launchpad, opencatalogi, pipelinq — has a webpack alias
`@conduction/nextcloud-vue` → `../nextcloud-vue/src` (the shared main checkout),
gated by `USE_LOCAL_LIB` (default true). Consequences:

- A fix edited into the shared `nextcloud-vue/src` reaches ALL apps on their next
  local rebuild — **no per-app package.json version bump is needed** for the fix to
  land at runtime. The `@conduction/nextcloud-vue` pin in each app's package.json is
  effectively **cosmetic metadata** for local dev; it only matters for CI/production
  builds that set `USE_LOCAL_LIB=false`.
- Building an app against the **published dist** (`USE_LOCAL_LIB=false`) can FAIL:
  procest's webpack errored with `"." is not exported under conditions [require,...]`
  for `@nextcloud/paths`, `@nextcloud/notify_push`, `@nextcloud/files` when consuming
  `dist/nextcloud-vue.cjs.js`. This is why procest builds from src, and why bumping a
  pin then rebuilding against the dist is not a safe verification path.
- Therefore "bump the fleet to a new beta" is usually churn: apps that build from src
  already have the fix; apps on a local `.tgz` override (opencatalogi) risk having
  in-progress work disrupted by a repoint.

The map-view basemap only renders in procest — the other four apps don't use
CnMapWidget/CnMapPage at all (grep=0). See [[ncvue-app-lib-resolution-and-beta-publish]]
and [[ncvue-fix-needs-every-consumer-rebuilt]].

**Correction, launchpad (seen 26 Oct 2026, session 2c393fa6).** Launchpad no longer has this alias. Since 11 Oct 2026 its `webpack.config.js` resolves `@conduction/nextcloud-vue` from `node_modules` at the pinned version, because the alias silently built a 2.54-era branch of the sibling checkout and the start page lost its greeting and date line. For launchpad the pin is NOT cosmetic: an nc-vue change reaches it only through merge, promotion to `main` (npm), a version bump, then a rebuild. A build brief claiming the alias was wrong and hid this release chain. To build against a local checkout on purpose: `npm i ../nextcloud-vue/` and build the library there. Read each app's `webpack.config.js` before relying on this memory.

**Oct 2026 update:** the alias bit in the other direction. On 11 Oct launchpad's webpack config aliased `@conduction/nextcloud-vue` to `../nextcloud-vue/src` whenever that folder existed, and the shared clone sat on `feat/nc-dashboard-widget-flag` (about 2.54) while package.json asked ^2.67.0, so :8080 showed no greeting or date and a plain blue banner. launchpad and pipelinq removed the alias; decidiq and openregister have it opt-in (`USE_LOCAL_LIB=true`); the lane listed portaliq, decidesk, doriath, hermiq, hrmq, fx-learniq and several fx-* clones as still having it (not verified). The shared clone must never be assumed current: either build against the released npm package or pin the clone to a known version before trusting a live check.
