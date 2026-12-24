---
name: speed-is-a-failing-test
description: "Ruben 24 Nov 2026: speed is a failing test fleet-wide; every API request <= 100 ms and every main page usable <= 300 ms warm (CI ceiling 3x: 300 ms / 1 s), enforced by Newman response-time asserts, a Playwright perf spec and a hydra gate."
metadata:
  type: feedback
  node_type: memory
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---

On 24 Nov 2026 Ruben asked why pages taking seconds never failed our tests. The answer:
- No Newman collection asserted a response time.
- Playwright auto-waits up to 10 s per expect and 60 s per test.
- No hydra gate measured speed.
- CI runs on small, fresh databases.
He decided that speed becomes a failing test: API <= 100 ms server time and main page usable <= 300 ms warm. CI runners use a 3x ceiling (300 ms and 1000 ms). Local runs and the nightly matrix hold the real target.

**Why:** pages of 3-11 s shipped while every suite was green; nothing measured speed.
**How to apply:** never loosen the budget to turn a suite green. A temporary exception is per request or page, with a reason and an expiry. Every new page gets a route entry in the app's perf spec. Lane perf-gates builds the central parts (ADR in hydra, Newman injection in the shared workflow, the Playwright helper, the hydra gate).

Related: [[dead-gates]] [[the-instrument-answers-about-something-adjacent]]
