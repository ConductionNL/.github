---
name: gridstack-enabled-through-a-vue-proxy-never-ends-a-drag
description: "CnDashboardGrid built in view mode and switched to edit called grid.enable() through Vue's reactive proxy: the widget moved, dragstart fired, but dragstop and change never did, so no drag was ever saved (launchpad, nc-vue #2224)."
metadata:
  node_type: memory
  type: reference
  modified: 2026-11-21T13:30:00.000Z
  hub: hub_ui-layer-traps
  visibility: public
---

`this.grid` in CnDashboardGrid's `data()` is a Vue 3 reactive proxy of the GridStack instance. Calling a method that sets up the drag handlers (`enable()`, `makeWidget()`, `update()`) **through the proxy** makes GridStack bind its handlers to the proxy. On screen the widget still moves and `dragstart` fires. But the drop never ends: no `dragstop`, no `change`, no `layout-change`, and the host saves nothing.

It only shows when the grid is **built disabled and enabled later**. That is launchpad's case: view mode first, then edit. A grid mounted already editable works, which is why ~90 jest tests and the existing e2e stayed green.

- **Fix:** call every GridStack method after init on `toRaw(this.grid)` (nc-vue #2224, 21 Nov 2026).
- **How it was found:** a real-browser harness (`e2e/harness/l7/GridDragSaves.vue`, `?late=1`) that listened to the grid's `dragstart`/`dragstop`/`change`. jsdom has no drag.
- **The rule:** for any third-party engine kept in Vue `data`, call its methods on the raw instance. A "moved but not saved" bug points here first.

Related: [[a-fixed-element-inside-app-content-loses-to-the-app-navigation]]
