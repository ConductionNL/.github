---
name: setup-wizard-replaces-the-shell
description: "A first-run setup wizard renders INSTEAD of the app shell, so every UI e2e spec times out on a nav selector while API specs pass — and the flag you reach for is not the one the code reads."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-16T17:32:23.954Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**CnAppRoot gates the shell behind a SETUP PHASE.** When setup is incomplete it
renders `CnSetupWizard` *instead of* `CnAppNav`, so `[data-testid="cn-nav"]` is
absent from the DOM entirely. Enabling a wizard by default (opencatalogi,
ADR-042) therefore reds every UI spec at once while every API-only spec keeps
passing — 86 failed / 21 passed, all with `element(s) not found`.

🔑 **The job log names only the selector. The Playwright REPORT names the cause**
— its per-failure `error-context.md` page snapshot carried
`dialog "Set up this app"` exactly where the nav should be. Download the
`playwright-report` artifact and read `data/*.md` before theorising; I burned a
long detour on the webpack bundle (all three chunks built, shipped, restored and
served fine).

🔴🔥🔥 **COMPLETION WAS COMPUTED FROM REAL STATE, NOT FROM THE OBVIOUS FLAG.**
My first fix set `onboarding_completed_version` and would have shipped changing
nothing. `SetupController::status()` reads

    $completed = ($registersWired && $scopeChosen && $catalogReady);

and **never consults that key** — it is only one of two ways to satisfy
`catalogReady`, while `default_catalog_scope` is a separate gate nothing sets
automatically. 🔑 **grep who READS the value, then assert on the thing the code
consults** (here `GET /api/setup/status` → `.completed`), not on the flag whose
name matches your intent. Same family as [[declared-config-enforced-nowhere]].

**The fix that worked**: drive the app's OWN contract in the CI seed — the same
calls the wizard makes (`POST /api/setup/config` with the scope, then
`POST /api/setup/action/create-first-catalog`) — and guard on `status().completed`.
Honest because the seed has already done that setup; teaching every spec to click
seven wizard steps would make each spec measure the wizard instead of its subject.

⚠️ **Reproduce locally by clearing the gates, not by clearing the flag.** With
`default_catalog_scope` + `onboarding_completed_version` deleted the browser gave
`cnNav: false`, headings `["Nextcloud", "Set up this app"]` — the CI symptom
exactly; after the two contract calls, `cnNav: true`. Run the NEGATIVE arm first:
a guard nobody has watched refuse is untested. Also make `unreadable` a DIFFERENT
value from `no` and fail both — see [[my-own-merge-guard-read-empty-as-pass]].

⚠️ A shared-dev reproduction can be invalid for reasons that are invisible: the
:8080 checkout sat on another branch whose `SETUP_VERSION` was 2 and whose
instance already had catalogs, so `status()` said `completed: true` and no wizard
appeared. **Check the deployed constant and the deployed manifest, not the ones
in your clone** — related: [[stale-node-modules-green-build-broken-app]].
