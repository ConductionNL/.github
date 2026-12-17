---
name: mcp-bridge-drops-undeclared-descriptor-keys
description: "OpenRegister's McpProviderBridge rebuilds each descriptor from a fixed key list, so any provider annotation not in PASSTHROUGH_KEYS is dropped between apps — and a fail-closed consumer reads the absence as maximum restriction, not as 'unset'."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-08-03T12:39:47.865Z
  hub: or-gotchas
  visibility: public
---

**`McpProviderBridge::getFunctions()` (openregister `lib/Tool/`) does NOT pass
descriptors through — it REBUILDS each one** from `name`/`mcpId`/`description`/
`parameters` + `McpAnnotationValidator::HINT_KEYS` + `PASSTHROUGH_KEYS`
(`['scope','reach']` as of or#2302). **Any other key a provider sets is silently
dropped at the app boundary.**

🔑🔥 **Combined with a fail-closed consumer this is not a degradation, it is an
outage.** hermiq's `reach` axis treats an absent value as `external` (maximum
restriction). Un-forwarded → all 14 native tools resolve `external` → stripped
from every agent's catalogue, **no error anywhere**. Would have shipped
green-but-dead (hq#130 + or#2302, 2026-08-03).

🔑 **What caught it: a unit fixture that mirrors the bridge KEY FOR KEY**
(`ToolGrantResolverTest::hermiqCatalog()` copies exactly the keys the bridge
copies). The fixture was RIGHT and the code was wrong — the inverse of
[[fixture-shaped-like-the-code-cannot-catch-shape-drift]]. When a
fixture models a cross-app boundary, keep it key-exact and treat a surprising
failure as evidence about production, not about the fixture.

⚠️ **hermiq unit tests cannot see this**: `tests/bootstrap.php` shadows
`OCA\OpenRegister\` with `tests/Stubs/`. Only a live instance with both apps, or
the e2e, exercises the real round trip.

⚠️ **Related trap in the same stubs:** `tests/Stubs/Db/ObjectEntity.php` declares
`getUuid()` as a REAL method; the real OR entity resolves it via `Entity::__call`
(`@method` on `protected ?string $uuid`). So
`createMock(ObjectEntity::class)->method('getUuid')` **passes locally and throws
`MethodCannotBeConfiguredException` on all 6 CI matrix legs**. Build a real
entity + `setUuid()` instead. The stub is more mockable than the thing it stands
in for.

🔑 Anything added to a provider descriptor must be registered in
`PASSTHROUGH_KEYS` or it does not exist to consuming apps.
