---
name: ncvue-dist-sideeffects-treeshake-empty-render
description: Published nc-vue 2.x dist gets its render-attach wrappers tree-shaken by webpack (sideEffects misses *.vue.js) — every Cn component renders as a silent comment node; fix = webpack sideEffects module rule
metadata:
  node_type: memory
  type: reference
  originSessionId: 47cb0e08-8478-4464-8719-59f99913b2d3
  modified: 2026-07-27T17:54:02.127Z
  hub: hub_build-deps-e2e
  visibility: public
---

**2026-07-27, hermiq skill wave e2e.** Every Cn component from the **published `@conduction/nextcloud-vue` 2.0.6 dist** rendered as a single `<!---->` comment node — app mounts, `created()` runs (deprecation warnings print), ZERO console/page errors, `#content` ends as `<div class="hermiq-root"><!----><!----></div>`. Whole app silently blank.

**Root cause:** the dist's rollup output splits each SFC into `X.vue2.js` (options), `X.vue3.js` (render fn), and a side-effectful wrapper doing `script.render = render`; `index.js` imports the wrapper for side effects only. The lib's `package.json` `sideEffects: ["**/*.vue"]` allowlist does NOT match the compiled `*.vue.js` filenames → webpack drops the wrappers → components ship render-less → Vue 3 renders `Symbol(v-cmt)`.

**Why it's vicious:** dev builds against LOCAL_LIB source (`*.vue` matches the allowlist) work fine; only consumers of the published dist break — and Vue 3 gives no warning for a render-less component. Diagnosis probe: `document.querySelector('.approot')?.__vueParentComponent` → subTree type `Symbol(v-cmt)`; or grep the emitted chunks for a known template literal (`data-testid="cn-app-root"` absent = shaken).

**Fix (consumer side):** webpack.config.js module rule marking the nc-vue dist as side-effectful (hermiq commit `a209755e`). **Real fix (lib side, OPEN):** add `**/*.vue.js` + `**/*.vue2.js` to the dist `sideEffects` allowlist in nc-vue's package.json.

Sibling failure mode: [[ncvue-published-dist-vue-runtime-bug]] (dist crashes at runtime). Both prove the rule: **RUN the bundle, don't grep it** — and e2e on a fresh instance catches what the bind-mounted dev instance (LOCAL_LIB) structurally cannot.

Bugs the newly-alive UI exposed same session (all green-but-dead behind permissive mocks): seeds owned by `__system__` → every owner-guarded surface 404 for everyone (fix = SeedCustodyService, instance admin = custodian of system-seeded objects only); OR `AuditTrailMapper::findAll` string-casts array filter values → `"Array"` → version history always empty (pass comma-separated string); Approval schema `required: agentId` silently failed EVERY skill-draft approval write; Vue-2 `:value.sync` bindings silently dead under Vue 3 (~70 remnants across 15+ hermiq files, follow-up open).
