---
name: cnstatwidget-range-tokens-never-resolve
description: "nc-vue CnStatWidget @range tokens, @object tokens in a tile route, and the blank per-tile picker: all fixed (2.57.2, 2.57.3); history of the portaliq workaround"
metadata:
  node_type: memory
  type: reference
  originSessionId: 41f0824f-6d90-4735-9d7f-919029f57394
  modified: 2026-09-23T09:57:55.591Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Measured 2026-09-23 on nc-vue 2.56.0 (also absent on nextcloud-vue origin/development, main, beta).

`CnStatWidget` renders `content.dateRange.presets` as a `<select>` and puts `range: {preset, from, to}` into the endpoint token context, and its docs promise `@range.from` / `@range.to` / `@range.preset`. But `src/utils/resolveFilterTokens.js` `resolveFilterValue` only knows `@objectId`, `@object.*`, `@workspace.*`, `@config.*`, `@me` and the date tokens. The literal `@range.preset` stays in the params, `hasUnresolvedTokens` marks the request **blocked**, and the card never loads. `isOptionalUnresolved` covers only `@workspace`/`@config`, so a trailing `?` doesn't rescue it either.

Two more traps on the same card:
- `widgetLink` route tokens resolve only GLOBAL tokens: `@object.*` in `route.query` is silently DROPPED, so a card cannot link to "this object's" filtered page from the manifest.
- With no page-level range, the picker opens BLANK unless one preset has `id: ''` (the select's value starts as '').

Workaround used in portaliq#666 (`src/widgets/PortalTrafficKpi.vue`): wrap CnStatWidget, `$watch` `this.$refs.card.tileRange`, pass the preset into `endpointSource.params` as a literal. The real fix is a `@range.` branch in `resolveFilterValue` (plus `@range` in `isOptionalUnresolved`), offered to Ruben, not yet done.

Related: [[the-instrument-answers-about-something-adjacent]] (documented ≠ wired).

## FIXED 2026-09-28 in nc-vue 2.57.2
nextcloud-vue#1273 (development) + hotfix #1274 (main, merge commit) → 2.57.2, verified by unpacking the npm tarball. `resolveFilterValue` resolves `@range.<key>` from `ctx.range` (optional `?` like `@workspace`), `isOptionalUnresolved` knows `@range.`, `interpolateUrlTokens` does URLs. 9 tests; 7 fail with the fix set aside. The `@object.*`-in-route drop and the blank-picker-until-a-preset-id-'' behaviour are NOT changed. portaliq's `PortalTrafficKpi` tileRange watcher can now be replaced by `days: '@range.preset?'` once portaliq is on >=2.57.2 (not done).
🔑 nc-vue's `development` and `main` rulesets REQUIRE checks an admin merge cannot skip (dev: Quality Report, Playwright (e2e), Dist sideEffects; main: check-branch, Quality Report): wait with a Monitor, then merge.

## Both remaining quirks FIXED 2026-09-28 in nc-vue 2.57.3
nextcloud-vue#1275 (development, squash 48b882c) + hotfix #1276 (main, merge commit 00053b1) → 2.57.3, verified in the unpacked npm tarball (`linkTokenContext`, `defaultRange`). `widgetLink` now resolves `@object.*`, `@workspace.*`, `@config.*` and `@range.*` in a tile's `route` (unresolved still dropped). A tile with its own `dateRange.presets` starts on `dateRange.default`, else the first preset; a tile without presets is unchanged. 8 tests in `tests/components/CnStatWidgetRangeAndLink.spec.js`, 4 fail with the fix set aside.
portaliq#831 removed the tileRange watcher (`days: '@range.preset?'`) and the id-'' preset trick (ids '30' + `default: '30'`).
🔑 The npm registry served 2.57.3 as 404 for ~6 min after semantic-release logged "Published": `npm pack --prefer-online` in a Monitor, not a single try.
