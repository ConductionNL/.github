---
name: an-optional-walkthrough-step-with-no-anchor-is-skipped
description: "CnWalkthrough silently skips an optional step whose target element is absent, so a tour step can ship fleet-wide and reach nobody."
metadata:
  node_type: memory
  type: reference
  originSessionId: 0e3ac5d3-d7d5-4168-95d5-3efaa772b736
  modified: 2026-08-27T19:39:40.884Z
  hub: hub_ci-local-verdicts
  visibility: public
---

`CnWalkthrough.armStep()` reads:

```js
const el = this.resolveTarget(this.step)
if (!el) {
    // Optional step whose target is absent → skip; else wait for it.
    if (this.step.optional) { this.wt.skip(); return }
    ...
}
```

**`optional: true` + missing anchor = the step is never shown.** No warning, no
console error, no telemetry. The manifest declares it, the gate that reads the
manifest passes, and the user sees nothing.

## Why this bites exactly when you least want it

`optional: true` is what you set when the product rule is *"show them where X
lives, but do not force them to build one."* That is the friendly, correct
authoring choice — and it is precisely the flag that converts "anchor missing"
from a visible stall into a silent disappearance. The kinder the step, the
quieter its failure.

## The near-miss (2026-08-27)

Seven fleet apps got a `see-flows` walkthrough step targeting
`{kind: 'nav-item', ref: 'Flows'}`. All seven put Flows in the **settings**
section. `CnAppNav` emitted `data-cn-route` on its main, child and footer loops
but **not** the settings loop (fixed in nextcloud-vue#811). So:

- `[data-cn-route="Flows"]` — absent, the attribute was never rendered.
- `a[href$="#/Flows"]` — `itemHref()` returns null (router-link via `itemTo`),
  and real paths are kebab-case under `/settings/` (`/settings/case-types`),
  never the route **name**. `ref` is the route NAME; the href carries the PATH.
  These two are not the same string and a fallback keyed on one cannot find the other.
- `[data-route="Flows"]` — never rendered by this library.

All three selectors miss → skipped in all seven apps.

## The anchorless fallback does NOT cover this

`computeRect()` does fall back to an anchorless centered coachmark — but only
when the target **resolved and has zero size** (collapsed nav group). An
**absent** target never reaches `computeRect()`. Do not read the presence of a
centered-fallback path as protection against a missing anchor.

## What this means for gates

A gate that reads the manifest for the step (gate 70) **passes an app whose step
is skipped at runtime.** The manifest is a proxy; the rendered anchor is the
deliverable. Same shape as
[[a-shipped-step-dated-before-its-users-reaches-nobody]] — the gate is
green and the user is not reached.

Consuming apps pin the library in `package-lock.json`, so shipping the manifest
step **without bumping each app's lock** past the library fix ships the whole
feature as a no-op. Check the lock, not just `package.json`'s caret range.

🔑 When a step targets a nav item, verify the attribute is rendered **for that
menu section** — sections are separate `v-for` loops and can drift apart.

Related: [[a-class-that-exists-is-not-a-class-that-runs]] ·
[[would-the-instrument-say-the-same-thing-if-it-were-broken]] ·
[[a-check-that-reads-the-source-cannot-see-the-artifact]]
