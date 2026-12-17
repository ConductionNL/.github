---
name: or-object-roundtrip-save-gotchas
description: "OpenRegister read-modify-write (getObject → mutate → saveObject) corrupts data on save; normalize before persist and don't trust the in-memory entity after save"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Any app that does **read-modify-write on an OpenRegister object** (`$e = objectService->find/findAll`; `$data = $e->getObject()`; mutate; `saveObject($data, uuid:…)`) hits a cluster of round-trip landmines, because `saveObject` re-validates the **whole** object against its schema but OR's own read side returns shapes that fail that validation. All four bit Hermiq's schedule dispatcher (2026-07-03), each PASSING the mocked unit tests and only caught by live verification on NC 34 + OR 0.2.17:

1. **date-time fields** — `getObject()` returns them as `Y-m-d H:i:s` (space, no `T`), but the schema's `format: date-time` requires ISO-8601 with `T`. Re-saving a carried-through date field → `Property 'X' should match format 'date-time' but '2020-01-01 00:00:00' does not`. **Fix:** before every save, reparse each `format:date-time` field and `->format('c')`.
2. **nullable nested objects** — a property stored as `null` (e.g. `repeat`) comes back materialized as `{"times":0,"completed":0}`; re-saving fails the nested `minimum:1` (`Property 'repeat.times' should be at least 1, but is 0`). **Fix:** collapse non-well-formed nested objects back to `null` before save.
3. **soft references** — `agentId`/any uuid ref is NOT enforced; a dangling ref surfaces only at use time as `Did expect one result but found none` from the mapper (`findByUuid`). Catch it where you dereference, not at save.
4. **stale in-memory entity after save** — `saveObject($data, uuid)` writes the DB but does **NOT** update the `$entity` you read from. If a later code path re-reads `$entity->getObject()` (e.g. an error handler), it sees the PRE-save data and can clobber your just-committed write. **Fix:** keep mutating the one `$data` array through the whole operation; if you must re-read after a commit, `find()` the fresh object — never trust the old entity.

**Pattern that works:** funnel every save through one `sanitizeForSave($data)` seam that normalizes dates + nested objects, mutate a single `$data` array end-to-end (commit-before-side-effect for crash safety), and on failure update status fields on THAT same `$data` (or re-`find()`), not the stale entity. Sanitize repairs OR's read-side artifacts only — never mask genuinely invalid user input, or validation stops surfacing real bugs.

Verify these LIVE — mocked ObjectService unit tests will not reproduce any of them. Related: [[or-objectservice-api]] [[or-register-import-union-merge]] [[hermiq-nextcloud-hermes-port]].
