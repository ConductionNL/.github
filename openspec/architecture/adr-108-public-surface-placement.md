# ADR-108: Public Surface Placement — Citizen-Facing Object Access Belongs to Portaliq

> **Renumbered ADR-081 → ADR-108 on 2026-08-26.** `ADR-081` was claimed by two
> documents at once. It stays with [Adopt Vue 3 across the fleet](adr-081-vue3-migration.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-081"; this document moved to the
> next free number. Existing citations reading "ADR-081" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status
Proposed

## Date
2026-08-14 (public-endpoint sweep, prompted by the pipelinq gate-7 work)

## Context

A sweep of `#[PublicPage]` across the 18 core apps found **157 public
endpoints in 14 apps**.

**That number was 223 in the first three drafts of this ADR, and 223 was
wrong.** `grep -c '#\[PublicPage\]'` counts every *occurrence of the string*,
including the many times an attribute is discussed in a docblock.
hermiq's `MetricsController` carries the comment *"Deliberately NOT
`#[PublicPage]`"* and was counted as a public endpoint. Line-anchoring the
pattern and pairing each match with the method that follows it gives the real
figure — a **30% overcount**, uniformly in the alarming direction.

Per-app (line-anchored, counted per method, against `origin/development`):

| app | public | app | public |
|---|---|---|---|
| openconnector | 29 | decidesk | 9 |
| doriath | 22 | launchpad | 5 |
| portaliq | 21 | docudesk | 4 |
| openregister | 19 | hermiq | 3 |
| pipelinq | 15 | scholiq | 3 |
| procest | 13 | softwarecatalog | 2 |
| shillinq | 11 | openbuild | 1 |
| | | opencatalogi / nldesign / larpingapp | 0 |

The corrected shape does not change any decision below — openconnector is
still by a wide margin the largest public surface, portaliq is still third,
and the protocol-versus-portal split is unaffected. It is recorded because a
security sweep that reports 40 endpoints where there are 29 will be re-run by
someone else, who will then have to work out which of us was wrong.

The instinct behind this ADR was "public means portaliq". The sweep says that
is **about half right**, and the half it gets wrong matters, because forcing
protocol endpoints through a portal would break them.

### What must NOT move (roughly 110 endpoints)

- **Standards endpoints with mandated URLs.** openconnector's `LtiController`
  (9) and `EudiWalletController` (8) publish `jwks`, `issuerMetadata`,
  `token`, `statusList`, `credential`. OIDC/LTI/OpenID4VCI require these at
  well-known paths on the issuer origin. A portal in front of them is a
  spec violation, not an indirection.
- **Inbound webhook receivers.** pipelinq (~21: sendgrid, ses, twilio,
  whatsapp, ZGW notifications, POS payment), shillinq (~10: deposit, payroll,
  payment-request, billing intake), procest (`DwangsomPaymentCallback`),
  scholiq (`PaymentTransaction`). The caller is a third-party system holding a
  provider-issued secret. There is no citizen and no session.
- **Server-to-server federation.** openregister's `FederationController` (7)
  and procest's `CaseFederationController` (4) implement scoped-bearer-token
  federated shares, mirroring Nextcloud's own model.
- **Health, metrics, and PWA assets.** ~11 health/metrics endpoints plus
  doriath's service worker, web manifest and discovery document.

### The one substantive exception found by reading, not by name

`doriath/SecretRequestFillController::fill(string $token, ?array
$encryptedFields)` takes **client-side-encrypted** fields. Doriath's public
flow is zero-knowledge: the server never holds plaintext. Routing that
through portaliq's generic object writer would either break the encryption
model or force portaliq to grow secrets-specific handling. Doriath's public
surface stays where it is.

This exception is recorded because it was nearly mis-filed. A name-based
triage put doriath's 30 endpoints in the "should move" column; one read of
the signature moved them out. **The rest of the classification below is
name-based and has not been read.** It is a work list, not a verdict.

### What portaliq already provides

Portaliq is not a proposed destination — the machinery exists today:

- `PortalObjectReader` / `PortalObjectWriter` — generic object read/write
- `PortalSchemaReader` — schema-driven form rendering
- `PortalFileReader` / `PortalFileWriter`, `SubmissionReceiptService`
- `PortalSessionService` + `OidcClientService` / `OidcStateStoreService` /
  `OidcClaimMapperService` — citizen authentication
- `ContributionController` exposing `object`, `collection`, `schema`,
  `create`, `update`, `catchAll`, `serve`, `servePath`, `uploadFile`,
  `downloadFile`
- `PortalOrganisationConfigService`, `PortalAuditHook`, `AuditTrailService`

An app that wants a public form does not need a controller. It needs a
register, a schema, and a portal configuration.

### Corroborating evidence: only four apps render a public page

Filtering the 157 for endpoints that return a `TemplateResponse` /
`PublicTemplateResponse` yields exactly four: `portaliq/PortalPageController::index`,
`doriath/PublicShellController::page`, and `launchpad/PageController::publicShare`.
The fleet's public surface is almost entirely JSON APIs. Where an app has
built a public *page*, it has built a second portal.

## Decision

1. **Citizen-facing object and form access is portaliq's responsibility.** An
   app that needs anonymous or citizen-authenticated CRUD over OpenRegister
   objects exposes a register + schema through portaliq rather than adding
   `#[PublicPage]` controllers of its own.

2. **Machine-to-machine surfaces stay in the owning app.** Protocol endpoints
   (OIDC, LTI, OpenID4VCI), webhook receivers, federation receivers, health,
   metrics and PWA assets are explicitly out of scope. They are public because
   the *caller* is not a browser, not because the caller is the public.

   **openconnector is the named, standing exception to this ADR.** It carries
   40 public endpoints — the largest public surface in the fleet, more than
   portaliq itself — and essentially none of them may move:

   | controller | n | why it cannot move |
   |---|---|---|
   | `LtiController` | 9 | LTI 1.3 / IMS Global: `jwks`, `login`, `launch`, `token`, `agsScore`, `nrpsMembership` are fetched by the *platform*, at URLs registered with it out-of-band |
   | `EudiWalletController` | 8 | OpenID4VCI: `issuerMetadata` and `jwks` are discovery documents the wallet resolves from the issuer identifier itself |
   | `UserController` | 4 | OAuth login/logout + CORS preflights |
   | 11 more | 19 | DSO, Peppol, StUF-ZKN, iWmo/iJw, Notificaties, payments, NotifyNL, OpenFormulieren — each a receiver for a named external standard |

   The governing principle: **when a specification, a registration, or a
   counterparty's configuration names the URL, the URL is not ours to move.**
   Fronting it with a portal breaks discovery, invalidates registrations, or
   silently drops callbacks — and the failure is on the counterparty's side,
   where we will not see it.

   openconnector is the integration layer. A large public surface is what that
   job *is*, not evidence of drift. It should not be counted against the ADR
   in future sweeps, and its endpoint count is not a metric to drive down.
   What openconnector does owe this ADR is ADR-082: it has 40 public endpoints
   and **no throttling of any kind**.

3. **Zero-knowledge flows stay in the owning app.** Where the server must not
   see plaintext, a generic object gateway is the wrong layer. Doriath is the
   current instance.

4. **Every public endpoint is throttled** — see ADR-082. This applies
   regardless of which side of the split an endpoint falls on.

### Migration candidates (name-based; verify before acting)

| app | controllers | why |
|---|---|---|
| softwarecatalog | `IntakeController` (2), `ReviewController` (3) | public submission + review = schema-driven forms |
| decidesk | `ParticipationController`, `ProjectionController`, `OriController` (4) | anonymous reaction + public state |
| shillinq | `ConfirmationApiController`, `WidgetApiController`, `BarcodeLookupController` | public booking lookups |
| pipelinq | `PortalDocumentController` | portal document fetch |
| opencatalogi | `SearchController` | public catalogue search |
| openbuild | `GeneratedDocumentController` | token-scoped document download |

openregister's own public endpoints (`Names`, `Vocabulary`, `Icon`,
`Manifest`) serve static reference data from the foundation layer and are
left alone pending a separate decision.

### VERIFIED 2026-08-14 — the name-based list was mostly wrong

🔑 **The table above says "verify before acting". Acting on it unverified
would have moved a standards-mandated API and an app's entire product.**

All 12 named controllers exist and are public — 21 public methods. Reading
them, **4 of 21 endpoints qualify**:

| candidate | verdict | why |
|---|---|---|
| softwarecatalog `IntakeController::submit` | ✅ **MIGRATE** | its own docblock: "Public, write-only anonymous registration intake" — a schema-driven anonymous form, exactly what portaliq implements |
| softwarecatalog `ReviewController::aggregate` | ✅ **MIGRATE** | public approved-only aggregate; `submit` is authenticated and stays |
| decidesk `ParticipationController::submitAnonymousReaction` | ✅ **MIGRATE** | anonymous submission. **1 of its 8 methods** — the other seven are staff workflow (transition, approve, reject, publish) and must not move |
| openbuild `GeneratedDocumentController::download` | ✅ **MIGRATE** | token-scoped document fetch, no app logic |
| decidesk `OriController` (4) | ❌ **EXCEPTION** | **ORI API 1.4** — standards-mandated JSON-LD at fixed URLs `/api/ori/v1/{resource}` (REQ-ORI-001..004). Same class as the openconnector exception: the URL is the contract |
| opencatalogi `SearchController` (1 public of 7) | ❌ **KEEP** | the public catalogue browse API — index/show/attachments/download/uses/used. This is opencatalogi's product, not a form. Moving it moves the app's reason to exist |
| shillinq `WidgetApiController::slots` | ❌ **KEEP** | calls `getAvailableSlots(serviceId, resourceId, date)` with ETag negotiation — booking-engine computation, not a schema query |
| shillinq `ConfirmationApiController` | ❌ **KEEP** | `confirm` / `resend` are appointment workflow with mail side effects |
| shillinq `BarcodeLookupController::lookup` | ❌ **KEEP** | barcode + unit-of-measure resolution is domain lookup |
| decidesk `ProjectionController::publicState` | ⚠️ **READ FURTHER** | a computed projection rather than raw schema; needs the same treatment docudesk's signing receiver got |
| pipelinq `PortalDocumentController` | ⚠️ **SPLIT** | `download(token)` is portaliq-able; `sign()` is legally meaningful and sits in the same unresolved class as docudesk's `PortalSigningReceiverController` |

**So the migration is roughly one fifth of what the name-based table implied,
and two of its six apps should not move anything at all.** The pattern in the
misses is consistent: a *name* cannot distinguish a generic anonymous form
from a standards API, a booking engine, or a product's core browse surface.
Only reading does. This is the same failure mode as grepping for the shape of
a guard — it finds the wrong set in both directions.

## Consequences

**Good.** Six apps can delete public controllers rather than maintain them.
Citizen authentication, audit trail, submission receipts and rate limiting
are implemented once. The blast radius of a public-surface bug shrinks to one
app. New apps get a public surface without writing security-sensitive code.

**Bad.** Portaliq becomes a single point of failure for citizen access across
the fleet, and a deploy dependency for apps that previously stood alone. Its
public surface (23 endpoints today) grows, which raises the value of ADR-082.

**Unresolved.** Whether docudesk's `PortalSigningReceiverController` belongs
here. Signing has legal-evidence requirements (intent, non-repudiation,
timestamping) that a generic object writer does not model, and it may be a
second legitimate exception alongside doriath. It needs a read, not a name.

## Related

- ADR-082 — throttling every public endpoint (the security half of this sweep)
- `feedback_public-forms-belong-to-portaliq-and-openregister`
