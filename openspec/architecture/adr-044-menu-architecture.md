# ADR-044: Menu architecture — shared buildManifest pipeline, settings-foldout, and cards-collapse

## Status

Proposed

## Date

2026-06-24

## Context

Every manifest-v2 app (ADR-024) builds its effective navigation by merging
`src/manifest.d/*.json` fragments (ADR-037) onto the base manifest, then applying
relocations and removals. Until 2026-06 each app carried an **identical ~150-line
copy of that pipeline inline in `src/main.js`** (`mergeMenuItems`, `mergePages`,
`applyMenuRelocations`, `applyMenuRemovals`, `mergeManifestFragments`). The
duplication drifted between apps and made navigation-IA changes a per-app rewrite.

Two recurring IA problems also surfaced:

1. **Config clutter in the scrollable nav.** One-time setup entries
   (configuration, definitions, rules, admin, integration/connection plumbing,
   import/onboarding) sat in the main menu alongside daily-use operational items,
   crowding it.
2. **Over-deep groups.** A top-level group with many sub-items (e.g. shillinq
   Reporting & Compliance, with 7 framework sub-groups) forced 3-level navigation
   and hid related views.

`@conduction/nextcloud-vue` now ships a single shared `buildManifest(base,
fragments, menuLayout)` util (the lifted pipeline). Nextcloud's
`NcAppNavigationSettings` foldout (the bottom-left gear, outside the scrollable
list) is the idiomatic home for setup entries. The shillinq "Reporting &
Compliance → one card per report" landing page proved the deep-group remedy.

The hard risk in any navigation refactor is **silently losing a page**: an entry
removed from the menu whose route also disappears breaks deep links and e2e
targets (ADR-029 route-reachability). This ADR exists to make the rollout safe by
construction.

## Decision

1. **Shared pipeline, not a per-app copy.** Apps MUST build their effective
   manifest via `@conduction/nextcloud-vue` `buildManifest(base, fragments,
   menuLayout)`. No app may re-implement `mergeMenuItems` / `applyMenuRelocations`
   / `applyMenuRemovals` / `applySettingsSection` inline. Collecting the
   `src/manifest.d/*.json` fragments via `require.context` is the ONLY app-local
   step (ADR-037), passed in as `fragments`.

2. **Navigation layout is data, declared in `src/menu-layout.json`** with three
   keys: `relocations` (sourceId → targetGroupId), `removals` (leaf ids retired as
   DUPLICATE navigation — page stays routable), and `settingsSection` (leaf ids
   lifted into the settings foldout). The manifest fragments remain the source of
   WHAT exists; `menu-layout.json` is the single place deciding WHERE it lives.

3. **Settings foldout placement.** Configuration / definitions / mappings / rules
   / policies / master-data setup / admin / integration & connection plumbing /
   import & onboarding leaves go to the foldout (`section: "settings"` via
   `settingsSection`). Transactions / operational lists / dashboards / reports /
   registers / data-content stay in the main nav.

4. **Cards-collapse for deep groups.** A top-level group whose sub-items are a
   long list of peer views SHOULD collapse into a single top-level menu item that
   links to a card-grid landing page — one card per former sub-item — instead of a
   nested menu. The former group becomes a clickable direct link; its leaves
   become cards.

5. **No-functionality-loss invariant (hard rule).** A navigation refactor MUST NOT
   drop any page route or any reachable function. Every pre-existing menu entry
   MUST remain reachable after the change — relocated into the foldout, folded into
   a card, or kept in the main nav. Every page MUST stay routable so deep links and
   e2e targets survive (ADR-029). `removals` may retire ONLY a duplicate navigation
   entry whose page is still reachable by another route. Removing a leaf and its
   only route in the same change is forbidden.

6. **Prerequisite for monolithic apps.** An app whose manifest is a single
   monolithic `src/manifest.json` with no `src/manifest.d/` pipeline MUST first
   adopt the ADR-037 fragment pipeline (introduce `manifest.d/` + the
   `require.context` collection) before it can adopt `buildManifest` and this ADR.

## Consequences

- One shared implementation of the menu pipeline; navigation-IA changes become a
  `menu-layout.json` edit, not a per-app code rewrite.
- The main nav holds only daily-use items; setup lives in the foldout; deep groups
  flatten into discoverable card pages.
- Deep links and e2e targets stay stable because the invariant forbids dropping a
  route while removing its menu entry.
- Apps on a monolithic manifest take an extra refactor step (introduce fragments)
  before they can adopt the foldout/cards.
- Shipped 2026-06 to shillinq, pipelinq, procest, openregister, decidesk,
  openconnector, opencatalogi, softwarecatalog, larpingapp, doriath (9+ apps).

## Related

- ADR-024 (App Manifest) — the manifest-v2 contract this builds on.
- ADR-037 (Modular config & manifest fragments) — the `manifest.d/` pipeline,
  prerequisite for this ADR.
- ADR-016 (Routes) and ADR-029 (Route-reachability gate) — the route invariant
  this ADR's no-functionality-loss rule enforces at the navigation layer.
- ADR-018 (Features & roadmap menu) — an existing fixed foldout/footer entry.
- ADR-110 (App navigation contract) — adds a fourth section, `integrations`, for
  links whose target is another app; they render in the per-user settings modal
  rather than in the navigation. Decision 5's no-functionality-loss invariant
  still holds there: such an entry is relocated, never dropped. Note the
  consequence for anything that partitions `menu[]` — the split must match
  `section` exactly, because a `!== 'settings'` test silently reclassifies an
  integrations entry as a main one.
