---
name: openbuild-virtual-app-no-local-rebuild
description: "Don't try to rebuild a deployed OpenBuild virtual app's JS bundle locally to swap nc-vue versions — it breaks the app"
metadata:
  node_type: memory
  type: reference
  originSessionId: f06ab5bb-d11a-4ae3-94ca-63341a08542f
  hub: hub_build-deps-e2e
  visibility: public
---

Deployed OpenBuild virtual apps (e.g. `custom_apps/petstore`) are the **app-template scaffold cloned + customized by OpenBuild's deploy pipeline**. Their `js/` bundle is **gitignored** and was built by that pipeline against a **deploy-time nc-vue SOURCE checkout** (via the `localLib` webpack alias `../nextcloud-vue/src`), NOT from npm. There is **no occ/CLI deploy command** to regenerate it; re-deploy happens through OpenBuild (publish/deploy a version) or external CI.

**Do not rebuild the bundle locally to change nc-vue versions.** Tried 2026-06-30 to bump petstore from nc-vue beta.101→beta.142 for the widget-cog "chrome gap" fix ([[manifest-v2-renderer-chrome-gap]]); it broke the app and could not be cleanly restored. Each installable nc-vue version had a DIFFERENT incompatibility with the deployed manifest+app:
- **beta.142**: renders some widgets but the cross-app `decidesk-integration-init.js` (a global integration script every OpenBuild app loads) crashes on `useNcFormBox` returning undefined; data binding also misfired.
- **beta.101 (npm)**: builds, but its built-in widget registry **lacks `stats-block`** ("Unknown widgetKey stats-block") → page body renders empty (the app's `src` doesn't register widgets; it relies on nc-vue's built-in registry).
- **beta.3 (committed scaffold version)**: too old → mounts but renders nothing.

So the cog/detail-page fix is **not a single-app upgrade** — it needs the **coordinated fleet nc-vue beta rollout** (apps + every cross-app integration script rebuilt together = the "stuck beta publish" work [[procest-leaf-restructure-and-ncvue-publish-block]]).

**Build-dep traps hit when forcing a local build (Vue 2.7 app):** must run `npx vue-demi-switch 2.7 vue` (postinstall skipped by `--legacy-peer-deps`/`--ignore-scripts` → `hasInjectionContext not found in vue-demi`); pin `@nextcloud/axios@2.5.2` (2.6.0 dropped the CJS `require` export that @nextcloud/vue 8's dist needs); pinia must be ~2.1.x for Vue 2.7 [[vue27-pinia-vueuse-pin]]; the eslint ERESOLVE conflict is devDeps-only (safe to `--legacy-peer-deps` past for a build). `npm ci` from the committed lock builds cleanly (beta.3) because it runs postinstalls.

To restore a broken virtual-app bundle: **re-deploy via OpenBuild**, don't rebuild locally.
