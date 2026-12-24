---
name: a-fixed-element-inside-app-content-loses-to-the-app-navigation
description: A position-fixed overlay inside #app-content can never out-z-index NcAppNavigation, because it is trapped in a sibling stacking context
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

`position: fixed` escapes the SCROLL FLOW, not the STACKING CONTEXT. An overlay
rendered inside `#app-content` is a descendant of a subtree whose own z-index is
`auto`, and `.app-navigation` is a SIBLING carrying `z-index: 1400`. A sibling
with a z-index paints above the whole of such a subtree, so the overlay's own
1500 cannot win: it is competing inside a box that already lost.

**Why:** launchpad's dashboard switcher (`z-index: 1500`) became unclickable the
moment #551 adopted the shared shell. Before that the view WAS the page, so
there was no context to escape. 58 e2e tests across eleven specs failed as
`locator.click` timing out, and all 240 interception lines named the same
element: `[data-testid="cn-nav"] .app-navigation`. Raising the number is the
obvious first move and changes nothing.

**How to apply:** `<Teleport to="body">` the overlay AND its backdrop, then give
them z-indexes above 1400. Teleporting makes them siblings of the navigation
rather than descendants of the content, which is the only place their z-index
means what it says. The tell in the log is `<X> subtree intercepts pointer
events` on an element that is reported visible, enabled and stable.

Related: [[a-cross-app-leafs-js-half-was-never-loaded]],
[[cnapproot-mounts-a-support-dialog-that-masks-every-click]].
