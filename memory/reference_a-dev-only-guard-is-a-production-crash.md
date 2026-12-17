---
name: a-dev-only-guard-is-a-production-crash
description: "Vue's setRef guards a null ref owner INSIDE an if (NODE_ENV !== production) block — the guard and its return are stripped from production, so the same defect is a warning in dev and a fatal TypeError in prod"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T00:42:04.545Z
  hub: hub_ui-layer-traps
  visibility: public
---

Every `type: "detail"` page in hrmq rendered blank in production and looked
fine in development. Cause, in `@vue/runtime-core`'s `setRef()`:

```js
const { i: owner, r: ref } = rawRef;
if (!!(process.env.NODE_ENV !== "production") && !owner) {
    warn$1(`Missing ref owner context. ref cannot be used on hoisted vnodes…`);
    return;                                        // <-- guard AND return are dev-only
}
const refs = owner.refs === EMPTY_OBJ ? owner.refs = {} : owner.refs;  // owner is null here
```

The early `return` lives inside the dev-only block. Strip it for production and
execution falls straight through to `owner.refs` — `TypeError: Cannot read
properties of null (reading 'refs')`.

**So a dev-mode "warning" can be a production crash for the SAME input.** Never
conclude a component is fine because dev only warned; the warning may be the
only thing standing between you and a dereference.

The trigger was `CnDetailPage.vue:416`, a string `ref` on a `<component :is>`
in the content-only catalog branch (`object-list` / `object-table`). The ref is
load-bearing — `invokeCatalogAdd()` reads `$refs['catalog-' + widgetId]` to call
`openCreate()` — so it cannot simply be deleted, which the upstream report says
explicitly so nobody "fixes" it by breaking the Add button.

**How to read a minified stack:** resolve it through the source map rather than
guessing. `js/*.js.map` + `source-map`'s `originalPositionFor({line, column})`
turned `2:4008616` into `runtime-core.esm-bundler.js:1784 (refs)` in seconds,
after a long detour theorising about duplicate Vue copies (there was exactly
one).

Filed as ConductionNL/nextcloud-vue#705; leaf-side ConductionNL/hrmq#112.
Related: [[a-gate-that-supplies-the-condition-it-tests]], [[patterns]].
