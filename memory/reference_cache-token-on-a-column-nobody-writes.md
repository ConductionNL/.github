---
name: cache-token-on-a-column-nobody-writes
description: "A perf cache keyed on MAX(updated) silently deleted RESTRICT-protected data, because SchemaMapper never writes `updated` on an edit — and the same dead column was already breaking JSON-LD ETags"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-08-02T07:03:57.048Z
  hub: or-gotchas
  visibility: public
---

Caught 2026-08-01 on openregister#2250, **because the user asked "do we still have
integrity onDelete?"** rather than because any test failed.

## 🔑🔥 The shape: a cache-invalidation token keyed on a column nothing writes

The PR made DELETE ~400 ms faster by caching a relation index across requests,
keyed on `COUNT(*)|MAX(updated)` over `oc_openregister_schemas`.

**`updated` is never written on a schema EDIT.** No `setUpdated()` anywhere in
`SchemaMapper`/`Schema`; no DB trigger. Proven empirically, not by grep: a schema
edited twice (properties changed, version `0.0.1`→`0.1.0`, HTTP 200) still showed
`updated` = its creation time minutes later.

⇒ token moves on schema INSERT/DELETE only. Add a `RESTRICT` relation to an
EXISTING schema → cache stays stale → **the delete is allowed and protected data
is destroyed, with no error.** A regression: `development` returns 409.

⚠️ The PR docblock asserted *"The version token below makes a stale index
impossible."* Taken at face value, that sentence is what would have let it merge.

## 🔑🔥 The dead column was ALREADY breaking two other things

`ContextsController::buildEtag()` and `JsonLdContextService::cacheKey()` both key
on `updated` — so a stale JSON-LD ETag was served with a 304 after every schema
edit. Nobody had noticed. **Writing `updated` fixed a second, unrelated bug.**
🔑 When you find a column nothing maintains, grep its *readers* — they are all
silently wrong.

## The fix that held (all three, each closes a different hole)

1. `SchemaMapper::update()` stamps `updated` (checked consumers first — no caller
   treats `created == updated` as "never edited").
2. Token = digest over `(id, version, updated)`, not one aggregate — moves on
   three independent signals, so it does not depend on any single mechanism
   staying correct. That is exactly how the bug happened.
3. `timestamp(0)` whole-second precision closed **structurally**, not documented
   away: a token whose newest stamp has not settled past the truncation boundary
   is refused, as is a future stamp. Costs ~2 s of slow-path deletes after an edit.

A refused token bypasses the cache **in both directions** — nothing read, nothing
written back. 🔑 Fail-safe direction: a missed RESTRICT destroys data; a missed
cache hit costs milliseconds.

## 🔑🔥 The methodology that settled it — reproduce the bug FIRST

Three-way live comparison on a **disposable** instance (`:8085`, own DB/volume —
never the shared one), identical script + fixture, `lib/` md5'd every run:

    development  -> 409 DELETION_BLOCKED, parent alive
    PR head      -> 204, parent GONE      <-- data loss reproduced
    fixed        -> 409 DELETION_BLOCKED, parent alive

**Without the middle row, "blocked" only proves the cache never engaged.**

⚠️ An earlier attempt was a FALSE POSITIVE: the schema PUT had been rejected
`409 acknowledgeBreaking required`, so the relation never existed and the 204
proved nothing. **Verify the relation exists in the DB before trusting a verdict**
— the script now aborts if `properties::json->'parent'->>'onDelete'` is absent.

All five modes exist (`RESTRICT`, `CASCADE`, `SET_NULL`, `SET_DEFAULT`,
`NO_ACTION`) and all were verified live by reading the child row out of the magic
table.

## Also

- The PR added an `ICacheFactory` ctor arg without touching the 5 test classes
  that construct the service → **191 tests failed** with `ArgumentCountError`,
  while the PR still showed ✅ (see [[or-check-strict-green-but-dead]] — `test:all`
  ends `|| echo` so it can never fail).
- `onDelete`/`RESTRICT` is **unspecced**: the `@spec
  openspec/specs/object-lifecycle/spec.md` tag points at a file with zero mentions
  of either.

Related: [[or-update-delete-unscoped-uuid-lookups]].
