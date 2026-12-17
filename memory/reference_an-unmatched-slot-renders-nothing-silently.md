---
name: an-unmatched-slot-renders-nothing-silently
description: "hermiq passed #edge to a canvas that had removed that slot; ~120 lines compiled, reviewed clean and rendered nothing, with four requirements green throughout"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-25T13:48:17.464Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CnGraphCanvas` dropped its hand-drawn `#edge` slot in the Vue Flow migration.
hermiq still passed one. **Vue discards a slot the child does not render — no
warning, no error, no dev-mode notice.** So ~120 lines of template compiled,
passed review, passed every gate, and drew nothing.

What had been invisibly missing from the board for weeks:

- the connection's title
- moving that title along its line — **including the keyboard path**
- clicking a line to select it, and its context menu
- the **payload control**: the JSON that passed along a followed connection,
  which is the whole point of a run replay

🔴🔥 **FOUR WRITTEN REQUIREMENTS DESCRIBED IT AND CI WAS GREEN THE ENTIRE TIME**,
because their scenarios stood down with:

    @e2e exclude covered by the canvas's component tests

There were none. The canvas had no edge component to test — **the library that
owned the "other place" was the one that had removed the feature.**

🔑 **AN EXCLUSION REASON THAT NAMES NO FILE CANNOT BE CHECKED.** "Covered
elsewhere" is only a claim; "covered by `tests/components/CnFlowEdge.spec.js`"
is a claim someone can falsify. Demand the path.

🔑 **THE TELL WAS A LIVE TEMPLATE REFERENCE, NOT DEAD CODE.** I went looking to
DELETE `edgePath()`/`labelPoint()` as leftovers and found they were still
referenced from the template — which is what proved the slot itself was the
dead thing. Grepping for unused helpers would have found nothing.

⚠️ **`type` SELECTS A COMPONENT, AND A ROUTER IS NOT A COMPONENT.** The edge
half of the same lesson the node side already learned: while `type` carried
`smoothstep`, Vue Flow answered with its own built-in edge, so no consumer
could attach anything to a line **even if the slot had survived**. The router
belongs in `data.lineType`.

⚠️ **GATE ON WHAT A SLOT RENDERS, NOT ON WHETHER IT EXISTS.** A host fills a
slot once, for every edge, and most edges have no title — so `Boolean($slots.x)`
prints an empty chip on every unnamed line, which reads as "the name is blank"
rather than "it has none". Verified by mutation: the test fails against the
naive implementation.

**Sibling faults found the same day, same shape** — the shipped artifact not
matching the source: only `@vue-flow/core`'s two stylesheets were imported, so
published CSS carried 47 `vue-flow__node` rules and **zero** `resize-control`
rules. Every resize handle shipped with no size and no position. See
[[a-check-that-reads-the-source-cannot-see-the-artifact]].

Related: [[a-component-that-applies-instead-of-reporting]] (the same canvas,
the write path), [[a-stand-down-is-where-defects-hide]].
