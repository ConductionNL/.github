---
name: or-update-delete-unscoped-uuid-lookups
description: "OR update resolved the same UUID FOUR times across every magic table before doing any work; delete twice — 2.2s of a 2.8s update was five unscoped find() calls, one of them a post-save unlock that had nothing to unlock"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-30T21:42:40.963Z
  hub: or-gotchas
  visibility: public
---

Fixed 2026-07-30 (openregister `development` 85a30ae25 + 4f432f297). The write
programme's create work was done; update was **15×** a create and delete **6×**.
The cause was not storage, events, or validation — it was the *same UUID being
resolved over and over*, each time unscoped.

## 🔑🔥 The pattern: a lookup that drops the scope the caller already resolved

Every site had the register and schema **in hand** and passed `null` anyway.
Unscoped, `find()` falls through to `findAcrossAllMagicTables()` → enumerate
`information_schema` → UNION the candidate tables (2,728 magic tables on dev).

| site | fix |
|---|---|
| `ObjectsController::update()` → `findSilent(register: null, schema: null)` | pass `$resolved[...]` — resolved 3 lines above, and the very next check asserts the object is in that scope |
| `ObjectService::checkSavePermissions()` → `objectMapper->find($uuid)` | scope it; **also the wrong question** — a same-UUID object in another register must not supply the owner the permission check is made against |
| `ObjectService::rejectIfTransferred()` | same UUID, same phase, second time |
| `ObjectService::ensureObjectFolder()` | third time — directly below `enforceReadOnlyOnUpdate()`, which was already scoped **and carried a comment warning about this exact fallback** (or#1520) |
| `ObjectsController::destroy()` → `deleteObject(uuid:)` | `deleteObject` gates scoping on `$hasScope` = its **ARGUMENTS**, not on the register/schema the controller set on the service two lines earlier |

🔑 **`setRegister()`/`setSchema()` on the service does NOT scope a call that
decides scoping from its own parameters.** That silent mismatch is what made
delete's scope drop invisible.

⚠️ **Security, not just perf**: the unscoped delete meant the URL's scope was
never enforced — an object could be deleted through a register/schema it does
not belong to. Now 404 + object intact (verified).

## 🔑🔥 The biggest single win was a no-op

`ObjectsController` post-save `unlockObject()` = **780 ms of a 1.3 s update**.
`LockHandler::unlock()` must resolve the identifier before it can act, then
returns immediately when nothing is locked (the or#195 idempotence branch) —
the normal case for a defensive post-save unlock. Guarded on
`$objectEntity->isLocked()`; the controller already holds the entity, so the
question is free. Applies to `update`, `patch`, `postPatch`.

## Measured (WritePhaseProbe, same host, minutes apart)

    pc:permissions   1,435 ms -> 2 ms
    folder           1,030 ms -> 2 ms
    post-save unlock   780 ms -> 0 ms
    update wall      1,260 ms -> ~550 ms

Full CRUD on a quiet host (load 4.6), wall / **minus instance floor** (174 ms):
create 514/**340** · read 187/**13** · search 171/**0** · update 591/**417** ·
delete 809/**635**.

🔑 **Read and search were never slow.** The "read = 458 ms, 40× search" figure
from the loaded-host session was load, not code. See
[[e2e-blocked-by-globalsetup-race-and-zombie-workflow]] for the same confounder.

## ⚠️ The instrument was itself green-but-dead

`WritePhaseProbe` writes with `@file_put_contents`. I created
`/tmp/or-write-phases.log` **root-owned** via `docker exec`; PHP runs as
www-data → every write failed **silently** and the log stayed empty while
requests plainly worked. I read that as "stale opcache" and burned ~2 minutes
waiting. 🔑 `chmod 666` the log, and treat an empty log from a suppressed write
as *unproven*, not *negative*.

Also: the harness default payload `{"name":...}` **400s** on `larpingapp/character`
(requires `ocName`, format uuid). A seed that silently fails yields empty UUIDs
and every later request hits a route that does not exist — which looks exactly
like the code under test not being live.

## Still open

- ~430 ms inside the delete handler, unattributed (`del.permitted` → flush);
  candidates: referential integrity, cascade, file cleanup, audit sealing.
- `mm:EVENT-DISPATCH` 147–248 ms on update/delete — `defer_object_events`
  covers **created only** (plan phase C3). ⚠️ any deferred path must carry the
  acting user or it is a flawless no-op.
- `magicTables.enumerate=1` still fires once per write: a fifth lookup reaches
  `findAcrossAllMagicTables()`, now register-scoped so far cheaper, but present.

Related: [[or-gotchas]], [[or-saveobject-put-semantic-nulls-omitted]].
