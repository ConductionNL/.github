---
name: credential-appside-injection
description: "App-side credential injection — how OpenConnector Sources (and any app) store a Doriath credentialRef instead of a secret for ARBITRARY/self-hosted hosts the immutable broker catalogue can't host-lock"
metadata:
  node_type: memory
  type: reference
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  hub: evergreen-refs
  visibility: public
---

**The rule (user, 2026-07-14): never store secrets in a schema; store a reference, the
secret lives in Doriath.** `writeOnly` redaction (or#386/#392, ocon#162) is a mitigation,
NOT the fix. For CATALOGUED SaaS the broker PROXY already does this zero-knowledge
(pipelinq/hermiq/openbuild). The gap was **arbitrary/self-hosted hosts** (OpenConnector's
own Sources) which the immutable `credential-providers.json` cannot host-lock — the
catalogue's own `$fleetComment` named this. **App-side injection** closes it.

**Why not Doriath-direct from the consuming app:** an app registered by OR's AppHost is
**identity-only** (no EncryptionSuite) → it CANNOT own/decrypt Doriath ciphertext. Only
OR's custody vault holds it. So the consuming app must go **through OR's broker**, never
straight to Doriath. (`DoriathApplicationRegistrar` identity-only vs OR's own suite-backed
`doriath_application_id`.)

**The two paths, kept strictly distinct:**
- **PROXY** (existing): `authentication.credentialRef = {credentialId|credentialName}` at
  the TOP of the auth block → whole call brokered through `CredentialBrokerService::request()`
  (4 guards: owner → allowedApps → allowRules → host-lock). Secret NEVER leaves OR.
  Host-locked to a catalogued provider.
- **APP-INJECT** (new, OR PR #404 + ocon PR #168): any LEAF under
  `configuration.authentication` may be a placeholder `{"credentialRef": {"credentialId":
  "<uuid>"}}`. At call time OpenConnector resolves it and substitutes the plaintext IN
  PLACE, then the normal Twig auth render runs. Secret briefly in app memory (NOT
  zero-knowledge) but lives in Doriath; schema holds only the ref.

**OR side (`CredentialBrokerService`):**
- `credential-providers.json` v1.4.0: **generic inject-only providers** `generic-apikey/
  bearer/basic/oauth2/jwt` with `inject_only:true`, **NO baseUrl, NO allowRules**. Creating
  a credential for them works unchanged (`CredentialController::create` only checks the
  provider is catalogued, then `credentialStore->put()` → Doriath).
- `resolveInjectable(credentialId, appId, actingUserId): ?string` — runs ONLY guard 1
  (owner/org IDOR) + guard 2 (allowedApps), skips allowRules+host-lock, returns the raw
  secret. Returns **null** for a normal (proxy) provider → caller must use `request()`.
  Denies an inject-only credential with no stored secret.
- `request()` now **REFUSES** an inject_only provider (no host to lock = must never become
  an open proxy).
- Test invariant flipped: `testEveryProxyProviderIsHostLockedOverHttps` skips inject_only;
  new `testInjectOnlyProvidersCarryNoProxyAffordance` asserts they have no baseUrl/allowRules.

**OpenConnector side (`BrokeredCallService` + `CallService`):**
- `hasInjectableCredentials(sourceData)` detects a NESTED placeholder (distinct from the
  top-level proxy form — checks values, not the auth root).
- `hydrateInjectableCredentials(sourceData)` walks `configuration.authentication`, replaces
  each `{credentialRef:{...}}` via `broker->resolveInjectable()` (feature-detected via
  `method_exists`; older OR fails closed with an upgrade hint; reuses proxy path's
  credentialName→id + owner-pinned acting user). A proxy credential (resolveInjectable→null)
  is a hard 409, never injected.
- `CallService` Phase 7c hydrates ONLY when NOT a proxy call, BEFORE the Twig auth render.
- **Key mechanism insight:** the Twig auth helpers (`oauthToken/jwtToken/decosToken` via
  `AuthenticationRuntimeLoader`) + header templates ALL read from
  `source.configuration.authentication.*` (= `sourceData`). So hydrating `sourceData`'s
  authentication subtree is the ONE universal injection point — no per-scheme key mapping
  needed. Positional (not named) args to `resolveInjectable(...)` — PHPStan can't verify
  named params on a `method_exists`-narrowed `object`.
- Because the injected secret lands where an embedded one would, existing CallLog redaction
  (SensitiveFieldRegistry, ocon#164) covers it identically — no new leak.

**Live-verified 2026-07-14** on dev instance (deployed overlay, restored after): created a
`generic-apikey` credential (secret→Doriath), `resolveInjectable` returned it under guards
1+2, `request()` refused to proxy it, hydration turned `apikey:{credentialRef}` →
`apikey:"<secret>"`, and the stored OR source object held ONLY the ref (no plaintext, flat
secret/jwt/username columns null). PRs: **openregister#404**, **openconnector#168** (→
development). CI `app-tests` red = pre-existing baseline (PhotoLink/PollLink/PermissionHandler
URL-prefix env failures, NOT credential-related; diff touches only 4 credential files).

## 2026-07-16 — the rule is now an ADR, and the mint API exists

**✅ [[ADR-064]] `hydra/openspec/architecture/adr-064-credential-custody.md` (hydra#107 MERGED)** —
records this rule fleet-wide. 🔑 **Reconciles the [[or-mdm-trust-and-repair-step-writes]]
boundary ("MDM trust = OpenRegister, NOT Doriath"): TWO DIFFERENT AXES.** Master-data
*authority* = OR (Doriath is not an MDM source of truth); secret *custody* = Doriath. OR keeps
the authority plane (credential object, provider catalogue, both authz guards); Doriath only
holds ciphertext keyed by an OR UUID. Neither remit moves — not a contradiction.
Also decided: prefer PROXY, injection is the *documented exception*; **infrastructure
credentials (source/consumer) MUST use `organisation` scope, never `personal`** (sessionless
resolution pins acting user to the credential owner → a personal-scoped source credential
couples an integration to an employee's account); `credentialRef` MUST be a declared schema
field; legacy inline fields go writeOnly → migrated → **REMOVED**, never merely deprecated.

**✅ `CredentialBrokerService::mint()` (or#440 MERGED)** — there was NO app-facing way to create
a credential: the only mint path was **inline in `CredentialController::create()`**
(`saveObject()` + `credentialStore->put()`) — business logic stranded in a controller, so no
other app could call it. Now extracted:
`mint(name, provider, owner, allowedApps=[], ?secret=null, scope='personal', ?organisation=null): ObjectEntity`
🔑 **Sessionless by design** (consults NO `IUserSession`; `$owner` is an assertion by the trusted
caller, mirroring the `actingUserId` posture) — that is what makes a repair-step migration
possible at all. Returns `ObjectEntity` not a string (controller needs it to serialise; a string
would force a re-`find()`); `->getUuid()` is the credentialRef. **Atomicity: if `put()` throws
after `saveObject()` succeeded, the orphan object is DELETED and the original rethrown** — a
metadata object with no secret looks usable in the UI but fails closed only at broker time.

⚠️ **ocon#147's premise is STALE**: `source` was ALREADY fixed (writeOnly overlay
`register.d/99-source-secrets-writeonly.json` + admin-authz `99-source-lockdown.json`, live via
`InitializeRegister.php` glob+deepMerge). The **actual remaining leaks** are
`consumer.authorizationConfiguration` (no writeOnly AND **no `authorization` block at all** → OR
default = any authenticated user can read) and `event_subscription.protocolSettings.signingSecret`
(controller-side redaction only). The source lockdown was never applied to them.

**Phase B ocon#212 MERGED (07-16):** writeOnly+admin-authz overlays for `consumer`; **blanket
writeOnly on `event_subscription.protocolSettings`** (🔑 OR resolves writeOnly AND property-authz
from **TOP-LEVEL properties ONLY** — `RenderObject::getWriteOnlyProperties`/
`Schema::getPropertiesWithAuthorization` — so marking a NESTED field writeOnly or giving it
property-authz is a **SILENT NO-OP**; must be top-level or blanket the parent object); declared
`credentialRef` as a real schema field (shape `{credentialRef:{credentialId|credentialName}}`,
`additionalProperties:false`, exactly 1 key — matches `validateInnerRef`). Bumped source/consumer/
event_subscription versions. ⚠️ **#147 NOT closed** — its text also names `rule` (bearer token),
`lti_platform`/`lti_tool` (`signingKeys`), `eudi_*` (`callbackSigningSecret`/`currentToken`), ALL
still leaking → **ocon#214**.

## 🔥🔥 `_render:false` ≠ `_rbac:false` — the writeOnly strip is SCHEMA-gated, not rbac-gated
The or#389 fix made writeOnly stripping **unconditional**: `RenderObject` does
`$doWriteOnly = $schema->hasWriteOnlyProperties()` (gated on NOTHING but the schema); only the
property-`authorization.read` strip is `_rbac`-gated. **So `_rbac:false` does NOT preserve a
writeOnly secret — only `ObjectService::find(..., _render:false)` (skip rendering entirely) does.**
🔥 **ocon#212's OWN #215 fix was DEAD**: `EventService` read subscriptions with `_rbac:false`
expecting the signingSecret preserved → **every webhook push went out UNSIGNED**. Phase C (ocon#226)
corrected the 2 delivery reads to `_render:false`. ⚠️ **The brief's "read raw via `getMapper()`"
was ALSO a trap**: `ObjectService::getMapper()` returns an adapter that **delegates back to
`find()` with rendering ON**. The sanctioned raw read is **`ObjectService::find(..., _render:false)`**
(then `entity->getObject()` is raw). Test-fake drift again: the OR ObjectService stub had DROPPED
the `_render` param — the exact blind spot that let #215 ship.

## Phase C shipped as PLANNER-ONLY (ocon#226 MERGED) — executor BLOCKED on or#450
🔥 **`organisation`-scoped credentials CANNOT be resolved sessionlessly at OR HEAD** —
`assertOrganisationMember()` denies when `userSession->getUser()===null` (design D3: the
`actingUserId` fallback is deliberately NOT consulted on the org branch). But ADR-064 Rule 4
mandates org-scope for infra creds, AND the callers (migration repair step + **every background
sync job**) are sessionless. So org-scope creds would **fail closed on every background call** —
trading a stripped secret for a broken integration. Phase C correctly **refused to default to
`personal`** (ADR-064 forbids it), shipped a **read-safe planner + `occ openconnector:migrate-inline-secrets
--dry-run --json` + fail-closed executor**, deferred mint→verify→null to **or#450**.
- **or#450 fix (in progress):** add sessionless `?actingOrganisationId` to `resolveInjectable()`,
  threaded to `assertOrganisationMember`; sessionless path admits iff `actingOrganisationId===$org`
  (honored sessionless-ONLY; never from request input — `resolveInjectable` is unrouted, `request()`
  passes null). Decoupled from any user's membership (org scope's whole point). Mirrors the
  `actingUserId` posture.
- **Phase D gate:** `--dry-run --json` `"clean":true` (wouldMigrate==0 && needsReview==0) AND
  appconfig `openconnector/inline_secrets_clean=='1'` (repair step writes it, fails closed to '0').
  An unmappable secret (e.g. `authenticationConfig` multi-value → **manual review**) still blocks.
- **Provider mapping:** apikey→`generic-apikey`, password→`generic-basic` (pw only), secret→
  `generic-oauth2` (client_secret), jwt→`generic-bearer` (pre-issued token, NOT `generic-jwt`
  =signing key), authenticationConfig→manual.

🔥 **Once migrated, #215 evaporates for that source**: the ref lives in `configuration.authentication`
(NOT writeOnly) so it SURVIVES rendering → no unauthenticated dispatch. Phase C IS the durable #215 fix.

## ✅ or#450 (PR #451) + Phase C executor (ocon#226 planner + #229 executor) MERGED — LIVE-VERIFIED 07-16
or#450 = sessionless `?actingOrganisationId` on `resolveInjectable` (admits iff `===` credential's org;
sessionless-only; unrouted so never request-input). Executor = `InlineSecretMigrationExecutor::migrateAll`,
driven by `occ openconnector:migrate-inline-secrets [--dry-run] [--json]`; per-field mint→verify→null;
org from `$entity->getOrganisation()`; empty-org → **blocked, never personal**; gate appconfig
`openconnector/inline_secrets_clean` (`RecordInlineSecretMigrationStatus`).

🔥🔥 **LIVE-VERIFY on :8099 (openconnector docker-cp'd + enabled, OR credential files overlaid to HEAD,
real source with inline apikey + Default Org) CAUGHT TWO REAL BUGS unit tests could NOT — the whole
point of live-verify:**
1. **ocon#230 (MERGED): `info.xml` had `--dry-run` inside an XML comment → double-hyphen is illegal →
   info.xml fails to parse → `occ app:enable openconnector` aborts "appinfo file cannot be read" → app
   **cannot enable at all, any instance**. No unit test parses info.xml.**
2. **or#454 (MERGED): `CredentialBrokerService::mint()`'s create `saveObject()` OMITTED `_rbac:false`**
   → the sessionless occ/repair caller is the **anonymous principal** → OR denies the create →
   `NotAuthorizedException` → mint fails → migration can NEVER complete. mint's OWN contract says
   "authorization is the caller's" + its rollback delete already used `_rbac:false` — so it contradicted
   itself. Fix = `_rbac:false, _multitenancy:false` on the create. 🔑 **existing mint tests stubbed
   saveObject ignoring its ARGS → shipped green; regression test asserts the `_rbac` arg.**
   ⚠️ generalises: **any sessionless writer (occ/repair/bg-job) hitting ObjectService::saveObject must
   pass `_rbac:false` (+`_multitenancy:false`) or anonymous RBAC denies the create** — cf. the
   `catalog_item upsert failed / Anonymous cannot create` noise on every openconnector repair run.

**Sequence proven:** dry-run reads inline apikey through the writeOnly boundary (find `_render:false`);
first real run FAILED (pre-mint-fix) → secret intact, gate stayed `pending:1` (**safety held**); after
the mint fix → **`migrated:1`, apikey nulled, `configuration.authentication.apikey={credentialRef}`
written, sessionless resolveInjectable round-trip MATCHED, `clean:true`**. or#440+or#450 compose on real
infra. 🔑 live-verify method = **run the actual `occ` migration command on a real instance**, not a harness.

## ✅ Phase D (ocon#233) MERGED + LIVE-VERIFIED 07-16 — self-gating removal
User chose "self-gating repair". `RemoveMigratedSourceSecretFields` repair step (ordered after
`RecordInlineSecretMigrationStatus`, which now RUNS `migrateAll()` — its "blocked" docblock was stale).
Gate = `planAll()['wouldMigrate']===0` (all-4-or-nothing; `wouldMigrate` counts ONLY the 4 provider-
mapped fields, `authenticationConfig` counts in `needsReview` → **excluded by construction**). If clean:
`find('source')→getProperties()→unset the 4→setProperties()→patch-bump version→update()` (the
`FlagSourceSecretsWriteOnly` live-schema-mutation pattern). **Live-verified :8099:** source schema went
`[apikey,secret,password,jwt,authenticationConfig]` v1.2.0 → `[authenticationConfig]` v1.2.1; migrated
source still works (ref lives in `configuration.authentication`, unaffected by removing the top-level prop).

🔥🔥 **THE CATASTROPHIC TRAP (avoided): OR schema import PRUNES absent properties** — `Schema::hydrate()`
does `setProperties($value)` = **wholesale REPLACE** (NOT merge). So removing the 4 fields from
`openconnector_register.json` would drop them **fleet-wide, UNGATED by migration state** → orphan every
un-migrated secret. ✅ **Register JSON KEEPS all 5 fields** (with a `_comment` explaining the transition);
removal happens ONLY via the per-instance self-gating repair on the LIVE schema. ⚠️ **Prune only fires on
a VERSION-BUMPING import** (`ImportHandler` `version_compare(incoming,existing,'<=')`→skip); the repair's
patch-bump makes removal STICK on non-bumping upgrades, and re-removes if a future register bump re-adds.

**STILL REMAINING (tracked, NOT part of the original ask):** ocon#232 (`authenticationConfig` manual-
review migration — multi-value, planner refuses to guess its shape + eventual permanent JSON removal once
fleet converges); ocon#214 (#147's OTHER secrets: `rule` bearer / `lti_*` signingKeys / `eudi_*` still
leak — Phase B only did source/consumer/event_subscription); ocon#215 (~18 unaudited `call()` sites —
migration fixes it for migrated sources since the ref is in `configuration` not writeOnly).
🔥 **Never null an inline secret until its mint verifiably round-tripped — per-object+per-field isolation.**

Related: [[or-object-fields-leak-secrets-to-any-user]],
a private note,
[[credential-broker-fleet-migration-2026-07-12]]
