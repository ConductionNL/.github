---
name: or-objectservice-api
description: "OpenRegister ObjectService real public method names — agents invent wrong ones; PHPStan can't catch it"
metadata:
  node_type: memory
  type: reference
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

OpenRegister `lib/Service/ObjectService.php` public CRUD API (verified 2026-05-28 against openregister `development`): **`find`**, `findSilent`, **`findAll`**, **`saveObject`**, **`createObject`**, **`updateObject`**, **`deleteObject`**, `saveObjects`, `deleteObjects`, `getObject`.

**Both call styles are valid for `saveObject`.** Real signature: `saveObject(array|ObjectEntity $object, ?array $extend=[], Register|string|int|null $register=null, Schema|string|int|null $schema=null, ?string $uuid=null, bool $_rbac=true, bool $_multitenancy=true, bool $silent=false, ?array $uploadedFiles=null): ObjectEntity`. Named-arg form `saveObject(object: $x, register: 'slug', schema: 'name')` is **correct PHP and correct OR usage**. Fluent form `$objectService->setRegister(...)->setSchema(...)->saveObject($x)` also works (uses context state). Do NOT flag named-arg saveObject calls as "named args don't exist" — that claim is false. (Wave-3 shillinq agent invented this finding 2026-05-28; verify any "named args don't exist" claim against the real signature before accepting.)

**`findAll` does NOT filter by `id`/`uuid` — use `find($id)`.** `findAll(config: ['filters' => ['id' => $x]])` returns rows as if unfiltered: OR's `filters` only honour **data-properties** of the object, and `id`/`uuid` are metadata (`@self`), not data. To fetch one object by identifier use `find(id: $x, register: …, schema: …, _rbac: false, _multitenancy: false): ?ObjectEntity` (returns null when absent). Live symptom (portaliq Phase-1 scoped-CRUD, 2026-07-08): the OWNER got 404 reading/patching their own object because the by-id fetch used a `findAll(filters:['id'=>…])` that matched nothing. Unit stubs that mock `findAll` hid it — only a live integration test caught it. Applies to any per-subject single-object read/update path.

**Methods that do NOT exist on ObjectService** (they're `Db/*Mapper` methods or made up): `createFromArray`, `updateFromArray`, `deleteFromId`, `findObject`. A Sonnet fan-out agent inventing these for a gate-17 (redundant-controller) "fix" on decidesk (2026-05-26) would have fataled at runtime — **PHPStan did NOT catch it** because OR is a cross-app dependency suppressed in every leaf app's `phpstan-baseline.neon`/psalm config. Caught only by manually grepping OR's ObjectService.

**Rule for fan-out and review agents:** never inline/invent ObjectService calls; verify against `openregister/lib/Service/ObjectService.php`. Before flagging an OR API call as wrong, READ the actual signature — invented "API drift" findings are themselves a finding. **gate-17 (redundant-controller) de-dup is NOT a safe mechanical fix** — it needs the correct OR API + runtime verification (most leaf apps aren't deployed) — so EXCLUDE it from automated Bucket-B fan-out; leave it red + tracked. The other Bucket-B gates (route-auth, no-admin-idor, orphan-auth, semantic-auth, route-reachability) are safe to fan out. See [[fleet-hydra-gates-sweep]].
