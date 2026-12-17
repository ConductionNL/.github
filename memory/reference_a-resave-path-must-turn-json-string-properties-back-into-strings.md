---
name: a-resave-path-must-turn-json-string-properties-back-into-strings
description: "dossiq stores 19 JSON properties (e.g. case.statusHistory) as strings; OpenRegister reads them as arrays and only the PATCH path re-encodes them, so rematerialise and other re-save paths failed validation."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

27 Oct 2026. `occ openregister:rematerialise-calculations dossiq case` failed 46 of 75 cases with `Property 'statusHistory' should be type 'string or null' but is 'array'`.
- dossiq's register declares those properties as strings holding JSON on purpose (19 properties across 13 schemas) and its own writes encode them. OR decodes them on read; a normal edit encodes them again.
- Three paths that re-save a stored row unchanged did not: the rematerialise command, the case-type-change re-save job, the daily date-calculation sweep (fix OR #4899, `fix/resave-restores-string-typed-values`). A caller that deliberately writes an array into a string property is still refused.
- Turning the property into an array type was rejected: breaking schema change, row migration, and it breaks dossiq's own writes.
**How to apply:** a new code path that reads an object and saves it back must re-encode string-typed JSON properties the way PATCH does; re-run rematerialise after deploy to heal the rows.
