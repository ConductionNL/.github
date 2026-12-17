---
name: or-has-no-deleted-only-lens-and-the-all-tables-scan-pages-before-filtering
description: "OpenRegister has no 'deleted only' list lens; `_includeDeleted=true` returns live and deleted rows together, and findDeletedAcrossAllMagicTables scans every table and cuts to one page before the app filters, so a deleted case behind 50 other deleted objects is never listed and the call takes 20 to 32 s."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 23 Oct 2026 on dossiq "Verwijderde zaken" (spinning page).
- `CaseRecycleService::deletedCases()` called `findDeletedAcrossAllMagicTables(limit, offset)`: scans the magic table of every schema of every app, pages to 50, THEN dossiq drops non-case rows. Slow (20 to 32 s as admin on :8080) and wrong (page says "Nothing was deleted").
- `@self[deleted]=IS NOT NULL` over HTTP gives a total (10) but no rows; `_includeDeleted=true` mixes live and deleted.
- dossiq fix: read only the case table with `searchObjectsInRegisterSchemaTable` plus `_includeDeleted` and `@self.deleted IS NOT NULL`, scope, sort, then page; fall back to the all-tables scan without the page cut. OR #4808 adds `MagicSearchHandler::DELETED_ONLY` (alias of `DeletedLens::ONLY`).
**Why:** a page cut applied before an app-side filter silently drops matches.
**How to apply:** never page an OR cross-table scan and filter afterwards; filter in the query or page after filtering.

Related: [[or-nested-dotpath-filters-return-zero]]
