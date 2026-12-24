# ADR-101: Universal In-App Editing via OpenBuild

> **Renumbered ADR-041 → ADR-101 on 2026-08-26.** `ADR-041` was claimed by two
> documents at once. It stays with [Cross-App Commands via Events](adr-041-cross-app-commands-via-events.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-041"; this document moved to the
> next free number. Existing citations reading "ADR-041" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status
Proposed

## Date
2026-06-18

## Context

Every Conduction app renders its UI from a JSON manifest (ADR-024 v1; ADR-036
v2 — unified `widgets[]`, five-kind registry, runtime-manifest loader). The
manifest is the single contract through which an app's pages, menu, sidebar,
and widgets are declared. That contract already makes the UI *introspectable*;
what it does not yet make it is *editable in place by the people running the
app*.

Today exactly one surface offers drag-drop layout editing: **mydash /
launchpad**, and it does so with app-local code (a per-user dashboard stored in
OpenRegister, a bespoke Add-widget modal, the 21 mydash widgets imported
directly). No other manifest-rendered app can move a widget, add a widget, or
re-order the left menu / right sidebar without a developer editing
`src/manifest.json` and shipping a release. The editing capability is trapped
in one app instead of being a property of the manifest renderer that every app
shares.

The ADR-036 Amendment (2026-06-17, delivered by nextcloud-vue
`manifest-delta-merge-and-flex-columns`) removed the last structural blocker.
It added `diffManifest(base, edited)` / `mergeManifestDelta(base, delta)`, a
keyed `widgetEntry.id`, and an opt-in loader mode `mergeStrategy: 'delta'`. A
runtime layer can now persist *only the user's changes* against an app's
bundled manifest, rather than freezing a whole-manifest blob. That is the
primitive a universal editor needs.

We want EVERY manifest-rendered app editable in place — move widgets, add
widgets, edit the left menu and right sidebar — **without per-app editor
code**. This ADR records the architecture decision behind a three-change
programme:

- **nc-vue `cn-openbuild-edit-shell`** — the universal edit shell + OpenBuild
  action button placed on every page.
- **nc-vue `cn-widget-library`** — the 21 mydash widgets + Add-widget modal
  promoted to shared `Cn*` widgets in the v2 registry.
- **openbuild `openbuild-inline-edit-persistence`** — the backend that stores
  edits as a per-app manifest delta and serves them to the `delta` loader.

All three build on the shipped nc-vue `manifest-delta-merge-and-flex-columns`.

## Decision

### 1. A universal edit shell lives in nc-vue, not in each app

The edit affordance is a component (`CnOpenBuildEditShell`) wired into
`CnAppRoot` / `CnPageRenderer`, so it ships once and appears for all
manifest-rendered apps. No app declares or hosts editor code.

It surfaces as a single **Conduction-orange OpenBuild button** (brand colour
`#F36C21` / `var(--c-orange-knvb)`, the OpenBuild glyph) placed **immediately
right of the page refresh button** on every page header. Activating it opens an
action menu:

| Action | Behaviour |
|---|---|
| **Edit / Save page** | Toggles edit mode; on save, diffs and persists (Decision 4). |
| **Add widget** | Disabled unless editing; opens the shared Add-widget modal (Decision 5). |
| **Edit Menu** | Edits the left `menu[]` of the manifest. |
| **Edit Sidebar** | Edits the right sidebar slot widgets. |

The shell edits the in-memory v2 manifest using the existing
`widgets[]` / `menu[]` / slot model (ADR-036). It introduces no new UI dialect —
it manipulates the same manifest the renderer already consumes.

### 2. Gating is "anyone with OpenBuild access" — no new role model

The button appears for **anyone who can reach OpenBuild**, defined as: OpenBuild
installed **and** enabled **and** reachable by the current user (Nextcloud app
group-restriction resolved client-side via `OC.appswebroots`), optionally
confirmed by an OpenBuild `ICapability` returning `{ enabled, canEdit }`.

This deliberately reuses Nextcloud's existing app-enablement + group-restriction
machinery. There is **no per-app editing role**, no new permission matrix.
In-app editing is a **privileged-but-broad** capability gated entirely by *who
can reach OpenBuild*. Restricting OpenBuild to a group restricts editing to that
group, fleet-wide, through one lever the admin already understands.

### 3. Persistence is a delta, not a fork

When the user saves, the edited manifest is diffed against the app's **bundled**
manifest with `diffManifest(bundled, edited)`. Only the structural delta is sent
to OpenBuild, which stores it as a **per-app manifest delta** keyed by
`baseRef = appId`. At runtime the app's loader resolves
`bundled-manifest + delta` via `mergeStrategy: 'delta'`
(`mergeManifestDelta`), so:

- Apps **inherit upstream manifest upgrades** — a new release ships a new
  bundled manifest, the stored delta re-applies on top.
- Only the user's changes are overlaid; nothing else is frozen.

This is the explicit alternative to forking the whole-manifest blob, which would
sever the app from upstream upgrades.

**Persistence scope = per-instance shared override.** A delta stored by
OpenBuild applies to the app for every user on that instance. Rationale: an
app's page layout, menu, and sidebar are a **shared customization** of how the
organisation uses the app, not a personal preference — the same reasoning that
makes the manifest a shipped artifact rather than per-user state. **Per-user
deltas are a possible later mode** (a second `baseRef` dimension keyed by user),
explicitly out of scope for this programme but compatible with the same
`delta` loader.

### 4. The widget library is shared

The 21 mydash widgets and the Add-widget modal move out of mydash and into
nc-vue as `Cn*` widgets registered with `kind: "widget"` in the ADR-036 v2
registry. Once promoted they are placeable in any allowed slot of any app's
manifest — the editor's Add-widget modal reads the shared registry, not a
per-app list.

App-coupled widgets (`spend-analytics`, `files`, `people`, `calendar`,
`nc-widget`) MUST be **data-injection / prop-driven**, not hard imports of
sibling apps. A widget that needs pipelinq spend data receives it through a
declared `dataSource` / prop, never by `import`-ing pipelinq. This keeps the
shared library free of app-to-app coupling and consistent with ADR-022 (apps
consume OR abstractions, not each other's internals).

## Consequences

### Positive

- **No per-app editor code.** Editing is a property of the renderer; every
  manifest-rendered app gets it for free, and mydash/launchpad's bespoke editor
  collapses onto the shared shell.
- **Consistent UX.** One OpenBuild button, one action menu, one Add-widget
  modal across the fleet.
- **Upgrade-safe overrides.** Deltas re-apply over new bundled manifests, so
  customised apps still receive upstream layout improvements.
- **Citizen-developer empowerment.** Functional admins reshape an app's pages,
  menu, and sidebar without a developer or a release.
- **Registry consolidation.** The widget library lands in the one ADR-036
  registry instead of living app-local.

### Negative / risks

- **Broad gating is a trust model.** "Anyone with OpenBuild access can edit the
  shared layout" means the admin's OpenBuild group-restriction is the whole
  access-control story. Mis-scoping OpenBuild over-grants editing. Documented as
  the deliberate trade for not building a role matrix (Decision 2).
- **Base drift orphans deltas.** If an upstream manifest renames or removes a
  page/widget a stored delta targets, the patch is orphaned. The `delta` loader
  already fails soft (skips + warns + surfaces on `orphanedDeltaPaths`); the
  shell MUST surface orphaned paths to the editor rather than swallow them.
- **Concurrent edits.** Per-instance shared scope means two editors can race on
  one app's delta. First cut is last-write-wins on the whole delta; ADR-033
  (collaborative editing) is the path to lock/subscribe if contention is real.
- **Bundle size.** Shipping the 21-widget library in nc-vue grows the base
  bundle for every consuming app; mitigated by lazy-loading widget components
  from the registry.
- **GridStack-in-CSS-grid.** Dashboard slots use GridStack; non-dashboard slots
  (sidebar, tab, section) use the ADR-036 per-slot CSS grid. The drag-edit layer
  must drive both without forcing every slot onto GridStack.

## See also

- **ADR-036** (Universal Widget Manifest v2) — the contract the shell edits;
  its 2026-06-17 Amendment (`mergeStrategy: 'delta'`, `diffManifest`,
  `mergeManifestDelta`, `widgetEntry.id`) is the persistence primitive this ADR
  builds on.
- **ADR-024** (App Manifest v1) — the original manifest convention; `menu[]` and
  the bundled-manifest loader path carry forward.
- **ADR-022** (Apps consume OR abstractions) — why app-coupled widgets must be
  prop/data-injected, never sibling-app imports.
- **ADR-033** (Collaborative editing) — the escalation path for concurrent-edit
  contention on a shared delta.
- **ADR-040** (Declarative observability / OpenRegister AppHost) — orthogonal;
  AppHost owns declarative *backend* surfaces, this ADR owns declarative *UI
  editing*. Both treat the manifest as the editable artifact.

## Alternatives considered

1. **Per-app bespoke editors (the mydash pattern, generalised by copy-paste).**
   Rejected — duplicates editor code, widget registries, and Add-widget modals
   across ~15 apps, and guarantees drift. The whole motivation is to make
   editing a renderer property, not an app feature.
2. **Fork the whole-manifest blob on edit.** Rejected — a frozen
   per-app manifest copy severs the app from upstream manifest upgrades. The
   delta approach codified in the ADR-036 Amendment supersedes it: store
   `baseRef + delta`, re-apply over each new bundled manifest.
3. **A per-user / per-group role matrix for editing.** Rejected for now —
   another permission model to design, store, and reason about. Gating on "can
   the user reach OpenBuild" reuses Nextcloud's existing app group-restriction
   and is sufficient for the privileged-but-broad capability we want.
   Per-user delta scope (Decision 3) remains a compatible later mode if finer
   granularity is needed.
