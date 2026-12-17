---
name: vue3-webpack-exports-map-alias-and-publicpath
description: "Two fleet-wide Vue 3 build traps: exports-map-only packages break Vue-2-era DIRECTORY aliases (234 resolve errors), and a wrong webpack publicPath returns 200 text/html instead of 404"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-07-31T21:49:23.567Z
  hub: hub_build-deps-e2e
  visibility: public
---

2026-07-31, found migrating **petstore**. Both hit *every* Conduction app the moment its
Vue 3 build starts; neither produces the error you would expect.

## 1. `exports`-map-only packages break DIRECTORY aliases

`@nextcloud/vue@9`, `@nextcloud/dialogs@7` and `vue-router@5` ship an `exports` map with
**no `main` and no `module`**. A Vue-2-era directory alias then resolves to nothing:

```js
'@nextcloud/vue$': path.resolve('node_modules/@nextcloud/vue')   // ✗ resolves to nothing
```

🔑 **webpack applies an exports map to a *package request*, never to an already-absolutised
path.** petstore's first Vue 3 build: **234 × `Can't resolve '@nextcloud/vue'`**.

Fix: alias to the **absolute file**, not the directory — for all three. The playbook had this
documented for `vue-router` only.

## 2. `publicPath` — the wrong path returns **200**, not 404

`@nextcloud/webpack-vue-config` hardcodes `/apps/<app>/js/`. Apps installed under
`custom_apps/` are served from `/custom_apps/<app>/js/`, and the wrong path **does not 404** —
Nextcloud answers **200 with `text/html`**. So the symptom is a MIME refusal plus
`ChunkLoadError`, not a missing file.

🔑 **Vue 2 never surfaced this because it emitted no async chunks.** The Vue 3 dep set splits
`@nextcloud/dialogs@7`, `@nextcloud/files`, `@nextcloud/paths` and `@mdi/js` into 40+.

```js
// first import in EVERY entry point
import { generateFilePath } from '@nextcloud/router'
__webpack_public_path__ = generateFilePath(appName, '', 'js/')
```

Worth a helper in nc-vue — every consuming app in `custom_apps/` will hit this.

## 3. `mount()` renders INSIDE the match; `$mount()` REPLACED it

The shared app template's `<div id="content">` **duplicates** Nextcloud's own
`layout.user.php` wrapper. Vue 2's `$mount('#content')` matched core's outer div and replaced
it, hiding the duplication. Vue 3 renders inside core's wrapper instead. Rename the host
element rather than reasoning about which div wins — I first wrote a comment asserting Vue 3
would leave a dangling wrapper, and live inspection disproved it.

Same family as [[gridstack-dual-package-zero-width-items]] and
[[semrel-green-release-publishes-nothing]]: **a mechanism that looks connected and isn't.**
See also [[vue3-eslint-preset-parser-and-prop-default-crash]].
