# ADR-053: Semantic Color Tokens for Manifests, Widgets, and Charts

## Status
Proposed

## Date
2026-07-07

## Context

ADR-004/ADR-010 require NC CSS variables and forbid hardcoded colors, but the
2026-07-07 fleet review found the rule is systematically escaped through three
surfaces the existing checks never look at:

1. **Manifest widget config.** Dashboard `type: "stat"` widgets hardcode hex
   `valueColor` directly in `src/manifest.json` — confirmed in procest
   (`"#0082c9"`, `"#e9322d"`, `"#46ba61"`), pipelinq (identical `"#0082c9"`
   pattern), and larpingapp (`"#0082c9"` ×4). This is currently the *de facto*
   fleet convention for the stat widget's accent color: it is not fixable
   per-app because `CnStatWidget` accepts only a literal color value.
2. **Hand-rolled badge/status palettes in Vue.** pipelinq carries four distinct
   hex badge palettes duplicated across 7 files while already consuming the
   shared `CnStatusBadge` elsewhere — the component whose own docblock says it
   exists to replace this pattern (and names procest as a second offender).
   openbuild (`ApplicationDetailHeader.vue`, `GroupsWidget.vue`,
   `VersionHistory.vue`), zaakafhandelapp (`#ccc` in 5 sibling modals), and
   opencatalogi (107 hex hits, including one ~15-line CodeMirror JSON-highlight
   palette copy-pasted verbatim across 6 modal files) show the same class.
3. **Chart series palettes.** ApexCharts `colors: [...]` arrays are hardcoded
   per app (opencatalogi `Dashboard.vue`), with no agreed position on whether a
   categorical data-viz palette is a legitimate exception — two review passes
   on the same app reached opposite conclusions.

Legitimate exceptions exist and must stay legal: brand hex in brand contexts
(cobalt `#21468B` per the brand rules), fixed-theme simulation swatches (e.g.
openbuild's icon light/dark preview canvases), and syntax-highlighting token
pairs that are theme-scoped by design.

## Decision

### 1. Manifest color fields take semantic tokens, not hex

Manifest widget color fields (`valueColor` and any future color-bearing
config) accept a small enum of semantic tokens — `primary`, `success`,
`warning`, `error`, `info`, `neutral` — which the rendering component
(`CnStatWidget` et al. in `@conduction/nextcloud-vue`) resolves to NC CSS
variables (`--color-primary-element`, `--color-success`, …). Literal hex in a
manifest color field is a gate failure.

### 2. Status/role badges use `CnStatusBadge`

Apps MUST NOT hand-roll status/role badge chips with local hex palettes.
`CnStatusBadge` (nc-vue) is the single implementation; missing variants are
added there, not worked around locally.

### 3. Chart palettes come from a shared, theme-aware helper

`@conduction/nextcloud-vue` gains a `useChartColors()` composable that returns
a categorical palette resolved from NC CSS variables at runtime (charts need
concrete values; the helper reads the computed style, so dark mode and NL
Design token sets flow through). Apps MUST source ApexCharts/chart series
colors from it. Hand-authored `colors: ['#...']` arrays are a lint warning
until the helper ships, an error after.

### 4. Allowlisted exceptions

Hex literals remain legal only in: brand assets/brand-context components,
fixed-theme simulation surfaces (annotated `/* fixed-theme: <reason> */`),
syntax-highlighting theme token pairs, and `var(--nc-token, #fallback)`
fallback positions.

### 5. Enforcement

- Extend the manifest validation gate (gate-22 family) to reject
  `#rrggbb`/`#rgb` literals anywhere in `src/manifest.json` / `src/manifest.d/`
  widget content.
- New lint in the hydra gate set: hex literals in `.vue` `<style>`/`<script>`
  outside the allowlist above; plus a duplication heuristic flagging an
  identical >10-line style block appearing in ≥3 sibling components.

## Consequences

- One nc-vue change (semantic token resolution in `CnStatWidget` +
  `useChartColors()`) unblocks mechanical cleanup across the fleet; per-app
  cleanups already specced this round: pipelinq `adopt-shared-status-badge`,
  opencatalogi `nc-css-vars-color-cleanup`, openbuild
  `openbuild-nc-color-variables`, larpingapp `dashboard-widget-hygiene`,
  zaakafhandelapp `consolidate-audit-trail-modal`.
- Existing manifests with hex `valueColor` keep working until the gate flips
  to error; the semantic enum ships with a hex→token migration table.
- Dark mode and NL Design theming become correct by construction for stat
  tiles, badges, and charts.
