---
name: vue27-pinia-vueuse-pin
description: Vue 2.7 Conduction apps must pin pinia ~2.1.x and @vueuse/core ~10.x — newer majors break the build via vue-demi
metadata:
  node_type: memory
  type: reference
  originSessionId: 4c58acf6-f49c-4fae-a501-5e44512a96f5
  hub: hub_build-deps-e2e
  visibility: public
---

Conduction NC apps on **Vue 2.7** (most of the frontend fleet, via `@conduction/nextcloud-vue`) must keep **`pinia` on the `~2.1.x` line** and **`@vueuse/core` on `~10.x`**. pinia `2.2+`/`2.3+` and `@vueuse/core` `11+` import Vue-3-only symbols (`Fragment`, `TransitionGroup`, `hasInjectionContext`) from `vue-demi`, which the Vue 2.7 shim doesn't export → `npm run build` fails.

GOTCHA: a `^2.1.7` caret constraint **still permits the broken 2.3.1**, so a loose caret + a lockfile regen silently re-breaks the build. Pin tight (`~2.1.7`, in BOTH the direct dep AND `overrides`) — `@vueuse/core` is transitive so the `overrides` pin is the only lever.

Discovered 2026-06-15 on **launchpad**: dev's committed lockfile had already floated to `pinia@2.3.1` (build broken on `development` head); PR #84 restored it via `overrides`, PR #90 hardened the pins to `~2.1.7`/`~10.11.1` and regenerated the lockfile to 2.1.7. If another Vue-2.7 fleet app's build breaks with `vue-demi`/`hasInjectionContext` errors, check these two pins first. See [[fleet-openspec-reconciliation-2026-06-14]].
