---
name: ncvue-usemodel-kebab-listener-silently-dead
description: "CORRECTED 2026-08-02 — the kebab/camel diagnosis was WRONG. v9 field components die on the wrong NAME (`value` instead of `modelValue`); listener CASING is irrelevant."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-08-02T13:04:30.406Z
  hub: hub_ui-layer-traps
  visibility: public
---

## ⚠️ CORRECTED 2026-08-02 — the casing half of this was WRONG, and I propagated it

**`@update:model-value` is NOT dead.** Compiled both spellings with `@vue/compiler-dom@3`:

```
kebab  @update:model-value ->  "onUpdate:modelValue"
camel  @update:modelValue  ->  "onUpdate:modelValue"      IDENTICAL
```

Vue **camelizes `v-on` arguments**, so the hyphenated listener lands on the same key. Casing
is irrelevant. I repeated this false rule into several agent briefs before testing it.

🔑 **The real defect is the NAME, not the case: v9 uses `modelValue`, not `value`.** This
memory's own diagnostic evidence says so — the vnode showed **`onUpdate:value`**, i.e. the
listener was `@update:value`, binding an event v9 never emits. Independently confirmed on
doriath: plain `:value=` on a v9 field component is **as dead as `:value.sync=`**, and worse —
`NcInputField` declares `modelValue` **required**, so `:value` throws
`Cannot read properties of undefined (reading 'toString')` and renders **no `<input>` at
all**, while the wrapper div makes the field look present. That shipped: every secret's
password was unreachable in doriath's detail view.

**Sweep for `:value`, `@update:value` and `@input` on v9 field components — not for casing.**

---

*Original (superseded) reasoning, kept for context:*

`@nextcloud/vue` v9 (Vue 3) `NcTextField`/`NcInputField` use `useModel()`/`defineModel`. Their two-way binding **silently no-ops** if the parent listener is written kebab-case `@update:model-value` — `useModel` only recognises a parent binding under the camelCase prop key `onUpdate:modelValue`, so with the kebab key it runs in **local-only mode**: the input's displayed value updates but **no `update:modelValue` is ever emitted** to the parent. No error, no console warning — the field just looks editable and drops every keystroke.

**Fix:** use camelCase `@update:modelValue="..."` on NcTextField/NcInputField/NcPasswordField (any useModel component). `:model-value=` (kebab prop) is fine — the compiler camelizes *props*; only the *event listener* casing bites.

**Why NcSelect masks it:** older components (NcSelect) `this.$emit('update:modelValue', …)` unconditionally, and Vue's emit-side hyphenate-matching finds the kebab `onUpdate:model-value` — so a form where the select works but text fields silently don't is the tell.

**Diagnosis that nailed it:** walk the DOM→Vue tree (`el.__vueParentComponent`, climb `.parent`, read `vnode.props`) — the NcTextField vnode showed only `onUpdate:value`, proving my listener never landed as `onUpdate:modelValue`.

Found live 2026-07-23 building CnFlowCanvas (flow builder). [[manifest-widgetkey-phantom-and-renderer-bypass]] — same lesson: schema/markup-legal ≠ runtime-live; BUILD+EXECUTE a probe.

⚠️ Sibling trap that wasted a cycle: NC serves app JS with an immutable `?v=<cachebuster>` that does **not** change when you `docker cp` a new bundle over the old file — the browser keeps executing the STALE bundle. `maintenance:repair` clears NC's server-side combine cache but NOT the `?v=`. Bump the app `<version>` in info.xml **and** `occ config:app:set <app> installed_version` to the same value → `?v=` changes → browser refetches. Verify with `fetch(url,{cache:'reload'})` vs the executing module. See [[nc-immutable-cache-bust]].
