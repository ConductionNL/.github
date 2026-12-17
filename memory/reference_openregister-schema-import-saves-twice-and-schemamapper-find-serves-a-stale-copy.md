---
name: openregister-schema-import-saves-twice-and-schemamapper-find-serves-a-stale-copy
description: "OpenRegister's schema import saves the in-memory entity a second time, and SchemaMapper::find() keeps a per-request cache that update() never refreshes, so a listener that re-reads the schema after the first save sees stale data and writes nothing."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 2026-11-01 (dossiq DQ-ROLES, case-role vocabulary lost after a schema re-import).
- `ImportHandler::updateImportedSchema` (lib/Service/Configuration/ImportHandler.php ~2536) calls `updateFromArray()` and then `update()` on its own in-memory entity, which still holds the shipped values. QBMapper does not reset the entity's updated fields after a save, so the second save writes the shipped values (6 roles) back.
- Each save fires `SchemaUpdatedEvent`; the app listener (`CaseSchemaVocabularyListener` -> `CaseRoleVocabulary::sync()`) reads the schema through `SchemaMapper::find()`. That has a per-request cache filled on first read and not refreshed by `update()`, so the second sync sees the vocabulary the first sync wrote, decides nothing needs writing, and the stored row keeps the stale roles.
- Fix used in the leaf app: call the mapper's `clearFindCache(id)` (guarded with `is_callable`) before comparing, then re-read. The underlying OpenRegister bug (update() not refreshing find()'s cache) is unfixed.
- Symptom 1 Nov 2026 on :8080: the dossiq case schema held 6 built-in roles instead of 110, so DqZaakBetrokkenen showed role ids. Fixed in dossiq b71 (#4997); until then window.sh re-ran the role sync after every data load.
**Why:** any code that reads a schema after another caller saved it in the same request (imports, repair steps, listeners) gets the stale copy and its idempotency check says "already done".
**How to apply:** in a schema-event listener or repair step, clear the find cache before the read-compare-write, and prove it with a mapper double that has a per-request cache (a plain double hides this).

Related: [[cache-token-on-a-column-nobody-writes]] [[or-gotchas]]
