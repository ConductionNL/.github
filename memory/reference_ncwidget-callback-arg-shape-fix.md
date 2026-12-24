---
name: ncwidget-callback-arg-shape-fix
description: "nc-vue CnNcWidgetWidget passed wrong 2nd arg to NC dashboard callbacks → all callback widgets rendered empty; fixed to { widget }"
metadata:
  node_type: memory
  type: reference
  originSessionId: f3a1fe63-be5a-4305-b0f1-e8e204a3bca0
  hub: hub_platform
  visibility: public
---

**Bug (2026-06-22):** nc-vue `CnNcWidgetWidget.vue` `mountNative()` invoked the native NC-Dashboard render callback as `callback(container, this.widgetMeta || {})` — passing the bare metadata as the 2nd arg. But NC dashboard widgets register as `OCA.Dashboard.register(id, async (el, { widget }) => { … widget.title … })` (pipelinq/opencatalogi/docudesk all use this `{ widget }` envelope). So `widget` destructured to `undefined` → threw on `widget.title`. Because the callbacks are **async**, the throw became a rejected promise the surrounding sync `try/catch` never saw → no fallback, no error in console, widget rendered **empty**. This made every callback-based NC widget on the launchpad/mydash workspace dashboard (Deals overview, My Leads, Catalogi Overview, Document Anonymization, Recommended files) show an empty card. (The `activity` widget rendered fine because it uses the OCS items-API path, not a callback.)

**Misdiagnosis to avoid:** I first concluded "empty = no data in env" and *deleted* the widgets during a "tidy." WRONG — it was this arg-shape bug. The data was there all along; after the fix all widgets show real content.

**Fix:** `callback(container, { widget: this.widgetMeta || {} })` + capture the returned promise and `.catch(fallback)` so async rejections fall back to the API list too. Test added in `tests/components/CnNcWidgetWidget.spec.js` asserting the `{ widget }` envelope + async-reject→mode='api'. 4/4 green.

**Deploy chain (local, unpublished nc-vue):** edit nc-vue → `npm run build` (rollup → dist/*.esm.js+.cjs.js) → `cp dist/*.js launchpad/node_modules/@conduction/nextcloud-vue/dist/` → rebuild launchpad (`npx webpack --mode production`) → deploy to the SERVED mydash copy (see [[launchpad-thin-offload-2026-06-21]] / the mydash deploy note below). Affects ALL consumers embedding NC widgets via the shared lib.

**Edit-cog positioning bug (same session):** launchpad's per-widget edit cog landed *in flow* (pushed content / top-left) instead of floating top-right, while OpenBuild's cogs (via nc-vue CnDashboardPage) were correct. ROOT CAUSE: launchpad applied the positioning class (`.tile-widget__edit` / `.launchpad-widget__cog`, `position:absolute`) DIRECTLY on `<CnWidgetEditCog>`, whose root IS an NcActions `.action-item` carrying `position:relative` at EQUAL specificity (both `0,2,0` once scoped `[data-v]` is added) → cascade TIE broken by source order → nc-vue's `relative` (loaded later) won → cog in-flow. FIX (matches nc-vue CnDashboardPage's `.cn-dashboard-page__widget-edit` pattern): wrap the cog in a plain `<div class="…">` and put the absolute positioning on the DIV, not the component — the `.action-item` is then a child and doesn't conflict. Applied to launchpad WidgetWrapper.vue + TileWidget.vue. Live-verified all 6 cogs floatsTopRight (dxFromRight=8,dyFromTop=8). LESSON: never put `position:absolute` directly on an `<NcActions>`/`CnWidgetEditCog` root — always wrap.

**STATUS: live-verified + PUSHED 2026-06-22.** nc-vue commit **c4f273a4** pushed to **origin/beta** (FF ca8ba000→c4f273a4; also carried 4 pending dashboard-embeddable feature commits per user choice "whole branch to beta"; semantic-release publishes new beta). launchpad commit **b410eb74** pushed to **origin/development** (FF 92712a58→b410eb74): Views.vue + DashboardRowActions.vue (cog/menu/Share consolidation) + WidgetWrapper.vue + TileWidget.vue (cog-positioning wrap). nc-vue full suite 3348/3348 green. GOTCHA repeated: nc-vue package.json whitespace-noise → `git checkout -- package.json` before commit; mydash login needs `occ app:disable password_policy` before resetpassword admin (policy silently blocks "admin").
