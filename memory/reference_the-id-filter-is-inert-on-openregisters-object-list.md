---
name: the-id-filter-is-inert-on-openregisters-object-list
description: "OpenRegister's object list ignores an `id` filter and returns EVERY row, so a widget scoped by id silently lists the whole table; array-property filters DO work by containment, and a scalar written into an array property is refused with 400."
metadata:
  node_type: memory
  type: reference
  originSessionId: 7f52edaa-f610-4493-8e8f-48057a1330dd
  modified: 2026-09-03T09:50:56.446Z
  hub: or-gotchas
  visibility: public
---

Measured against a live instance 2026-09-03 while wiring pipelinq's LeadDetail
tabs, on `/apps/openregister/api/objects/pipelinq/<schema>`:

| filter | result |
|---|---|
| `?id=<uuid>` | **returns all 4 rows** |
| `?id=<a>,<b>` (CSV) | **returns all 4 rows** |
| `?id[]=<a>&id[]=<b>` | **returns all 4 rows** |
| `?client=<uuid>` (ordinary FK) | correctly returns 2 of 4 |
| `?categories=algemeen` (ARRAY property) | correctly returns the 1 row containing it |

**`id` is not a filterable field.** It is silently dropped, so the request
succeeds, returns 200, and lists the entire table. Nothing errors and nothing
warns. A `CnObjectListWidget` configured `filter: { id: '@object.someArray' }`
therefore shows every object of that schema while looking exactly like a
correctly-scoped list.

🔑 **This kills the obvious modelling choice.** To render "the things this
record points at" as an object-list, the relation must live on the CHILD as a
filterable property. An array of ids held on the PARENT cannot drive the
widget, because resolving it would mean filtering the child on `id`.

So `lead.contacts` (array on the parent) is unrenderable, and `contact.leads`
(array on the child, filtered by containment) is the shape that works. See
[[a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema]] for the
neighbouring trap when looking a schema up by slug.

**Array containment DOES work**, and single-valued: a plain `?field=value`
against an array property emits `JSON_CONTAINS` / jsonb `@>`
(`MagicSearchHandler::buildArrayPropertyConditionSql`).

**But a SCALAR written into an array property is refused with 400.** That
matters because `CnObjectListWidget`'s `allowCreate` pre-fills the created
object by merging its resolved filter in as a scalar
(`payload[k] = v`, guarded by `typeof v !== 'object'`). So an object-list
filtered on an array property must set `allowCreate: false` — an Add button
there offers a create that can only ever fail.

⚠️ The stats-block widget is a DIFFERENT code path and its `filter: {id:
'@objectId'}` DOES scope correctly (pipelinq's "Deal value" tile reads 45,000,
this lead's own value, not the 639,400 sum of all 20 leads). Do not "fix" it
by analogy with the list finding — check which path the widget uses.

Related: [[the-filters-query-param-is-inert-in-useobjectstore]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
