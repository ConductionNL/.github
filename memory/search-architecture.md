---
name: search-architecture
description: "OpenRegister Search Architecture"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---
# OpenRegister Search Architecture

## Key Facts
- Multi-magic-table search does NOT require Solr — works via SQL UNION
- Magic tables = per-schema DB tables with typed columns (MagicMapper)
- Solr is OPTIONAL — only when configured or `_source=index` requested
- `ObjectEntityMapper.searchObjects()` (blob fallback) has NO `_search` support

## Full-Text Search
- `MagicSearchHandler.applyFullTextSearch()` handles `_search` via ILIKE on schema properties + metadata
- `MagicMapper.searchAcrossMultipleTables()` uses UNION ALL

## Code Paths in `UnifiedObjectMapper::searchObjectsPaginated()`
- PATH A: Multi-schema (`_schemas` array + register)
- PATH B: Single register+schema → magic table
- PATH C: Global by IDs → all magic tables
- PATH D: Global by relations → all magic tables
- PATH E: Blob fallback (NO text search)

## Faceting
- `facetable.aggregated: false` = scoped to own schema (not merged cross-schema)
- `type` property should NEVER be `aggregated: true` (different meanings per schema)
- `FacetHandler.getSchemasForQuery()` must check `_schemas` (plural), not `@self.schema`
- Schema lookups for facet config: bypass RBAC (`_rbac: false, _multitenancy: false`)
- Non-aggregated scoped queries: `unset @self.schemas, _schemas` to force single-schema routing

## Rules Ruben set for search, count and facets (2026-01-22 to 2026-01-28, harvested from prompts-2026-01.md)
- Count, search and facets share ONE query builder for their select and filters, so totals always match results (2026-01-27). RBAC hooks in at that single point.
- Fuzzy matching is opt-in with `_fuzzy=true`; plain search uses ILIKE. With fuzzy on, results can be ordered by `_order[_relevance]=desc` and the match score goes into each object's `@self` (2026-01-27).
- `pg_trgm` may be missing on a hosted PostgreSQL (`similarity()` does not exist): fall back to LIKE. OpenRegister detects and stores the available PostgreSQL extensions in its config, refreshable from the settings page (2026-01-26).
- Array-valued properties are split and counted per value in PHP, never returned as one JSON-string bucket (2026-01-27). Facet labels and keys carry no brackets (2026-01-08).
- Filtering on a facet value narrows the facet counts too; several values of one facet were expected to narrow, not widen, the result (2026-01-08).
- Ordering: `_order[_name]=asc` for metadata columns, `_order[<property>]` for properties (2026-01-26).
- `_limit=0` must return zero objects (count and facets only) (2026-01-08).
- Metadata facets were removed except a `_schema` facet titled "Type"; facets with only one option are still returned (2026-01-28).
- Do not alias un-prefixed parameters such as `limit` to `_limit`: objects may have properties with those names (2026-01-22).
- Uuid-to-name label lookups use the name cache (24 h TTL, updated on save and update, nightly warmup) (2026-01-23).
