---
name: schema-delete-cascade-2026-07-12
description: "Deleting a schema with objects was broken 4 ways. Cascade shipped (or#347 + ncvue#185, beta.196). Found: dropTable() NEVER worked; the SchemaMapper guard was dead; check:strict can't fail."
metadata:
  node_type: memory
  type: project
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_gates-defects-behind-green
  visibility: public
---

Triggered by a 409 on deleting a `Cow` schema. The 409 was CORRECT (1 object, in magic table `oc_openregister_table_2466_4434` — objects live in per-register/schema magic tables, NOT `oc_openregister_objects`, which is why a naive query shows zero).

**Shipped:** `DELETE /api/schemas/{id}?deleteObjects=true` — audit + hard-delete objects, drop the magic table(s), delete the schema. Mutually exclusive with `force` (both → 400): force ORPHANS, deleteObjects REMOVES. No-flag path byte-for-byte unchanged (409 + objectCount). openregister **#347** → development; nc-vue **#185** → beta; **beta.196** published + tarball-verified.

**Two-phase, and it has to be:** `DROP TABLE` is DDL and implicitly commits on MySQL/MariaDB — it CANNOT be rolled back. Phase 1 = one transaction (audit + rows + schema). Phase 2 = post-commit best-effort drop; on failure log WARNING and return success with `tableDropped:false`. Never fail a request whose data work already succeeded.

**A schema can live in MULTIPLE registers**, each with its own magic table, and the guard counts across all of them — so the cascade must iterate every one, or it leaves orphans the guard already counted.

## Four bugs found, all pre-existing

1. **`MagicMapper::dropTable()` NEVER WORKED.** It called `$connection->quoteIdentifier()` — Nextcloud's `ConnectionAdapter` has no such method, so it threw *"Call to undefined method"* on EVERY call. That is why deleted schemas always left their magic table behind. Fix: quote via `getDatabasePlatform()->quoteIdentifier()` (the pattern `DbalObjectSourceProvider` / `DatabaseIntrospectionService` already use).
2. **`SchemaMapper::delete()`'s guard was DEAD** — it queried the RETIRED `openregister_objects` blob table, always empty for magic-table objects, so it counted 0 and waved everything through. Repaired with a direct magic-table query (`MagicStatisticsHandler` injects `SchemaMapper`, so injecting it back would be circular — the old "avoid circular dependency" comment was real). **Two of its 4 callers (`SchemasToolProvider`, `SchemaTool`) are LLM-invokable with no controller in front.**
3. **`ObjectService::deleteObjectsBySchema()` was a THROWING STUB**, so `POST /api/bulk/{r}/{s}/delete-objects` had been returning **HTTP 500**. The MagicMapper method it needed was already fully implemented — never wired up.
4. **`TablesSchemaSyncService::retireMissing()`** unlinked a schema from its register BEFORE deleting, and left it unlinked when the delete threw — the same corruption the frontend had.

## ⚠️ openregister's `composer check:strict` is largely theatre

`phpmd`, `psalm`, `phpstan` and `test:all` are ALL defined with `|| echo '…skipping'`, so **only `lint` and `phpcs` can fail it**. That is how a dead guard and 57 PHPCS errors survived. Always run the tools individually and **diff against an `origin/development` baseline worktree** — every suite has pre-existing failures (PHPUnit ~57 errors/9 failures at baseline), so "some failures" ≠ "your failures".

Frontend (nc-vue `CnEditDataModal`): `removeSchema()` unlinked the schema from its register BEFORE deleting → a REFUSED (409) delete left the schema alive but detached, vanishing from the pages editor. Fixed: DELETE first, unlink only on success. Also `parseAxiosError()` — axios's `e.message` is only ever "Request failed with status code 409"; the real body is on `e.response.data`.
