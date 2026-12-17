---
name: a-class-instance-in-vue-data-becomes-a-proxy-and-gridstack-drops-every-drop
description: Storing a GridStack instance in Vue 3 component data wraps it in a reactive proxy; handlers armed through the proxy fail GridStack's own `node.grid !== this` check against the raw instance, so drags snap back and nothing saves. markRaw() the instance.
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

Found 2026-10-08 in the Tables grid canvas (ConductionNL/tables, PR #4 branch). Ruben reported: move a widget, it
snaps back; save and reload, old layout. Reproduced on every drag, every page, every width.

Mechanics: `GridStack.init()` creates the nodes with `node.grid = <raw instance>`. The component stored the
instance in `data()`, so `this.grid` is a reactive Proxy. `this.grid.enable()` (or `setStatic(false)`) arms the
drag handlers with `this` = proxy. On drop, GridStack's `onEndMoving` does
`if (target.gridstackNode.grid !== this) return;` — raw !== proxy — and returns before writing the position or
firing `dragstop`/`change`. No error, no log, the item animates back.

Why it passed in round one: the widgets were ADDED through the proxy (`makeWidget`), so their nodes pointed at
the proxy too and the check held. Only widgets that come from `init()` (a saved grid) hit the mismatch, which is
every real-world page.

What it looked like from outside: `dragstart` fires, `dragstop`/`change` never; `gs-x` attribute updates (GridStack
writes it) while inline `left` stays; re-arming the handlers via the RAW `el.gridstack.setStatic(true/false)` fixes
it, which was the clue that `this` differed. Probe that settled it: call the stored `option.stop` with a fake
target whose `gridstackNode.grid` is the raw instance; silent return = handler bound to something else.

🔑 `this.grid = markRaw(GridStack.init(...))` (same for ResizeObserver and any other class instance held in
component state). More generally: a library that compares `this` against references it stored itself must never
be reached through a Vue proxy. Buildiq's `CnDashboardGrid` keeps the instance off `data()` for the same reason.

Related: [[a-tool-result-is-model-input]] (the first round's passing drag test measured the wrong path),
a private note.

Second form of the same trap (nextcloud-vue #1680, Oct 2026, portaliq PortalDetail lost its tab strip with "RangeError: Maximum call stack size exceeded"): `CnDashboardGrid.keepOrderOnGrowth` read `this.grid` through Vue's proxy, so `grid.engine.nodes` was a list of proxies while `el.gridstackNode` was the plain node. The self-check `other === node` in `planGrowth` was never true, the growing cell was treated as a card under itself and moved down by its own growth, GridStack re-measured the moved cell (`update` > `moveNode` > `resizeToContentCheck` > `resizeToContent`) and recursed until the cell reached row 50,847. Not caused by overlapping items or NaN sizes; any size-to-content cell whose content outgrows its rows after build hits it, so an earlier shot that showed the tabs was data luck. Fix: read `toRaw(this.grid)`, skip nodes sharing the growing cell's `el`, and send a cell already being grown straight to GridStack's own `resizeToContent`. Identity comparisons against GridStack objects need raw objects on both sides.
