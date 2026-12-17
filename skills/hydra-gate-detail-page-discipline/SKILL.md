---
name: hydra-gate-detail-page-discipline
description: Enforce the manifest side of the ADR-062 detail-page grid discipline (rules 1/2/5/8/9) on every changed manifest (`src/manifest.json`, `src/manifest.d/*.json`). For every `type:"detail"` page the diff touches, catches — page-level `widgets[]` AND `config.widgets` both present (render-path shadowing); deprecated `config.summaryAggregates`; broken widgets↔layout integrity (one `config.layout[]` entry per widget, no overlapping cells on the 12-col grid); audit tabs that do not resolve (`CnAuditTrailTab`, `type:"audit-trail"`); `icon` names outside the shared registry; and `viewAllRoute`/`rowRoute` values resolving to no page id. Each is explained in full below. Observed 2026-07-08 on the procest `CaseDetail` evaluation and the 14-app fleet redesign. Diff-scoped per ADR-020, so legacy debt never blocks an unrelated PR. Gate 32 in `scripts/run-hydra-gates.sh`; complements gate 30. Invoked by the builder before push, by the reviewer's mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, manifest, detail-page, adr-062]
---

## Purpose

ADR-062 keeps detail pages grid-based with `gridHeight` authoritative, but the
2026-07-08 live evaluation of procest `CaseDetail` (the reference
implementation) surfaced manifest-level defects the grid rules alone do not
catch: `summaryAggregates` KPI chips colliding with the header, page-level and
`config.widgets` render paths shadowing each other, sidebar tabs pointing at the
unresolvable `CnAuditTrailTab` component, widget cards naming MDI icons the
shared registry cannot render (the "?" fallback), and object-list widgets
linking to non-existent pages. This gate is the cheap mechanical pre-deploy
check for those.

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 32); the
validator is the package's `scripts/lib/check_detail_page_discipline.py`. For every `type:"detail"`
page the diff touches:

1. **(a) Render-path shadowing** — page-level `widgets[]` AND `config.widgets`
   both present fails (rules 1/5: one render path).
2. **(b) summaryAggregates** — `config.summaryAggregates` present fails
   (deprecated on detail pages, rule 2 — the header holds only icon + title +
   description + `lifecycleActions` + Actions menu; KPIs move into an in-grid
   `stats-block`).
3. **(c) widgets ↔ layout integrity** — every `config.widgets[].id` must map to
   exactly one `config.layout[]` entry (matched by `widgetId`) and vice versa;
   layout cells (`gridX/gridY/gridWidth/gridHeight`) must not overlap on the
   12-col grid.
4. **(d) Sidebar** — a tab with `"component": "CnAuditTrailTab"` fails (it does
   not resolve; use `widgets:[{type:'audit'}]`); a tab widget `type:
   "audit-trail"` fails (the built-in key is `audit`). This is the GOTCHA from
   the 2026-07-07 fleet redesign — `CnAuditTrailTab` never resolved.
5. **(e) Icons (rule 8)** — a widget `icon` not in the shared registry set
   fails, naming the invalid icon. The valid set is hardcoded in the helper as
   `ICON_REGISTRY`, mirroring nextcloud-vue
   `src/components/CnWidgetGrid/widgetIcons.js` — kept as a single ordered
   constant so the swap is a one-line edit when the registry changes.
6. **(f) Routes** — `viewAllRoute` and `rowRoute` values must match an existing
   page id (or route) in the MERGED manifest (base + `manifest.d` fragments).
   This complements gate 30, which resolves `menu[].route` and deepLink
   prefixes but does NOT look at widget `rowRoute`/`viewAllRoute` — no overlap.

Diff-scoped (ADR-020): only the changed manifest files are inspected, and
within them only detail pages the diff touches (page object line-span vs
`HYDRA_GATE_BASE_REF`). Legacy debt on an untouched detail page never blocks an
unrelated PR. Builder full-repo runs (env unset) check every detail page in a
changed manifest.

## Reference exemplar

procest `CaseDetail` (`src/manifest.json`) is the ADR reference page: no
page-level `widgets[]`, no `summaryAggregates`, 14 widgets ↔ 14 layout cells
(1:1, no overlap), sidebar audit tab as `widgets:[{type:'audit'}]`, all icons
in the registry, `viewAllRoute`/`rowRoute` resolving to real pages. Other
procest detail pages still carry `summaryAggregates` (rule-2 debt the
diff-scoped gate surfaces only when touched).

## Fix action

- Shadowing: delete the page-level `widgets[]`; keep `config.widgets` +
  `config.layout`.
- summaryAggregates: remove it; add a `stats-block` widget (top-right, ~4 cols)
  with `@objectId`-scoped `entries[]`.
- widgets↔layout: add the missing `config.layout[]` cell (or remove the orphan
  widget/cell); resize/reposition cells so none overlap on the 12-col grid.
- Sidebar: replace `component:"CnAuditTrailTab"` and `type:"audit-trail"` with
  `widgets:[{ "type": "audit" }]`.
- Icons: pick an MDI name from `ICON_REGISTRY` / `widgetIcons.js`.
- Routes: point `viewAllRoute`/`rowRoute` at an existing page id.

Re-run the gate to confirm zero findings, then load the page and confirm no
"?" icon fallbacks, no header/KPI collision, and working View-all / row links.
