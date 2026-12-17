---
name: ncvue-schema-editor-related-object-and-enum-wiring
description: "nc-vue CnSchemaPropertyActions: multiselect NcActionInput must use @input (not @update:value) and needs {id,label} option normalization; enum add needs @submit (not @keydown.enter)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 59fe837b-0fb9-4601-b2c5-543d366862aa
  hub: hub_ui-layer-traps
  visibility: public
---

⚠️ **All three fixes below were DOCUMENTED 07-11 but NEVER merged to beta** (a commit even *deleted* the CnSchemaPropertyActions spec as "tests unimplemented API"). The user re-hit all three live on 07-13; each was then re-implemented for real WITH an e2e guard. Do not trust "fixed" in this file's history — grep the actual beta source. Landed for real: enum→#195/beta.201, schema-ref+register→**#198/beta.202** (+openbuild#161), both synced to development.

`CnSchemaFormDialog/CnSchemaPropertyActions.vue` (nc-vue) — schema-property NcActions popover. Three classes of bug (root cause = `NcActionInput` internals):

1. **`type="multiselect"` NcActionInput forwards only `$listeners` to its inner NcSelect and NEVER emits `update:value`** — that event is a text-input-only model-migration shim. NcSelect emits **`input`**. So every `@update:value` handler on a multiselect (Schema reference, Register — both object + array-items) was DEAD: `$ref`/`register` never set, and because Register/InversedBy are `:disabled="!$ref"`, they stayed permanently disabled. Fix: wire `@input`. (v-model multiselects like Object handling already worked because v-model = `:value`+`@input`.)
2. **NcSelect renders `option.label`** — consumers pass schema objects keyed by `title`/`slug` with NO `label` → every option shows literal **"undefined"**. Fix: normalize options to `{id,label}` (computed `schemaRefOptions` maps id→`#/components/schemas/<slug>` or `s.reference`; `registerSelectOptions` maps id/label). Also bind `:value` to the matched option object (getters), and broaden `findSchemaBySlug` to match slug/id/uuid/title/reference-tail so InversedBy resolves `referencedSchema.properties`.
   ✅ **Bugs 1 + 2 LANDED FOR REAL 07-13: ncvue#198 → beta.202 + openbuild#161** (they were never on beta before — "barn schema, cows = array of related-schema" showed "undefined/undefined" and picks didn't save). Both selects in BOTH blocks now use `schemaRefOptions`/`registerSelectOptions`, `:value="…ValueFor(key)"` matched-option resolvers, and `@input` (not `@update:value`). Guarded by `e2e/schema-reference.e2e.js` (harness `?sref=1`) — asserts options are exactly the titles (stray "undefined" fails) and a pick sets `items.$ref` + resolves the schema id; verified to render `undefinedundefined` against the old bindings.
3. **Enum "Add enum value" used `@keydown.enter.prevent`** — NcActionInput never emits that; its `<form>`/trailing-arrow fire **`submit`**. Fix: `@submit="addEnumValueAndClear"`. (Same dead-multiselect pattern also fixed on the file-tag `allowedTags`/`autoTags` selects.)
   ⚠️ **REGRESSED — this fix never reached `beta`.** On 2026-07-13 the user hit it live again ("thought we fixed that"); `git blame` on the `@keydown.enter.prevent` line pointed at the **March** split-up commit, i.e. the 07-11 fix above was documented but never landed on beta. Re-fixed for real: **ncvue#195 → beta.201 + openbuild#159**, and this time guarded by `e2e/schema-enum-add.e2e.js` — drives the REAL `CnSchemaFormDialog` (harness `?spa=1`) and clicks the actual arrow, verified to FAIL against the keydown-only binding. A jsdom unit test can't cover this: the jest setup stubs `@nextcloud/vue`, so the NcActionInput `<form>`/submit wiring is absent (all `.props('label')` come back `undefined`) — use e2e for anything depending on NcActionInput's form/arrow. **General rule: any NcActionInput with an add-action listens to `@submit`, never `@keydown.enter` alone** — third time this class of bug surfaced ([[ncvue-related-widget-note-and-tab-title-2026-07-12]] = note-add).

Consumers passing availableSchemas must include per-schema `properties` (+ `slug`,`label`) or InversedBy stays empty — openregister `EditSchema.vue computedAvailableSchemas` was missing them (fixed same day).

Saving these edits then hits the backend breaking-change gate — see [[or-schema-save-breaking-change-gate]]. Deploy topology: [[openbuild-deploy-path-and-cachebust]].
