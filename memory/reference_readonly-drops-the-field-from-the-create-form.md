---
name: readonly-drops-the-field-from-the-create-form
description: "marking a REQUIRED schema property readOnly breaks object creation — nc-vue's field pipeline drops readOnly props from the form dialog, so the payload omits a required field"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T22:45:09.280Z
  hub: hub_platform
  visibility: public
---

🔴🔥 **`readOnly: true` on a property that is also `required` BREAKS CREATE.**

`nextcloud-vue/src/utils/schema.js:487` drops readOnly properties by default:

```js
if (prop.readOnly === true && !includeReadOnly && overrides[key]?.readOnly !== false) return false
```

That pipeline feeds **the form dialog as well as the data widget**. So the field
disappears from the CREATE form → the payload omits it → the object fails its
own `required` validation. The server is innocent: readOnly is *not* enforced on
CREATE. The client simply stops offering the field.

I marked `tenant_id` readOnly on 116 scholiq schemas. **116 of 117 were
`required`** — creation broke across the whole app. Caught by e2e:
*"submitting the AccessibilityFeedback create form should either navigate off
/new or show a success confirmation"* — **1 failed, 427 passed.** Reverted
(scholiq f379c9b, plus one field in procest). openconnector (26 fields) and
hermiq (4) had **zero** required and stand.

🔑 **Before marking anything readOnly, intersect it with `required`.** One line:

```python
[p for p,q in props.items() if q.get('readOnly') and p in set(schema.get('required') or [])]
```

⚠️ `readOnly` means "immutable **and invisible to every form**" — not
"immutable". A field like `tenant_id` needs *settable at create, frozen after*,
and the schema vocabulary cannot say that. Neither can
`x-openregister-readonly-when` (client-only, and keyed on another field's
value). Recorded on openregister#2644.

⚠️ The refusal also surfaced as **HTTP 500**, not the intended
`Cannot modify readOnly properties: …` — `ValidationException::getErrors()` is
`?ValidationError` and `ErrorFormatter::format()` requires non-null, so a
hand-built violation raises a TypeError. Fixed in openregister#2649.

Related: [[readonly-has-no-backend-bypass]],
[[a-body-widget-short-circuits-the-typed-page-component]], [[patterns]].
