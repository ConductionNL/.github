---
name: ncvue-scoped-css-dup-bundle-hash-miss
description: nc-vue <style scoped> can silently not apply in consumer apps — data-v hash mismatch from duplicate lib copies; fix via global patches.css
metadata:
  node_type: memory
  type: reference
  originSessionId: fe12e849-7c7d-4c4b-95b3-58a555ebb39c
  hub: hub_ui-layer-traps
  visibility: public
---

Symptom: a nc-vue component's `<style scoped>` rule intermittently doesn't apply in a consuming app. Live element carries e.g. `data-v-2f65ec3c` while the CSS rules are `.foo[data-v-159939b1]` / `[data-v-65c4ba0f]` — **three hashes for one component**. The component is bundled in duplicate (aliased local `../nextcloud-vue/src` copy + a deep/relative import producing a second scope id), so the runtime template's scope id doesn't match the injected scoped CSS → the rule is dropped and the element falls back to defaults.

Observed 2026-07-09: procest's OpenBuild edit button (`CnOpenBuildEditButton`, scoped orange trigger) was **intermittently not orange**, and `CnWidgetWrapper`'s `__floating-meta` KPI date-chip rendered `position:static` (overflowing a flush stat tile with an inner scrollbar) instead of the scoped `position:absolute`.

Fix for brand-critical / layout-critical rules: move them out of `<style scoped>` into the lib's **unscoped global** `src/css/patches.css` (imported by consumers via `@conduction/nextcloud-vue/css/index.css`). Global rules have no data-v hash so they always apply. Keep the scoped rule too (belt-and-suspenders). Root cause (dedup the duplicate bundle copy in webpack) is the deeper fix but riskier. [[ncvue-app-lib-resolution-and-beta-publish]]
