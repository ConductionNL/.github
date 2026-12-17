---
name: ncvue-css-entry-shipped-no-scoped-styles
description: "nc-vue's published css/index.css shipped ONLY unscoped globals — every dist-consuming app rendered components with data-v-* attrs and no rules; fixed beta.190"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1e2b0136-e124-46d0-8df0-e7ba1188a8ef
  hub: hub_build-deps-e2e
  visibility: public
---

**FIXED in beta.190** (nextcloud-vue#171 + #173). Root cause of "app looks messy /
buttons stack on the left / widgets have stray scrollbars" across dist-built apps.

`css/index.css` — the entry EVERY consumer imports — did `@import '../src/css/index.css'`,
which holds only the **unscoped globals**. Every component's scoped SFC `<style>` lives
solely in the built `dist/nextcloud-vue.css`. Its only reference was the
`import './nextcloud-vue.css'` banner atop `dist/esm/index.js` — and that barrel is NOT in
`package.json#sideEffects`, so webpack treats it as side-effect-free and **skips the module,
and its CSS import**, whenever a consumer imports named components (not the namespace).

Net: components rendered `data-v-XXXX` scope attributes with **no matching rules**. No error,
no console warning — they silently lost every scoped declaration, so flex containers fell back
to `display: block`. On pipelinq: 11 components unstyled, dashboard header stacked its buttons
under the title.

**Fix**: `css/index.css` now `@import`s `../dist/nextcloud-vue.css`, which is a strict superset
(rollup's postcss `extract` folds `src/css/index.css` in via `src/index.js:2`, alongside every
scoped block). Consumers keep their one existing import line. Deliberately did NOT add
`dist/esm/index.js` to `sideEffects` — that forces webpack to evaluate the barrel and can defeat
tree-shaking.

**Guard**: `npm run check:css-entry` (scripts/check-css-entry.js, wired into code-quality.yml
after the build) asserts every scope id in the built JS has a rule in the CSS reachable from
`css/index.css`. Against the old entry: 280/280 unstyled. Vue only emits a scope id when a
component HAS a scoped style, so an id with no rules always means the styles were dropped.

## Why it hid for months — the trap to remember

**Local builds could not reproduce CI.** Apps alias `@conduction/nextcloud-vue` to the sibling
`../nextcloud-vue/src` checkout when it exists, so vue-loader compiles the SFCs *and their scoped
styles* in-app — hashes always match, everything looks fine. **CI and production have no sibling**,
always resolve the npm dist, and always shipped the broken CSS. Only 4 apps (pipelinq, openbuild,
opencatalogi, shillinq) hard-wired `useLocalLib = false`, which is why only they looked broken.

To debug this class of bug: compare `data-v-*` hashes in the DOM against hashes present in
`document.styleSheets`. Orphans = unstyled components. procest had 1 orphan (a NC core element);
pipelinq had 14.

Added the `USE_LOCAL_LIB=false` escape hatch to docudesk, doriath, nextcloud-app-template, planix
(openregister keeps `OR_SKIP_LOCAL_NCVUE` too) — they previously had NO way to build the CI config.

nldesign's summer-breeze theme was band-aiding the symptom with
`.cn-dashboard-page__header-actions { margin-left: auto !important }`. Removed — but note
`margin-left: auto` was doing real work (a *wrapped* actions row falls left; `space-between` only
distributes within a line), so it moved into CnDashboardPage itself in #173.

Supersedes the older guesses in [[ncvue-scoped-css-dup-bundle-hash-miss]] and
[[ncvue-sideeffects-vue-scoped-css-dropped]].
