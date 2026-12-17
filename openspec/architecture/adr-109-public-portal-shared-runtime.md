# ADR-109: The Public Portal Runs the Shared Manifest Runtime

> **Renumbered ADR-084 → ADR-109 on 2026-08-26.** `ADR-084` was claimed by two
> documents at once. It stays with [OpenRegister Publishes Its Consumed Surface as an Interface](adr-084-openregister-published-contract.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-084"; this document moved to the
> next free number. Existing citations reading "ADR-084" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status
Proposed

## Date
2026-08-15 (Portaliq phase two)

## Context

Portaliq ships **two** front-ends out of one repository:

| Surface | Stack | Entry | Size |
| --- | --- | --- | --- |
| Admin SPA | Vue 3 + `@conduction/nextcloud-vue` + manifest v2 | `webpack.config.js` | the fleet-standard shape |
| Public portal | bespoke React 18 | `webpack.portal.js` | 7 files, 1,208 lines of JSX |

The public portal renders `PageView.jsx`, `CollectionTable.jsx`,
`SchemaForm.jsx`, `ActionFieldsForm.jsx`, `InboxPage.jsx` and `RichText.jsx`
against the portal manifest that `PortalContributionRegistry` aggregates. It is
a second, parallel implementation of what `CnPageRenderer` already does for
every other app in the fleet.

A third public front-end exists outside Portaliq entirely: `tilburg-woo-ui`,
a ~490-file React SPA that ten municipalities deploy as their public site
(`localhost:8306`). It renders the CMS menu/page tree, publication search,
the `/beheer` back-office and seven registration wizards. **That site is the
thing Portaliq is meant to deliver.** Today it is a per-tenant fork.

### What the split costs, concretely

Three capabilities the fleet already has cannot reach the public portal,
because every one of them is a Vue component:

1. **The grid.** Manifest v2's `$defs.widgetEntry` (`widgetKey`, `slot`,
   `gridX/Y/Width/Height`, 12 columns) is *uniform on every page type* — not
   just dashboards. `CnPageRenderer` places it; `CnDashboardGrid` renders it.
   OpenBuild's Page Designer authors it. The React portal has no grid at all:
   `PageView.jsx` renders a linear stack.
2. **The widgets.** nc-vue's communal `dashboardWidgetRegistry` carries **40
   registered widget types** (39 `Cn*Widget` renderers plus the `nc-widget`
   proxy). LaunchPad's `src/constants/widgetRegistry.js` is a thin re-export of
   it with four host overrides; OpenBuild consumes the same catalog. A widget
   added to nc-vue appears in LaunchPad and OpenBuild for free — and is
   invisible to Portaliq.
3. **Forms with steps.** Manifest v2 `pages[].config.steps[]`,
   `fields[].visibleWhen` and the closed `$defs.fieldValidation` shape are
   already in the schema (v2.22.0) and already rendered by `CnFormPage`.
   `SchemaForm.jsx` implements none of it.

Porting the grid and 40 widgets to React would mean maintaining every widget
twice, forever, and would put the fleet's single most-shared UI surface behind
a per-framework fork. ADR-071 already decided the opposite direction: *nc-vue
owns the frontend runtime, apps consume it rather than hand-rolling.*

### Why this was not already true

`CnAppRoot` assumes it boots **inside Nextcloud**: an `#app-content` mount, an
OCS/`requesttoken` CSRF idiom, `@nextcloud/router`'s `generateUrl`, and an
authenticated `OCP` session. The public portal has none of those — it is
served from nginx at a public origin, authenticates with a bearer session
(DigiD / eHerkenning / eIDAS / anonymous), and talks to `/portal/api`, not
`/apps/openregister/api`. That gap — not a preference for React — is why a
second runtime was written.

The gap is a boot-and-transport concern, not a rendering one. Every page type,
every widget and every form field is agnostic to which of the two it is running
under.

## Decision

**There is one manifest runtime, it lives in `@conduction/nextcloud-vue`, and
the public portal runs it.**

This ADR governs the **built-in renderer**. Portaliq is a headless CMS first
(ADR-086): its content API is the primary contract, and the portal decided
here is the renderer shipped for clients who do not bring their own front-end.
A renderer is therefore never allowed to become the only way to reach content
— if a capability exists solely inside the Vue portal, that is a defect in the
API, not a feature of the portal.

1. **nc-vue gains a public boot mode.** `bootstrapCnApp()` (ADR-071 §3) takes a
   `host: 'nextcloud' | 'public'` option. Under `public` it mounts a
   caller-supplied element, resolves URLs from a runtime-configured base
   instead of `generateUrl`, and uses bearer-token auth in `cnFetch` instead of
   `requesttoken`. **No component changes** — the difference is confined to
   boot, routing base and transport.

2. **Portaliq's React portal is deleted.** `src/portal/*.jsx` and
   `webpack.portal.js` are removed; the public portal becomes a manifest-v2 app
   booted through `bootstrapCnApp({ host: 'public' })`. The portal manifest that
   `PortalContributionRegistry` already aggregates becomes a manifest-v2
   document, so a `portalPage` object and an app manifest describe pages the
   same way.

3. **Portal pages are manifest-v2 pages.** Every page type available to an
   in-Nextcloud app is available to a portal page, including `widgets[]` grid
   placement on every page type — the openbuild grid, unchanged, not a portal
   variant of it.

4. **The communal widget registry is the portal's widget catalog.** Portaliq
   consumes `dashboardWidgetRegistry` directly, exactly as LaunchPad and
   OpenBuild do. Adding a widget stays a single nc-vue change. Portaliq MAY
   register host overrides (as LaunchPad does) but MUST NOT fork the catalog.

5. **A widget declares whether it is public-safe.** Registry entries carry
   `public: boolean` (default `false`). The portal renders only entries with
   `public: true`, and an unknown or non-public `widgetKey` renders an inert
   placeholder rather than failing the page. A widget that reads an
   authenticated Nextcloud API is not silently exposed at a public origin by
   being added to the shared catalog.

6. **`tilburg-woo-ui` is the migration target, not a parallel product.** Its
   surfaces are reproduced as portal manifest pages. It is retired only when a
   control pair proves parity per tenant; until then it keeps shipping.

### Not decided here

Whether the `/beheer` back-office moves to the portal runtime or stays a
Nextcloud-side admin SPA. It is authenticated, in-Nextcloud-equivalent, and out
of scope for the public-portal decision.

## Consequences

- One runtime, one grid, one widget catalog, one form renderer across
  Portaliq, OpenBuild, LaunchPad and every Tier-4 app.
- 1,208 lines of JSX and a second webpack config are deleted, together with the
  `output.clean` hazard documented in `webpack.config.js` (an admin-only
  rebuild silently deleting the portal bundle and serving a bare `<div>` with a
  404 on its script and **no console error**).
- `react` leaves Portaliq's dependency set.
- **The public portal becomes a place where an authenticated-only component can
  be mounted anonymously.** That is a new fail-open risk in a codebase whose
  security posture is fail-closed (ADR-005); §5's `public` flag is the guard,
  and it defaults to closed.
- nc-vue takes on a second boot contract. `host: 'public'` must be exercised by
  CI, or it rots in exactly the way an unexercised second path always does.
- Portal bundle size becomes a real constraint: the portal is a public,
  first-visit, mobile-visited surface, unlike an in-Nextcloud SPA behind a
  login. Widget code must be route-split, not eagerly imported.

## Enforcement

- A gate rejects a new `.jsx`/`.tsx` file under `portaliq/src/`.
- A gate rejects a portal-rendered `widgetKey` whose registry entry does not
  set `public: true`.
- The portal build asserts a first-load transfer budget in CI (fail, not warn).
- `host: 'public'` is covered by an nc-vue integration test that boots a
  manifest with **no** Nextcloud globals present — a positive control that the
  path can fail, run before the path is claimed to work.

## Related

- ADR-086 — Portaliq is the fleet's headless CMS; this ADR's renderer is one
  of its consumers
- ADR-071 — the shared frontend runtime lives in nc-vue
- ADR-024 / `manifest-v2` — the manifest contract
- ADR-036 — universal widget manifest
- ADR-046 — Portaliq's portal contribution contract
- ADR-005 — fail-closed security
- ADR-081 (public-surface-placement) / ADR-082 — public endpoint throttling
- ADR-085 — forms and journeys (this ADR's sibling; the runtime that renders
  them is the one decided here)
