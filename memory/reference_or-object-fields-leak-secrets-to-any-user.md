---
name: or-object-fields-leak-secrets-to-any-user
description: "A secret in ANY OpenRegister object field is readable in cleartext by any authenticated user via the generic object API — controller-side redaction is bypassed, and the value also lands in the audit trail where rotation cannot remove it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  hub: or-gotchas
  visibility: public
---

**Never store a secret in an OpenRegister object field.** OR has **no field-level
redaction** (or#380), so `GET /apps/openregister/api/objects/{register}/{schema}` returns
every field verbatim to anyone who can read the object. An app's own controller-side
redaction is decorative — the generic OR read path bypasses it entirely (ocon#147).

**Exploited 2026-07-13** on openconnector `source` (schema 213), which carries plaintext
`apikey` / `secret` / `password` / `jwt` columns:

- A brand-new user in **zero groups, not an admin** read every Source's credentials in
  cleartext. The `source` schema has **NO `authorization` rules at all** → the default is
  readable by any authenticated user. On a municipality install that is the BRP/HaalCentraal
  keys, ZGW credentials and SMS-gateway tokens.

**Two aggravating factors nobody had recorded:**

1. One `saveObject()` writes the secret to **four** places: the magic-table column, the
   `_relations` index, and `oc_openregister_audit_trails.changed`.
2. **Rotation/deletion does NOT remove it.** OR soft-deletes (the row stays) and the audit
   trail is append-only. Deleting the object through the API left all four copies intact —
   hand-written SQL was the only way to expunge them.

**ROOT FIX SHIPPED — or#386 + or#392 MERGED (2026-07-13/14):** OR enforces JSON Schema
**`writeOnly: true`** on read. The official stripper is **`PropertyRbacHandler::
filterReadableProperties`** (body) + **`stripWriteOnlyProperties`** (the `@self.relations`
search-index mirror — secrets are copied there too, strip BOTH), off
`Schema::hasWriteOnlyProperties()`/`getWriteOnlyProperties()`. Gated `$_rbac !== false &&
!SystemOperationContext::isActive()` — **admins pass `_rbac=false` and are NOT stripped**
(RBAC-bypass conflated with secret-hiding; source is admin-only anyway so this is fine, but
writeOnly-strips-even-for-admins is a possible future policy change). Strictly opt-in.

🔥 **The strip was ARCHITECTURALLY SCATTERED — renderEntity was NOT the only render path.**
#386 only covered `renderEntity()`; the **list read paths bypass it** and leaked:
`QueryHandler` cheap-path (no _extend/_fields/_filter), and **`ObjectsController`'s 3
direct-magic-mapper serialize paths** (`searchAcrossMultipleTables`,
`searchObjectsInRegisterSchemaTable` ×2 → raw `$entity->jsonSerialize()`). The ocon#147
exploit was a LIST read → hit these. or#392 added `RenderObject::redactWriteOnlyFromRows`
(handles entity-rows AND array/SOLR rows, per-row schema) and wired it into all of them.
⚠️ **the paginated-search family (`searchObjectsPaginated`→`paginateObjectSource`) is NOT
yet audited** — a single serialization chokepoint is the real fix. There is NO shared
serialize chokepoint; every `$entity->jsonSerialize()` site is a potential leak.

🔥 **OR's descriptor import does NOT update an EXISTING schema's `properties`** (only on
CREATE, to not clobber runtime UI edits). So a register-JSON/fragment change to a secret
field lands on **fresh installs only**; existing installs need a **repair step** that
patches the schema via `SchemaMapper::find()`→`setProperties()`→`update()` (ocon
`FlagSourceSecretsWriteOnly`). Same as the openbuild/decidesk write-path+repair pattern.

So the fix for a leaky OR field: **mark it `writeOnly: true` (register fragment) + a repair
step for existing installs.** Done for ocon `source` (or#162). Also resolves or#380 (MCP).

**Still TODO (needs or#386 in a release):** opt-in the actual schemas — source
apikey/secret/password/jwt (= ocon#147 phase 2, cleaner than deleting columns),
portalAccount.mfaSecret, caseShare.token, channelProvider/ctiAdapterConfig webhookSecret.

**How to apply (app secrets NOT in OR objects):** store a `credentialRef` / `credentialId` (a UUID), never a secret.
OpenConnector already supports `configuration.authentication.credentialRef` (via
`BrokeredCallService`) with sibling embedded secrets a hard 409 — the safe path exists, the
unsafe one is just still open. **Delete the field, don't redact it**: a field that cannot
hold a secret cannot leak one (the openbuild#156 / pipelinq#387 / hermiq#43 pattern).

**FIXED (phase 1) ocon#152 MERGED** — added `authorization: {create/read/update/delete:
[admin]}` to the `source` schema as a register.d fragment + bumped app version so OR
re-imports. **Non-breaking** because the engine's OWN source reads move to system context
(`_rbac: false`): SynchronizationService, CallService (×2), EndpointService, RuleService,
MappingRuntime, PingAction. The pattern: **admin-owned config the engine reads as system;
the user never sees it.** Re-ran the exploit as a fresh non-admin → 0 sources, no leak;
admin + engine paths still work. `SourceLockdownTest` pins it (forbids public/authenticated
ever being granted back). Phase 2 (delete the plaintext columns, make credentialRef the
only path) still TODO — the legacy reader is `AuthenticationService`.

**decidesk voter_token_secret** (HMAC key signing votes) was cleartext in `occ config:list`
→ FIXED same session: all 3 write sites `sensitive: true` + `InitializeSettings`
re-flags existing via `updateSensitive()`. Verified type 4→5, `***REMOVED SENSITIVE VALUE***`.

**Unpopulated landmine columns** (plaintext secret columns nobody has filled yet, strip
before they are): `caseShare.password`, `channelProvider.webhookSecret`,
`ctiAdapterConfig.webhook_secret`, `portalAccount.mfaSecret`, pipelinq dead `paymentProvider`
seed schema (id 674, register 16 — separate from the appconfig PSP keys already migrated).
`zgwClient.secretKluisRef` is the RIGHT pattern (a vault ref, leave it).

**How to audit:** find schemas with secret-shaped properties, then check `authorization`:
```sql
SELECT s.id, s.slug, coalesce(CAST(s."authorization" AS text),'(NONE=open!)')
FROM oc_openregister_schemas s
WHERE jsonb_typeof(s.properties::jsonb)='object'
  AND EXISTS (SELECT 1 FROM jsonb_object_keys(s.properties::jsonb) k
              WHERE k ~* '(secret|password|apikey|token|privatekey|clientsecret)'
                AND k !~* 'credentialid|credentialref|hash|prefix');
```
Ignore `*Hash`/`*Prefix` (hashed), `maxTokens`/`tokenQuota` (LLM counts), `secretary` (a
person). `zgwClient.secretKluisRef` is the RIGHT pattern — a vault ref.

Related: [[credential-broker-fleet-migration-2026-07-12]],
a private note
