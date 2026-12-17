---
name: docusaurus-preset-accepts-react-19-from-3-54
description: "@conduction/docusaurus-preset 3.54.0 (design-system #1458, 9 Dec 2026) is the first with peer react ^18 || ^19; a doc site moves to React 19 by bumping react, react-dom, @docusaurus/* ^3.10.2 and the preset ^3.54.0 together. portaliq docs is the pilot (#4089)."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---
Until 3.53.x the preset's peer said `react ^18`, so any doc site on React 19 failed `npm ci` with ERESOLVE. design-system #1458 widened it to `^18.0.0 || ^19.0.0` and moved the repo itself to React 19.3 and semantic-release 25 (with @semantic-release/npm 13, @semantic-release/github 12; Node 24 in release-npm.yml meets their engines).

Evidence that React 19 changes nothing visible: the component kit (`scripts/build-kit.mjs`) renders byte-identical under 18 and 19; 421 preset tests pass; portaliq docs on 19.3 + Docusaurus 3.10.2 builds clean and loads without console/hydration errors.

**How to apply:** move a doc site with one PR: `react`/`react-dom` ^19.2.0, every `@docusaurus/*` ^3.10.2, preset ^3.54.0, delete and regenerate `package-lock.json`, then `npm ci` + a clean `docusaurus build` (see [[a-second-docusaurus-build-in-the-same-folder-reads-the-first-builds-output]]). No site is forced to move: Docusaurus 3.7+ and the preset accept both.

**redocusaurus sites (openregister, opencatalogi) need one more thing:** under React 19 the server bundle includes debug's Node build (redoc -> @redocly/openapi-core -> https-proxy-agent -> debug), and docusaurus-theme-redoc defines `process.env.DEBUG`, so the build dies with `SyntaxError: Invalid left-hand side in assignment` at `(void 0) = namespaces`. Fix (openregister #14308): an inline plugin in docusaurus.config.js whose `configureWebpack(_c, isServer)` returns `{resolve:{alias:{debug$: require.resolve('debug/src/browser.js')}}}` for the server only. The /api page's recovered hydration errors (#418) are inherited from redoc's SSR: 5 on React 18, 1 on 19.

**Rollout done 10 Dec 2026: all 21 fleet doc sites on React 19** (list in ~/memcap-work/react19/PLAN.md). Traps met on the way:
- redocusaurus is in 7 doc sites (openregister, opencatalogi, filinq, dossiq, pipelinq, shillinq, learniq), not 2; every one needs the debug-browser-build plugin above.
- thematiq and launchpad have a read-only development (ADR-122 ruleset "development and beta are read-only"); the admin merge fails with "Cannot update this protected ref". Land on main instead. Check with `gh api repos/ConductionNL/<r>/rules/branches/development` (an `update` rule = read-only).
- Many repos' documentation.yml has no workflow_dispatch and publishes on push, so a `[skip ci]` merge leaves the live docs stale until the next normal push. Merge docs changes there without [skip ci].

Side facts: the committed kit pages in design-system `preview/components/` were stale since 17 Oct (components changed without `npm run build:kit`). npm takes ~20 min to list a preset release after "Your package is being processed" ([[nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases]]); do not republish meanwhile.
