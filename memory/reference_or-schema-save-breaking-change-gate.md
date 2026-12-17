---
name: or-schema-save-breaking-change-gate
description: "OR schema PUT 409s on breaking changes (add enum / new related-object constraint) unless ?acknowledgeBreaking=true; the CnSchemaFormDialog save flow doesn't send it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 59fe837b-0fb9-4601-b2c5-543d366862aa
  hub: or-gotchas
  visibility: public
---

OpenRegister's `PUT /apps/openregister/api/schemas/{id}` classifies certain edits as **breaking** and rejects them with **409 Conflict** unless the request carries **`?acknowledgeBreaking=true`** (query param — verified working 2026-07-11; a body field `acknowledgeBreaking:true` was NOT the accepted form in this test).

409 body shape:
```json
{"error":"Schema change classified breaking; acknowledgeBreaking required.",
 "classification":"breaking",
 "changes":[{"property":"size","kind":"constraint_tightened","old":null,"new":{"enum":["small"]}}]}
```
Triggers seen: adding an `enum` to an existing property (`constraint_tightened`); adding a new related-object property likely counts too. With `?acknowledgeBreaking=true` the same PUT returns 200 and persists (incl. `$ref:"#/components/schemas/<slug>"` + `objectConfiguration{handling,schema,register}`).

**Frontend gap (2026-07-11):** the nc-vue `CnSchemaFormDialog` / `CnEditDataModal` save path (and openregister's own `EditSchema.vue`) PUT **without** `acknowledgeBreaking`, so saving any breaking schema edit silently 409s in the UI — the dialog shows a generic failure and nothing persists. Proper fix = surface a "this is a breaking change, proceed?" confirm in the save flow that re-PUTs with `?acknowledgeBreaking=true`. Separate from the dropdown/enum-wiring fixes in [[ncvue-schema-editor-related-object-and-enum-wiring]].
