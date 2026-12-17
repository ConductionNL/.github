# ADR-096: Dashboards are the app landing page; every other collection surface is a CnIndexPage index leading to a detail page

## Status
Accepted

## Date
2026-08-18

## Context

A fleet-wide sweep on 2026-08-18 measured what every app's default route
renders and what its collection pages are built on:

- **17 of 17 checked-out core apps land on a dashboard at `/`.** Nine declare
  a bare manifest `type:"dashboard"` page (rendered by `CnDashboardPage` with
  zero app code); seven wrap it in a `type:"custom"` component whose body is
  still `CnDashboardPage`; launchpad is a routing anomaly (no `/` page and no
  vue-router at all — `src/App.vue` mounts `WorkspaceApp` directly).
- That uniformity is **intended**: the dashboard is the product's front door.
  Apps may also render additional dashboards elsewhere — nothing restricts
  dashboards to the landing page.
- Outside the landing page, the picture was not uniform. The concrete case:
  `/apps/openconnector/flows` rendered `CnFlowIndexPage`, a hand-rolled
  `<table>` inside nextcloud-vue with no title header, no search, no filters,
  no pagination, no card/table toggle and no row-action menu — while every
  other collection page in the same app is a `CnIndexPage` surface with all of
  those. hermiq's flow list, by contrast, was already built on `CnIndexPage`
  and got the full chrome for free.

The norm existed implicitly (manifest `type:"index"` pages are `CnIndexPage`
by construction) but nothing said a *custom* collection page must be one too,
so bespoke tables kept appearing — each a second product surface free to
drift, and each invisible to improvements landing in `CnIndexPage`.

`CnIndexPage` already supports non-object collections: the external
`:objects` prop feeds it rows from any source (hermiq's `FlowIndex.vue` uses
it because `flow-storage/spec.md` forbids storing a flow as an OpenRegister
object, so there is no register/schema pair to bind). "My rows are not
OpenRegister objects" is therefore not a reason to hand-roll a table.

## Decision

1. **The default route (`/`) of every app is a dashboard.** Either a manifest
   `type:"dashboard"` page or a custom page whose body renders
   `CnDashboardPage`. This is the landing-page norm, not a cap: apps may
   render more dashboards on other routes.
2. **Every other collection surface is an index page built on `CnIndexPage`,
   leading to a detail page** (or, where the collection's editor IS its
   detail — a flow's canvas — to that editor). Manifest `type:"index"` pages
   satisfy this by construction; custom pages satisfy it by rendering
   `CnIndexPage`, using `:objects` when the rows are not OpenRegister
   objects.
3. **No special-purpose index components in nextcloud-vue.** A component that
   is "an index page for X" (the deprecated `CnFlowIndexPage` is the type
   specimen) duplicates `CnIndexPage`'s job with less of it. Domain-specific
   index needs are met by *configuring* `CnIndexPage` — columns, actions,
   header slot — in the consuming app, not by a bespoke sibling component.
4. **Enforcement**: a PR adding a collection surface that hand-rolls a table
   (or a new `Cn*IndexPage`-shaped component) is a review flag pointing back
   to this ADR. Launchpad's missing router is an existing violation of the
   landing-page norm, tracked as its own work — not grandfathered as a
   pattern.

## Consequences

**Positive**

- Every collection page gets search, pagination, view modes, mass actions and
  row actions the day it is born, and every future `CnIndexPage` improvement
  lands fleet-wide.
- "Where am I?" is answerable by shape: dashboard = front door, index = a
  collection, detail = one thing. openconnector's flow list stops being the
  one page in the app that looks like a different product.
- The deprecation of `CnFlowIndexPage` (console.warn + docs banner, still
  rendering) gives consumers a migration window instead of a break.

**Negative / costs**

- Custom collection pages carry a little more wiring (columns + `:objects`)
  than a quick `<table v-for>`. Accepted: that wiring is the price of the
  chrome, and the template exists (hermiq `FlowIndex.vue`, openregister
  `FlowsIndex.vue`).
- `CnIndexPage` is large; pages with truly trivial needs still load it. No
  measured cost so far — it is already in every app's bundle.

**Neutral**

- Dashboards outside `/` are untouched. Detail pages are untouched (ADR-004 /
  `CnDetailPage` already govern them).

## Verification

- The 17-app default-route table and the `CnFlowIndexPage` vs `FlowIndex.vue`
  comparison were measured directly on the 2026-08-18 checkouts (manifest
  `pages[]` + `src/main.js` routing per app), not assumed.
- `CnIndexPage`'s external-source path is real and in production: hermiq's
  flow list has shipped on `:objects` since flow-engine-unification.

## Related

- ADR-004 — frontend component rules this norm slots into.
- ADR-017 — component composition; this ADR is its index-surface corollary.
- ADR-036 — universal widget manifest; `type:"dashboard"` / `type:"index"`
  pages are its vocabulary.
- ADR-065 — flow engine and canvas; the flow editor is the "editor IS the
  detail page" case in decision 2.
- ADR-096 landed alongside the flow-editor consolidation change
  (nextcloud-vue `feat/flow-editor-consolidation`), which migrated
  openregister's and openconnector's flow lists to `CnIndexPage` and
  deprecated `CnFlowIndexPage`.
