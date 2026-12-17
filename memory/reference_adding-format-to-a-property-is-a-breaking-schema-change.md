---
name: adding-format-to-a-property-is-a-breaking-schema-change
description: "OpenRegister classifies adding `format` to a schema property as `constraint_tightened` and REFUSES the update with 409, so a UI hint like `format: textarea` makes every register import a breaking change; put presentation in the manifest's fieldOverrides instead"
metadata:
  node_type: memory
  type: reference
  originSessionId: c73df97d-c68f-41b8-aba4-2a7b1abbf00e
  modified: 2026-09-03T07:19:52.202Z
  hub: or-gotchas
  visibility: public
---

**Adding `format` to an existing property is classified BREAKING**, even when
the format is a pure UI hint that constrains nothing.

Measured 2026-09-03 adding `format: "textarea"` to dossiq's `case.description`
so a case description would render as a textarea rather than a single-line
input. `PUT /apps/openregister/api/schemas/<id>` answered:

```json
{"error":"Schema change classified breaking; acknowledgeBreaking required.",
 "classification":"breaking",
 "changes":[{"property":"description","kind":"constraint_tightened",
             "old":null,"new":{"format":"textarea"}}]}
```

`textarea` is not a JSON Schema format at all — nc-vue's `fieldsFromSchema`
reads it to pick a widget. The classifier does not care: any `format` where
there was none is a tightened constraint.

## Why it matters beyond the one PUT

The register import runs on every app upgrade. A schema carrying that change
needs an explicit breaking acknowledgement **forever**, for a decision about
which control renders.

🔑 **Presentation belongs to the surface, not to the data contract.** The
manifest already carries it, and it costs nothing:

```json
"fieldOverrides": { "description": { "widget": "textarea" } }
```

Recognised `fieldOverrides` keys: `label`, `order`, `hidden`, `readOnly`,
`widget`. Same result, no schema change, no classification.

⚠️ The engine ALSO picks `textarea` from `maxLength > 255`. That is a real
constraint and would be classified the same way, so it is not the escape
hatch it looks like.

## The general shape

Before putting anything on a schema property, ask whether it describes the
DATA or how the data is DRAWN. `order` and `visible` are already presentation
living on the schema for historic reasons; that is not a reason to add more.

See also [[visible-false-hides-a-property-from-every-surface]] ·
[[openregister-drops-undeclared-properties-on-save]] ·
[[hub_platform]]
