---
name: visible-false-hides-a-property-from-every-surface
description: "`visible: false` on an OpenRegister schema property removes it from the form, the data widget AND the table, and it is evaluated BEFORE any include whitelist, so a manifest that names the property renders a blank cell"
metadata:
  node_type: memory
  type: reference
  originSessionId: c73df97d-c68f-41b8-aba4-2a7b1abbf00e
  modified: 2026-09-02T09:59:13.711Z
  hub: or-gotchas
  visibility: public
---

**`visible: false` is total, and it wins over an explicit `include`.** In
`fieldsFromSchema` and `columnsFromSchema` (nc-vue `src/utils/schema.js`) the
check is the FIRST filter, before `overrides[key].hidden`, before `readOnly`,
and before `include`:

```js
if (prop.visible === false) return false
if (overrides[key]?.hidden === true) return false
if (prop.readOnly === true && !includeReadOnly && …) return false
if (exclude.includes(key)) return false
if (include && !include.includes(key)) return false
```

So a manifest widget that names the property in its `include` list still gets
nothing. The cell renders empty, no warning anywhere.

## Measured on dossiq, 2026-09-02

`case` had **31 properties** already `visible: false` on `development`. Among
them: `description`, `startDate`, `endDate`, `plannedEndDate`, `result`,
`workflowTemplate`, `workflowVersion`, `extensionCount`. Consequences:

- The **case description was on no surface at all** — not the create form, not
  the detail data widget, not the table.
- The case detail **Process widget** lists 10 fields in its `include`; **6 of
  them were hidden**, so 6 of 10 cells could never render.

## The tell, and the fix

⚠️ **`CnAdvancedFormDialog` IGNORES `visible`.** It renders every property in
the schema. So the properties/JSON table looks complete while the plain form,
the data widget and the table all silently drop the same fields. A screenshot
of the advanced dialog is not evidence of what the app shows.

🔑 Before adding `visible: false`, and before trusting an `include` list, run
the intersection: any property that carries an `order`, or that a manifest
`include`/`columns` list names, must NOT be hidden.

```python
ordered = {k for k, v in props.items() if isinstance(v.get('order'), int)}
hidden  = {k for k, v in props.items() if v.get('visible') is False}
named   = <every include/columns entry in src/manifest.json>
assert not ((ordered | named) & hidden)
```

## The other half: an `include` that OMITS the property (2026-09-03)

`visible: false` beating an `include` is one direction. The other bites just
as hard and looks like nothing at all: **a widget's `include` allowlist that
simply does not name the property.** `visible` is `true`, the property has an
`order`, the schema is perfect, and it renders NOWHERE.

Measured on dossiq's `parentCase`. Keeping it off the New case form was right,
but the detail page's `case-core` widget carries an explicit `include` and
never listed it, so excluding it from create left it editable on **no surface
at all**. I checked the create form, saw it correctly absent, and called the
item done. The create form could not have told me.

🔑 The question is never "is this property hidden". It is **"which surfaces
render it"** — and the answer needs BOTH the schema's `visible` and every
manifest `include`/`columns` list. Extend the intersection check: a property
that is `visible: true` and carried an `order` but appears in NO `include`
list anywhere is very likely an accident.

See also [[openregister-drops-undeclared-properties-on-save]] ·
[[hub_platform]] · [[patterns]]
