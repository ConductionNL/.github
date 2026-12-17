---
name: or-objectservice-findall-signature-and-fake-drift
description: OR ObjectService::findAll takes ONE $config array — the old named-arg form throws; 68 dead call sites hid for months because hand-rolled test fakes declared the OLD signature
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  modified: 2026-07-24T11:13:06.120Z
  hub: or-gotchas
  visibility: public
---

**`ObjectService::findAll(array $config = [], bool $_rbac = true, bool $_multitenancy = true)`** takes ONE array. The old `findAll(register:, schema:, filters:, limit:, offset:, params:)` named-argument form **no longer exists** → PHP throws `Unknown named parameter $register` at runtime.

Correct form (register/schema go INSIDE `filters`):
```php
$objectService->findAll([
    'filters' => ['register' => $r, 'schema' => $s, /* + data-property filters */],
    'limit' => $n, 'offset' => $o,   // also: sort, search, extend, fields, ids
]);
// or set context by chaining, then:
$os->setRegister($r)->setSchema($s)->findAll(['filters' => $filters]);
```
Bare `register`, `schema`, `registers`, `schemas`, `extend` ARE in `MagicSearchHandler::getReservedParams()`, so they set context and are skipped by the field-filter builder. ⚠️ Without that reserved list an unknown filter key adds `1=0` → **silently zero rows**. portaliq's inline comment claiming register/schema in `filters` "matches nothing" is **STALE/WRONG**.

**NOT broken — these genuinely accept named args (verify the real signature before "fixing"):**
`ObjectService::find(id:, register:, schema:)` · `saveObject(object:, register:, schema:)` · `getMapper(register:, schema:)` · `ObjectServiceMapperAdapter::findAll(config:, filters:, ids:, limit:, offset:, sort:, extend:, search:)` · OR mappers (`AuditTrailMapper::findAll(limit:, offset:, filters:, sort:, search:)`, `OrganisationMapper`, `ConsumerMapper`) · apps' OWN local `findAll()` wrappers/traits.

## 🔥 Why it hid for months: TEST FAKES DRIFTED FROM THE REAL CONTRACT
Apps hand-roll `ObjectService` fakes/stubs in tests. Many still declared the OLD signature
(`findAll(array $filters, $register, $schema)`), so the fake **happily accepted a call shape the real class rejects** → suite green, production 100% dead on every call. Found in pipelinq (14 fakes) and decidesk (3 fakes); procest's fakes were already correct, which is exactly why its 13 dead sites never flagged either.

**A test fake that drifts from the real API converts a hard runtime error into permanent green.** Realigning a lying fake is *tightening*, not loosening — if it turns tests red, that's real coverage appearing; fix the production code, don't re-loosen the fake.

Fixed 2026-07-13 (68 sites): plq#394 (49!), procest#200 (13 — whole Tenant-SaaS cluster dead), decidesk#130 (6 — `ApiController::index()` had no try/catch → hard **500 on every REST list request**). Most sites sat inside `catch (\Throwable)` → silent. Same swallowed-failure family as [[or-entity-missing-hydrate-silent-dataloss]].

Detector: `grep -rn "findAll(" */lib | grep -E "findAll\((register|schema|filters|params|limit|offset):"` then **check each receiver's real class** (high false-positive rate: local wrappers, mappers, the adapter, comments).

## 🔥🔥 Second axis of the same trap: RETURN-SHAPE drift (found live 2026-07-24)
Not just call *signatures* — **return shapes** drift too, and they hide even better.

**`searchObjects()` / `searchObjectsPaginated()` return `results` as `OCA\OpenRegister\Db\ObjectEntity` instances, NEVER plain arrays.** Consumers that declare `array`-typed helpers get a fatal `TypeError` at the *call boundary* (before the method body, so any defensive `is_array()` check inside is unreachable dead code).

softwarecatalog `FacetService` shipped with 268 green tests and `GET /api/facets/module` was **100% dead in production** (500 on every call) because `tests/Stubs/Service/ObjectService.php` returned plain arrays. Fixed sc#392 by normalizing at each fetch boundary:
```php
private function normalizeObject(mixed $o): array {
    if (is_array($o)) return $o;
    if (method_exists($o,'jsonSerialize')) return $o->jsonSerialize(); // merges payload + @self + top-level id
    if (method_exists($o,'getObject')) return $o->getObject();
    return (array) $o;
}
```
⚠️ Prefer `jsonSerialize()` over `getObject()` — only the former carries `@self`/`id` metadata that identifier helpers rely on.

**Regression-test rule:** a fake must return the *real* shape. Add a `JsonSerializable` fake mirroring `ObjectEntity` and run the SAME assertions through both shapes — array-shaped tests alone prove nothing. Audit sibling services built in the same wave from the same pattern (PortfolioReport/SbomImport/EolSync/MergeOrganisatie were checked and were already correct — they used `->getUuid()`/`->getObject()`).

🔑 **Only a LIVE run proves an OR-consuming endpoint works.** See [[orphaned-capability-defect-class]], [[no-mock-fixes-real-functionality]].
