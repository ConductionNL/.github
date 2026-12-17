---
name: anonymous-name-lookup-bypasses-rbac
description: "openregister's GET /api/names/{id} is #[PublicPage] and resolves any object's name with _rbac:false and _multitenancy:false — anonymous cross-tenant disclosure in the foundation repo"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-16T02:44:22.257Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Found 2026-08-16 by running gate-7's own script instead of filing it as
"content debt".

## 🔴🔥🔥 THE FINDING

`GET /api/names/{id}` → `NamesController::show()`
(openregister `lib/Controller/NamesController.php:379`):

```php
#[NoAdminRequired] #[NoCSRFRequired] #[PublicPage] #[AnonRateLimit(120, 60)]
```

resolves through `CacheHandler::getSingleObjectName()`:

```php
$this->getObjectMapper()->findAcrossAllSources(
    identifier: $identifier, includeDeleted: false,
    _rbac: false, _multitenancy: false      // ← both explicitly OFF
);
```

**An anonymous caller holding a UUID gets that object's name, from any
register/schema, across tenants.** Names are person names, case titles,
document titles.

🔑 **The tell that it may be unintentional**: its own siblings `index` and
`create` are `#[NoAdminRequired]` **only** — not `#[PublicPage]`. An endpoint
more public than its neighbours, in the same controller, is worth a second look.

✅ **FIXED (openregister#2519)** — and the lesson is that I nearly filed it as
"needs a product decision". **The decision was answerable by measurement.**
`GET /api/names/{id}` has **NO caller anywhere** — not in the 18 apps, not in
nc-vue; the only `api/names` hit fleet-wide is a POST to `.../names/warmup`.
🔑 **grep who READS it before asking whether it can be removed.**

⚠️ Residual, and **already tracked as `SEC-CTRL-2`** — `NamesController:124`
and `:273` carry `TODO(SEC-CTRL-2): make name resolution RBAC/tenant-aware`. That
TODO covers the RBAC half; **it did NOT cover the anonymity half, which is what
I fixed.**

🔑 I first said the flag "feeds the list-view name cache". Measured:
`getSingleObjectName` has **exactly one caller** (this endpoint). The broad path
is its sibling `getMultipleObjectNames()` (`ObjectsController`, `ExportService`,
batch endpoints), sharing the same **global, warmed-for-all-objects** cache.
That is why the residual is **not a flag flip**: enabling RBAC on the DB path
alone would still serve a CACHED name to a user who cannot see the object —
protection-shaped and not protection.

## 🔑 A SANITISER IS A GUARD THE GATE CANNOT SEE

Three sibling findings were **false positives, verified by reading the code**:
`WebPushController::hexIcon`/`hexBadge` take a caller-supplied `$app`, but
`HexIconService::getOrRender()` does
`preg_replace('/[^a-z0-9_-]/', '', strtolower($appId))` **before** any
filesystem use — no `/`, no `.`, so **path traversal is impossible**.

🔑 gate-7 recognises authorisation CALLS, not input sanitisation. Triage each
`publicpage-unscoped-object-lookup` by reading the resolver, not by counting.

## 🔑 RUN THE GATE'S OWN SCRIPT — the CLI shape matters

`check_no_admin_idor.py` takes **file paths as argv** and **always exits 0**
("caller counts printed lines"). Passing a repo directory prints nothing and
exits 0 — indistinguishable from clean. Pass the controller files:

```sh
python3 check_no_admin_idor.py $(find lib -name '*.php' -path '*Controller*')
```

That produced the fleet inventory in seconds: **153 findings across 15 repos**
(zaakafhandelapp 84, procest 27), saved as
`fleet-board/gate-7-idor-inventory-2026-08-16.tsv`.

⚠️ **An AUTHENTICATION check is not a guard** — the gate's most important line.
`$user === null → 401` answers "is anyone logged in?", which under
`#[NoAdminRequired]` the framework already settled. It once cleared gate-7 in
**all eighteen** apps while 453 of 791 controllers carried it.

## 🔑🔥🔥🔥 BUT 153 FINDINGS ARE NOT 153 IDORs — A DEFAULT-ON DATA LAYER *IS* A GUARD

Traced zaakafhandelapp's `ZakenController::show` (representative of its 84):

```
show → ObjectService::getObject → ObjectQueryService → $mapper->find($id)
     → ObjectServiceMapperAdapter::find()   ← passes NO _rbac
     → openregister ObjectService::find(_rbac: TRUE, _multitenancy: TRUE)
```

**RBAC is enforced four hops away, through two apps** — far outside the gate's
delegation patterns. The controller body legitimately contains no guard call.

🔑 **So invert the triage rule: hunt the OPT-OUT, not the missing call.**
Fleet-wide `_rbac: false` = **776** occurrences, only **71** inside a
controller; intersected with the gate-7 file list → **2**, and both survive
inspection (one fails CLOSED and forces its scope after `getParams()`; the other
match is a comment). Net genuine exposure across 153 findings: **one endpoint**,
the `NamesController::show` above.

⚠️ Still worth attention: "guarded by a downstream default" is fragile — anyone
adding `_rbac: false` to a shared service silently un-guards every controller
above it.

See [[publicpage-does-not-mean-anonymous]].
