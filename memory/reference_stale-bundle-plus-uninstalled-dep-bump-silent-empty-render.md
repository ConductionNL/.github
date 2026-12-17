---
name: stale-bundle-plus-uninstalled-dep-bump-silent-empty-render
description: A bind-mounted NC app can render a blank page with ZERO console errors when the built bundle is older than src/ and node_modules is behind package.json — check mtimes and installed version before debugging component internals.
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-29T11:42:35.613Z
  hub: dev-environment
  visibility: public
---

2026-07-29, hermiq: `/apps/hermiq/` rendered a **completely blank** app area. **Zero JS errors**, every bundle 200, `status.php` 200. The only DOM was:

```html
<div id="content" class="app-hermiq" data-v-app="">
  <div class="hermiq-root"><!----><!--v-if--></div>
</div>
```

`.hermiq-root` (the app's own root) mounted, but `<CnAppRoot>` collapsed to a bare comment node. Nothing threw.

## 🔑 Two independent staleness faults, compounding

| | Expected | Actual |
|---|---|---|
| `@conduction/nextcloud-vue` | `^2.0.7` (bumped in-repo 07-27, *"settings-widget h() render fix"*) | **2.0.5** in `node_modules` |
| `js/hermiq-main.js` | built from current `src/` | built **07-27 12:45** |
| newest source (`App.vue`, `registry.js`) | — | **07-28 08:24** |

`package.json` was bumped but **`npm install` was never run**, and the bundle then predated a day of source changes (including a `development` merge into the feature branch). hermiq is **bind-mounted**, so that stale `js/` is exactly what the browser gets — no `docker cp` step to make the staleness visible.

Fix = `npm install && npm run build` (webpack ~2 min). nc-vue chunk went 9.7 MB → 12.9 MB on 2.0.5→2.0.7.

## 🔑 Diagnose by mtime FIRST, not by component internals

The cheap decisive check is two `ls -l`:

```sh
find src -name "*.vue" -o -name "*.js" | xargs ls -t | head -2   # newest source
ls -l js/<app>-main.js                                            # built bundle
node -e "console.log(require('./node_modules/<dep>/package.json').version)"  # vs package.json
```

## ⚠️ Red herrings that cost time here

- **`#content.__vue_app__._instance === null` is NORMAL** in this stack — it is *not* evidence of an unmount. It reads exactly like "the app was mounted then torn down". It is present on the healthy page too. Don't build a theory on it.
- **`CnAppRoot.vue2.js` / `.vue3.js` in nc-vue's `dist/esm` are Rollup chunk-name disambiguators, NOT Vue-2 vs Vue-3 builds.** The barrel exporting `CnAppRoot.vue2.js` looks alarming and is fine.
- `ERR_CONNECTION_RESET` on `collectives-*.css` / `firstrunwizard-style.css` in the console belonged to *other* apps — unrelated noise.

## Verify the fix in a FRESH browser context

NC's `?v=` cachebuster does **not** change on an in-place rebuild, so a warm tab keeps running the pre-fix bundle — same trap as [[api-green-is-not-ui-green]]. Close the Playwright page and re-navigate (empty cache) before believing either a pass or a fail.

Related: [[ncvue-dist-sideeffects-treeshake-empty-render]] (a *different* cause with the same silent-empty-render signature), [[nc-immutable-cache-bust]].
