---
name: ncvue-fix-needs-every-consumer-rebuilt
description: An nc-vue component fix (e.g. CnFilesWidget/CnDetailPage) only appears in an app after THAT app is rebuilt against the new beta — each consuming app bundles its own copy
metadata:
  node_type: memory
  type: reference
  originSessionId: 353ace22-7bf3-4c5f-b15b-1a2b640480cf
  hub: hub_build-deps-e2e
  visibility: public
---

nc-vue is bundled into each app's webpack output, so publishing a fix to a new beta (e.g. beta.168) does **nothing** for a page until the app rendering it is rebuilt+redeployed against that beta. The same detail/widget surface (CnDetailPage with Data/Audit/Related/Files) is rendered independently by **openregister** (generic object view), **opencatalogi** (publications), and **openbuild** virtual apps — a fix to `CnFilesWidget`/`CnDetailPage` must be built into **all three** to show everywhere.

Per-app build gotchas when forcing a published beta over the local-src alias:
- **openregister**: `webpack.config.js` aliases `@conduction/nextcloud-vue` → `../nextcloud-vue/src` when that dir exists. Build with `OR_SKIP_LOCAL_NCVUE=1 npm run build` to use `node_modules` instead. (Also install with `--legacy-peer-deps`.)
- **opencatalogi**: `useLocalLib` already hard-forced `false`; its dep may be pinned to a local `.tgz` (demo branches) — `npm install @conduction/nextcloud-vue@<ver> --legacy-peer-deps` overrides node_modules; **restore package.json/package-lock afterward** to keep the WIP branch pristine (the deployed `js/` is what matters, not the committed dep).
- **openbuild**: `USE_LOCAL_LIB=false npm run build` (its `../nextcloud-vue/src` usually doesn't exist relative to worktrees, so alias is off anyway).

Deploy = `docker cp js/. nextcloud:/var/www/html/custom_apps/<app>/js/` + `chown -R www-data:www-data`. openregister/opencatalogi have no separate `css/` dir (CSS inlined). Verify a fix landed: `grep -l '<new-css-class-or-string>' js/*.js`. After deploy, sanity-check the app loads with **0 console errors** (a 20+ beta jump can regress). Browser holds unversioned bundles — [[dev-instance-unversioned-js-stale-bundle]] (close+re-nav). Related: [[ncvue-app-lib-resolution-and-beta-publish]], [[openbuild-virtual-app-no-local-rebuild]].
