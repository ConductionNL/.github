---
name: ncvue-object-reference-form-fields
description: "Relations between schemas didn't work in forms: fieldsFromSchema DROPPED type:object $ref props (field never rendered), and normalizeRef passed the JSON-Pointer $ref through as the schema id (picker queried '#/components/schemas/cow' → empty dropdown). Fixed ncvue#200 → beta.203."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_platform
  visibility: public
---

**Symptom (2026-07-13, cowboy app):** user made `barn` + `cow` schemas and linked them. **Create cow** showed NO `barn` field at all; **Create barn** showed a `cows` dropdown that was **empty** (their 2 cows — betty, oscar — never listed). The user's schema config was CORRECT; both bugs were in `src/utils/schema.js`.

**Bug 1 — object references never rendered.** `fieldsFromSchema()`'s filter:
```js
if (prop.type === 'object' && !prop.widget) return false   // ← dropped every object REF
```
An OpenRegister object reference (`cow.barn`: `type:'object'`, `$ref:'…/barn'`) is exactly that shape, so it was filtered out **before** `resolveWidget()` — which explicitly maps `$ref` → `'select'` (line ~336) — ever ran. Fix: keep object props that carry a `$ref`; plain object blobs are still dropped.

**Bug 2 — the picker queried a bogus schema.** `normalizeRef()` returned a string `$ref` **unchanged**. The schema editor writes the **JSON-Pointer** form `#/components/schemas/cow`, so the field recorded `reference: { schema: '#/components/schemas/cow' }` and the object picker queried a schema literally named that → no match → dropdown rendered but **empty** (the array case wasn't filtered, it just had nothing to show). Fix: take the tail after the last `/` — which `updateSchemaReference` in the editor already does. Bare slugs / numeric ids pass through untouched.

**Key shape facts:**
- `fieldsFromSchema` emits BOTH `type` (raw JSON-Schema type) and **`widget`** (`resolveWidget(prop)`). Assert on **`field.widget`** (`'select'` / `'multiselect'`), NOT `field.type` — `type` stays `'object'`/`'array'`.
- Field also emits `reference: { schema, multiple }` — this is what CnFormDialog uses to fetch the related objects.
- `$ref` may legitimately be: a JSON pointer (`#/components/schemas/<slug>`, what the editor writes), a bare slug, or a numeric schema id. **All three must resolve.**

**Testable in jest** (unlike the NcSelect/NcActionInput bugs) — these are pure functions, no `@nextcloud/vue` stubbing problem. Guard: 5 tests in `tests/utils/schema.spec.js` using the real persisted barn/cow shapes; 4 fail pre-fix.

**Live-verified** after beta.203 + openbuild#162: Create cow shows `barn`; Create barn lists betty + oscar.

**Not bugs (checked):** magic tables are created **lazily on first object save** — a schema with 0 objects legitimately has NO `oc_openregister_table_<reg>_<schema>` (hello-message and barn both had none while cow did). Also `objectConfiguration.handling` (`nested-object` vs `related-object`) does NOT drive the form widget — `$ref` does — so a "wrong" handling value doesn't break the picker.

See [[ncvue-schema-editor-related-object-and-enum-wiring]] (the editor side that WRITES these $refs).

**Plain objects too (portaliq, 2026-09-22, harvested from 27101462).** The same `fieldsFromSchema` filter drops any `type: object` property that has neither a `widget` nor a `$ref`: `if (prop.type === 'object' && !prop.widget && normalizeRef(prop.$ref) === null) return false`. That is why portaliq's portal `traffic` and `authentication` blocks were invisible in the edit form. The documented opt-in is `"widget": "json"` on the property (portaliq#646); OpenRegister persists property-level `widget` (openregister's `consumer` schema has three `type: object` + `widget: "json"` properties). A JSON editor is the supported path, not a good one (an 18-key blob to flip one boolean); the `form-field` registry kind is not consumed by the library yet.
