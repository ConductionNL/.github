# ADR-049: Declarative Widget Vocabulary (extends ADR-036)

> **Keeps ADR-049; two other documents shared this number until 2026-08-26.**
> [Security-relevant config keys must declare a fail-mode](adr-102-config-fail-mode.md) is now **ADR-102**.
> [Nextcloud entities as virtual schemas](adr-103-virtual-schemas-and-nc-entity-semantic-providers.md) is now **ADR-103**.
> This document keeps the number because the fleet's citations of "ADR-049"
> overwhelmingly mean it. A pre-2026-08-26 citation may still intend one of the
> others — check the surrounding sentence.

## Status
Proposed

## Date
2026-07-05

## Extends
[ADR-036 — Universal Widget Manifest (v2)](adr-036-universal-widget-manifest.md). Nothing in ADR-036 changes; this ADR applies its Decision-7 ratchet — built-in-first, `_note`-justified escape hatch, gate-enforced — to custom **widgets**, and enriches the built-in widget vocabulary so the escape hatch is rarely needed.

## Context

ADR-036 ratcheted custom **pages** to a rare escape hatch: when a built-in page type can express a surface, apps MUST use it; a surviving `type: "custom"` page MUST carry a `_note`; `gate-manifest-validates` flags undocumented customs. It worked — customs are converging toward zero across the fleet.

Custom **widgets** never got the same treatment. A fleet audit on 2026-07-05 found **~30 bespoke widget components** across the fleet, nearly all `NcDashboardWidget`-based or hand-rolled `v-for` lists rendering the same surface — a filtered, ordered, limited list of OpenRegister objects with a couple of columns, row-click navigation, an optional per-row action menu, and a "view all" footer:

- **zaakafhandelapp: 6** (Zaken, OpenZaken, Taken, Personen, Organisaties, ContactMomenten) — highly uniform `{id, mainText, subText, avatarUrl}` shape; 4 of 6 carry per-row action menus (1–4 actions including status-change writes); ContactMomenten varies its row icon by channel.
- **opencatalogi: 5** — 3 clean list candidates (Catalogi, UnpublishedPublications, UnpublishedAttachments), 1 needing a sibling period-picker (MostViewedPublications), and 1 stat-card in disguise (Retention → belongs in `stats-block`, not a list).
- **pipelinq: 3** clean (DealsOverview, MyLeads, RecentActivities) plus a second wave of bespoke `v-for` list widgets (MyWork, ClosingSoon, RecentlyWonLost, ClientOverview, RequestsByStatus, Complaints).
- **procest: 6** — just consolidated onto `CnDataTable` via thin wrappers (procest#160); these dissolve into manifest JSON the moment the built-in list contract exists.
- **scholiq**: ManageListWidget + consumers (scholiq#37); **softwarecatalog: 1** (ConceptOrganisaties — needs a row write-action: Accept → PATCH `status`).
- **nextcloud-app-template**: `src/views/widgets/ExampleWidget.vue` is a verbatim `NcDashboardWidget` scaffold cloned byte-identical into every new app (petstore, hermiq, portaliq confirmed) — the template re-seeds the legacy pattern with every scaffold.

Two root causes:

1. **Vocabulary gap.** The built-in `object-table` widget could not yet express the whole dashboard-list surface as manifest config. The gap is nearly closed in code: `CnDataTable` already has `register`+`schemaId` self-fetch, `limit`, `viewAllRoute`/`viewAllLabel`, `rowClickRoute`, `rowIcon` (string | fn), `#row-actions`/`#empty` slots, `rowClass`/`cellClass`, sorting, selection, a `cnFormatters` registry — and, as of nc-vue PR #85 (beta, 2026-07-05), `hideHeader`, a `#footer` scoped slot `{ total, shown }`, and `cn-cell--strong/muted/end` cell utilities. Manifest `type: "stat"` widgets are already fully declarative in production with token-resolved `source` filters; `CnObjectListWidget` already implements `resolveFilterTokens` (`@today`, `@me`, `@workspace.*`, `?`-optional).
2. **No governance.** Nothing counts `kind: "widget"` registry entries, requires justification, or pushes the number down.

## Decision

Six decisions. This ADR ships with a hydra `kind: config` change (`declarative-widget-vocabulary`) as ADR + specs only — no code — the head of an ADR-032 chain (Decision 6).

### Decision 1: Built-in-first rule for widgets (twin of ADR-036 Decision 7)

When a built-in widget type can express a surface, apps MUST use it. A custom `kind: "widget"` registry entry REQUIRES a `_note` field justifying why no built-in widget fits (a genuine one-off: a real-time chat panel, a bespoke analytics canvas). A diff-scoped hydra gate — **gate 29, `hydra-gate-custom-widget-ratchet`** — enforces two mechanics per ADR-020:

- **Justification:** any `kind: "widget"` entry ADDED or MODIFIED in the PR diff without a `_note` fails the gate. Untouched legacy entries never block a PR.
- **Ratchet:** the app's total custom-widget count on the PR head MUST NOT exceed the count on the base ref. Migrations shrink it; growth fails even with a `_note`, unless accompanied by a documented exception (mechanics defined by the gate implementation change, matching the gates-16/19 `exclude`-reason convention).

Target end-state: custom widgets fleet-wide in the **single digits**, each `_note`-justified. Normative text: `manifest-v2` spec ("Built-in-first rule for custom widgets") + `hydra-gate-custom-widget-ratchet` spec.

### Decision 2: Enriched built-in list-widget contract (on `object-table`, not a new key)

The existing `object-table` built-in (delegating to `CnDataTable`) is enriched — no parallel `object-list` key, which would re-fragment the vocabulary ADR-036 just unified. The declarative contract (implemented by the nextcloud-vue chain link):

- **`source`** `{ register, schema, filter, order, limit }`, self-fetched; `filter` token-resolved with the production stat-widget grammar (`@today`, `@me`, `@workspace.*`, `?`-optional tokens drop their clause when empty); `register` may carry `@resolve:` sentinels.
- **`columns`** — string keys or `{ key, label, sortable, width, cellClass, formatter, widget, format, aggregate }`; `formatter` names a `cnFormatters` entry, including NEW generic `daysSince` / `daysUntil` (i18n'd "N days overdue" / "N days remaining" phrasing).
- **Compact list mode** — `hideHeader` + borderless + `#footer` `{ total, shown }` (already shipped, PR #85).
- **`viewAllRoute`** / footer, **`rowRoute`** row-click, **`emptyText`**, optional **`rowIcon`** (string | fn — covers channel-dependent icons).

Example v2 widget entry (placeholder values):

```json
{
  "widgetKey": "object-table",
  "slot": "body",
  "gridX": 0, "gridY": 0, "gridWidth": 6, "gridHeight": 4,
  "props": {
    "source": {
      "register": "@resolve:tenant_register",
      "schema": "case",
      "filter": { "assignee": "@me", "status?": "@workspace.openStatus" },
      "order": { "dueDate": "asc" },
      "limit": 5
    },
    "columns": [
      { "key": "title", "cellClass": "cn-cell--strong" },
      { "key": "dueDate", "formatter": "daysUntil" }
    ],
    "hideHeader": true,
    "rowRoute": "case-detail",
    "viewAllRoute": "cases",
    "emptyText": "No open cases"
  }
}
```

### Decision 3: Declarative row `actions[]` + new action type `object-op`

List rows reuse ADR-036 Decision 5's unified `actions[]` (`handler | open-modal | open-page | navigate`) PLUS one new type: **`object-op`** — a declarative mutation of the row's own object, `{ "type": "object-op", "op": "patch" | "delete" | "create", "values": { ... } }`, dispatched via the shared object store (`useObjectStore`). `values` is the partial object for `patch`, the new object's properties for `create` (against the widget's `source` register/schema), and omitted for `delete`. `delete` always requires a confirmation dialog; `patch`/`create` opt in via `confirm: true`.

**Intent, never authority.** The manifest declares what the action does; RBAC is enforced server-side by OpenRegister per ADR-022/ADR-023. Authorization-shaped fields on an action have no effect. This keeps zaakafhandelapp's 4 row-action menus and softwarecatalog's Accept action expressible as JSON without app-side write services.

### Decision 4: Derivation placement rule

- **Cross-object / derived FIELDS** (open-vs-final via `case.status → statusType.isFinal` join, materialised `daysOverdue`, `lastActivity`) belong **server-side** in OpenRegister declarative calc (`x-openregister-calculations`, `@ref`/`@aggregate`, `materialise: true`) per ADR-031 — NOT in widget code and NOT as new client-side computation. Materialised fields are then ordinary columns, filterable and sortable.
- **Display-only transforms** ("N days overdue/remaining/inactive" phrasing, currency, relative dates) belong in the `cnFormatters` registry (`daysSince`/`daysUntil` are the only new entries the audit requires).

A widget component MUST NOT introduce a `computed` that joins or aggregates across objects.

### Decision 5: Scaffold ships ZERO custom widgets

`nextcloud-app-template` MUST NOT ship any custom `kind: "widget"` component. `ExampleWidget.vue` is rewritten as a manifest `object-table` widget-entry example (Decision 2 shape). Delivered via the existing ADR-036 `scaffold-v2` change. This closes the re-seeding vector: every new app currently starts life with a byte-identical legacy widget.

### Decision 6: Chain (ADR-032)

1. **This change** (hydra, `kind: config`) — ADR-049 + `manifest-v2` delta + gate-29 spec. Merges first.
2. **nextcloud-vue list-widget enrichment** (`kind: code`, `beta`) — Decision-2 contract + `daysSince`/`daysUntil` + `object-op` dispatch + Decision-7 stats-block entries.
3. **hydra gate-29 implementation** (`kind: code`) — `check_custom_widget_ratchet.py` + `run-hydra-gates.sh` wiring + companion skill.
4. **scaffold-v2 addendum** (nextcloud-app-template) — Decision 5.
5. **Per-app fleet migrations** via `opsx-pipeline` (each `depends_on` link 2) — zaakafhandelapp (6), opencatalogi (5; Retention → `stats-block`), pipelinq (3 + second wave), procest (6 wrappers dissolve to JSON), scholiq, softwarecatalog (Accept → `object-op`); cross-object derivations land as schema-register calculation patches in the same per-app changes, each PR shrinking the app's custom-widget count.

### Decision 7: Enriched built-in stats-block contract (grouped declarative KPIs)

The built-in `stats-block` widget accepts multiple stat entries in one card. Each entry carries the same token-resolved `source` contract as a `type: "stat"` widget (`register`/`schema`/`metric`/`filter` with `@today`/`@me`/`@workspace.*` and `?`-optional clauses), an optional `route` deep link, and an optional `hideWhenZero` flag. This covers the grouped-KPI surfaces the fleet audit found masquerading as list widgets (opencatalogi Retention: 0–3 conditional counts, each deep-linking to a filtered listing) so they, too, dissolve into manifest config.

## Consequences

### Positive

- Dashboard list widgets become manifest config: introspectable by OpenBuild, editable per ADR-041, portable across surfaces, and covered by `gate-manifest-validates`.
- ~30 bespoke components collapse toward single digits; the surviving customs are genuinely custom and say why.
- One list primitive (`object-table`) instead of N per-app list dialects; one action grammar including row mutations.
- Derived values become shared data (OR calc) instead of duplicated client logic — filters/sorts/exports see the same values widgets display.
- The template stops re-seeding the legacy pattern into every new app.

### Negative

- Migration churn across ~7 apps (mitigated: per-app opsx changes; procest/scholiq wrappers dissolve mechanically).
- The ratchet adds friction for legitimate new one-offs in apps at their floor (mitigated: documented exception path + `_note`; the gate message names the compliant alternatives).
- Registry-entry detection in JS/TS/Vue is heuristic (mitigated: same helper pattern as gates 15/27; WARN-skip when the helper is absent; the spec gates on outcome).
- `object-op` could tempt authority-in-manifest thinking (mitigated: normative intent-not-authority scenario; OR RBAC is the only authority).

## See also

- **ADR-036** (Universal Widget Manifest v2) — extended by this ADR; Decision 7 is the page-side twin of Decision 1 here.
- **ADR-031** (Schema-Declarative Business Logic) — Decision 4 routes derived fields to `x-openregister-calculations`.
- **ADR-020** (Gate scope is the PR diff) — gate 29 is diff-scoped.
- **ADR-032** (Spec sizing and chaining) — this ADR is `kind: config`, head of the Decision-6 chain.
- **ADR-022 / ADR-023** (Apps consume OR abstractions / action authorization) — `object-op` authority model.
- **ADR-041** (Universal In-App Editing) — declarative list widgets become OpenBuild-editable for free.
- `hydra/openspec/changes/declarative-widget-vocabulary/` — the change shipping this ADR.

## Alternatives considered

1. **Amend ADR-036 in-file (the `manifest-single-widget-dashboard-rule` precedent).** Rejected — six decisions, a new gate, a new action type, and a migration chain exceed amendment scope; ADR-036 is already 250+ lines.
2. **A new `object-list` built-in key beside `object-table`.** Rejected — two list built-ins re-create v1's shape fragmentation at the widget level; compact list mode is presentation, not a different widget.
3. **Justification-only governance (no ratchet).** Rejected — `_note`s alone let justified widgets accumulate; the count starts at ~30 and needs downward pressure.
4. **Hard per-app cap on custom widgets.** Rejected — arbitrary; the ratchet self-calibrates and never blocks an already-compliant app.
5. **Row writes via `type: "handler"` only.** Rejected — keeps a per-app JS shim alive, defeating the dissolution of bespoke widgets into JSON.
6. **Patch-only `object-op` verb set.** Rejected — the audit found only status patches today, but a patch-only vocabulary forces the next delete/create row action back into a custom widget or a per-verb ADR amendment; the full `patch|delete|create` set ships from day one with a mandatory confirmation dialog on `delete` (and opt-in `confirm: true` for the others) as the safety counterweight.
