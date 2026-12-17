---
name: ncvue-card-widget-chrome-and-title-controls
description: "KPI/stat dashboard tiles wrongly rendered chrome header (\"stat\") + Actions menu; Title control was unreachable for any typed widget. Fixed in ncvue#182."
metadata:
  node_type: memory
  type: reference
  originSessionId: d31d822d-acee-4ae2-9341-c888bdf430c1
  hub: hub_ui-layer-traps
  visibility: public
---

`stat` / `gauge` / `delta` are the **card** widget family (`card: true` in the registry). There is **no** `kpi` / `metric` / `counter` type — `stat` (`CnStatWidget`) *is* the modern KPI card (icon + big number + label + trend).

**Symptom (2026-07-12, openbuild `cowboy`):** four KPI tiles each rendered a chrome header reading literally **"stat"** plus an overflow Actions menu. pipelinq/procest looked different only because their manifests set real titles — they had the *same* bug (pipelinq shipped `title: "Revenue"` AND `label: "Revenue"`, the string rendered twice).

**Three defects, one root cause** — `CnDetailPage` already renders cards headerless (ADR-062) and cards-vs-widgets says cards have **no** Actions menu; `CnDashboardPage` never implemented it (it computed `isCardWidget()` but used it only for a CSS class):

1. Registry branch hardcoded `show-title`/`show-actions` to `!== false` (always on) and never passed `show-refresh` → the `widgetShowRefresh` tri-state was **silently ignored** for registry widgets.
2. 🔥 The Show-title toggle wrote `showTitle` onto the widget **def** while the template read it off the **layout item** → toggling it was a **no-op**. Resolver must consult layout item → def → card default.
3. `CnWidgetStyleEditorModal` hid the whole Title section behind `v-if="!hasTypeForm"`, and the type sub-forms (`CnStatWidgetForm` etc.) have **no** title field → for stat/gauge/delta there was *no way in the UI* to set a title or hide the header.

Junk titles were minted by `CnOpenBuildEditButton` (`title: chrome.customTitle || content.title || payload.type` → the raw type key) + `CnAddWidgetModal` (`chrome: { showTitle: true }` hardcoded for every type).

**Gotcha:** the fix only changes the *default*. Manifests that already persisted `showTitle: true` (everything the old add-flow ever created) **keep their header until edited** — a library bump alone will not clean them.

**Layout is separate from all this:** the compact 4-across KPI strip is `gridWidth: 3, gridHeight: 2` (pipelinq/procest). Cowboy used `6 × 3` → half-width, tall, 2-across. Pure manifest data, not a bug.

## 🔥 Widget **Delete** was a silent no-op — ✅ FIXED ncvue#188 → beta.199 + openbuild#157 (UI-verified)

`CnDashboardPage.removeWidget()` filtered `widgets` / `layout` into **NEW** arrays and emitted them via `@layout-change` / `@widget-remove`. **Nothing listens to `@widget-remove`** — not in the library, not in OpenBuild — so the working manifest was never touched and the widget stayed on the page. The modal closed, which made it look like it had worked. Its own docblock already claimed it *"drops it from `config.widgets` + `config.layout` (the working manifest, by reference)"* — it just never did.

**Fix = splice those arrays IN PLACE.** The props **are** the working manifest, passed by reference on purpose: `CnOpenBuildEditButton.onAddWidgetSubmit` pushes straight into them to add a widget, and `onWidgetConfigSave` mutates a def in place to save one. So the `vue/no-mutating-props` disable is deliberate. Both events are still emitted for consumers that persist on them.

Reported live: a stat widget pointing at a cascade-deleted schema 404'd on every load **and could not be removed**. Guard: `tests/components/CnDashboardPageWidgetRemove.spec.js` (verified to go red against the pre-fix code).

⚠️ **The fix sat in an already-open PR for hours.** Before rewriting a fix, run `git log origin/beta..origin/<branch>` and check open PRs — it may already exist.

See [[ncvue-fix-needs-every-consumer-rebuilt]] — needs a beta publish + every consumer rebuilt. [[detail-page-widget-resolution]] [[ncvue-nested-dialog-stacking]]
