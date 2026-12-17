# ADR-060: Test Reality — Closing the Phantom-Green Gaps

## Status
Proposed

## Date
2026-07-07

## Context

The test/e2e lens of the 2026-07-07 fleet sweep confirmed the concern that
motivated it: green pipelines that don't prove the behaviour they claim. The
gaps fall into four mechanically-detectable shapes.

**1. Security-relevant controllers with zero tests.** Repeatedly, the most
consequential endpoints are the least covered:
- hermiq — 10 of 16 controllers untested, including `TenantOpsController`
  (audit export), `SkillMarketplaceController` (install/approve/publish),
  `MemoryController`.
- decidesk — eIDAS QES signing, proxy-vote delegation, governance-report,
  regulator-export have only direct-controller PHPUnit (no e2e); these are
  legally-consequential actions.
- openconnector — StUF PKIoverheid mTLS + WS-Security auth path: zero tests.
- docudesk — `PolicyController` (10 RBAC endpoints) + guards: zero tests.
- shillinq — `PaymentRequestWebhookController` (public, signature-gated): zero
  tests, while its structural twin `DepositWebhookController` has a 281-line
  suite.
- portaliq — 3 controllers, zero tests. pipelinq — `BerichtenboxAdminController`
  zero tests.

**2. Unit tests that bypass the middleware they're supposed to prove.** decidesk
and opencatalogi both have PHPUnit that instantiates the controller directly, so
`SecurityMiddleware`/router/auth never run — the admin-only or CSRF posture is
asserted nowhere as a real request. opencatalogi's Newman suite authenticates
every request as `admin/admin`, so no non-admin path is exercised at all.

**3. Blanket mocks that can't fail.** hermiq's `AnalyticsServiceTest` mocks the
mapper with `willReturn(...)` ignoring call arguments — structurally unable to
catch the unbounded-query bug in the code it "covers."

**4. "Implemented" / "DONE" that isn't.** larpingapp's `pdf-export` spec marks
six MUST rows `Implemented` for a download button + modal that **do not exist**
in `src/`. portaliq's `tasks.md` marks security tasks "DONE — LIVE-VERIFIED"
citing one-time manual probes with no regression test behind them. Several apps
carry a `check-l10n-parity.js` (or similar) that is built but never wired.

The existing gates catch annotation mismatches (`route-auth`, `semantic-auth`)
and scenario→test traceability (gate-19 `e2e-coverage`), but none catch the
*complete absence* of a real-request test on a security route, a mock that
ignores its arguments, or a `status: Implemented` claim whose named source file
is missing.

## Decision

### 1. Security routes require a real-request test
A controller method reachable by non-admins that performs a privileged or
state-changing action (auth, signing, publish/approve, delete, financial,
export, webhook) MUST have at least one test that exercises it through the real
router + middleware stack (Newman/API-direct against a running instance, or an
e2e), not only a direct controller instantiation. Diff-scoped per ADR-020: a PR
adding/altering such a method must add or update that test.

### 2. `status: Implemented` must resolve to real code
A spec requirement marked `Implemented`/`Status: done` whose "Key source files"
(or the symbols it names) do not exist in the repo is a gate failure. This is
the test-dimension complement to ADR-056's status-truth rule and closes the
larpingapp phantom-Implemented case mechanically.

### 3. Task language distinguishes "verified" from "tested"
"DONE" on a security/behaviour task means a regression test exists. Manual
one-time verification is recorded as "manually verified" and does NOT satisfy a
`[x]` on a security task without an accompanying automated test (extends the
gate-19 discipline; see `reference_gate19-live-verify-deploy-reality`).

### 4. Mocks of data-access assert their arguments
A PHPUnit mock of an OR mapper/service used to stand in for a query MUST assert
the call arguments (`with(...)`), not only the return value, so the test can
fail when the caller builds the wrong query. Blanket `willReturn` on a
data-access double is a review-blocking smell.

### Enforcement
- New/extended hydra gates: `security-route-has-realrequest-test` (diff-scoped),
  `status-implemented-file-exists` (complements ADR-056 phantom-reference and
  gate-16), and a reviewer-checklist item for argument-ignoring mocks (hard to
  fully mechanize; grep for `willReturn` on mapper doubles without a paired
  `with(` as a warn).
- Wire every already-built-but-unwired quality script (l10n parity, manifest
  validators) into CI — a one-time fleet sweep for "built but not invoked."

## Consequences

- Per-app remediation changes already written this sweep: hermiq
  `playwright-regression-coverage`, decidesk `security-flow-e2e-coverage`,
  openconnector `connector-adapter-e2e-traceability`, docudesk
  `docudesk-policy-controller-test-coverage`, shillinq
  `shillinq-payment-webhook-controller-test-coverage`, portaliq
  `portal-controller-http-test-coverage`, pipelinq
  `berichtenbox-admin-stats-pagination-and-tests`, hrmq
  `hrmq-test-coverage-baseline`, larpingapp `larpingapp-pdf-frontend-download-action`,
  scholiq `controller-test-coverage-security-critical`, planix
  `e2e-seed-fixtures-for-real-assertions`, launchpad
  `add-dashboard-sharing-e2e-coverage`, opencatalogi
  `e2e-verify-listings-admin-gates`, zaakafhandelapp
  `verify-opschorting-verlenging-e2e-assertions`.
- Decisions 1 and 4 raise the bar on the tests that matter most (security,
  data-access) without mandating blanket coverage everywhere.
- Decision 2 makes "Implemented" mean something a reviewer can trust, which is
  the recurring theme across ADR-056 and this ADR.
