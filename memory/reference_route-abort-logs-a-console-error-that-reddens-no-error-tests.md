---
name: route-abort-logs-a-console-error-that-reddens-no-error-tests
description: "Playwright `route.abort()` makes the browser log `Failed to load resource: net::ERR_FAILED`, so a spec asserting no console errors fails; conduction-website development went red until the analytics stub used `route.fulfill({status: 204})`."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752.md
  visibility: public
---

Around 2026-09-22: conduction-website #227 ("the suite must not post page views to the live collector") added `route.abort()` on the traffic collector. `space-invaders.spec.js` asserts a page produces no console errors, and the aborted beacon logged one, so it failed 3 of 3 attempts and `development` stayed red, blocking every deploy behind it.

Proven directly: `abort()` gave exactly one console error with the CI log's string; `fulfill({status: 204})` gave none. The fix keeps #227's intent (nothing reaches the collector) and answers with the 204 the real endpoint returns. It did not reproduce locally because the beacon only fires when the Portaliq traffic endpoint is configured, which CI has and a local build does not.

**How to apply:** to block a third-party or analytics request in e2e, fulfill it with the status the real endpoint returns; reserve `abort()` for tests that assert the failure path. When a failure only happens in CI, check which env-gated client code CI enables.

Related: [[the-unfixed-spec-passed-locally-39-of-39-too]]
