---
name: credential-broker
description: "OpenRegister credential-broker capability — apps call external providers via OR without ever holding the secret; 3-spec chain, config head shipped"
metadata:
  node_type: memory
  type: project
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  hub: hub_programmes
  visibility: public
---

**Credential broker** = a foundational OpenRegister capability: a user gives a secret to OR *once*, and apps make constrained outbound calls to external providers (GitHub, GitLab, …) *through* OR without ever seeing the token. Unblocks Hermiq publish-to-GitHub ([[hermiq-nextcloud-hermes-port]]) and OpenBuild external-app discovery. Motivated by "apps shouldn't each store PATs."

**Spec:** `openregister/openspec/changes/credential-broker` (opsx spec-driven, valid). Designed 2026-07-05 via opsx-new → opsx-ff (Opus subagent). ADR-grounded: hydra ADR-005 (NC-native auth, per-object IDOR, IUserSession, static errors), ADR-001 (metadata→OR object; secret→NC vault, NOT an OR object), ADR-011 reuse.

**Signed-off design decisions:**
- **Constrained proxy** — app sends `{method, path, body}`; OR injects auth + calls the provider, but ONLY methods/path-prefixes the provider's `allowRules[]` permit.
- **Provider catalogue = runtime-immutable `lib/Settings/credential-providers.json`** (github/gitlab: host-locked baseUrl + authScheme `{secret}` template + allowRules), NOT register-seeded objects — the allow-rules are a security control that must not be widenable at runtime via any API (ADR-031 exception).
- **Signed per-app tokens** for app identity (D5) — the calling app is the verified subject of a signed token, never a body field; works in-process AND HTTP/cross-runtime.
- **Per-user ownership** — credential `owner` = the NC user; secret stored per-user in `ICredentialsManager` keyed by the credential UUID; managed from Personal settings.
- Metadata = a `credential` OR object `{name, provider, owner, allowedApps[], createdAt}`, NO secret property.
- Four ordered broker guards: owner IDOR → allowed-app → allow-rules → host-lock, THEN inject secret; secret never in a response/log/error.
- Shared `CnCredentials` nc-vue settings section (create/name/duplicate/allow-per-app), mounted between Notifications and Walkthrough.

**3-spec chain (ADR-032):** `credential-broker` (config head) → `credential-broker-service` (code) → `credential-broker-ui` (code).

**GOTCHA that reshaped the head:** OpenRegister does NOT self-import its own `*_register.json` at boot (register.d/README = ADR-037). OR is the *platform* other apps import *into*; for its OWN schemas OR uses PHP **Repair steps** (`lib/Repair/`, cf. `SeedAppVirtualSchemas`, runs on `occ upgrade`). So the register descriptor is INERT until a Repair-step import — which is CODE → moved to the service phase. The config head therefore ships only declarative descriptors.

**CONFIG HEAD SHIPPED (2026-07-05) — 2 PRs:**
- **OR PR #287** (→ development): `lib/Settings/credential_broker_register.json` (credential schema descriptor + 2 secret-less example objects, type:core) + `lib/Settings/credential-providers.json` (github/gitlab catalogue) + the full openspec change.
- **nc-vue PR #84** (→ beta): optional app-manifest `credentials[]` field (`{provider, reason, scopes}`) on both app-manifest.schema.json (1.6→1.7) + app-manifest-v2.schema.json (2.12→2.13); additive, back-compat. Compiled validators are gitignored (built via `npm run build:validators`).

**SERVICE PHASE BUILT + PR'd (2026-07-05) — OR PR #289 (stacked on #287):** `credential-broker-service`, implemented by an Opus subagent from design.md D3–D6, security-reviewed by main. Files under `lib/Service/Credential/` (CredentialStore + NextcloudVaultCredentialStore leaf, ProviderCatalogue, CredentialAppTokenService, CredentialBrokerService, 2 exceptions) + `lib/Controller/CredentialController.php` (6 endpoints, all #[NoAdminRequired]+owner IDOR; broker call takes appId ONLY from verified `X-Credential-Token`, cross-checked to URL cred) + `lib/Repair/ImportCredentialBrokerRegister.php` (registered in info.xml) + DI alias in Application.php + 6 routes. Signed tokens = HMAC-SHA256, `hash_equals` timing-safe, expiry, CSPRNG per-app secret system-scoped in vault. **TESTED:** 18 unit tests green (each guard→403, token forge/expiry, path-traversal, secret-never-in-output); phpcs/phpmd/psalm/phpstan clean; Hydra gates ✓; **real GitHub plumbing proven** (dummy token→401 "Bad credentials", no secret leak). **NOTE:** full deployed HTTP e2e DEFERRED — the live OR checkout is on `ci/composer-auth` heavy-WIP (memory: don't touch), so no occ-upgrade/clobber; unit + real-network + review substituted. ICredentialsManager IS in the OCP stubs (no stub needed). GOTCHA: OR clone local php=8.2 but deps need 8.3 → run strict tools per-component under docker php:8.3.

**UI PHASE BUILT + PR'd (2026-07-05) — nc-vue PR #86 (→ beta):** `CnCredentials` shared settings pane (`src/components/CnCredentials/`), built by an Opus subagent + reviewed by main. Three sections: apps-requesting-credentials (read-only from manifest `credentials[]`), your-credentials (list + delete-confirm + duplicate + allowed-apps multiselect saved via PUT w/ revert), add-credential (name + provider from `GET /api/credentials/providers` + WRITE-ONLY secret + allowedApps). Talks only to OR `/api/credentials`; secret sent on create/rotate, never read back; fails soft (404→empty+note); every NcSelect has inputLabel (WCAG). Props appId + appCredentials (host-agnostic). Mounted in `CnAppRoot` `#user-settings` slot BETWEEN CnNotificationPreferences and the walkthrough section (its own NcAppSettingsSection, fed `:app-id`+`:app-credentials="(manifest&&manifest.credentials)||[]"`; both are CnAppRoot props). Exported + documented (docs/components/cn-credentials.md). eslint+stylelint clean. Added `GET /api/credentials/providers` (id+title only) to the service controller for the picker (on PR #289).

**ALL 3 CHAIN PHASES CODED + PR'd:** config head (OR #287 + ncvue #84), service (OR #289), UI (ncvue #86).

**DEPLOYED E2E PASSED (2026-07-06):** wired into the live OR WIP checkout + ran the full deployed recipe. `occ upgrade` (via the dev-sync merge) fired the repair → **brokeredcredential schema (id 4354) + credential-broker register (id 2437) materialised cleanly** (no collision, existing id-1308 `credential` schema untouched). Recipe: register app 'hermiq' (64-char signing secret) → create credential (owner=admin, **secret absent from response**) → mint HMAC token → brokered `GET /repos/Conduction/openregister` reached GitHub, got real **401 "Bad credentials"** (dummy token = plumbing proven, **0 secret leak**). **All 7 guards deny 403**: disallowed-method, disallowed-path, path-traversal, forged-sig, expired-token, wrong-app (not in allowedApps), credentialId-cross-check (token bound to cred A used against cred B). Test creds deleted, 0 leftover. 18 unit tests still green after fixes.

**2 LIVE-E2E BUG-FIXES (committed to the PR branches):**
- **Schema slug collision** — a `credential` schema (id 1308) already exists globally (another app); OR resolves schemas by GLOBAL lower(slug) and would UNION-merge+corrupt it. Renamed slug `credential`→`brokeredcredential` in the register descriptor + broker `SCHEMA` const. Landed on **config-head (PR #287, commit 6ab44ae)**, merged forward into service.
- **Repair import path rejection** — `ConfigurationService::importFromFilePath` REJECTS absolute paths (ImportHandler guards paths starting with `/`), so the repair silently failed. Switched to `importFromApp(json_decode'd data)`. Landed on **service (PR #289, commit f8179eb)** with the SCHEMA const.

**REMAINING:** consuming-app wiring (Hermiq publishToHub→git-tap, OpenBuild discovery); retarget #289/#86 to development/beta bases after #287/#84 merge.

**Auth-storage context:** NC-native answer = `OCP\Security\ICredentialsManager` (encrypted per-user vault). Conduction's existing pattern for outbound auth = OpenConnector Sources (apikey/basic/authorizationHeader/OAuth via authenticationConfig; secrets stored in the register, NOT via ICredentialsManager). OR must NOT depend on OpenConnector (foundation direction), so the broker is OR-native on `IClientService`.
