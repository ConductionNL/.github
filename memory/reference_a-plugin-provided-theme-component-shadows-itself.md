---
name: a-plugin-provided-theme-component-shadows-itself
description: "A Docusaurus plugin that ships getThemePath and wraps the component it shadows recurses into itself: @theme-init keeps whichever theme registered FIRST, and plugin themes are ordered among the plugins."
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

**What happened.** 2026-09-22, adding a `data-portaliq-status="404"` marker so the traffic client stops counting 404s as page views. The obvious home was `@conduction/docusaurus-plugin-portaliq` via `getThemePath()` + a `NotFound/Content` that wraps the original. Both wrapper imports failed the same way:

```
Error: Can't render static file for pathname "/404.html"
  [cause]: RangeError: Maximum call stack size exceeded
```

🔑 **Read `@docusaurus/core/lib/webpack/aliases/index.js` before reasoning about this.** It builds `createThemeAliases([ThemeFallbackDir, ...pluginThemes], [userTheme])`, and `@theme-init` is set **only when a later theme shadows an earlier one, storing the EARLIER one**. A plugin's theme is ordered among the plugins, so the plugin's own component can be the "first" registrant: `@theme-init` then resolves to itself. `@theme-original` recurses for the same reason. Worse, when it does not recurse, `@theme/NotFound/Content` resolves to the classic theme, so the wrapper never renders and the change is a **silent no-op** rather than a crash.

🔑 **A site swizzle under `src/theme/` is the unambiguous place.** User themes are applied last, with `addOriginalAlias: false`, so `@theme-original/<X>` still points at the theme's version. That is the documented swizzle-wrap pattern and it works.

🔑 **Only building the CONSUMING SITE catches it.** The plugin's own 27 unit tests passed against both the broken and the working import: they read the source and assert on strings. `npm test` green, `npm run build` dead. When a package's output is consumed by another build, the other build is the test.

🔑 **Narrow a "must not contain" matcher to the code line.** `assert.doesNotMatch(source, /@theme-original/)` failed on the COMMENT that existed to explain why not to use it. `from '@theme-original` is the assertion that means what it says.

🔑 **`getThemePath()` must return an ABSOLUTE path** or Docusaurus resolves it against the consuming site and silently finds nothing. In an ESM package there is no `__dirname`: derive it from `import.meta.url`.

Landed as a site swizzle in conduction-website#231; the plugin attempt is ConductionNL/docusaurus-plugin-portaliq#3, closed with the finding.

Related: [[the-instrument-answers-about-something-adjacent]], [[a-cross-app-leaf-needs-a-leaves-webpack-entry]].
