---
name: verifying-css-with-important-hides-the-cascade-bug
description: "Previewing a CSS change by injecting it with !important proves the declarations look right and hides every ordering and specificity bug, which is what actually breaks on ship."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-08-31T01:21:09.274Z
  hub: hub_ci-probe-design
  visibility: public
---

**Injecting a CSS preview with `!important` verifies the wrong thing.** It proves
the *declarations* produce the look. It cannot prove they will *win* — and
ordering and specificity are precisely what breaks when the real sheet ships.

Measured 2026-08-30 on the KPI-card convergence. The preview was injected into
the live page with `!important` on every rule and looked perfect: eight tiles,
nothing clipped. Two defects were invisible in it, and both shipped in
`@conduction/nextcloud-vue@2.25.0`:

1. **Source order.** A container query carries NO extra specificity.
   `@container … { .cn-kpi-card__value }` and the base `.cn-kpi-card__value` are
   equal, so the later one wins — and the block had been written directly under
   `.cn-kpi-card`, ABOVE the base rule. On a live 173px tile the value stayed at
   1.75rem and `€224,070` overflowed the card's `overflow: hidden` by 35px.
   🔑 The decisive test: append the IDENTICAL rule last at runtime. 26.25px →
   18.75px proves ordering and nothing else.
2. **A scoped rule outranking the canonical one.** `-webkit-line-clamp: 2` needs
   `display: -webkit-box`, but that element is also CnStatWidget's flex row for
   the range select, whose SCOPED `display: flex` (data-attribute specificity)
   won. Computed `display` on a live title was `flex`; the clamp silently did
   nothing.

**Verify a CSS change the way it will ship**: build the package, install it, and
read `getComputedStyle`. If a preview is unavoidable, inject WITHOUT
`!important` so the real cascade still decides.

⚠️ **Measure the box that clips, not the box that overflows.** `value.scrollWidth
> value.clientWidth` answered "not clipped" while the number was visibly cut:
the clipping happens at the ancestor's `overflow: hidden`, so compare the value's
`getBoundingClientRect().right` against the CARD's content edge. Sibling of
[[a-check-whose-page-is-too-small-blames-the-import]] — the instrument was
pointed at the wrong element.

**jsdom implements no container queries**, so no mounted-component test can catch
(1). The check that can is reading the stylesheet: assert the `@container` block's
byte offset is greater than the base rule's. `tests/css/kpiCardCascade.spec.js`
does this, and moving the block back fails it.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[i-measured-the-wrong-version-three-times]].
