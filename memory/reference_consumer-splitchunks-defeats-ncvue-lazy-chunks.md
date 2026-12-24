---
name: consumer-splitchunks-defeats-ncvue-lazy-chunks
description: "A consumer's splitChunks cacheGroup with chunks:'all' hoists nc-vue's async-imported modules into the eager shared chunk, silently destroying code-splitting"
metadata:
  node_type: memory
  type: reference
  originSessionId: 0636a502-1c54-4b60-a79a-4e1d23324e7e
  hub: hub_build-deps-e2e
  visibility: public
---

**A fleet app's `splitChunks` can silently undo every lazy chunk nc-vue ships.**

pipelinq's `webpack.config.js` had an `ncVue` cacheGroup:

```js
splitChunks: { chunks: 'all', cacheGroups: { ncVue: {
  test: /node_modules[\\/]@conduction[\\/]nextcloud-vue[\\/]/, enforce: true, ... } } }
```

`chunks: 'all'` matches **async chunks too**, so ANY module nc-vue `import()`s dynamically — but which lives inside the package — gets hoisted into the eager `pipelinq-shared-nc-vue.js`. Discovered 2026-07-12 when the new lazily-loaded RVO icon set (1.9 MB) landed in the eager chunk in full: no `pipelinq-cn-icons-rvo.js` was emitted at all, and the shared chunk was 9.0 MB.

**Fix:** set `chunks: 'initial'` on the cacheGroup — the eager shared chunk keeps the sync graph, async imports keep their own chunks. pipelinq: `pipelinq-shared-nc-vue.js` 9.0 MB → **6.8 MB** (RVO out, plus other async modules like the compiled manifest validator correctly split out). openbuild has no such cacheGroup and split correctly without changes.

**How to spot it:** after a build, `grep -c 'rvo-bestelbus' js/<app>-shared-nc-vue.js` (or any known async-only payload). Non-zero = the cacheGroup is swallowing async chunks. Also: a missing `<app>-cn-icons-rvo.js` when the same build in another app emits one.

**Related — the chunk must also be REACHABLE.** `@nextcloud/webpack-vue-config` hardcodes `output.publicPath = '/apps/<app>/js/'`, but a custom_apps-installed app serves from `/custom_apps/<app>/js/`, so async chunks 404 → NC routes them to `index.php` → the browser gets HTML where it expected JS (blank page / failed dynamic import). pipelinq and openbuild both set `output.publicPath = 'auto'` for this reason. Any fleet app WITHOUT that line cannot load a lazy chunk. Verify live: fetch the chunk URL derived from a loaded entry script and assert the body doesn't start with `<`.

See [[ncvue-icon-browser-url-icon-injection]], [[openbuild-webpack-publicpath-custom-apps]], [[ncvue-cnmapwidget-barrel-and-lazy-chunk]].
