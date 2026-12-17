---
name: a-gate-that-supplies-the-condition-it-tests
description: "hrmq's widget-key gate passed green in CI while two widget keys resolved to nothing in the running app — its probe imported the self-registration module by path, supplying the very side effect the app was missing"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T00:41:48.043Z
  hub: hub_gates-detection-logic
  visibility: public
---

`tests/validate-widget-keys.js` verified `object-list` and `stats-block` by
building a throwaway probe bundle that does
`import '.../CnWidgetGrid/registerDashboardWidgets.js'` **by absolute path**.
That import is a side effect: it populates the dashboard widget catalog. The
real app never made it, because the published `@conduction/nextcloud-vue`
dropped the bare side-effect import from its BUILT entrypoint:

```
src/index.js       13:  import '.../registerDashboardWidgets.js'      <-- side effect
src/index.js      442:  export { registerBuiltinDashboardWidgets } …
dist/esm/index.js   2:  export { registerBuiltinDashboardWidgets } …  <-- ONLY this
```

`package.json`'s `module` points at `dist/esm/index.js`, and a re-export does
not execute a module unless the binding is used. So the catalog stayed empty,
six widget keys resolved to nothing, and `EmployeeDetail` rendered COMPLETELY
BLANK with 13 `[CnWidgetGrid] Unknown widgetKey` warnings — while the gate
guarding exactly that was **green in CI**.

**The rule: a probe must reach its subject the way the SHIPPING code does.**
Importing by path when the app imports through the package entrypoint tests a
different program. The instrument created the condition it was checking for, so
it could only ever pass.

Two supporting traps from the same investigation:

- The local run of that gate FAILED, and I attributed it to `node_modules`
  drift. Re-measured: node_modules matched the lockfile exactly. The local
  failure was the probe's webpack build erroring on this host — and it
  correctly failed CLOSED. **A gate failing locally and passing in CI is not
  automatically "local noise"; check which one is lying.**
- `grep -c "ERROR in"` returned 0 on a build log that had 13 errors: ANSI codes
  sit between `ERROR` and `in`. Strip colour before counting.

Related: [[measure-the-entrypoint-not-the-chunk]],
[[a-stub-never-fires-when-the-real-class-is-cloned]], [[patterns]].
Filed as ConductionNL/nextcloud-vue#704; fixed app-side in ConductionNL/hrmq#111.
