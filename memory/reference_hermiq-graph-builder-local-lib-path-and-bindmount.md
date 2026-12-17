---
name: hermiq-graph-builder-local-lib-path-and-bindmount
description: "Building/deploying the hermiq Vue-3 graph builder — which nc-vue checkout to point LOCAL_LIB_PATH at, and why PHP edits in the worktree are never live"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-24T10:14:47.415Z
  hub: hub_build-deps-e2e
  visibility: public
---

Building hermiq's Vue 3 graph builder has two traps that both produce a
*silently wrong* result rather than an error.

**1. `LOCAL_LIB_PATH` must point at a nc-vue checkout's `src`, and at the RIGHT
checkout.** Three look plausible:

| path | branch | verdict |
|---|---|---|
| `flow-worktrees/nextcloud-vue` | `feat/adr-065-canvas-and-flows-fix` | Vue **2** beta line — build dies on `vue-demi` |
| `flow-worktrees/nextcloud-vue-vue3` | `feat/vue-3` | Vue 3, but **lacks** the `CnGraphCanvas` `viewBox` fix → edges draw offset from nodes |
| `gate19-worktrees/ncvue-vue3-reconcile` | `fix/vue3-remaining-vue2-idioms` | ✅ the one to use |

So: `LOCAL_LIB_PATH=/home/rubenlinde/gate19-worktrees/ncvue-vue3-reconcile/src npm run build`.
Pointing at a package **root** instead of `src` resolves `dist/esm` and hits
[[ncvue-published-dist-vue-runtime-bug]] — CnAppRoot renders
`<!----><!---->` with **zero console errors**.

`CnGraphCanvas` `viewBox` must default to `null`; a fixed `0 0 2000 1500`
rescales user units so the edge layer drifts out of the node layer's
coordinate system. That fix lives only on `fix/vue3-remaining-vue2-idioms`
and still needs merging into `feat/vue-3`.

**2. hermiq is bind-mounted from the MAIN checkout, not the worktree.**
`apps-extra/hermiq → /var/www/html/custom_apps/hermiq`. PHP edited in
`gate19-worktrees/hermiq-vue3` is **never live** — copy the file into the main
checkout and `docker exec nextcloud apachectl -k restart` (graceful does not
clear opcache). `docker cp js/…` writes into that same main checkout, which is
how its tree ends up dirty on an unrelated branch. See
[[hermiq-bindmount-docker-cp-writes-checkout]].

Bumping `appinfo/info.xml <version>` to bust the `?v=` cache leaves the
instance in `needsDbUpgrade` until `occ config:app:set hermiq installed_version`
matches.

**3. The shared nc-vue `node_modules` is contested.** `flow-worktrees/*` and
`gate19-worktrees/*` nc-vue worktrees symlink their `node_modules` at the main
checkout's. A concurrent session reinstalling there flips all seven nested
`vue-demi` copies back to Vue 2 and every Vue 3 build breaks at once. Give a
worktree its own `npm install --legacy-peer-deps` rather than switching
vue-demi in the shared tree — the beta line legitimately needs Vue 2 there.
