---
name: credential-broker-fleet-migration-2026-07-12
description: "Fleet-wide migration of app-held secrets onto OpenRegister's credential broker — status, merged PRs, and the four classes that still cannot be brokered"
metadata:
  node_type: memory
  type: project
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  hub: hub_programmes
  visibility: public
---

Started 2026-07-12. Goal: no Conduction app holds a secret; every outbound call goes
through OpenRegister's **credential broker** (the thing the user calls "decidesk"), with
the token in the **Doriath** vault and injected server-side.

**Root cause of the sprawl:** `credential-providers.json` is runtime-immutable and listed
only github/gitlab/doffin, while `CredentialController::create()` rejects unknown
providers. Apps therefore *could not* comply — compliance was impossible, not neglected.
Fix the catalogue FIRST. See a private note.

## Merged — ALL THREE APP MIGRATIONS DONE
- **openregister #348/#351** — 12 fleet providers added (mollie, stripe, adyen(+test), ccv(+sandbox), kvk, twilio, messagebird, cmcom, openai, fireworks) + `POST /repos/*/pulls` for github; 4 security invariants (no DELETE, no root wildcard, host-locked HTTPS, single-header secret). Also fixed a tripwire that had been **red and ignored** while github silently gained repo-WRITE grants.
- **openregister #350** — the broker had **no UI at all** (`CnCredentials` existed but nothing mounted it). Now at `/settings/user/notifications`.
- **openbuild #156** — GitHub PAT custody **deleted**. Also fixed 2 pre-existing bugs found while live-verifying: the export returned `202` for a job **never recorded** (dialog never sent `applicationUuid`; `persistJob()` swallowed the failure).
- **pipelinq #387** — PSP keys deleted. `BrokerHttpTransport` implements the existing `HttpTransport` seam so **no adapter changed shape**. Live-proof: a real `GET api.mollie.com/v2/methods` returned Mollie's own `400 "Invalid Authorization header"` — i.e. host-lock resolved, allow-rule passed, **broker DID inject auth** (the test key was fake).
- **hermiq #43** — LLM keys deleted. They were **CLEARTEXT** in the `hermiq.llm` appconfig blob (worse than everyone else). `occ config:app:get hermiq llm` printed them verbatim.

## The three migration patterns (reuse these)
1. **Own HTTP seam** (pipelinq) → implement the app's existing transport interface with a broker-backed one; adapters untouched.
2. **Third-party lib** (hermiq/LLPhant+openai-php) → **PSR-18 client**. `OpenAI::factory()->withHttpClient($psr18)` + `OpenAIConfig::$client` — proxies every library call with **no fork, no vendor patch**.
3. **Raw cURL** (openbuild, hermiq/Fireworks) → replace with a `broker()` helper.

**Placeholder trick**: rather than rewrite N `if ($apiKey === '')` guards into a second code path that can drift, hand the adapters a labelled placeholder (`__managed_by_credential_broker__`); the broker transport strips the auth header built from it. **Add a tripwire**: the direct-cURL transport must REFUSE to send anything still carrying the placeholder.

**Rename the field.** A `$apiKey` that now holds a UUID is a bug waiting to happen (`ChatDriver::$apiKey` → `$credentialId`).

## NOT brokerable — filed as issues, need broker CAPABILITY work
- **or#357** — `injectAuth()` does ONE header. Cannot express: BRP (OAuth2 token *exchange*), procest (mTLS cert rides the TLS handshake), scholiq (a *sign* op — the key is never sent), softwarecatalog SMTP/ESP (Symfony Mailer DSN; SMTP isn't HTTP).
- **or#358** — self-hosted/arbitrary hosts can't be host-locked from an immutable file: OpenConnector Sources, xWiki, zaakafhandelapp ZGW, decidesk `ori`, custom Fireworks baseUrl. Needs per-install admin-approved provider registration.
- **or#359** — 2 broker weaknesses: `sessionBrokerRequest` takes `appId` from the **request body** (Guard 2 self-asserted); sessionless personal-scope vault read falls back to the system namespace (why every app must carry `actingUserId`/`requestedBy` explicitly on the cron path).
- **shillinq + scholiq OC token** — internal app-to-app; should not use bearer tokens at all.

**How to prove a migration:** create the credential through the UI, then sweep **every
text/json column of every table** for the plaintext — must be 0 — and confirm the
ciphertext row in `oc_doriath_secrets` (named for the credential UUID).
