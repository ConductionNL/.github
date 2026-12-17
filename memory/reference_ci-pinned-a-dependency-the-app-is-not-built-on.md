---
name: ci-pinned-a-dependency-the-app-is-not-built-on
description: "hrmq's CI cloned openregister at ref main while the app is developed against a checkout 3644 commits ahead — CI reported the resulting 403 as an application bug for weeks"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T00:42:21.905Z
  hub: hub_ci-stale-world
  visibility: public
---

hrmq's Dashboard e2e failed on six 403s. The seed proved every input correct:
pointer read back as `E2E-ADM-001`, access row present with `userId=admin`
`role=hr` for that exact administration. The identical fixture returned **200**
locally.

Cause: `.github/workflows/code-quality.yml` pinned
`additional-apps: [{repo: ConductionNL/openregister, ref: "main"}]`. Measured:
the openregister checkout the app is actually developed against is **3644
commits ahead of origin/main**, including **98 commits on
`lib/Service/ObjectService.php`** — the file
`AdministrationService::loadAll()` calls to resolve AdministrationAccess rows.

That call sits inside `catch (\Throwable) { return []; }`, so against `main` the
load yields nothing, the role resolves to null, and
`AnalyticsController::authorizeCaller()` answers 403. CI was testing the app
against a foundation it is not built on, and reporting the difference as an
application defect.

**hrmq was the ONLY app pinning `main`** — docudesk, opencatalogi,
openconnector, hermiq and softwarecatalog all pin `development`. The pin's own
comment admitted it was temporary ("this is hrmq's first CI run ever").

🔑 **When CI fails and local passes with the same fixture, diff the DEPENDENCY
REFS before the application code.** `grep -h "ConductionNL/openregister" */.github/workflows/*.yml`
across siblings takes seconds and would have found this immediately.

🔑 **A swallowed Throwable in an auth path makes "could not load" look exactly
like "no access".** `loadAll()` logs its reason to nextcloud.log and nowhere
else, so the seed now dumps that log tail when its guard probe is refused.

🔑 **Seeding is not proving.** The seed created both objects and set the pointer
— three green lines — while the only question that matters (does the guard
actually open?) went unasked. It now probes the real endpoint and, on refusal,
prints the rows the caller can see with their userId/administrationId/role.

Related: [[a-stub-never-fires-when-the-real-class-is-cloned]],
[[gates-that-lie-about-their-own-subject]], [[patterns]].
