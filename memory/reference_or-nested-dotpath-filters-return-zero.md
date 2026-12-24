---
name: or-nested-dotpath-filters-return-zero
description: "OpenRegister dot-path filters on nested JSON silently return total:0 — any key you must RESOLVE BY must be a top-level schema property, never inside metadata"
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-28T16:18:30.881Z
  hub: or-gotchas
  visibility: public
---

🔥 Measured live on NC 34 + OR (2026-07-28, hermiq talk-chat-bridge):

```
POST conversation {"talkRoomToken":"tok"}            → GET ?talkRoomToken=tok        → total: 1 ✅
POST conversation {"metadata":{"talkRoomToken":"tok"}} → GET ?metadata.talkRoomToken=tok → total: 0 ❌
```

The nested object **exists and is stored correctly** — the filter just matches nothing, returns
`total: 0`, and raises **no error**.

## Why this is the dangerous kind of bug

`metadata` is free-form JSON and is the obvious-looking home for a binding/correlation key. But a
key you must *resolve by* has to be filterable. Nested → every lookup silently returns nothing,
so the feature looks fully wired and is dead:

- In the Talk bridge, a `metadata.talkRoomToken` lookup would have opened a **fresh blank
  session on every inbound message** instead of continuing the bound one.
- **Unit tests stay green throughout** — in-memory doubles happily return the object a real
  filter query would not. Only a live round-trip against the real register catches it.

## Rule

Any property used as a **resolve/lookup key** is declared **top-level** on the schema, with a
`title` (fleet `schema-property-titles` gate). Free-form `metadata` is for data you only ever
read back off an object you already found. When adding such a key, verify with an actual filter
query against the live register — a passing schema import proves only that the column exists.

Adding a top-level property to an existing schema reconciled the magic-table column
(`oc_openregister_table_<reg>_<schema>.talk_room_token`) automatically on import — no manual
`openregister:tables:reconcile` was needed. Still bump `info.version`, since a `force:false`
import advances the stored version WITHOUT applying to already-existing schemas
([[swc-register-changes-need-forced-import]]) — check BOTH that the version moved and
that the schema actually changed.

See [[talk-bot-bridge-gotchas]] · [[or-gotchas]] · [[api-green-is-not-ui-green]].

**Array-element answers (24 Oct 2026):** dossiq case answers live in `properties[{name,value}]`; the filter bar queried `caseProperty` rows (0 on :8080 against 14 cases that carry answers), so it filtered nothing. OpenRegister PR #4812 adds `_element[<array property>][...]`: a case matches when ONE element carries every field asked for (PostgreSQL and MariaDB); nc-vue builds it instead of `_related`. Until #4812 and the nc-vue head are released, the bar sends a key OpenRegister ignores.
