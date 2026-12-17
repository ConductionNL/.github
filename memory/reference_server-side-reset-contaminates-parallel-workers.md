---
name: server-side-reset-contaminates-parallel-workers
description: "An e2e spec that resets SERVER-side state gates the shell for every parallel worker on a shared backend — the failures land in OTHER spec files, and fixing the spec's own bugs widens the window"
metadata:
  node_type: memory
  type: reference
  originSessionId: 29f93596-af13-4f74-9c72-47b315316fa2
  modified: 2026-08-20T05:48:39.908Z
  hub: hub_build-deps-e2e
  visibility: public
---

# A server-side reset in one spec fails OTHER specs (2026-08-20, shillinq)

Development's E2E job was red for 3+ consecutive commits. The failing set: 5 failed / 261 passed — but only ONE failure was in the spec that caused it.

**Mechanism.** `setup-wizard-english.spec.ts` must reproduce the first-run wizard, and `SetupController::status()` gates on SERVER-side app-config, not browser state. So its `beforeAll` runs `occ config:app:delete` on the setup keys. Playwright runs spec FILES in parallel (`workers: 4`) against ONE shared Nextcloud. For the whole window between that reset and the `afterAll` restore, **every other worker's shillinq renders the blocking "Set up this app" dialog instead of its page** — so `provincies-bbv-variant` and `belastingen` specs fail with "index surface did not render", in files whose code nobody touched.

🔑 **A fresh browser context does NOT isolate server state.** Per-worker isolation is a client-side promise only.

**Why it reads as flake and gets dismissed:** the victim set VARIES run to run (2+2 one run, 3+5 another, identical code) because it's a race window, not a deterministic failure. That variance is the tell it was misdiagnosed as "environmental" three times, including by me.

🔑 **Diagnostic:** correlate failure TIMESTAMPS across spec files. Victims cluster in the same ~30s window as the resetting spec's execution.

⚠️ **The cruel part: fixing the resetting spec's own bugs makes it WORSE.** The spec had 6 chained defects and fail-fast in ~10s. Fixing them made it walk all 7 steps incl. two real run-actions — a much LONGER contamination window. A green spec can be a redder suite.

**Fix = isolation, not the spec's assertions:** a dedicated Playwright project with its own `testMatch` + the default project's `testIgnore`, `workers: 1`, ordered so it cannot run concurrently (or its own CI job). Property to state explicitly: *while this spec's beforeAll→afterAll window is open, no other spec executes against the same backend.* Also verify `afterAll` restores even when the walk fails mid-way — otherwise a failure leaves the instance un-set-up and contaminates by another route.

Related: [[a-first-open-modal-covers-the-canvas-in-every-ci-run]], [[deferred-register-import-invalidates-every-e2e]], [[local-e2e-failures-were-my-own-throttle]].
