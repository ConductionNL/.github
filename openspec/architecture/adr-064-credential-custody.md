# ADR-064: Secrets live in Doriath — apps store a `credentialRef`, never a secret

## Status
Proposed (2026-07-16)

> **Amended 2026-09-04** for the pipelinq marketing programme: decision #8
> adds an **OAuth2 token-set credential kind** that the broker refreshes and
> proxies, and a **connect flow with a relay callback**, so social networks
> and Google Search Console can be reached without a token ever landing on an
> OpenRegister object. Implemented by the openregister changes
> `credential-oauth2-token-set` and `credential-oauth2-connect-flow`.

> **Amended 2026-12-05**: decision #9 lets a credential **refer to a secret in
> an outside vault** (HashiCorp Vault, OpenBao) instead of holding it.
> Implemented by the openregister change `credential-outside-vault-reference`.

## Date
2026-07-16

## Context

openconnector#147 is a live, reproduced credential disclosure. A `source` object stored its `apikey` / `password` / `secret` / `jwt` in **plaintext on the OpenRegister object**, and `SourcesController` masked them only *on the way out of that controller*. Every other read path returned them in the clear — and several already exist:

- the Vue frontends, which read objects straight from `/apps/openregister/api/objects`;
- OR-derived MCP tools, which go `ObjectService → object` with no controller in the path;
- any direct object GET by UUID, which a relation reference leaks.

A non-admin `GET /api/objects/{register}/source/{id}` returned a plaintext apikey and password, HTTP 200 (reproduced 2026-07-13). The same shape existed on `consumer.authorizationConfiguration`, `event_subscription.protocolSettings.signingSecret`, `rule` (an `authorization`-typed rule carries a live bearer token), `lti_platform`/`lti_tool` (`signingKeys`), and the EUDI schemas.

The lesson is not "add another mask". It is that **controller-side redaction cannot hold the moment a second read path exists**, and in this fleet a second read path always exists — OR's generic object API is a design goal, not an accident. The repo's own `CallService::buildResponseData()` already had the right instinct ("never persist live secrets to the CallLog") by redacting **at write time**, which is why `call_log` was safe on every read path and `source` was not.

So safety must be a property of the **stored object**, not of the code path used to read it. The only way to get that unconditionally is for the secret to not be on the object at all.

### What already exists (verified at HEAD, 2026-07-16)

The machinery is built and live; what was missing is the *rule*.

- **OpenRegister owns the broker.** `lib/Service/Credential/CredentialBrokerService.php` — `REGISTER = 'credential-broker'`, `SCHEMA = 'brokeredcredential'`. A credential's **metadata** (name, provider, owner, allowedApps) is an ordinary OR object; the **secret** is not, and never is.
- **The secret lives behind a leaf seam.** `CredentialStore` (interface) — `put()` / `get()` / `delete()`, keyed by the credential object's UUID. Its docblock is already categorical: the secret "MUST NEVER be logged, persisted to an OR object, exported, or returned in any API response."
- **Doriath is the custody leaf.** `CredentialStoreResolver` prefers `DoriathCredentialStore` when Doriath is enabled and all of `OCA\Doriath\Service\{ApplicationService,SecretService,EncryptService,DecryptService}` exist; it falls back to `NextcloudVaultCredentialStore` otherwise. `DoriathCredentialStore::put()` upserts via `SecretService::createByApplication(['name' => $uuid, 'key' => $ciphertext], $applicationId)`.
- **Two consumption modes, deliberately distinct.**
  - *Host-locked proxy* — `CredentialBrokerService::request()`. The secret **never leaves OR**; OR makes the call. Requires `baseUrl` + `allowRules`. Zero-knowledge for the consuming app.
  - *App-side injection* — `CredentialBrokerService::resolveInjectable()`. The secret **does** enter the trusted in-process app. Reachable only for providers marked `inject_only: true` (the five `generic-*` entries in `lib/Settings/credential-providers.json`, which carry no `baseUrl`/`allowRules`, so `request()` refuses to proxy them). This exists because arbitrary/self-hosted hosts cannot be proxied.
- **openconnector already consumes it on the real call path.** `BrokeredCallService` is wired into `CallService::call()` (Phase 7b/7c) — not an orphan. A `{credentialRef: {...}}` placeholder nested under `configuration.authentication` is hydrated by `resolveInjectableSecret()`; a top-level `authentication.credentialRef` dispatches the whole call through the proxy. The two are mutually exclusive by construction.

### The boundary this ADR must reconcile

Fleet memory records **"MDM trust = OpenRegister, NOT Doriath"** (openregister#356, pipelinq#388). Read carelessly, that reads as "Doriath is not trusted, so credentials belong in OR" — the opposite of this ADR.

It is not a contradiction, because the two statements are about **different axes**:

| Axis | Question | Owner |
|---|---|---|
| **Master-data trust** | Which system is *authoritative* for a business record, and which wins on survivorship? | **OpenRegister** — Doriath is not an MDM source of truth |
| **Secret custody** | Which system *holds the secret bytes* at rest? | **Doriath** — OR must not hold them |

OR remains the **authority plane**: it owns the credential's identity, its metadata object, the provider catalogue, and every authorization decision (`resolveInjectable()`'s Guard 1 owner/membership check, Guard 2 `assertAppAllowed`). Doriath is a **custody leaf** behind `CredentialStore` — it stores ciphertext keyed by an OR UUID and answers nothing about who may have it. Neither system's remit moves.

## Decision

### 1. No app schema may store a secret

A secret MUST NOT appear as a property value on any OR object. An app that needs one stores a **`credentialRef`** — an identifier resolved at call time through the broker.

This is a hard rule, not a default. "Encrypted at rest in the object" does not satisfy it (`x-openregister-encrypted` protects the column, not the render path). "Redacted in the controller" does not satisfy it — that is precisely the defect this ADR closes.

### 2. OpenRegister is the broker; Doriath is the custody leaf

- OR owns the credential object (`credential-broker` register, `brokeredcredential` schema), the provider catalogue, and all authorization.
- Doriath holds the secret, reached only via `CredentialStore`.
- Apps MUST NOT build their own broker (openconnector#151), MUST NOT call Doriath directly, and MUST NOT read `CredentialStore`. The only sanctioned surfaces are `CredentialBrokerService::request()`, `::resolveInjectable()`, and `::mint()`.
- The `NextcloudVaultCredentialStore` fallback stays, so an install without Doriath still functions. It is a **degradation, not an alternative**: Doriath is the intended custody leaf, and the resolver MUST log which leaf served.

### 3. Prefer the proxy; injection is the documented exception

Use `request()` (host-locked proxy) whenever the upstream has a stable `baseUrl` — the secret then never leaves OR, which is the strongest posture available.

Use `resolveInjectable()` only for arbitrary/self-hosted hosts that cannot be proxied, and only via an `inject_only: true` provider. The trade-off is explicit and accepted: the secret enters the trusted in-process app, so this is not zero-knowledge — but the secret still lives in Doriath and the app's schema still holds only a `credentialRef`. That is strictly better than plaintext-on-the-object, which is what it replaces.

### 4. Infrastructure credentials use `organisation` scope

A credential backing a `source`, `consumer`, or any other piece of infrastructure is **not personal**. It MUST be minted with `organisation` scope, which stores it under a reserved system identity so no individual user owns a shared secret.

`personal` scope is for credentials that genuinely belong to one user. Minting infrastructure credentials as `personal` couples an integration's lifetime to an employee's account and breaks sessionless/background resolution, whose acting user is pinned to the credential owner.

### 5. `credentialRef` is a declared schema field, not a convention

Any schema that references a credential MUST declare `credentialRef` as a real property with the shape the runtime actually accepts. A ref that lives only in an untyped `object`'s prose description is undeclared, unvalidated, and unadvertised — the runtime honours it while the schema denies it exists, and nothing stops an object carrying both a ref *and* an embedded secret.

### 6. Legacy secret fields are removed, not deprecated

Where inline secret fields exist today, the sequence is:

1. mark them `writeOnly: true` and gate the schema with an admin-only `authorization` block — this stops the disclosure immediately;
2. migrate every stored value into the broker, per-object, and **only null an inline value once its mint verifiably succeeded** — a partial failure must leave that object working, not bricked;
3. **remove the properties from the schema.**

Stopping at step 1 leaves the plaintext at rest and the leak one `_rbac: false` call path away. Stopping at step 2 leaves a field that will be repopulated by the next well-meaning integration.

### 7. Enforcement

- `writeOnly: true` is the fleet's marker for "a client may send this, the server never returns it". It is a **hard render-boundary rule** — OR strips it unconditionally on the render path, including for admins and including the `@self.relations` mirror (openregister#389, #429). It is the correct interim guard and the correct permanent guard for any write-only field.
- A schema-level `authorization` block is required on any schema that has ever carried a secret. Absent one, OR's default is "readable by any authenticated user" — which is exactly how openconnector#147 happened on `consumer`.
- A hydra gate SHOULD fail any register JSON that declares a property named `apikey`/`password`/`secret`/`jwt`/`token`/`signingSecret`/`clientSecret` (or similar) without `writeOnly: true`, and any such property that is not accompanied by a migration to a `credentialRef`.

### 8. OAuth2 token sets are a credential kind, refreshed by the broker (amendment 2026-09-04)

The broker as first shipped injects one static secret into one header and, as its own catalogue comment records, "cannot do a token exchange". Social networks (LinkedIn, Meta Graph, X, Bluesky, Mastodon) and Google APIs issue short-lived access tokens with refresh tokens per connected account. Storing those on a `source` or an app object would recreate openconnector#147 with a token that also rotates.

- **The secret payload of an `oauth2-token-set` credential** is the whole token set: access token, refresh token, expiry, token type, scopes, the provider account identity and the raw token response. It lives in the custody leaf like any other secret. The `brokeredcredential` object carries only non-secret metadata: provider, scopes, account handle, expiry, and a `status` of `pending`, `active`, `expired`, `relink_needed` or `disabled`.
- **The broker refreshes.** `request()` refreshes when the expiry margin has passed, under a per-credential lock, and writes the rotated set atomically. A daily job refreshes every `active` set whose expiry is near. A refresh that fails with `invalid_grant` flips the status to `relink_needed`, notifies the owner, and makes `request()` fail closed. Re-authorisation overrides the same credential id so every `credentialRef` pointing at it keeps working.
- **The connect flow is a broker endpoint**, not an app endpoint: an authenticated start that returns the authorization URL with PKCE and a signed short-lived `state`; a public, throttled callback that verifies `state`, exchanges the code and mints the credential. Because every network except Bluesky keeps an exact-match allow-list of callback URIs, a Conduction-owned developer app needs a **relay**: one registered callback that reads the receiving instance from `state` and forwards the code without exchanging it. A tenant may bring its own client id, in which case its own callback is registered and no relay is used. Bluesky serves its own client metadata and needs no relay; Mastodon registers an app per instance at connect time.
- **Scope follows decision #4.** A person's own account is `personal`; a company page or an organisation's Search Console property is `organisation`.
- **Consuming apps never see the token.** They call `request()` with the `credentialRef`; `resolveInjectable()` is not offered for this kind.

### 9. A credential may refer to a secret in an outside vault (amendment 2026-12-05)

Some organisations already keep their secrets in their own vault and will not copy them into Nextcloud. Swapping the instance's custody leaf for that vault would move every secret, including the OAuth2 token sets of decision #8 that the broker refreshes and writes. So a single credential declares where its secret lives instead.

- **A reference, not a second custody leaf.** A credential may declare `custody: "outside"` with a `vaultRef` of `{ connection, path, key }`. It holds no secret of its own; without that declaration the secret is in the custody leaf, as before.
- **The vault connection is an ordinary credential.** It is a `brokeredcredential` of kind `outside-vault`, scope `organisation` (decision #4): the vault's base URL, the auth method (token or AppRole) and the vault's own secret, minted into the custody leaf. There is no bootstrap secret outside the broker.
- **The broker reads on use.** `request()`, `resolveInjectable()` and the proxy read the secret from the vault (KV v2) when it is needed and keep it for that one request only, never in the custody leaf, the database, a log or a response. A failed read reports the vault's status, not the target's. Authorization runs first, exactly as for a held credential: an app a held credential would refuse cannot make the broker read an outside one.
- **The broker stays the only door** (decision #2). Apps keep storing a `credentialRef` and never call the vault, Doriath or the NC vault themselves. The custody leaf stays Doriath for every secret the instance holds.

## Consequences

**Positive**

- The disclosure closes structurally: a secret that is not on the object cannot leak from any read path, present or future. Safety stops depending on which code path reads.
- One credential story fleet-wide. Apps that need a secret learn one API and inherit rotation, audit, and authorization from OR + Doriath.
- MCP can expose `source` and `consumer` reads to agents, which openconnector#147 made impossible.
- Controller-side masking becomes dead weight and can be deleted rather than maintained per-endpoint.

**Negative / costs**

- **Migrating live credentials is irreversible.** The migration rewrites real secrets; a mistake is not a rollback, it is an outage. Per-object isolation and "never null before a verified mint" are mandatory, not stylistic.
- `resolveInjectable()` is not zero-knowledge. We accept a real weakening versus the proxy in exchange for supporting arbitrary hosts, and we accept it *explicitly* rather than by drifting into it.
- An install without Doriath silently degrades to the NC vault. Acceptable, but it must be visible in logs — otherwise "secrets are in Doriath" becomes a claim we cannot substantiate.
- Owner/scope is now load-bearing. A credential minted with the wrong scope resolves for nobody at call time, and the failure surfaces at integration-run time, not at mint time.

**Neutral**

- Existing `x-openregister-encrypted` keeps its job (column-level encryption for ordinary sensitive data). It is orthogonal: it protects data at rest in the column, this ADR keeps secrets out of the object entirely.

## Related

- **Amendment (decision #9):** openregister change `credential-outside-vault-reference` (design D-1 to D-5).
- **Amendment (decision #8):** openregister changes `credential-oauth2-token-set` and `credential-oauth2-connect-flow`; the requesting design is pipelinq `docs/Technical/marketing-architecture.md` (section "How a tenant connects an account").

- Supersedes the per-app "plaintext per ADR-007" convention in openconnector's register (which was wrong twice: ADR-007 is i18n, and plaintext-readable was the leak).
- openconnector#147 (the disclosure), openconnector#151 (source credentials → Doriath, do not build a local broker).
- openregister#380 / #385 / #386 (property-level read RBAC), #389 (writeOnly is unconditional on the render path), #429 (writeOnly also strips the `@self.relations` mirror).
- [ADR-022](adr-022-apps-consume-or-abstractions.md) — apps consume OR abstractions rather than re-implementing them.
- [ADR-031](adr-031-schema-declarative-business-logic.md) — behaviour is declared in the schema register.
- [ADR-063](adr-063-mcp-platform-abstraction.md) — the MCP surface whose read exposure this unblocks.
