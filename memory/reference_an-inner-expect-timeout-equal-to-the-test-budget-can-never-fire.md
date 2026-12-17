---
name: an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire
description: "A Playwright `expect(...).toBeVisible({timeout: 90_000})` inside a test whose own timeout is also 90s reports a bare \"Test timeout exceeded\" with NO failing assertion, which reads as flake."
metadata:
  node_type: memory
  type: reference
  originSessionId: cca4decf-4691-4f3d-b405-8aa0e0c27b06
  modified: 2026-09-06T09:40:22.703Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

`tests/e2e/spec-coverage/playwright.config.ts` sets `timeout: 90_000` per test.
`chat.spec.ts` then waited for the turn to settle with
`await expect(bubble.or(errorNote)).toBeVisible({ timeout: 90_000 })`.

The inner wait can **never reach its own limit**: setup already spent seconds, so the
test budget expires first. Playwright then prints

```
Test timeout of 90000ms exceeded.
```

with **no failing assertion and no clue which step was outstanding**. It reads exactly
like flake, and a retry does not change it.

The same shape hit `speech-services.spec.ts:544` differently: its 20s `expect.poll` of the
API was still retrying when the budget went, so it reported
`Expected "local", Received "auto"` — the pre-save value. That reads as **a broken save
path**, and the save path was correct. I only proved it by driving the same clicks by
hand and reading the object back.

**🔑 THE INNER WAIT MUST BE STRICTLY LESS THAN THE TEST BUDGET, WITH ROOM FOR SETUP.**
Fix by raising the budget for that test (`test.setTimeout(180_000)`), not by shortening
the assertion, when the wait is the thing being asserted.

⚠️ Where an LLM IS reachable (a dev instance with Ollama on `host.docker.internal`) a
chat turn does a **real generation**; a cold 4b model on CPU passes 90s with nothing
broken. Do not read that as a hang.

Related: [[read-the-exit-code-not-the-summary-line]] — same family, an instrument
reporting something other than what happened.
