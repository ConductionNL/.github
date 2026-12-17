---
name: an-e2e-spec-that-depends-on-ambient-state
description: Four launchpad e2e specs were red for months because they needed a dashboard nothing seeds — they passed on a warm rig and failed on a cold one, and the failure never named the cause
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---

`tests/e2e/seed.sh` creates the `e2e-grantee` **user** and nothing else — no
dashboard. On a cold instance LaunchPad renders "No dashboards available" and
every control in the workspace shell is absent. The failures look like this:

```
expect(locator).toBeVisible() failed
Locator: locator('.launchpad-sidebar-toggle').first()
Error: element(s) not found
```

Four specs (`active-dashboard-resolution`, `add-widget-modal`,
`allow-personal-dashboards-flag`, `label-widget-content-edit`) had sat in
`testIgnore` with notes like "4 of 4 fail at 47s" — a recorded symptom with no
cause. They were depending on **a dashboard some EARLIER spec happened to
leave behind**.

🔑 **The tell: passes on a warm rig, fails on a cold one.** Any spec whose
result changes with the ORDER it runs in, or with how dirty the instance is,
is reading ambient state. The fix is to seed its own fixture in `beforeAll`,
not to re-run it and hope.

🔑 **ACTIVATION IS TWO MECHANISMS.** `POST /api/dashboard/{id}/activate` sets
the legacy id-based `is_active` column; `POST /api/dashboards/active` sets a
per-user **UUID preference**, and the shell resolves through THAT. Seeding
with only the first loads whichever dashboard a previous spec's preference
points at — measured.

⚠️ Corollary for local verification: **a dirty rig is not a valid oracle and
neither is a cold one that CI doesn't match.** I got opposite results from the
same spec on the same commit twice in one night. Reproduce CI's seed exactly,
or treat CI as the oracle.

Fixed by `tests/e2e/support/dashboardFixture.ts`; see
[[nextcloud-first-run-wizard-eats-e2e-keystrokes]] for the other half of the
same `testIgnore` block.
