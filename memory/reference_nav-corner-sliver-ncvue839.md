---
name: nav-corner-sliver-ncvue839
description: White sliver at top of app-navigation (near collapse toggle) is an @nextcloud/vue <8.39.0 layout bug on Nextcloud <34
metadata:
  node_type: memory
  type: reference
  originSessionId: 36574266-4946-4e08-9c0f-a4af42d1bfc8
  hub: hub_ui-layer-traps
  visibility: public
---

A small white curved sliver appearing at the top of the app-navigation panel,
next to the collapse toggle, is caused by an **@nextcloud/vue version < 8.39.0
running on a Nextcloud server older than 34** (dev container is NC 32).

**Root cause:** NC 34 introduced a new app layout where `.app-content` is a
rounded card (`border-radius: 16px 0 0 16px`). @nextcloud/vue **8.39.0** added a
guard `isLegacy34 = (window.OC.config.version major) < 34` (in
`dist/chunks/legacy-*.mjs`) that applies `content--legacy` /
`app-navigation--legacy` modifiers to keep the old flush, square layout on
NC < 34. Versions ≤ 8.38.0 lack this guard (their legacy module only knows
`< 32`), so they unconditionally render the rounded layout — the rounded white
`.app-content` corner pokes past the still-square translucent `.app-navigation`
at the seam = the sliver. Not decorative CSS, not a CnAppRoot/nldesign issue.

**Diagnose:** in the browser, `getComputedStyle(document.querySelector('.app-content')).borderRadius`
— `16px 0px 0px 16px` = affected; `0px` (+ `app-navigation--legacy` class) = fine.

**Fix:** bump `@nextcloud/vue` to `^8.39.0`. NOTE: some apps (e.g. openregister)
ALSO pin it in the npm `overrides` block — the override is the binding
constraint, so bump BOTH the direct dep and the override, then
`npm install --package-lock-only`. `js/` is gitignored fleet-wide, so the PR is
just package.json + package-lock.json; CI rebuilds the bundle on release.
Some repos need `--legacy-peer-deps` for the lockfile regen (pre-existing
eslint/webpack peer conflicts).

**2026-05-25 fleet sweep (11 PRs, all base `development`, all → 8.39.0, all
admin-merged — the red CI checks were pre-existing PHP/lint/composer debt
unrelated to a package.json-only change):** openregister#1917, opencatalogi#685,
pipelinq#555, procest#609, mydash#300, softwarecatalog#300, zaakafhandelapp#252
(was tilde `~8.36.0`), deskdesk#42, doriath#48, planix#241, docudesk#262.
Already clean (8.39.0): openconnector, larpingapp, decidesk, openbuilt, scholiq,
shillinq, nextcloud-app-template, nextcloud-vue. The sliver also self-resolves
once the server upgrades to NC 34+.

**docudesk shared-chunk mount gotcha (found during this sweep, already fixed on
`development`):** docudesk's webpack.config.js `splitChunks` hoists
Vue/@nextcloud/vue/vendor into `<app>-shared-vendor.js` + `<app>-shared-nc-vue.js`.
Webpack defers the entry (`s.O(...)`) until those chunks load, so the PHP
template MUST `Util::addScript` both shared chunks BEFORE `-main`/`-settings`
(see `templates/index.php`, mirror of the Dashboard widgets). If not, the entry
never executes, the app silently never mounts, and there is NO console error.
The local dev checkout had a stale May-23 bundle + pre-fix templates; updating
to development (or hand-adding the two addScript lines + OPcache graceful) fixes
local mount without a rebuild since the shared chunk files already exist in js/.

Related: [[shared-deps]], [[vue-logic-in-ncvue]].
