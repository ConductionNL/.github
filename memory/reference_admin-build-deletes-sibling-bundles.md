---
name: admin-build-deletes-sibling-bundles
description: A webpack config with output.clean deletes sibling bundles built by other configs into the same js/ dir; the page then renders an empty mount div with NO console error
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T09:37:35.635Z
  hub: hub_build-deps-e2e
  visibility: public
---

`@nextcloud/webpack-vue-config` sets `output.clean: true`. When an app emits
several independent bundles into the SAME `js/` directory from SEPARATE webpack
configs, rebuilding one **deletes the others**.

portaliq emits three: `webpack.config.js` (admin SPA), `webpack.portal.js`
(React portal), `webpack.site.js` (Vue site renderer). `npm run build` survives
only by accident of ordering. `npm run build:admin` / `npm run watch` alone
deletes the other two.

🔴🔥🔥🔥 **THE FAILURE IS COMPLETELY SILENT.** `Util::addScript()` for a missing
file emits a `<script>` that 404s; a 404 script produces **no console error**,
and a Vue app that never mounts logs nothing. The page serves a bare
`<div id="...">` with **0 children**. Screenshot, HTTP status and console are
all clean. Only `document.getElementById(id).children.length === 0` shows it.

## The guard, and how it rots

`webpackConfig.output.clean = { keep: /^portaliq-(portal|site)\.js/ }`

🔑 **The keep-list must name EVERY foreign entry, and nothing updates it when a
new bundle is added.** The guard existed for `portaliq-portal.js` — with a
comment describing this exact failure — and the site renderer, added later, was
never added to it. The comment predicted the bug that then happened.

Prove it: `ls` the sibling bundles, run `build:admin`, `ls` again. Both must
still be there with their byte sizes. See [[api-green-is-not-ui-green]].

## Two instruments that lied during this

- 🔴 **`npx playwright ... > f 2>&1; echo EXIT=$?` after a pipe/tail reports the
  TAIL's exit, not playwright's.** A run with **4 failed** printed `EXIT=0`.
  Capture `PW_EXIT=$?` on the line immediately after the playwright command.
- 🔴 **`--reporter=line` + `tail -3` showed "6 passed" for a 25-test suite** and
  nothing about the other 19. Use `--reporter=list` and read `Running N tests`
  against the summary. See [[three-detectors-for-one-question]].
