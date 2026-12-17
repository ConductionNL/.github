---
name: an-openregister-find-by-uuid-answers-a-row-of-another-schema
description: "OpenRegister's find given a uuid falls back to every schema of the register, so a caller that needs one schema must check the row's @self.schema, or it silently works on the wrong kind of object."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

30 Oct 2026, dossiq DqDocumentenBeheer: 23 documents had a twin record. The example set wrote an informatieobject; OpenRegister's ExampleSetFiles attached the file to the record's own folder; the file event called `CaseFolderNodeListener` -> `DocumentRecordStore::findCase(<record uuid>)`; `find` fell back to all schemas of the register, so the DOCUMENT passed for a case and the projection created a second record (no sender, install-day date) joined to the original.
**Fix pattern:** `DocumentRecordStore::findRow` answers only a row whose `@self.schema` is the asked schema (trait KeepsLookupsInSchema; id vs slug compared leniently), plus a post-migration repair that keeps the first-written record per file id. That repair ran inside `occ upgrade`, not the window's later maintenance:repair, because the upgrade sets the done flag first.
**How to apply:** any lookup by bare uuid in a multi-schema register needs a schema check; a "second copy of the same file" is a hint.

Related: [[nc-in-list-1000-and-uncovered-find]]
