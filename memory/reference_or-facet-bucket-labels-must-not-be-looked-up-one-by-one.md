---
name: or-facet-bucket-labels-must-not-be-looked-up-one-by-one
description: "OpenRegister's `_facets=extend` took 66 s on dossiq cases because each facet bucket was re-resolved with a per-uuid name lookup that scans every magic table and never caches misses."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Measured 2026-10-21 (R20-PERF), branch ConductionNL/openregister perf/facet-labels-no-per-bucket-lookup (d62e902650, no PR opened by the lane).
- Call: `GET /index.php/apps/openregister/api/objects/dossiq/case?...&_facets=extend`. nextcloud-vue `useObjectStore.fetchCollection` adds `_facets=extend` automatically when the schema has facetable properties (dossiq case: 51). Without it 1.2 s, with it 66 s.
- Two facets cost 64 s: `status` (55 buckets, 47.9 s) and `assignedGroup` (5 buckets, 16 s). The other 49 facets took about 3 ms each. No missing index, the GROUP BY queries are 3 ms.
- Cause in `MagicFacetHandler::getTermsFacet`: after one batch `batchResolveUuidLabels` call it called `getFieldLabel` again per bucket, i.e. `CacheHandler::getMultipleObjectNames([uuid])` once per bucket. A uuid with no name scans every magic table twice (UNION in `findMultipleAcrossAllMagicTables`, then `batchLoadNamesFromMagicTables`), misses are never cached, about 2.4 s each. 16 of 55 status buckets pointed at deleted statusTypes (E2E leftovers).
- Second cause: a property with `referenceType: nextcloud-group` holds group ids, never objects, but two group ids looked like UUIDs and went through the object-name lookup.
- Fix: keep the batch answer (or a short-uuid label) for any key the batch already asked about (`resolveBucketLabel()`), and skip the object-name lookup for properties that declare a `referenceType`. Patched total 4.5 s from the CLI (no distributed label cache there), status 0.93 s.
**Why:** a list page that is fast without `_facets` and slow with it points here, not at SQL.
**How to apply:** when an OR list endpoint is slow only with facets, read the response `_metrics` per facet before touching indexes; stale rows referencing deleted objects make it worse (every miss is a full scan).

Related: [[or-object-create-runs-301-queries]]
