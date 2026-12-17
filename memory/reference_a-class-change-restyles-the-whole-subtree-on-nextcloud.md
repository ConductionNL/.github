---
name: a-class-change-restyles-the-whole-subtree-on-nextcloud
description: "On any Nextcloud page a class change restyles the element's whole subtree (server.css `button:not([class^=vs__]) *`); visibility and inert do too. Hold state in a data attribute, hide with opacity + aria-hidden"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

30 Nov 2026, launchpad Workspace speed (help-launchpad-local-speed-2). Measured by toggling on a loaded Workspace and counting `UpdateLayoutTree.elementCount` in a Chromium trace:

| toggle on a big container (~650 descendants) | restyled |
| --- | --- |
| any class, even an unknown one | 645 |
| a `data-*` attribute no rule names | 0 |
| `data-settling` with one rule `[data-settling] .grid-stack-item` | 32 |
| `style.visibility` hidden/visible | 671 (10-33 ms) |
| `inert` | 671 |
| `style.opacity` 0/'' | 4 |
| `aria-hidden` | 1 |

Why: Nextcloud core `server.css` has rules like `button:not(.button-vue, [class^="vs__"]) *` and `#content[class*="app-"] *`: an attribute test on `class` followed by a universal descendant puts a whole-subtree invalidation set on the `class` attribute, so every class change anywhere restyles that element's subtree. Deleting the `[class…]` rules in the page brought the class toggle to 1. `visibility` and `inert` inherit.

Rules that follow:
- State on a large container that toggles during boot: a `data-*` attribute, not a class (launchpad#2776, `data-settling`).
- Hiding a mounted page behind an overlay: `opacity: 0` + `aria-hidden`, not `visibility`/`inert` (launchpad#2776). Trade-off: opacity does not block keyboard focus.
- A selector whose last compound is `*`, `:is(a, b)`, `[class*=…]`, `:not(…)` or a subject-less `:has()` is tried on every element on every recalc ("universal bucket"); end selectors in a class (launchpad#2773, nextcloud-vue#2527). splitpanes' `:has(.splitpanes--dragging)` (via @nextcloud/vue NcAppContent) alone was 64 ms of selector stats on the Workspace.
- Find them with the `disabled-by-default-blink.debug` trace category (`SelectorStats` events) and `disabled-by-default-devtools.timeline.invalidationTracking` for the cause of each big recalc.

Related: [[speed-measuring-on-the-shared-box-needs-cpu-time-and-load-gating]]
