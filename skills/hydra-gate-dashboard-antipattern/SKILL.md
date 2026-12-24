---
name: hydra-gate-dashboard-antipattern
description: Detect dashboard-in-dashboard nesting in NC apps — a `type:"dashboard"` page whose custom-widget body slot template renders `CnDashboardPage`, or a `type:"custom"` page whose component uses `CnDashboardPage` while also being referenced as a widget on another dashboard page. Closes hydra#316. Observed 2026-05-23 on pipelinq where the Dashboard page rendered with three nested "Dashboard" h2/h3/h2 headings because the page host component and its widget slot template both rendered `CnDashboardPage`. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, dashboard-antipattern, frontend, ux]
---

## Purpose

`<CnDashboardPage>` is the canonical dashboard wrapper from `@conduction/nextcloud-vue` — it renders the page chrome (header, breadcrumbs, widget grid, edit-mode toolbar) and expects to be the **root** dashboard surface, not something embedded inside another dashboard. When a dashboard's custom-widget slot also renders `<CnDashboardPage>`, the user sees a triple "Dashboard" heading cascade — page-chrome h1 → widget-chrome h2 → nested-dashboard h2 — and clicking the inner widget triggers nested edit-mode state machines that fight each other. This is mechanically detectable from `src/manifest.json` + the `.vue` files, so the gate enforces it pre-runtime.

The two anti-patterns:

- **Anti-pattern A — dashboard-in-widget-slot.** A `type:"dashboard"` page declares a custom widget (`widgets[].type == "custom"`, with an `id`). The host component renders the widget surface via `<template #widget-<id>>…</template>`. The slot body contains `<CnDashboardPage>` — the widget renders a full nested dashboard.
- **Anti-pattern B — dashboard-component-used-as-widget.** A `type:"custom"` page declares its `component` (e.g. `./views/SomeCustomPage.vue`). That `.vue` file uses `<CnDashboardPage>` in its template. The same page id is **also** referenced as a custom widget on a `type:"dashboard"` page elsewhere in the manifest. Net effect: the custom page is itself a dashboard, then gets dropped into another dashboard's grid → same cascade as A, different code path.

**Observed pattern (pipelinq, hydra#316, 2026-05-23):**

The Dashboard page's `Dashboard.vue` host component rendered `<CnDashboardPage>` (correct), AND its manifest registered a custom widget whose `#widget-pipeline-summary` slot template also rendered `<CnDashboardPage>` with `:page="'pipeline-summary'"` (wrong). Result: the user saw "Dashboard" as h1 (page chrome), "Pipeline summary" as h2 (widget chrome), then "Pipeline summary" as h2 again (nested dashboard's own header). Three headings. Clicking "Edit dashboard" toggled both edit-mode machines and corrupted the grid layout when the user dragged a widget.

## Check

Logic lives in `scripts/lib/check_dashboard_antipattern.py`, invoked from `scripts/run-hydra-gates.sh` as Gate 15. The bash gate is a thin wrapper: it calls the Python helper, captures stdout, filters by `CHANGED_FILES` (ADR-020 scope), and reports the line count via `_pass` / `_fail`.

Detection algorithm:

1. **Load manifest** — read `src/manifest.json`. If missing or unparseable, the gate is skipped (app has no manifest = no dashboards to nest).
2. **Build custom-widget id set** — for every page with `type:"dashboard"`, collect `page.config.widgets[] | select(.type == "custom") | .id` into a set. This is the set of widget ids whose slot templates we audit.
3. **Walk `.vue` files** — recursively scan `src/**/*.vue`, excluding `src/modals/` and `src/dialogs/` (those own their own page wrappers and don't get embedded as widgets). For each file:
   - Find every `<template #widget-<id>>` / `<template #widget-<id>="…">` / `<template v-slot:widget-<id>>` opener (regex: `<template\s+(?:#|v-slot:)widget-([A-Za-z][A-Za-z0-9_\-]*)`).
   - If `<id>` isn't in the custom-widget set, skip.
   - Slice the slot body — track template-open / template-close depth to handle nested `<template>` blocks correctly.
   - Grep the slot body for `<CnDashboardPage[\s>/]`. Match → print `<file>:<line> widget=<id> rule=dashboard-in-dashboard-slot`.
4. **Resolve page-component bypass** — for every `type:"custom"` page with a `component` field:
   - Resolve the component path to a `.vue` file under `src/`.
   - Check whether that file's template uses `<CnDashboardPage>`.
   - Check whether the page's `id` is referenced as a custom-widget id on a `type:"dashboard"` page elsewhere in the manifest.
   - Both true → print `<file>:<line> page=<id> rule=dashboard-component-used-as-widget`.
5. **Exit code** — the number of violations printed (0 = clean).

Run from the gate runner:

```bash
bash scripts/run-hydra-gates.sh dashboard-antipattern
# Or direct invocation:
python3 scripts/lib/check_dashboard_antipattern.py [app-dir]
```

Designed to finish in <2s on the largest app (Dossiq has ~12 dashboard widgets, ~80 `.vue` files).

## Fix action

For **Anti-pattern A (dashboard-in-widget-slot)**: replace `<CnDashboardPage>` inside the widget slot with a content-only component. Conduction's NC-vue library provides several legitimate slot bodies:

- `<CnStatsBlock>` — KPI tiles / metric cards.
- `<CnIndexPage>` — a paginated table or grid without the full dashboard chrome.
- `<CnDataTable>` / `<CnObjectList>` — a single data surface.
- Plain `<div>` + the widget's own markup.

```vue
<!-- BEFORE (wrong) -->
<template #widget-pipeline-summary>
  <CnDashboardPage :page="'pipeline-summary'" />
</template>

<!-- AFTER (correct) -->
<template #widget-pipeline-summary>
  <CnStatsBlock :metrics="pipelineMetrics" />
</template>
```

For **Anti-pattern B (dashboard-component-used-as-widget)**: choose one of the two roles for the page and remove the other:

- If the page is genuinely a dashboard in its own right, **remove its widget reference** from any `type:"dashboard"` page's `widgets[]` array.
- If the page is genuinely a widget body, **rewrite its `.vue` component** to not use `<CnDashboardPage>` — pick a non-dashboard wrapper like `<CnIndexPage>` or a bare `<div>`.

Do not try to "fix" either anti-pattern by passing a flag to `<CnDashboardPage>` to suppress the chrome — there is no such flag. The component is unconditional about being the dashboard root.

After fixing, re-run the gate (`bash scripts/run-hydra-gates.sh dashboard-antipattern`) and confirm zero findings.

## Scope + false positives

- **Modals and dialogs are excluded.** `src/modals/**/*.vue` and `src/dialogs/**/*.vue` are skipped by the file walker. Those components own their own page wrappers and are never embedded as widgets — the nesting risk doesn't apply.
- **Only custom widgets matter.** Built-in widget types (`type:"stats"`, `type:"chart"`, `type:"list"`, etc.) render their bodies via fixed wrapper components — they cannot contain `<CnDashboardPage>` markup because the app doesn't author their slot bodies. The gate only audits slot templates whose id matches a `type:"custom"` widget on a dashboard page.
- **`<CnDashboardPage>` in the dashboard page's own host component is correct.** That's the canonical pattern — `Dashboard.vue` rendering `<CnDashboardPage>` IS the dashboard. The gate flags the **second** occurrence inside a widget slot, not the root usage.
- **Template-open depth is brace-aware.** Nested `<template v-for>` / `<template v-if>` blocks inside a widget slot won't confuse the slicer — the closer count balances correctly. A regex-only scan would miscount; the python helper walks token-by-token.
- **The component-path resolver is best-effort.** `component: "./views/SomeCustom.vue"` is resolved relative to `src/`; aliased imports (`@/views/Some.vue`) and dynamic imports (`() => import('…')`) may not resolve, in which case Anti-pattern B is silently skipped for that page. Rare in practice — Conduction manifests use relative paths by convention.

## Implementation notes

- Logic lives in `scripts/lib/check_dashboard_antipattern.py`. Tested via `scripts/lib/test_check_dashboard_antipattern.py` (unittest-style).
- Bash wrapper in `scripts/run-hydra-gates.sh` (Gate 15) captures the helper's stdout into `/tmp/hydra-gate-dashboard-antipattern.log`, filters by `CHANGED_FILES` when `SCOPE_TO_DIFF=1` (ADR-020), and reports via `_pass`/`_fail`.
- Print format mirrors other gates: `<file>:<line> widget=<id> rule=dashboard-in-dashboard-slot` or `<file>:<line> page=<id> rule=dashboard-component-used-as-widget`.
- ADR-017 (component composition rules) documents the dashboard-as-root principle; this gate enforces the one mechanically-detectable corollary. Other dashboard composition rules remain reviewer-judgment.

## Sample output

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-dashboard-antipattern.log` so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
