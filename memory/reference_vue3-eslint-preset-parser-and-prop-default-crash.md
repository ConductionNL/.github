---
name: vue3-eslint-preset-parser-and-prop-default-crash
description: "The @nextcloud/eslint-config vue3 preset's bare-string parserOptions.parser causes hundreds of bogus valid-v-for errors; plus Vue 3 calls prop default() factories with no `this`"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-07-28T16:54:48.207Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

Two Vue-2→Vue-3 migration traps found on 2026-07-28 in `@conduction/nextcloud-vue`.

## 1. `vue3` ESLint preset looks unadoptable but is mis-wired

Adopting `@nextcloud/eslint-config/vue3` produced **379 bogus `vue/valid-v-for`
errors** ("key references the loop variable" on code that plainly does), plus 6
bogus `valid-v-slot`. In openbuild the same preset produced 128 of the same.

**Root cause:** the preset sets `parserOptions.parser` to the bare string
`'@typescript-eslint/parser'`. `vue-eslint-parser` then routes **template
expressions** through it, and its scope analysis drops the `v-for` iteration
variables. Fix = the documented object form:

```js
parserOptions: { parser: { js: '...', ts: '@typescript-eslint/parser' } }
```

That cleared all 385 false positives. **Critically, verify the rules stay ARMED**
after the fix — probe with an SFC using `:key="unrelatedConstant"` and a missing
key, and confirm both still error. The difference between fixing a gate and
silencing one is only visible if you test it.

⚠️ **NEVER run `eslint --fix` with `vue/v-on-event-hyphenation` enabled.** Its
autofix rewrites `@update:modelValue` → `@update:model-value`. Nextcloud Vue 3
field components resolve the listener through `useModel`, which reads the
`onUpdate:modelValue` prop **directly**, so the hyphenated form is SILENTLY DEAD —
no error, no render change, the handler just never fires. Narrow the rule with
`ignore: ['update:modelValue']` instead.

Related: `@nextcloud/eslint-config@8` can resolve eslint-plugin-vue's **Vue 2**
preset (`vue/no-reserved-props` arrives as `{vueVersion: 2}`), which *inverts*
rules — `vue/no-v-for-template-key` forbids the keyed `<template v-for>` that Vue 3
requires.

## 2. Vue 3 calls prop `default()` factories with no `this`

`CnLockedBanner` had:

```js
message: { type: String, default() { return t('...', { user: this.lockedBy }) } }
```

Vue 3 invokes default factories with **no `this` binding** → `TypeError` on mount
whenever the prop was omitted, which white-screened the whole detail page any time
another session held a lock. Zero console clue pointing at the banner.

**Fix = a computed, not a factory.** Also strictly more correct: prop defaults are
resolved once and cached per instance, so a value arriving asynchronously (here
`lockedBy` off a `useObjectLock()` ref) would never reach the text even without the
crash.

Same sweep also found: `$slots.default.length` is a **function's arity (0)** in Vue
3, not a content count — so `hasDefaultSlotContent` was permanently false and the
auto-body rendered *on top of* consumer slot content; and `$attrs['onWidget-refresh']`
never matches because Vue camelizes every `v-on` argument (`onWidgetRefresh`).

See also [[ncvue-usemodel-kebab-listener-silently-dead]],
[[ncvue-detailpage-editable-forwarding-and-hermiq-import-mismatch]].
