---
name: registerbuiltindashboardwidgets-tree-shake-widget-not-available
description: "A consumer app that never calls registerBuiltinDashboardWidgets() renders EVERY nc-vue registry widget type as \"Widget not available\" — silently, no console error"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-07-30T18:35:39.932Z
  hub: hub_platform
  visibility: public
---

nc-vue's catalog widgets (`stat`, `gauge`, `chart`, `delta`, `flow-runs`, …)
self-register into `dashboardWidgetRegistry` as an **import side effect** of
`components/CnWidgetGrid/registerDashboardWidgets.js`. Webpack **drops a bare
side-effect import** from a package whose exports it can tree-shake, so an app
that does not explicitly call the exported no-op gets an EMPTY registry.

Symptom: every `type: "stat"` / `"gauge"` / … tile renders the literal text
**"Widget not available"** (`.cn-dashboard-page__unknown`). 🔑 **ZERO console
errors, and `type:"custom"` widgets in the same grid still render** — so the
dashboard looks half-built rather than mis-wired, and the natural conclusion is
"my manifest is wrong", which it is not.

Fix, in `main.js` next to `registerIcons()` / `registerTranslations()`:

```js
import { registerBuiltinDashboardWidgets } from '@conduction/nextcloud-vue'
registerBuiltinDashboardWidgets()
```

Found 2026-07-30: hermiq had NEVER called it, which is why hermiq had never used
a declarative KPI tile — every attempt would have rendered the placeholder.
openbuild calls it; check any app whose dashboard shows the placeholder.

**e2e guard worth copying**: assert `.cn-dashboard-page__unknown` has count 0 on
a dashboard, not just that some widget is visible. See [[api-green-is-not-ui-green]].

Related: [[manifest-widgetkey-phantom-and-renderer-bypass]].
