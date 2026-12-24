---
name: a-37-character-slug-cannot-be-referenced
description: "OpenRegister types a relation column as varchar(36), so a seed object referenced BY SLUG is silently dropped when that slug is 37+ characters."
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-30T21:20:40.428Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

OpenRegister types a relation column as **`varchar(36)`**, the width of a UUID.
A seed object that points at another object **by slug** therefore cannot be
stored when that slug is 37 characters or longer. The importer skips the row:

```
[ImportHandler] Skipping seed object for 'termijnagenda-item' - import failed:
SQLSTATE[22001]: String data, right truncated: value too long for type
character varying(36)
```

Measured on decidiq 2026-08-30: loading the municipality example set reported
**"Imported 199 example object(s)" and 198 landed.** The count is taken from the
FILE (deliberately, so it names what was ASKED FOR), so the success message
could not reveal the gap. Only the importer's log could.

`lta-herziening-parkeerbeleid` referenced `goal-amsterdam-parkeerbeleid-kwartaal`
(37). Shortened to `goal-amsterdam-parkeerbeleid` (28).

🔑 **The rule is narrower than "keep slugs short".** `_slug` itself is a wider
column: 21 shipped slugs exceed 36 characters and 20 are harmless because
nothing points at them. **Only a slug that is REFERENCED is constrained.**
Exactly one was, and it is the one that failed.

So the guard asserts the real rule, not the tempting broad one:

> no seed may be referenced by another seed via a slug over 36 characters

🔑 **Always reconcile declared-vs-landed after a bulk import.** A count taken
from the source file and a count taken from the database are different
questions, and the difference is where this class of defect lives.

Related: [[a-check-whose-page-is-too-small-blames-the-import]],
[[four-layers-agreed-on-a-shape-none-of-them-produced]].
