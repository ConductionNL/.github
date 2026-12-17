# ADR-054: Public Surface Hardening — Rate Limits, CSRF on Writes, Webhook Secrets, Token Signing

## Status
Proposed

## Date
2026-07-07

## Context

The 2026-07-07 fleet review (23 apps) found a cluster of independent findings
that share one root cause: the fleet has no policy for endpoints reachable
without a normal authenticated NC session — public pages, token links,
webhooks, callbacks, and externally-facing bearer APIs. Each app invents its
own posture, and the misses are systematic:

- **doriath**: 8 `#[PublicPage]` endpoints across 5 controllers (including the
  application token exchange — the highest-value brute-force target in the
  fleet) carry no `#[AnonRateLimit]`/`#[UserRateLimit]`, while 5 other apps
  (decidesk, launchpad, openbuild, softwarecatalog) already adopted the
  attributes ad hoc.
- **openbuild**: `ExportsController::submit()` is a state-changing POST that
  accepts a GitHub PAT in the body, yet carries `#[NoCSRFRequired]` for no
  reason (its only caller posts via `@nextcloud/axios` with a requesttoken).
- **procest**: `DwangsomPaymentCallbackController::validateSignature()`
  returns `true` when the `dwangsom_callback_secret` app-config is empty — and
  no code path or admin UI anywhere in the repo can set that key, so the
  public financial webhook is permanently unauthenticated in every real
  deployment (fail-open by default).
- **portaliq**: external bearer tokens fall back to being signed with
  Nextcloud's shared instance `secret` when no dedicated `jwt_signing_secret`
  is configured (the default state on every fresh install); `logout()` is a
  no-op and `jti` is never checked against a revocation store, so a leaked
  token stays valid for its full 2h TTL; the portal page sets
  `addAllowedFrameAncestorDomain('*')`.
- **nldesign**: `#[PublicPage]` on `/api/metrics`, contradicting ADR-006's
  admin-auth requirement — a posture the sibling apps (pipelinq, docudesk) get
  right only by convention.

Existing gates cover adjacent shapes (`hydra-gate-csrf-cochange` guards the
*removal* of `NoCSRFRequired`; `hydra-gate-security-config-fail-mode` guards
empty security config values) but none of the five rules below.

## Decision

### Rule 1 — Rate limits on every public/token endpoint
Every controller method with `#[PublicPage]`, and every endpoint whose
authentication is a bearer/link token rather than the NC session, MUST carry
`#[AnonRateLimit]` (or `#[UserRateLimit]` where a session exists). Domain-level
lockout counters do not substitute — they are complementary.

### Rule 2 — No `NoCSRFRequired` on state-changing methods
`#[NoCSRFRequired]` is forbidden on POST/PUT/PATCH/DELETE-routed methods. The
one recognized exemption is browser-navigation downloads (GET returning a file
response), which MUST be annotated with a reason comment. Webhooks/callbacks
that genuinely cannot send a token MUST be `#[PublicPage]` + signature-verified
(Rule 3) instead of session-scoped-minus-CSRF.

### Rule 3 — Webhook/callback signatures fail closed and are configurable
Inbound webhook signature validation MUST fail closed when the shared secret
is unconfigured, and the secret MUST actually be settable (admin settings
field or setup step) in the same change that introduces the endpoint. A
validation path that returns `true` on missing config is a gate failure
(extends `hydra-gate-security-config-fail-mode` from "warn on silent empty
default" to "hard-fail on fail-open verify").

### Rule 4 — Dedicated signing secrets; revocable external sessions
Tokens minted for external/portal consumption MUST be signed with a dedicated,
generated-on-first-use secret — never Nextcloud's instance `secret` or any
other shared credential. Bearer sessions handed to external users MUST be
revocable: persist a session/jti record, check it on verify, and make logout
actually revoke. Frame-ancestor policy on portal pages MUST be an explicit
configured origin list, never `*`.

### Rule 5 — Observability endpoints are admin-only (reaffirms ADR-006)
`/api/metrics` and health-detail endpoints get NO `#[PublicPage]` /
`#[NoAdminRequired]` — SecurityMiddleware's admin-only default is the
contract. A minimal liveness ping MAY be public if it returns no version or
config data.

### Enforcement
New mechanical gates (numbered into `run-hydra-gates.sh` on implementation):
- `public-endpoint-rate-limit`: `#[PublicPage]` without `#[AnonRateLimit]`/
  `#[UserRateLimit]` on the same method → fail (diff-scoped per ADR-020).
- `csrf-on-writes`: `#[NoCSRFRequired]` on a method routed as
  POST/PUT/PATCH/DELETE without a reason-bearing exemption comment → fail.
- `metrics-auth`: `#[PublicPage]`/`#[NoAdminRequired]` on any method routed
  under `/api/metrics` → fail.
- Rule 3/4 checks fold into the existing security-config-fail-mode gate and
  reviewer checklists.

## Consequences

- Per-app remediation changes already exist from this review round: doriath
  `public-endpoint-rate-limits`, openbuild `openbuild-export-csrf-hardening`,
  procest `enforce-dwangsom-callback-signature`, portaliq
  `portal-auth-edge-session-hardening`, nldesign `metrics-endpoint-admin-auth`.
- The eHerkenning/DigiD broker work (openconnector#99) and any future external
  portal (shillinq, decidesk-citizen, scholiq-parent) inherit Rule 4 instead of
  re-deciding the auth-edge shape.
- Apps gain a small annotation burden on public endpoints; the exemption
  syntax keeps legitimate download/webhook shapes expressible.
