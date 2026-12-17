# ADR-062: Detail-Page Grid Discipline — the Cell Is the Budget

## Status
Proposed (rev 4 — rule 2 now mandates one widget per KPI on detail pages,
from the 2026-07-09 LeadDetail design review; rev 3 added rules 6–10 from
the 2026-07-08 evaluation rounds; rev 2 retained the grid per product
direction)

## Date
2026-07-09

## Context

The 2026-07-07 fleet detail-page redesign (14 apps, ~150 pages) moved every
detail page to purposeful `config.widgets` + `config.layout`. Live evaluation
of the flagship result (procest `CaseDetail`, measured in-browser 2026-07-08,
963px content column) showed the content was right but the discipline was
missing:

- The grid rendered **2,480px tall for ~1,200px of real content** (empty
  400px cells for leaves with 125–235px of content) while the Data widget
  had the inverse failure — 18 fields clipped behind an internal scrollbar.
- `summaryAggregates` KPI chips rendered inside the header text column,
  colliding with the title.
- Empty `object-list` widgets rendered without chrome or title — invisible
  voids.

Four evaluation rounds with Ruben (2026-07-08) then surfaced a second class
of defect that no layout rule covers: **reference fields displayed raw
uuids** (display, picker, and while loading), pickers offered unscoped
option sets, cards mixed square and rounded corners with inconsistent
icons, collections had no create affordance, and two apps (decidesk,
scholiq) declared relations in bespoke dialects the shared widgets cannot
read.

Product direction: detail pages **stay grid-based** and `gridHeight`
**stays authoritative**. Whole-page scrolling is fine. Forbidden: dead
whitespace, nested scrollbars, raw uuids anywhere a person reads or picks a
value, and per-app dialects of any kind.

## Decision

1. **Grid stays; the cell is the budget.** Every detail-page widget renders
   exactly its `gridWidth × gridHeight` cell: fill it, never overflow it,
   never scroll inside it. Content amount adapts to the cell:
   - **Collections (`object-list`):** show as many rows as fit, then a
     "View all (N) →" footer (`viewAllRoute` + token-resolved
     `viewAllQuery`) or a quiet "+N more" line. `content.limit` is a fetch
     cap, not a render promise.
   - **Data widgets:** fit by scoping (rule 3), sized to their field count.
   - **Typically-empty widgets get small cells**; the empty state is one
     quiet **centered** line (`emptyText`), never a tall void.
   - nc-vue emits a **dev-mode console warning** when rendered content
     overflows its cell — overflow is a design bug, not a scroll surface.
2. **KPIs are grid citizens, top-right — one widget per KPI.** Canonical
   lead row: core data widget left (~8 cols) + a right column (~4 cols) of
   **individual single-entry `stats-block` widgets** stacked vertically
   (each ~2 rows tall: one `entries[]` entry with an `@objectId`-scoped
   dataSource and a `route` deep link), further panels below them in the
   same column. Multi-entry stats-blocks are **banned on detail pages**
   (rev4, 2026-07-09 design review): each KPI is its own card with its own
   title, so the grid spacing works and a single number never shares
   chrome. (Multi-entry blocks remain fine on dashboards.)
   `summaryAggregates` header chips are **deprecated on detail pages**; the
   header holds only icon + title + description, `lifecycleActions`, and
   the Actions menu.
3. **One object, several purposeful data widgets.** `type: "data"` widgets
   accept `content.include` / `content.exclude` / `content.columns`.
   Reference split for a case: **"Core case data"** (identity/ownership)
   and **"Process"** (status/procedure/workflow), each sized so neither
   clips.
4. **One scroll context per surface.** The page is the only body scroller;
   the sidebar's tab content is the only sidebar scroller. Widgets and
   sidebar tabs never nest scrollbars; long lists paginate.
5. **Every body widget has card chrome and its manifest title** — including
   content-only catalog widgets (`object-list` / `table`), which render on
   `CnWidgetWrapper`.
6. **References display names — a raw uuid is never a user-facing value.**
   - *Display:* relation properties resolve to the target object's display
     name (`name` → `title` → `displayName` → `firstName lastName` →
     `@self.name`). Lookups run **in parallel**; while in flight a shimmer
     **skeleton** shows — never the uuid, never a bare "…". A uuid may
     appear only as the terminal fallback of a failed lookup.
   - *Edit:* clicking a relation field opens a **name-labeled object
     picker** (options fetched from the target schema); the persisted value
     stays the uuid.
   - *Scoping:* a relation property may declare
     `"x-relation-filter": { "<targetFk>": "@object.<field>" }` (property
     level, token-resolved, **dirty values win**, options reload per edit
     start) so pickers offer only objects that fit the current one — e.g.
     `case.status` scoped to the case's own type's statuses. Unresolved
     tokens drop their entry: an unfiltered picker beats an empty one.
7. **One canonical relation dialect — no bespoke dialects, ever.**
   A relation is a schema **property** carrying `"type": "string"` (or
   array `items`), `"format": "uuid"`, and `"$ref": "<schemaKey>"` (same
   register). That is the whole contract; `x-relation-filter` rides on the
   same property. Explicitly banned: per-schema `x-openregister-relations`
   blocks (retired from decidesk — nothing consumed them), bare-string
   FKs-by-naming-convention (retired from scholiq — 85 converted), and any
   future app-local convention. Two boundaries: fields holding **Nextcloud
   user ids** are NOT relations (ADR-046 pattern: `learnerId` = NC user,
   `learnerRef` = object FK — only the `*Ref` gets `$ref`), and consumers
   must accept `$ref` as **string slug OR numeric schema id** — the live
   schema API rewrites slugs to ids.
8. **One card family (NC design system).** Every detail-page card uses
   `var(--border-radius-large, 8px)`, a `1px solid var(--color-border)`
   border, and an **icon left of the title** (`widget def `icon`, an MDI
   name that MUST be resolvable by the shared icon registry — unknown names
   render the "?" fallback). The grid cell itself contributes **no chrome**
   on detail pages: the dashboard's square cell border/background is
   suppressed (`.cn-detail-page__grid`) so the widget's rounded card is the
   only box.
9. **Every collection carries its create affordance, twice.** A "+ Add"
   **footer** styled like the integration leaves' footer action
   (divider-topped, edge-to-edge, pinned to the card bottom) AND an **Add**
   entry in the card's Actions menu — both open the same schema-driven
   create dialog, with the list's resolved scalar filter values merged in
   as defaults so FK-scoped lists create **pre-linked children** (a task
   added on a case detail already carries the case). `content.allowCreate:
   false` opts out; `content.addLabel` renames.
10. **Lifecycle honesty.** `lifecycleActions` drive status changes ONLY
    where OpenRegister can express the transitions. OR's TransitionEngine
    supports **static** `from`/`to` state values; a per-parent dynamic
    status graph (procest's per-caseType statusTypes) is not expressible —
    for such fields, `readOnly` must NOT be declared (it freezes the field
    forever behind an always-empty `/available-actions`); the field is an
    editable relation with an `x-relation-filter`-scoped picker instead.
    Revert to `readOnly` + transitions when OR gains FK-based status
    graphs.

## Consequences

- **nc-vue** carries the mechanics (branch `feat/adr062-detail-grid-
  discipline`, 14 commits): include/exclude forwarding; object-list
  fit-rows / View-all / footer-Add / create dialog / compact empty; catalog
  card chrome + icons; relation name resolution + skeleton + picker +
  `x-relation-filter`; wrapper radius + title-left; detail-grid cell chrome
  suppression; dev overflow warning.
- **Manifests keep full height control**; pages get tightened, not
  migrated. procest `CaseDetail` is the reference implementation.
- **Registers**: the fleet sweep added 41 `x-relation-filter` scopings in 8
  apps; decidesk (46 relations) and scholiq (85) were converted to the
  canonical dialect. Apps whose FKs are still plain strings (hrmq,
  shillinq fragments, opencatalogi, portaliq) must adopt `$ref` before
  their references resolve to names — that is now a schema-hygiene defect,
  not a style choice.
- Dashboards are untouched — square cell chrome and user-arranged GridStack
  semantics stay a dashboard concern.

## Implementation notes (hard-won, keep)

- `package.json` `sideEffects: ["**/*.css"]` lets bundlers drop bare
  `import './X/index.js'` **registration side effects** — the published
  dist shipped without the `object-list` catalog entry and every such
  widget rendered blank. Catalog registrations must be **inline calls in
  `registerDashboardWidgets.js`**, never import-side-effects.
- dist `.js` and `.css` deploy as a **pair** — Vue scoped-style `data-v`
  hashes differ per build; mixing builds renders components unstyled.
- Consumer apps bundle the package **dist**, not `src/` (patching src in
  node_modules changes nothing); webpack treats node_modules as immutable —
  clear its cache after swapping a package build.
- Nextcloud server ships `#app-content button { margin: 3px … }` — an
  id-selector rule scoped classes cannot outrank; the footer-Add bleed
  legitimately uses `!important`.
- After an app version bump, Nextcloud's upgrade gate 503s the instance
  until `occ upgrade` runs.

## Verification

On the reference page (procest CaseDetail): zero internal scrollbars on
body widgets and sidebar tabs; no cell filled <60%; KPI panel top-right;
two field-scoped data widgets, no clipped fields; every card titled, iconed
(no "?" fallbacks), radius-uniform, with no square cell outline behind it;
Case type and Status display names (skeleton while loading, picker on
click, status options scoped to the case's own type); every collection
shows the footer "+ Add" and Actions-menu Add, and a created child carries
the parent FK without user input.
