---
name: three-verifier-traps-that-fail-for-reasons-that-are-not-the-code
description: "composer check:strict exits 1 on composer's own 300s timeout, hydra-gates picks origin/HEAD=main as its base, and a drift test compares against a stale sibling checkout — three red verdicts that are not about your code"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-11T08:35:34.833Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Three ways a local verifier went RED on dossiq for reasons that had nothing to do with the change under test. All three cost an agent time on 2026-09-11.

**1. `composer check:strict` exits 1 on composer's own process timeout.** It hits composer's default 300s limit partway through psalm and reports failure. Run it as `COMPOSER_PROCESS_TIMEOUT=0 composer check:strict` to get a real verdict. The tell: the failure lands mid-psalm with no finding attached.

**2. `hydra-gates` auto-detects its delta base as `origin/HEAD`, which is `main`.** On a repo whose working branch is `development`, that makes the diff enormous and reports failures from other people's merged work. CI uses `development`. Always pass `--base origin/development`. Two "failures" evaporated when it was passed.

**3. A drift test can compare against a STALE SIBLING CHECKOUT.** dossiq's `StubApiDriftTest` resolves OpenRegister at `__DIR__/../../../../openregister/lib`. On this box that is `~/memcap-work/openregister`, another agent's clone pinned to 2026-09-08, so the test compared a current stub against a fortnight-old contract and failed. CI clones openregister fresh and passes. 🔑 Before believing a cross-repo drift failure, fetch the other side from `@development` and compare directly: the answer there was 32 stubs and zero drift.

**Why this matters beyond the three:** each one produced a confident red that would have been "fixed" by changing correct code. It is the mirror of [[a-guard-test-must-be-mutation-checked]]: a test that cannot fail is one hazard, and a test that fails for a reason outside the diff is the other. Before acting on a red, ask what the verifier actually compared.

Related: [[read-the-exit-code-not-the-summary-line]] · [[hub_ci-lies]] · [[decidiq-debt-programme]]
