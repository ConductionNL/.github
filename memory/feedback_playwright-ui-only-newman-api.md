---
name: playwright-ui-only-newman-api
description: "Playwright e2e tests drive the UI through components; API contracts are tested by Newman, not Playwright"
metadata:
  node_type: memory
  type: feedback
  originSessionId: f801a21e-35d1-4e61-8b19-00af087c774e
  hub: hub_quality-coverage-and-tests
  visibility: public
---

Playwright e2e specs must exercise the app **through its UI components** (navigate, click, fill, assert on rendered DOM). They must NOT hit the API directly (`request.get`/`page.request`/`fetch` assertions on endpoint JSON) — **that is Newman's job** (the `tests/integration/*.postman_collection.json` collections).

**Why:** the layers are deliberately split — Newman owns the API/contract layer, Playwright owns the UI layer. A Playwright spec that asserts on an endpoint response is a misplaced Newman test and inflates the "UI is green" claim with coverage that doesn't actually exercise the UI. (Matches the gate-19 rule in [[gate19-e2e-coverage-rollout]]: "Playwright=UI-only, API=Newman, never @NoCSRFRequired-to-pass".)

**How to apply:**
- Using the API/occ for test SETUP / fixtures (seeding data before a UI test) is fine — it's not an assertion.
- A Playwright spec whose assertions are all `request.*`/`fetch` on endpoints (e.g. openbuild's `manifest-endpoint.spec.ts`) belongs in Newman; remove it from the Playwright suite (don't count it as UI green).
- When the UI is broken/unbuilt, the honest Playwright state is "UI specs blocked", NOT "green via API tests". Prove backend/API fixes via Newman, not via Playwright API specs.

**How I got this wrong (2026-06-04, openbuild):** I kept openbuild's pre-existing API-direct Playwright specs (manifest-endpoint, the bootstrap manifest assertion, openbuild-runtime's REQ-OBR-006c `request` tests) as the "23 passed green" while the real UI tests were quarantined on the broken SPA (#41). Correct picture: openbuild Playwright is fully UI-blocked on #41; the manifest endpoint is covered by Newman (which my getManifest fix also unblocks). pipelinq's rewritten suite is already UI-only (nav-click + rendered-DOM assertions) and compliant.

**⚠️ MOVING A TEST TO NEWMAN TAKES TWO WIRINGS, AND ONE OF THEM IS INVISIBLE (openregister, 2026-09-08).** Registering the collection in `tests/newman/run-all.sh` (`DOMAIN_ORDER` + `DOMAIN_COLLECTIONS`) is NOT enough to make it run in CI. `.github/workflows/api-test-coverage.yml` passes an explicit `COLLECTIONS:` subset — measured that day as `crud graphql relations auth-matrix error-matrix referential-integrity` — and anything outside that list executes nowhere, however carefully it is registered. `flow-engine`, `delegation`, `files` and `platform-annotations` were all registered and all unrun. The tell: the job log prints `━━━ Running domain: <name> ━━━` per collection, so **grep the CI log for your own domain name** rather than trusting a green "Newman API Test Suite". A collection qualifies for the default set when it seeds its own register/schema and needs no background worker; `flow-engine` is excluded because it needs the worker, not because it is broken.
