---
name: openbuild-webpack-publicpath-custom-apps
description: "NC webpack preset hardcodes publicPath=/apps/{id}/js/ but custom_apps apps serve from /custom_apps/{id}/js/ — async chunks return HTML, browser refuses on MIME, component renders blank. Fix: publicPath:'auto'."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_build-deps-e2e
  visibility: public
---

`@nextcloud/webpack-vue-config` hardcodes `output.publicPath = '/apps/{appId}/js/'`. An app installed under **custom_apps** is served from `/custom_apps/{appId}/js/`. So webpack requests its **async chunks** from a path Nextcloud routes into the app, which returns the app's HTML shell → browser logs:

> Refused to execute script from '…/apps/openbuild/js/…-chunk.js' because its MIME type ('text/html') is not executable

…and the component **silently never mounts** (blank page/dashboard, no JS exception).

**Latent until an always-rendered component gets code-split.** OpenBuild lived with this for ages because only rarely-used components (NcColorPicker, FilePicker) were chunked. It turned fatal on 2026-07-12 when `@conduction/nextcloud-vue` resolved via its `module` entry (`dist/esm/index.js`, chunked ESM) — webpack then split **CnDashboardPage / CnAdvancedFormDialog / CnActionButtons** into their own chunks and every virtual app's dashboard rendered empty.

**Fix** (openbuild `webpack.config.js`, after the preset is imported):
```js
webpackConfig.output = { ...webpackConfig.output, publicPath: 'auto' }
```
`'auto'` derives the base from the executing script's own URL → correct under **both** `apps/` and `custom_apps/`. Verify: `grep -o '"/apps/{app}/js/"' js/{app}-*.js` must return nothing after a rebuild.

Two people hit and fixed this independently the same day (my worktree + the `openbuild` main checkout), so expect a **merge conflict** on this hunk.

Diagnosis tip: the failure looks like a 404/MIME error but the file IS on disk with correct perms. Compare the `<script src>` the page actually loaded (`/custom_apps/…`) against the chunk URL in the console error (`/apps/…`) — the mismatch is the whole bug. See [[openbuild-deploy-path-and-cachebust]], [[ncvue-dashboard-widget-tree-shake-and-chunk-css]].
