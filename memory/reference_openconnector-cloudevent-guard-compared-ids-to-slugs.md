---
name: openconnector-cloudevent-guard-compared-ids-to-slugs
description: "openconnector's CloudEvent recursion guard compared numeric ids to slugs, so it never fired: 255 events per create, 45,398/45,715 rows self-generated"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-28T17:31:03.915Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CloudEventListener::isSelfReference()` read:

```php
$object->getRegister() === 'openconnector'
&& in_array($object->getSchema(), ['event', 'event_message'], true)
```

🔑🔥 **`ObjectEntity::getRegister()` / `getSchema()` return numeric ids as
strings (`'65'`, `'25'`) — never slugs.** Neither side could ever match, so the
guard returned `false` for **every** object, including the `event` rows the
listener writes itself. Each write re-entered the listener.

Measured on the dev instance before the fix (2026-07-28):

| | |
|---|---|
| events per single object create | **255** |
| `event` rows | 45,715, of which **45,398 (99.3 %)** carried `source = /objects/com.nextcloud.openregister.object.created` — events generated *from* events |
| growth | ~3–5 k rows/hour, unbounded |
| create latency | >120 s, client saw HTTP 000 |

After: **1 event per create, HTTP 201, log noise 383 → 70 lines.**

Fix (openconnector PR #1086): compare id-to-id.
`EventService::getSelfSchemaIds()` resolves the two slugs by reading one object
per schema through ObjectService (stays inside the ADR-022 boundary);
`CloudEventListener` caches them in a **static** so it costs one query per PHP
worker, not one per dispatched event. Resolution failure fails OPEN but logs
the guard as INERT — a silently inert guard is exactly what caused this.

⚠️ **The fix initially existed only in the gitignored deploy artifact.** The
compose file maps `openregister/custom_apps/openconnector` — a build artifact
with no `.git` — not the repo checkout. The workspace repo was on a stale
branch 1,536 lines behind while `origin/development` was the artifact's version
(0.3.3) and contained the bug. Editing the artifact changes nothing in git.
🔑 The reliable check is a canary edit, not reading the repo. Related:
[[hermiq-bindmount-docker-cp-writes-checkout]].

Fixing the recursion did NOT make creates fast — that is a separate,
larger OpenRegister problem:
[[or-object-create-schema-fanout-and-union-planning]].
