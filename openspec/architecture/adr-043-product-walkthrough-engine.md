# ADR-043: Abstract Product Walkthrough Engine

## Status
Proposed

## Date
2026-06-23

## Context

A new user dropped into an empty Conduction app has no idea where to start. The
shell renders, the menu is there, but nothing explains *the journey* — for
pipelinq: create a product, a contact, a lead, move it through the pipeline,
quote it, turn the (signable) quote into a contract, and hand it off to shillinq
for billing. Today that knowledge lives in people's heads and in static
documentation nobody reads in-context.

We already solved the adjacent problem — declarative, manifest-driven, gating
*configuration* — with the first-time **setup wizard** ([ADR-042](adr-042-first-time-setup-wizard.md)).
A walkthrough is the natural sibling: where the setup wizard gates the app until
it is *configured*, the walkthrough teaches the user how to *use* it, after the
shell is live, by spotlighting real UI elements and asking the user to perform
real actions against a real (empty) environment.

The constraints, learned from ADR-042 + ADR-036 (universal widget manifest) +
ADR-041 (universal in-app editing) + ADR-030 (journeydoc), are:

- **Abstract + manifest-driven.** No per-app bespoke tour code. The tour is data
  on the manifest, rendered by one shared engine in `@conduction/nextcloud-vue`,
  exactly like `manifest.setup` / `manifest.menu` / `manifest.pages`.
- **OpenBuild-editable for virtual apps.** Apps created in OpenBuild have no source
  tree; their tour must be authorable visually and persisted into the per-app
  manifest delta (ADR-041 + layered-versioned-app-deltas).
- **Spotlight that actually works in Nextcloud layouts.** Bringing one element in
  front of a gray dimmer via `z-index` silently fails inside `overflow:hidden`,
  `transform`, or `filter` stacking contexts — pervasive in NC's app-content +
  sidebar shells. The robust technique is an overlay with a *cutout* punched
  around the target's bounding rect, leaving the real element interactive in
  place.
- **Drives the real app.** Steps must navigate route→route, capture created object
  ids (the new product's id, the new lead's id), and gate advancement on real
  events ("you actually pressed the button / the object was created"), not just a
  Next click.
- **Versioned.** Steps are tied to app versions, so when a new app version adds
  functionality the user gets a "what's new" tour of only the added steps, not the
  whole thing again.
- **Restartable** from a settings/menu entry, dismissible, and resumable after a
  refresh or a cross-app hand-off.
- **Accessible (WCAG AA).** NL Design System compliance is non-negotiable: keyboard
  operable, focus management, screen-reader announcements.

The building blocks already exist: `CnAppRoot`'s phased boot, the v2 manifest +
`validateManifest`, vue-router, the OpenRegister object store (`useObjectStore`),
the `data-testid` instrumentation that journeydoc (ADR-030) already adds, and the
ADR-041 in-app editing + manifest-delta persistence machinery. What is missing is
the **walkthrough contract** and the **spotlight engine**.

## Decision

Introduce an **abstract product walkthrough engine**, owned by
`@conduction/nextcloud-vue`, declared in the app manifest, rendered as a gray
overlay with a spotlight cutout, driven by declarative advance conditions, and
versioned per step.

### 1. Manifest `walkthrough` block (v2 schema)

A new optional top-level `walkthrough` object, defined identically in
`nextcloud-vue/src/schemas/app-manifest-v2.schema.json` and the canonical
`hydra/scripts/schemas/app-manifest-v2.schema.json`:

```jsonc
"walkthrough": {
  "enabled": true,
  "version": 1,
  "completionConfigKey": "walkthrough_seen_version",
  "tours": [{
    "id": "getting-started",
    "title": "pipelinq.tour.gettingStarted.title",   // i18n key
    "trigger": "first-visit",        // first-visit | version-bump | empty-index | manual
    "minAppVersion": "1.0.0",
    "steps": [{
      "id": "open-products",
      "title": "...",
      "body": "...",                 // i18n key; supports {{contextVar}} interpolation
      "task": "...",                 // optional "go do this" instruction line
      "sinceVersion": "1.0.0",       // step-level versioning
      "target": { "kind": "nav-item", "ref": "products-index" },
      "placement": "right",          // auto | top | bottom | left | right | center
      "advanceOn": { "type": "route-match", "route": "products-index" },
      "capture": { "productId": ":id" },   // capture a route param into the context bag
      "optional": false,             // skip gracefully if target/condition absent
      "allowManualNext": true        // escape hatch if the user deviates
    }]
  }]
}
```

- **Target kinds** resolve to a DOM element via *stable manifest identifiers*, not
  brittle CSS: `nav-item` (menu route), `widget` (widgetKey), `action` (action id),
  `page` (route name), `element` (`data-walkthrough-id`, falling back to the
  `data-testid` journeydoc already adds), and `selector` (raw CSS, last resort).
- **advanceOn types**: `manual` (Next button), `click-target` (the spotlit element
  is clicked), `route-match` (router lands on a route, with `:param` capture),
  `element-appears` (a selector/target mounts), `object-created` (the OR object
  store emits a new object of a given register/schema), `delay`. A step with a
  `task` and a non-`manual` `advanceOn` is an **enforced action step** ("go press
  this button").
- **Context bag**: values captured by `capture` (route params, created object ids,
  store values) are interpolated into later steps' `body`, `target.ref`,
  `route`, and `advanceOn` via `{{var}}` tokens — this is how a step navigates to
  `/leads/{{leadId}}` after a previous step created the lead.

### 2. CnWalkthrough — the spotlight engine (native, no new dependency)

A new `CnWalkthrough` component renders:

- a **full-viewport dimmer** (same gray-transparent treatment as NC modals) with a
  **cutout** around the active target's bounding rect, implemented with an SVG
  `<mask>` (or `clip-path` with an even-odd rule). The cutout leaves the real
  element receiving pointer events; the rest of the page is click-blocked.
- a **coachmark card** (NL-Design themed) anchored to the target with auto
  flip/shift so it never leaves the viewport, showing title, body, the optional
  task line, a step counter, and Skip / Back / Next (Next hidden or disabled on an
  enforced action step until its `advanceOn` fires).
- **scroll-into-view** of the target before spotlighting; a recompute of the cutout
  on scroll/resize/route change.
- **a11y**: focus trap to the spotlit element, ESC to dismiss, an `aria-live`
  region announcing each step, full keyboard operation.

It coordinates z-index with `NcModal`/`NcDialog`: when a step's action opens a
modal, the cutout retargets *inside* the modal (the dimmer sits below the modal,
the coachmark above it).

### 3. `useWalkthrough(appId, manifest)` composable

Parallel to `useSetupStatus`. Reads `manifest.walkthrough`, the per-user
`walkthrough_seen_version` app-config, and the running app version; **composes the
active tour by version** (new install → full tour; upgrade vX→vY → only steps with
`sinceVersion` in `(vX, vY]`); installs the `advanceOn` watchers (vue-router guard,
a `MutationObserver`, and an object-store subscription); owns the context bag,
capture + `{{}}` interpolation; persists per-tour progress + completion so a
refresh or cross-app hand-off resumes.

### 4. CnAppRoot integration + restart entry

`CnAppRoot` auto-starts a `first-visit` (or `version-bump`) tour **after** the setup
phase clears, as a non-gating overlay (the shell renders underneath). A
personal-settings / menu **"Replay walkthrough"** entry lists the app's tours and
restarts the chosen one (resets its seen flag for that user). A `#walkthrough` slot
overrides the surface.

### 5. Cross-app hand-off

A tour step may target another Conduction app (pipelinq → shillinq for billing).
The engine deep-links to the other app with a resume token; tour progress lives in
per-user app-config under a tour id both apps can read, so the destination app
picks the tour up where it left off.

### 6. Versioning ties to ApplicationVersion

Step `sinceVersion` reuses the manifest/ApplicationVersion model (ADR-036 +
layered-versioned-app-deltas). The running app version comes from the manifest;
the per-user seen version is the gate. This is the mechanism for "a new version
drops → walkthrough for just the added functionality."

## Consequences

- One shared engine; apps declare tours as manifest data and (for virtual apps)
  edit them visually in OpenBuild — no bespoke tour code, mirroring ADR-042.
- The spotlight is robust across NC stacking contexts because it never relies on
  `z-index` promotion of the target.
- Enforced action steps keep the tour and reality in sync (the user really creates
  the product), with a manual-Next escape hatch when they deviate.
- Targeting leans on the same `data-testid` instrumentation as journeydoc (ADR-030)
  — one instrumentation pass serves both capture-driven docs and live walkthroughs.
- Versioned steps mean upgrades surface only the delta.

## Alternatives considered

- **Wrap driver.js / Shepherd.js.** Both solve the cutout well, but add a runtime
  dependency and we would still build the manifest-abstraction + OpenBuild-editor +
  versioning + object-store advance layer on top. The cutout is the small part;
  rejecting the dep keeps parity with the "own our components" ethos (CnWizardDialog,
  CnSetupWizard) and keeps the engine fully themeable + editable.
- **`z-index` promotion of the target.** Simple, but breaks inside `overflow:hidden`
  / `transform` / `filter` ancestors that are everywhere in NC layouts. Rejected.
- **Manual-Next-only tours.** Cannot enforce "go press this button" and cannot catch
  created ids; the tour desyncs from reality on an empty env. Rejected as the
  default (kept as a per-step escape hatch).
- **Per-app bespoke tour components** (procest/launchpad style). The exact
  fragmentation ADR-042 removed for setup. Rejected.
