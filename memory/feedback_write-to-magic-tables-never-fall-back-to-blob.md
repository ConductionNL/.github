---
name: write-to-magic-tables-never-fall-back-to-blob
description: "Ruben ruled on 2026-01-26 that OpenRegister writes always go to the register/schema magic table, never fall back to the blob table, and an object never lives in both"
metadata:
  type: feedback
  node_type: memory
  hub: or-gotchas
  harvested_from: prompts-2026-01.md
  visibility: public
---

On 2026-01-26 an organisation posted on the hosted acceptance environment landed in
`oc_openregister_objects` (blob) instead of its magic table, so the list endpoint (which reads
the magic table) could not find it. Ruben: "we should always save to magic mapper", "always use
the register schema combination to write to magic mapper and never fall back to blob storage",
and "objects should be in the blob or magic table, certainly not both".

Related rules from the same month:
- Any magic-mapper call that needs a table creates it when it does not exist yet (2026-01-12).
- Events (created, updated, status changes) are fired in the service that wraps both the ORM mapper
  and the magic mapper (the save handler / unified object layer), so listeners fire whichever store is used (2026-01-19).
- Services work on objects as the schema defines them, not on how they are stored: no custom SQL in a service (2026-01-18).
- The blob table is being deprecated, so searches go to the magic tables by default (2026-01-18).

**Why:** a silent fallback splits one schema's data across two stores; every reader then misses part of it, and nothing errors.
**How to apply:** when an object "disappears", check which store holds it before debugging the query; when changing save paths, fail loudly instead of falling back.

Related: [[search-architecture]], [[or-relations-and-related-widget]]

Append to the section "`oc_openregister_objects` IS EMPTY: OBJECTS LIVE IN MAGIC TABLES":

- Ruben's rule behind it (2026-02-20 and 2026-02-22, prompts-2026-02): "we should never ever use the blob table"; all data, remote included, is in the magic tables, so the unified mapper must always defer to the magic table. A read that falls back to the blob table is a bug, not a fallback.
