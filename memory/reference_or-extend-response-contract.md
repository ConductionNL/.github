---
name: or-extend-response-contract
description: "OpenRegister _extend contract Ruben set in January 2026: _schema/_register/_names land once in the root @self indexed by id, extended objects only when asked, fetched in one batched call"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: prompts-2026-01.md
  visibility: public
---

The response shape Ruben specified for OpenRegister and OpenCatalogi list and detail endpoints, 2026-01-07 to 2026-01-23:

- `_extend` accepts both an array (`_extend[]=a`) and a comma-separated list (`_extend=a,b`).
- `_extend` with `_schema` / `_register`: the root `@self` gets `schemas` and `registers`, each
  indexed by id, so the frontend can resolve the ids in each object's `@self`. They are built where
  the code decides which tables to query, so they cost no extra lookup. Not per object, and only when requested (2026-01-07, 2026-01-09).
- Extended related objects go in an `objects` map in `@self`, indexed by uuid.
- `_extend[]=_names` puts a uuid-to-name map in the root `@self`, built from the objects' relations,
  so the frontend stops calling `/api/names/{id}` per uuid (2026-01-23).
- Sub-objects are returned only when `_extend` asks for them, also on POST (2026-01-12).
- Extension fetches all ids in ONE call, never one per object or per property (2026-01-12). Ruben
  wanted the cost of extending documented in `website/docs` (he estimated about 300 ms).
- One-sided `inversedBy` is the pattern for reverse links: contactpersoon holds the organisatie id,
  organisatie holds no list, and `_extend=contactpersonen` still nests them (2026-01-19).
- `publications`, `uses`, `used` and app endpoints such as softwarecatalog `gebruik` share the
  same envelope (`results`, totals, root `@self`) (2026-01-20).
- `uses`/`used` are not register or schema specific by default, and `uses` must drop the
  object's own uuid from its relations first (2026-01-20, 2026-01-22).
- `total` comes from a separate count query, never from the page length (2026-01-07).

**How to apply:** check a new or changed list endpoint against this envelope before calling it done.

Related: [[or-relations-and-related-widget]], [[search-architecture]]
