# ADR-113: A widget that leans on another app says so, and never renders a number instead

## Status

Proposed — refines [ADR-062](adr-062-detail-page-grid-discipline.md) (detail-page
grid discipline) and [ADR-019](adr-019-integration-registry.md) (integration
registry) by generalising a rule the registry already had. Implemented in
`@conduction/nextcloud-vue` (nextcloud-vue#926), enforced by gate-55
(.github#663).

## Date

2026-09-02

## Context

A widget on a detail page may depend on another app: its data lives in that
app's OpenRegister register, or its component comes from that app's integration
leaf. Nothing in the fleet is installed everywhere. openregister is the only app
every other one assumes, and even that is not declared — no fleet app ships an
`<app>` dependency in `info.xml`.

So the question is not whether a widget will run on an install missing its
backing app. It is what it does when it happens.

### What it did

dossiq's `case-kpis-hours` tile aggregates humaniq's `TimeEntry` register:

```json
{ "id": "case-kpis-hours", "type": "stats-block", "title": "Hours booked",
  "content": { "entries": [{ "register": "humaniq", "schema": "TimeEntry",
                             "metric": "sum" }] } }
```

On an install without humaniq the aggregation endpoint 404s, and the tile
renders **`0`**.

`0` is what a real zero renders. A case with no hours booked and a case whose
hours cannot be read are the same pixels. There is no error, no empty state, no
console message a reader would see — the page looks finished and is wrong, on
every case, for as long as the app is absent.

This is the same shape as three other defects measured on that one page in a
single week:

- a schema slug that 404'd for weeks behind "No locations linked to this case
  yet" — the empty state and the broken state are identical;
- an object sub-resource that 404'd fleet-wide because `setSchema()` ran before
  `setRegister()`; every notes, tags and files widget in every app rendered its
  empty state rather than saying it could not ask;
- a milestone endpoint whose URL token collapsed on first render, 404'd, and
  showed `0%` until the corrected request landed.

Four instances, one class: **a failed read that renders as a legitimate value.**

### What the registry already did

`CnIntegrationWidget` had solved this for one widget type. An integration
descriptor carries `requiredApp`, and when that app is absent the widget renders
`NcEmptyContent` — the app's icon, "{App} not available", and a link to its
setup docs. That is why `case-decidesk-decisions` degrades legibly today and the
hours tile did not: they are different widget types, and only one of them had
the rule.

## Decision

**A widget that depends on another app declares it, renders its normal chrome
and a set-up state when that app is absent, and issues no request.**

```json
{ "id": "case-kpis-hours", "type": "stats-block", "title": "Hours booked",
  "requiredApp": "humaniq",
  "content": { "entries": [{ "register": "humaniq", "schema": "TimeEntry" }] } }
```

Three parts, each load-bearing.

**It renders.** Hiding the widget leaves a hole a reader cannot interpret —
nothing distinguishes "this app is not installed" from "this page never had that
section". The chrome and the title stay, so the reader can see *which* thing
they are not getting.

**It says which app.** "Humaniq is not installed. Hours booked needs the Humaniq
app." An admin can act on that. A blank card is a support ticket.

**It asks nothing.** The request is what produces the misleading value. Skipping
it also removes a 404 per page load from every install missing the app.

### Declared, not inferred

The app is named explicitly rather than derived from `content.register`. A
register slug is not always an app id, and a widget can depend on an app without
querying its register — an integration leaf's component is the obvious case.
Inferring would be right often enough to be trusted and wrong quietly.

### Where it does not apply

A widget reading its **own** app's registers declares nothing; that is the vast
majority. An app that ships no register file at all is not judged mechanically —
"which registers are mine" is unanswerable there, and the gate declines rather
than flagging everything.

## Consequences

Manifest authors gain one optional field. Nothing existing breaks: a widget with
no `requiredApp` behaves exactly as before.

Enforcement is mechanical. Gate-55 compares each widget's `content.register`
against the `components.registers` keys of the app's own
`lib/Settings/*register*.json`, and a foreign register without `requiredApp` is
a finding. Measured across 41 manifests in the workspace before shipping: five
findings, four of them stale scratch worktrees of the same file, one real — the
hours tile. The rule does not redden the fleet, because the fleet has almost no
cross-app widgets yet. It is being written down while it is cheap.

The cost is that the field can be forgotten on a widget the gate cannot see —
one whose register arrives through a token, or whose dependency is a component
rather than a register. The gate catches the common shape, not every shape, and
this ADR is the reason to reach for the field when the gate is silent.

## Alternatives considered

**Let it 404 and show the empty state.** This is the status quo and it is the
defect. An empty state is a claim about the data, not about the reader's access
to it.

**Hide the widget when the app is absent.** Cheaper, and it was the first
instinct. Rejected because a missing section cannot be told from a section that
was never configured, and because the person who can fix it — an admin — needs
to be told what to install. It also makes a page's layout depend on which apps
happen to be present, which is a worse thing to debug than a visible placeholder.

**Infer the app from `content.register`.** Rejected above: right often enough to
be trusted, wrong silently.

**Declare it at the app level via `info.xml` dependencies.** That is a different
decision with a different blast radius: an `<app>` dependency makes the whole app
refuse to install, where this is about one widget degrading. Worth doing
separately — no fleet app declares its openregister dependency today — but it
does not answer what a single widget renders.
