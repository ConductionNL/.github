---
name: pipelinq-manifest-e2e-and-openbuild-dupreg
description: pipelinq manifest-shell e2e rewrite rules + openbuild duplicate-register 500 fix + e2e login fragility
metadata:
  node_type: memory
  type: reference
  originSessionId: f801a21e-35d1-4e61-8b19-00af087c774e
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

**pipelinq UI e2e (manifest-driven shell, issue #392)** — rewritten 2026-06-04, `tests/e2e/{navigation,dashboard,pages,smoke}.spec.ts` + `helpers/nav.ts`:
- A full-page `goto('/apps/pipelinq/<route>')` RESETS the SPA to the Dashboard. Reach sub-views by CLICKING the in-app nav link `a[href="/apps/pipelinq/<route>"]` (client-side routing). The old skipped tests broke only because they used `goto`.
- Shared-list-component bug: visiting 2+ list views in one session collapses every "Add <Entity>" button/"Create <Entity>" modal to "Add Client"/"Create Client". Work around it by reloading to app-root before each entity test (the `openView()` helper does `goto(APP_ROOT)` then nav-click).
- Create forms are MODALS titled "Create <Entity>" with a "Create" submit that starts DISABLED until required fields filled; list views have Cards/Table radios + "Add <Entity>". Reporting h2 = "Reporting Dashboard". Kennisbank widgets render "Widget not available" (no create UI).
- Use `goto(..., {waitUntil:'domcontentloaded'})` + 60s nav timeout: dashboard widgets XHR spin on "Loading…" forever so `load` never settles on the slow dev instance.

**openbuild duplicate-register 500** — `AppNavigationService: Did not expect more than one result ... openregister_registers WHERE uuid=:x OR slug='openbuild'`. Env churn (container restart → app upgrade → repair step) created a SECOND `oc_openregister_registers` row with slug `openbuild` (the empty dup; the real one had the data + magic tables `oc_openregister_table_<id>_<schema>`). App config `register=openbuild` resolves by SLUG so two rows = 500 on every openbuild API. Fix: identify the empty dup (0 rows in all its magic tables, newer `created`), DROP its `oc_openregister_table_<dupid>_*` tables + DELETE the register row, `apcu_clear_cache` + `apache2ctl graceful`. See [[or-app-register-config-and-magic-tables]].

**e2e login fragility on slow NC**: the themed Nextcloud submit button's `.click()` is often swallowed (no navigation) → globalSetup times out → whole suite runs UNAUTHENTICATED → mass failure. Fix the app's `tests/e2e/global-setup.ts` to submit via `form.requestSubmit()/submit()` (fallback to button click) and bump `waitForURL` to 45s. openbuild had this (20s, button-click) and failed; launchpad/pipelinq wait for `#header` 45s and pass.

**openbuild e2e fixture drift**: the suite expects a seeded `hello-world` virtual app, but openbuild's repair steps now seed templates + demo apps (no `SeedHelloWorld` step) → bootstrap/builder-host/manifest/applicationCard tests fail on missing fixture. Gate-19 coverage is still 100%; the failures are fixture drift, not code regressions.
