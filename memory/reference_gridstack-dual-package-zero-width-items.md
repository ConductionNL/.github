---
name: gridstack-dual-package-zero-width-items
description: "nc-vue shipped gridstack as a dependency not a peerDependency — consumer's v12 CSS + nested v10 JS made every dashboard grid item 0px wide, with no error"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-07-28T17:28:08.296Z
  hub: hub_build-deps-e2e
  visibility: public
---

2026-07-28. Every `CnDashboardGrid` item rendered **zero-width** in launchpad, failing 12 e2e
tests. No console error, no warning, correct-looking DOM.

## Mechanism — a dual-package version split across the CSS/JS boundary

- nc-vue declared `"gridstack": "^10.3.1"` in **`dependencies`** (NOT `peerDependencies`).
- The consumer installed its own `gridstack@12.6.0` and imported
  `gridstack/dist/gridstack.min.css` from it.
- npm therefore nested a **second** copy at
  `node_modules/@conduction/nextcloud-vue/node_modules/gridstack@10.3.1` — the JS actually
  running `CnDashboardGrid`.
- v12's stylesheet sizes items with `.grid-stack > .grid-stack-item { width: var(--gs-column-width) }`.
  **Only v12's JS ever sets `--gs-column-width`** (`grep -c gs-column-width`: v12 JS ≥1, v10 JS = **0**).
- An undefined `var()` makes the declaration invalid at computed-value time → `width` falls back
  to `auto` → an absolutely-positioned empty div shrink-to-fits to **0px**.

🔑 **The diagnostic that cracked it: heights were correct, widths were zero.** Height is set by
JS (`gs-h × cellHeight` = 240px), width by CSS. Only a version split makes those two disagree.
Chase that asymmetry rather than the symptom.

Ruled out first, so don't re-chase: items WERE adopted (`hasEngineNode: true`), the container
was 1264px wide (not zero), the template renders items as direct children of `.grid-stack`
(no Vue-3 fragment breaking GridStack's child scan), and `syncGridItems` does `makeWidget()`
late arrivals.

## Fix

`gridstack` belongs in **`peerDependencies`** (+ a `devDependency` for the library's own build),
so exactly ONE copy exists in the consumer tree and its CSS and JS can never disagree. Any
dependency whose CSS and JS must agree is a peer dependency, not a dependency.

Second surface of the same fault: nc-vue *itself* builds a v12-shaped `columnOpts` bag via its
own exported `getDashboardColumnOpts()` (`src/utils/dashboardPlacement.js:70`, re-exported at
`src/index.js:359`) and feeds it to the v10 engine it pins. If v10 silently ignores it,
responsive column reflow was dead for every consumer.

⚠️ Verify a packaging fix by **packing the tarball into a scratch consumer and observing a real
non-zero width** — grep proves a symbol exists, not that two halves agree at runtime.

## The recurring shape

Four instances in one day of **a mechanism that looks connected and isn't**:

1. "Release run succeeded" ≠ published ([[semrel-green-release-publishes-nothing]])
2. `npm install` ≠ upgraded (a lockfile pins the resolved prerelease; a caret won't move it)
3. Green unit suite ≠ library works (the suite aliased the library to a stub)
4. v12 `columnOpts` ≠ v12 engine (this)

Before believing a signal, check that the mechanism which would make it true is actually wired.
See also [[api-green-is-not-ui-green]], [[ncvue-dist-sideeffects-treeshake-empty-render]].
