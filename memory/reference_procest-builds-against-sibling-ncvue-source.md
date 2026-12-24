---
name: procest-builds-against-sibling-ncvue-source
description: "procest builds against the local ../nextcloud-vue/src checkout (USE_LOCAL_LIB), so WIP nc-vue dep bumps break its build"
metadata:
  node_type: memory
  type: reference
  originSessionId: b0c6daec-f0a3-4bc3-a097-c4c2f9cffbbb
  hub: hub_build-deps-e2e
  visibility: public
---

procest's [webpack.config.js](procest/webpack.config.js) aliases `@conduction/nextcloud-vue` → sibling `../nextcloud-vue/src` whenever that dir exists (`useLocalLib`, unless `USE_LOCAL_LIB=false`). So procest bundles the **local nc-vue checkout source**, NOT the npm-installed package — and building with `USE_LOCAL_LIB=false` against published beta regresses procest's dashboard (KPI widgets render as `.cn-dashboard-page__unknown` "Widget not available", because procest's widget defs are coupled to the checkout's WIP `CnWidgetGrid/registerDashboardWidgets.js`).

Consequence (hit 2026-07-11): the WIP nc-vue checkout advanced to `@nextcloud/dialogs@^6` + a new `useAppInstaller.js` composable (pulled via the barrel → bundled even if procest doesn't use it). procest was on `@nextcloud/dialogs@^3.2.0`, so the local build broke on `spawnDialog` + missing `@nextcloud/dialogs/style.css`. Fix that unblocked it:
1. `npm install @nextcloud/dialogs@^6.4.2 @nextcloud/password-confirmation@^5.3.1` in procest (NO `--legacy-peer-deps`; openregister already runs dialogs v6 on the same NC8 stack so it resolves clean).
2. dialogs v6 ships CSS at `dist/style.css` via the `exports` map, but procest's webpack resolves the raw `style.css` subpath and can't find it → add alias `'@nextcloud/dialogs/style.css$': node_modules/@nextcloud/dialogs/dist/style.css`.
3. `npm run build` (default = local checkout). js/ is bind-mounted into the `nextcloud` container, so it's live immediately. Bust the unversioned-JS browser cache with a fresh browser context (`browser_close` + re-nav). [[dev-instance-unversioned-js-stale-bundle]]

Rounded-corner bug: nc-vue `src/css/dashboard.css` gave `.cn-dashboard-grid .grid-stack-item-content:has(.cn-widget-wrapper)` a `border: 1px solid` + white bg + square corners, so the outer square peeked behind the inner rounded `.cn-widget-wrapper` (16px). The detail-page grid was already fixed (`.cn-detail-page__grid` reset to `border:none;background:transparent;box-shadow:none`); the plain dashboard grid was missed. Fix = mirror that reset on the dashboard rule. [[ncvue-fix-needs-every-consumer-rebuilt]]
