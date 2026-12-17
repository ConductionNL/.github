---
name: property-read-rules-leaked-through-relations-self-and-facets
description: "OpenRegister property-level read rules removed a field from the object body but the same value still reached anonymous callers through @self.relations, the @self name/description/summary/image copies and explicit _facets (9 of 12 calls leaked; fixed openregister#4237)"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e41c3b4a-355a-4017-8780-efa9f001d0f0.md
  visibility: public
---

Found 2026-10-01 by a client programme while publishing stackiq's landscape through an OpenCatalogi catalogue. Property read rules stripped the ruled fields from the body, yet an anonymous `check.py` saw the values in 9 of 12 calls, through three copies:

1. **`@self.relations`**: the relations mirror kept every withheld property and dotted path under it.
2. **`@self` name, description, summary, image**: filled from `objectNameField` / `objectDescriptionField` / `objectSummaryField` / `objectImageField` even when the source field was withheld.
3. **Explicit `_facets[<prop>]`**: facet values were computed for a property the caller may not read.

Fix openregister#4237 (merged 2026-10-01): `RenderObject` removes the same paths from the relations mirror and blanks the `@self` copy, on single render and both list paths; facets go through `callerMayFacet()`, and a union facet is dropped when any schema withholds the property. After: 0 of 12 leaked, same visible objects, admin read unchanged.

**How to apply:** when testing that a field stays private, grep the WHOLE anonymous JSON (body, `@self`, relations, facets) for the value, not just the property key. Related trap from the same round: stackiq's `moduleVersion` was readable for unpublished modules, so it was left out of the public catalogue.

Related: [[opencatalogi-publishing-dcat-model]] a private note

- Earlier, 18-19 Sep 2026: openregister #3934 made `MagicFacetHandler::expandFacetConfig()` consult `PropertyRbacHandler`. The #3938 sweep checked 18 aggregate paths and found 3 leaks:
  - `AggregationRunner` gated on LIST permission, but a SUM over an unreadable salary is the salary total, and groupBy keys are distinct values.
  - The `ViewPresentationService` kanban column headings are distinct values.
  - FacetHandler advertised the facetable fields.
- Withheld means absent, not zero, and an aggregate over a withheld field is refused.
- #3947: the OAS and GraphQL schema descriptions now omit properties the caller may not read. They give a count instead of names and fail closed per property.
