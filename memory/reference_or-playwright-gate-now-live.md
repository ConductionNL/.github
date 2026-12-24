---
name: or-playwright-gate-now-live
description: "openregister's Playwright E2E job is enabled and GREEN as of 2026-08-02 — from a small tests/e2e/ci set, not the 58-spec root suite"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T20:19:46.800Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

**CORRECTS the older "shared E2E Tests (Playwright) NEVER succeeded" note.** As of
2026-08-02 the job is enabled for openregister and green: 6 specs, ~28s.

The reason it had never been enabled was structural, not broken tooling. The root
`playwright.config.ts` points `testDir` at all of `tests/e2e` — 58 spec files,
several of which write fixtures, shell out to `occ`, or capture documentation
screenshots. Enabling that wholesale is red on the first run, **and a gate that is
red on arrival is a gate nobody turns on.**

🔑 **The fix is a second config, not a fixed suite.** The shared workflow resolves
`<playwright-test-path>/playwright.config.ts` FIRST and only falls back to the
root one — so `playwright-test-path: tests/e2e/ci` selects a config whose
`testDir` is just that directory. The floor is green and it grows.

Enabled in `.github/workflows/code-quality.yml`:

```yaml
enable-playwright: true
playwright-test-path: tests/e2e/ci
```

🔑 CI exports `BASE_URL`, `ADMIN_USER`, `ADMIN_PASSWORD`, and runs a real NC on
`php -S`. `tests/e2e/base-url.ts` already accepts `BASE_URL` (the openconnector
`PLAYWRIGHT_BASE_URL`-only bug is fixed) and has NO localhost default, so a
suite run without it FAILS instead of silently hitting the shared dev container.

⚠️ **A fixture schema must list EVERY action it uses.** The first run failed with
"User … does not have permission to 'create' objects in schema" — a non-empty
`authorization` block fails closed for any action it does not list, and the
fixture listed only `read`. Not a bug; the rule working.

⚠️ Pre-existing CI noise, not fatal: `relation "oc_openregister_schema_cache"
does not exist` appears in the postgres log during the E2E job.

Related: [[shared-e2e-job-never-succeeded-and-irepairstep-rbac]] (the
note this supersedes), [[e2e-silently-targeted-shared-nextcloud-container]].
