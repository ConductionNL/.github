---
name: openregister-build-deps-legacy-peer
description: "OpenRegister won't build under --legacy-peer-deps (webpack/sass are peer deps); --no-save reconciliation trap; PR linting is diff-scoped vs full-tree lint-check"
metadata:
  node_type: memory
  type: reference
  originSessionId: c702c6d9-f4d3-4a3d-9064-7f49ee97a46e
  hub: hub_build-deps-e2e
  visibility: public
---

OpenRegister's `package.json` does **not** list `webpack`, `webpack-cli`,
`node-polyfill-webpack-plugin`, `sass`, `sass-loader`, or `linkifyjs` directly —
they're **peerDependencies** of `@nextcloud/webpack-vue-config` (and `linkifyjs`
of `@nextcloud/vue`). Plain `npm install` (npm 7+) auto-installs peers, but
`npm install --legacy-peer-deps` **skips** them. So the established
`--legacy-peer-deps` pattern leaves OR **unbuildable**: `node_modules/.bin/webpack`
is absent ("webpack NOT installed"), and the build dies on `linkifyjs doesn't exist`.

Fixes when you hit this in OR specifically:
- Install the missing peers explicitly in **one** command:
  `npm install --no-save --legacy-peer-deps --min-release-age=0 webpack@^5.74.0 webpack-cli@^5.0.1 node-polyfill-webpack-plugin@2.0.1 sass@^1.55.0 sass-loader@^13.1.0 linkifyjs@^4.0.0`
- **`--no-save` reconciliation trap:** every *new* `--no-save` install removes
  packages a *previous* `--no-save` install added (they're not in package.json).
  Install everything you need in a single `--no-save` invocation, not serially.
- A **parallel session** running any `npm install` in the same checkout re-prunes
  your `--no-save` deps — confirm `.bin/webpack` still exists right before building.

OR's full production build (`npm run build`) is ~12 min and emits to `js/` (which
is **gitignored** — never commit bundles). In the dev container the host
`apps-extra/openregister/js/` is **bind-mounted** to
`/var/www/html/custom_apps/openregister/js/`, so a host build is auto-deployed
(verify with matching md5); only `apache2ctl graceful` is needed to pick up new
PHP listeners. See [[app-served-paths]].

**CI lint scoping (OR):** PR checks `phpcs`, `Vue Quality (eslint)`, and
`Vue Quality (stylelint)` are **diff-scoped** (only changed files) — fix your own
files and they pass. `lint-check` runs **full-tree** `eslint src` and is
**pre-existing red on development** (660+ problems). Compare against the
development baseline run before assuming a failure is yours. See
[[fix-all-issues-encountered]].
