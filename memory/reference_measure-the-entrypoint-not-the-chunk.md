---
name: measure-the-entrypoint-not-the-chunk
description: "ls on one emitted .js reports a fraction of what a page actually loads — read webpack's ENTRYPOINT total; and splitChunks predicates must key on chunk.runtime, not chunk.name, or async chunks escape the exclusion"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-16T17:02:18.628Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

**`ls -l js/<entry>.js` is NOT what the page loads.** Measured 2026-08-16 on
hermiq's companion bundle: `ls` said **1,794,129 bytes** and I reported it as the
per-page cost. Webpack's own stats said the `companion` **ENTRYPOINT** was
**14.1 MiB across three files** — `hermiq-companion.js` plus
`hermiq-shared-nc-vue.js` plus `hermiq-shared-vendor.js`. **Off by 8×, and the
`ls` number looked authoritative.**

🔑 **Read the `Entrypoints:` block webpack prints, or `stats.entrypoints[name].assets`.**
A cacheGroup silently makes an entry multi-file.

## The failure that number was hiding

An entry attached with `\OCP\Util::addInitScript` gets **exactly one** `<script>`;
there is no PHP `load()` to attach shared chunks first. Leaving such an entry
inside `splitChunks.cacheGroups` means the page receives one of its three files.

⚠️ **The emitted bundle is NOT a deferred stub** — no `__webpack_require__.e(...)`,
so nothing announces it. It simply requires modules hoisted into a chunk nobody
loaded. Compare: an ASYNC chunk in that position *does* emit `.e()` and fails
loudly with `ChunkLoadError`.

## chunk.name is the wrong key

```js
// WRONG — async chunks have neither name
chunks: (chunk) => chunk.name !== 'agent-leaf' && chunk.name !== 'companion'

// RIGHT — runtime names the ENTRY and is carried by async chunks
const SELF_CONTAINED = ['agent-leaf', 'companion']
const rt = typeof chunk.runtime === 'string' ? [chunk.runtime] : Array.from(chunk.runtime ?? [])
chunks: (chunk) => !SELF_CONTAINED.includes(chunk.name)
                && !rt.some((r) => SELF_CONTAINED.includes(r))
```

**nc-vue calls `defineAsyncComponent` internally**, so any consumer's graph
contains async chunks. Under the name-only test their nc-vue modules were hoisted
straight back into the shared chunk, and the bundle carried
`n.e("hermiq-shared-nc-vue")` on paths the FAB and chat panel happen not to take.

🔴 **It rendered, the panel opened, it fetched nothing extra, and it was one
interaction from `ChunkLoadError`.** I had already watched it work in a browser and
was about to call it verified. The thing that caught it was a build assertion
grepping the emitted bundle for `hermiq-shared-` — **a check that failed on a
bundle I had personally seen succeed.**

## Cheap post-build assertions worth keeping

- size ceiling on the emitted eager file
- `__webpack_require__.e(` **absent** for a self-contained entry
- the shared chunk names **absent** from the source
- exactly **one** JS asset emitted for that entry

## Related traps hit in the same session

- **`new Vue({render})` in a Vue 3 app** → `TypeError: r.default is not a
  constructor`. That error is itself proof the bundle had never been run.
- **Nextcloud 34: `document.body.className` is the EMPTY STRING on every page.**
  No `OC.appName`, no `#content` class, no meta tag names the active app. Any
  "which app am I on?" guard written against a body class **can never fire** —
  match the URL (`/(^|\/)apps\/<id>(\/|$)/`).
- **A rebuild does not move NC's `?v=`**, so the browser serves the old bundle;
  `transferSize: 0` in `performance.getEntriesByType('resource')` is the tell.

See [[consumer-splitchunks-defeats-ncvue-lazy-chunks]] (which also names
the `output.publicPath = 'auto'` fix hermiq still lacks),
[[openbuild-webpack-publicpath-custom-apps]],
[[dev-instance-unversioned-js-stale-bundle]],
[[verify-executing-code-not-the-deployed-bundle]].
