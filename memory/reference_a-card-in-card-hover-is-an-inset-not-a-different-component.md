---
name: a-card-in-card-hover-is-an-inset-not-a-different-component
description: "Two apps whose KPI tiles hover differently were the same component; the difference was padding, and measuring the inset from the wrapper is what found it"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-09-02T18:17:23.937Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Reported 2026-09-02: hovering a KPI tile on dossiq drew a second, smaller card
inside the tile. decidiq did not, which made it look app-specific. **Both use
the same component.** The difference is an INSET:

| | variant | inset from wrapper | hover result |
|---|---|---|---|
| dossiq, pipelinq | card-fit stat widget | **9px** top, **15px** left | border draws a box INSIDE the card |
| decidiq | stats block, not card-fit | **1px** all round | border lands on the wrapper's edge |

`CnWidgetWrapper` draws the card (border, radius, white background). A card
widget renders `flush`, then `cn-dashboard-page__card-fit` puts `padding: 8px
14px` BACK so a short KPI tile does not scroll. That padding is the inset, and
`.cn-kpi-card--clickable:hover` then painted a 2px border plus a shadow on the
tile 8-14px in from the edge being hovered. Fixed in nextcloud-vue#932 (2.31.1)
by moving the affordance to the wrapper via `:has()`.

**🔑 The measurement that found it**, once two apps disagree about a visual:
compare `getBoundingClientRect()` of the inner element against its wrapper on
all four sides. A 1px inset and a 9/15px inset explain everything; component
names and class lists did not.

⚠️ **Do not sample `querySelectorAll(...)[0]`.** decidiq's first `.cn-kpi-card`
is a non-clickable one, which is how I first concluded "decidiq uses a
different component". It has 5 clickable cards. Filter to the elements that
actually carry the state you are studying.

⚠️ **`getComputedStyle` right after mutating stylesheets in the same call gives
contradictory reads.** Injecting a `<style>` and re-reading in one `evaluate()`
reported the wrapper updated and the inner card not; removing it and re-reading
disagreed again. Do one page load per state, hover, then read ONCE with no
mutation in between. Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

⚠️ **A modal steals the hover.** `browser_hover` failed with "subtree intercepts
pointer events" from `cn-wizard-dialog`; remove `.modal-mask` first. Same family
as the wizard modal-mask trap in [[hub_tests-that-cannot-fail]].

**A library CSS fix reaches apps through `dist/nextcloud-vue.css`**, which
`@conduction/nextcloud-vue/css/index.css` is a one-line `@import` of. Grepping
the CJS **JS** bundle for the rule finds nothing and proves nothing.
