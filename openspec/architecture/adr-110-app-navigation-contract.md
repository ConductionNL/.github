# ADR-110: A link that leaves the app leaves the navigation — Integrations, and Flows as a real page

## Status

Proposed — refines [ADR-044](adr-044-menu-architecture.md) (menu architecture) with a fourth section and a placement rule, and amends [ADR-047](adr-047-openregister-owns-avg-dsar-workflow.md), whose migration step prescribed the nav deep-link this ADR replaces. Builds on [ADR-079](adr-079-settings-surface-placement.md) (admin config lives in NC's settings framework) and [ADR-065](adr-065-flow-engine-and-canvas.md) / [ADR-098](adr-098-fleet-workflow-convergence.md) for the flow surface.

## Date

2026-08-26

## Context

ADR-022 moved capabilities into OpenRegister and left each leaf app a link to
where the capability now lives. ADR-047 wrote that down as an instruction: for
the AVG surface, *"replace the `AvgRequests` nav entry with a deep-link into
OR"*. The capability moved; its **nav entry stayed**, now pointing somewhere
else.

A fleet audit on 2026-08-26 measured what that produced, and the result is not
what the discussion assumed:

- **Cross-app deep links in the fleet: three. All in one app.** Every one of
  dossiq's `AvgRegisterLink` → `/apps/openregister/#/avg`, `AiOversightLink` →
  `/apps/hermiq/ai-oversight`, `FlowsLink` → `/apps/openregister/#/flows`. Across
  the other 18 manifests, the only `href` menu entry is a `Documentation` link in
  the `footer` section pointing at the app's own docs site, and every other
  `/apps/…` string is the app's own `deepLinks[]` inbound-object registry or its
  own API endpoints.
- So the premise "the settings menu is crowded with other apps' links" was **false
  fleet-wide**. It is true in exactly one app. The contract here is therefore not
  a decrowding exercise; it is about where the *next* such link goes, and there
  will be many — ADR-047 alone schedules one per app that fields data-subject
  requests.
- **Two apps hand-roll a link `CnAppNav` already provides.** dossiq
  (`AdminSettingsLink`) and shillinq (`GeneralSettings`) each declare an entry to
  `/settings/admin/<appId>` that the shell auto-prepends for instance admins
  (ADR-079). Two copies of one link, one of them unable to benefit from the
  shell's `isAdmin` gating.
- **Only three UI apps have a flow surface at all.** hermiq carries `Flows` in
  `main` (order 16), openregister in `main` (order 45), and integriq nests it
  under an `Automation` group in `main` alongside Jobs, Rules and Mappings. The
  other 14 UI apps have none, and dossiq reached OR's via a deep link.

  > **Corrected 2026-08-26.** This paragraph first claimed integriq had
  > `/flows` pages "with no navigation entry at all — a shipped flow editor
  > unreachable from its own app". That was an artefact of the audit, not of
  > integriq: the sweep walked only top-level `menu[]` entries and never
  > descended into `children[]`, so a nested entry read as absent. The claim
  > is withdrawn. It is left visible rather than deleted because a decision in
  > this ADR (Decision 4's exception list) was taken while it stood, and
  > because "the tool did not look where the thing was" is the failure mode
  > most likely to recur in the next fleet audit.

The shared components to fix the last point already exist. `CnFlowIndexPage`,
`CnFlowDetail`, `CnFlowSidebar` and `useFlowStore` were promoted into nc-vue by
`flow-engine-unification`, and `CnFlowIndexPage` takes an `app` prop precisely so
each app sees its own flows — "that single prop is what replaces a flow register
per app". Three apps consume it; nothing about it is app-specific.

What ties these together is one question the fleet has been answering
inconsistently: **when a capability lives in another app, what does this app's
navigation say about it?**

## Decision

### 1. A link that leaves the app leaves the navigation

A menu entry whose target is **another app** MUST NOT render in `CnAppNav`. It
is declared `section: "integrations"` and renders in an **Integrations** section
at the bottom of the per-user settings modal.

The reasoning is not tidiness. A cross-app link cannot be the active route, has
no counter, and cannot be reached by this app's router — it fails every property
the navigation's affordances imply. Worse, it presents another app's capability
as this app's feature, which is precisely the confusion ADR-022 created when it
moved capabilities out but left their entries behind.

The entry is **relocated, never dropped**. That is what keeps this inside
[ADR-044 Decision 5](adr-044-menu-architecture.md)'s no-functionality-loss
invariant, and it is why "delete the entry" was rejected as the alternative.

### 2. The only deep link in the navigation is Admin settings, and no app declares it

`CnAppNav` auto-prepends an Admin settings link to `/settings/admin/<appId>` for
instance admins (ADR-079). That is the single exception to Decision 1, because
app configuration genuinely belongs to this app even though NC's settings
framework renders it.

Apps MUST NOT declare their own entry for it. A hand-rolled copy duplicates the
shell's entry and misses its `isAdmin` visibility gating.

### 3. Cross-app links are gated on the target app being installed

An `integrations` entry SHOULD carry `visibleIf: { appInstalled: "<target>" }`.

Unlike a nav entry pointing at this app's own route, a cross-app link can be dead
through no fault of the app declaring it. Listing a link into an app the instance
does not have presents a guaranteed 404 as a feature. The Integrations section
applies the same `permission` and `visibleIf` rules the navigation applies, so an
entry's visibility does not change merely by being relocated.

### 4. Flows is a real page in every app, not a deep link

Every app with a manifest-driven UI SHALL host its own `/flows` and `/flows/:id`
pages, built from the shared `CnFlowIndexPage` / `CnFlowDetail` components and
scoped with `app: "<appId>"`, and SHALL carry a `Flows` entry in the settings
foldout.

Flows are app-specific — a dossiq flow operates on cases, a shillinq flow on
budget lines — so the authoring surface belongs in the app whose objects it
drives, not behind a link to somebody else's list. This is also what makes
Decision 1 affordable: the one cross-app link every app would otherwise need is
replaced by a page it genuinely owns.

**Three documented exceptions keep `Flows` in `main`:**

- **openregister** — it owns the engine, and its `/flows` is the unscoped
  fleet-wide view, a different surface from an app's own automations.
- **hermiq** — flow authoring is a core activity there, not configuration.
- **integriq** — its `Flows` is a leaf of an `Automation` group whose other
  members (Jobs, Rules, Mappings) are the same concern. Pulling one leaf out to
  satisfy the letter of this decision would fragment a coherent group and leave
  the app's IA worse than the rule was written to make it. The intent —
  flows authored in-app, reachable, on the shared components over the one
  engine — is already met.

All three are placement exceptions only; the components and the `app` scoping
are identical everywhere.

The general rule stands: an app **adopting** a flow surface puts it in the
settings foldout. These three had one before this ADR existed, and the cost of
moving them exceeds the value of uniformity.

**Tier-0 apps are out of scope by a mechanical test, not a judgement:** an app
shipping `pages: []` renders no manifest-driven UI (ADR-040), so a Flows page has
nothing to mount into. That is thematiq and planninq today; the test is
`pages.length === 0`, so the list does not need maintaining.

### 5. Placement is data, in `menu-layout.json`

Per [ADR-044 Decision 2](adr-044-menu-architecture.md), *where* an entry lives is
declared in `src/menu-layout.json`, not by hand-editing fragments. This ADR adds
an `integrationsSection` key alongside `settingsSection`, applied by
`applyIntegrationsSection` in the shared `buildManifest` pipeline.

`integrationsSection` is applied **last**, so an id named by both keys lands in
exactly one place, and that place is Integrations — an integration link is not a
settings page of this app.

## Consequences

- **ADR-047's migration step 3 is amended.** *"Replace the `AvgRequests` nav entry
  with a deep-link into OR"* becomes *"declare it as an `integrations` entry"*.
  Without this, the next app to consume OR's AVG surface correctly follows ADR-047
  and re-adds a nav entry this ADR removes. dossiq's own
  `page-topology-cleanup` change already went further than ADR-047 and required
  *no* processing-activities menu entry — that app was right, and this ADR makes
  its position the fleet's.
- **Two `page-topology-cleanup` spec scenarios in dossiq must be amended**, not
  worked around: `automatic-actions-surface` requires *"one navigation entry
  deep-links to OpenRegister's flows surface"* and `ai-oversight-surface` requires
  *"exactly one navigation entry links to hermiq's oversight surface"*. Both were
  written before this contract existed and now assert the opposite of it. A
  manifest edit that contradicts a live spec scenario fails `opsx-verify` and
  gate-16; leaving them stale would be a gate that detects the change and passes
  anyway.
- **14 apps gain a Flows surface they did not have.** openregister, hermiq and
  integriq keep theirs in `main` as documented exceptions; nothing about their
  flow surfaces changes.
- **Two apps lose a duplicated admin link.** No capability moves — the shell's
  auto-prepended entry already renders it.
- **The Integrations section will be empty in most apps at first**, and renders
  nothing when empty. This is expected: the contract is for the links ADR-022 and
  ADR-047 keep creating, not for a backlog that does not exist.
- **A new failure mode to watch:** a section that renders nowhere in the nav is
  invisible to a reviewer scanning the navigation. Any editor or tool that
  partitions `menu[]` MUST match `section` exactly rather than negating a known
  set — a `!== 'settings'` test silently reclassifies integrations entries as main
  ones. This was a real defect in `CnMenuTreeNode`, caught and fixed with the
  contract; it is the shape to look for in anything else that splits the menu.
- **Not addressed here:** whether `Documentation` footer links (18 apps, each
  pointing at its own docs site) belong in Integrations. They leave the app but
  not for another *app*, and they are deliberately always-visible per ADR-044
  Decision 3. They stay in `footer`.

## Related

- [ADR-044](adr-044-menu-architecture.md) — menu architecture; this adds a fourth section and keeps its Decision 5 invariant
- [ADR-047](adr-047-openregister-owns-avg-dsar-workflow.md) — **amended** by Decision 1; its deep-link instruction becomes an `integrations` declaration
- [ADR-079](adr-079-settings-surface-placement.md) — admin config in NC's settings framework; the source of the one nav deep link that stays
- [ADR-022](adr-022-apps-consume-or-abstractions.md) — the principle that keeps producing cross-app links
- [ADR-065](adr-065-flow-engine-and-canvas.md), [ADR-098](adr-098-fleet-workflow-convergence.md) — one engine, one canvas; Decision 4 is the per-app surface onto it
- [ADR-040](adr-040-apphost-declarative-observability-and-boilerplate-offload.md) — Tier-0 adopters, the mechanical scope test in Decision 4
- `openregister/openspec/changes/flow-engine-unification/` — where the shared flow components and their `app` scoping came from
