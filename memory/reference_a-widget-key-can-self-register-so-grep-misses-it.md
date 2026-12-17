---
name: a-widget-key-can-self-register-so-grep-misses-it
description: "28 nc-vue widget components self-register their key from their own index.js — grepping the central registerDashboardWidgets.js finds ~6 and makes working widgets look dead"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-21T10:00:00.000Z
  hub: hub_build-deps-e2e
  visibility: public
---

🔴🔥 **I concluded 65 `stat` widgets across 8 apps were dead. They all work.**

nc-vue resolves a dashboard widget type through three layers:
consumer `registry.js` → dashboard registry → `BUILT_IN_WIDGETS`.

I grepped `components/CnWidgetGrid/registerDashboardWidgets.js` for the keys it
registers and found six (`chart map object-list related stats-block table`).
`stat`, `banner`, `text`, `tile`, `header` were absent, so every app declaring
them without registering them looked broken.

**They self-register.** `CnStatWidget/index.js`:

```js
registerDashboardWidget('stat', { renderer: __sfc_main, ... })
```

**28 components do this**, each from its own `index.js`, imported by the central
file. Grepping the central file alone finds a fraction.

🔑 **Enumerate registrations across the package, not in one file:**
```sh
grep -rl "registerDashboardWidget(" node_modules/@conduction/nextcloud-vue/dist/esm/components/*/index.js
```
🔑 **Then confirm in a BROWSER.** pipelinq runs nc-vue 2.3.0, registers `stat`
nowhere, and its dashboard renders `cn-stat-widget` tiles with live values
("Weighted Forecast €559,220"). One page load refuted the whole grep-built
theory.

⚠️ A second grep bug in the same hunt: `grep -oE "'[a-z0-9-]+':"` misses
UNQUOTED object keys, so `header: __sfc_main$c` in `builtInWidgets.js` did not
show up and I reported `header` as unresolvable in a PR body. **Match both
quoted and bare keys**, or read the file.

**What genuinely does NOT self-register:** `nav-card-grid` — it lives only in
`BUILT_IN_WIDGETS`, which `CnDashboardPage` did not consult before 2.9.1. That
one really did need the bump (scholiq#541).

Related: [[verify-the-premise-before-hunting-the-cause]],
[[a-config-key-no-component-reads-is-a-comment]], [[patterns]].
