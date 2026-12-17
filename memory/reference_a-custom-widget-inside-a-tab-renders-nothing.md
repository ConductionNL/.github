---
name: a-custom-widget-inside-a-tab-renders-nothing
description: `CnDetailPage` renders a `widget-<id>` slot only for LAYOUT grid items, so a `type:"custom"` widget named as a tab child renders nothing, logs nothing and still passes check:manifest
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Two independent dossiq changes hit this on the same day, both while putting a widget inside the `case-panels` tabs widget.

`CnDetailPage` renders a `widget-<id>` slot per **layout grid item**. `CnTabsWidget` renders its children through `CnDetailWidgetHost`, which resolves the renderer by widget **type** against the consumer registry. So a tab child declared `type: "custom"` finds no renderer, renders nothing, logs nothing, and passes `npm run check:manifest`, because the manifest is perfectly valid.

**How to apply.** A widget that lives inside a tab must carry a registry **type** (register the component under that type in the app's `cnRegistry`), not `type:"custom"` plus a page slot. A widget that is a grid item may use the page slot as documented. When a tab renders empty and nothing is logged, suspect this before suspecting the data. Related: [[a-widget-inside-a-tab-has-no-aria-label]], [[a-cross-app-leafs-js-half-was-never-loaded]].
