---
name: a-write-without-a-session-is-refused-by-openregister-and-the-endpoint-still-answers-success
description: "Public webhooks, portals and background jobs that save to OpenRegister with no logged-in user are refused as Anonymous, and the endpoint still answers 200/202 or a misleading 401: measured across integriq, pipelinq and dossiq in Oct 2026."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

OpenRegister enforces RBAC against the session user. A request with no session (a `#[PublicPage]` webhook, a portal endpoint, a cron job, `occ`) is the Anonymous principal, so `saveObject()` throws `NotAuthorizedException` and an RBAC-on read of an admin-only object returns 0 rows. The callers swallowed that and answered success. Found live 2026-10-03 to 10-08:
- integriq DSO intake: a correctly signed DSO-LV push answered 202 and stored nothing (permit requests silently lost); the attachment job under cron changed nothing.
- integriq Open Formulieren and 11 other signed webhooks (Peppol, NotifyNL, OSO, UWLR, iWMO, StUF-ZKN, ROD...): the secret lives on an admin-only `source`, so the anonymous read found nothing and every delivery got 401 "invalid signature"; most also answered 200 when a write failed.
- pipelinq portal password reset: 200, no mail, login dead. dossiq: 17 background jobs and a listener wrote as Anonymous (sent counters never saved, so reminders would repeat nightly).

**How to detect:** unit tests pass because they mock the store. Prove it live on a throwaway: the same request logged out and, as a control, with an admin session. If only the admin one stores, this is the bug. Grep the log for `Anonymous' does not have permission`.

**Fix (Ruben's rule, ADR-099):** writes run as a configured service account (`setVolatileActiveUser()`, restored in `finally`, 503 and an admin notice when missing); only config/lookup reads may use `_rbac: false`. A refused save answers 503 so the sender retries (Digikoppeling treats 503 as recoverable, 4xx as final).

Related: [[grep-a-public-path-pr-for-rbac-false-writes-before-merging]] [[optout-and-service-account-programme]] [[or-empty-authorization-block-is-open-omission-closes]] [[the-instrument-answers-about-something-adjacent]]

Addendum (c16bbb9a, 2026-09-30, before ADR-099): learniq #1534 (`LtiAgsScorePollJob` saves GradeEntry with `_rbac:false, _multitenancy:false`; failed live "User 'Anonymous' does not have permission to 'read' ... 'GradeScale'") and #1542 (6 listeners, 10 writes to `_rbac:false`: AttendanceFlagCreationHandler, ApplicationConversionHandler, ItemAnalysisRecomputeHandler, SubjectChoiceEnrolmentBridge, SupportRequestSubmitHandler, WerkprocesGradeEmitHandler) conflict with ADR-099 service accounts and are migration candidates. Reusable method from #1542: per listener, compare the trigger's realistic actor with the target schema's authorization.create/update and switch only refused writes. Open for Ruben in #1542: dossier-review create excludes hr/compliance-officers/team-leads who submit the opening support request; admission has no authorization block (any user can `place`).
