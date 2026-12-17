---
name: running-builds-during-e2e-fakes-failures
description: npm ci/build running concurrently with a Playwright e2e starves the instance and produces FAIL verdicts for apps that are fine
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

Running `npm ci` / `npm run build` in another checkout **while** a Playwright
suite is driving the dev instance produces **false FAIL verdicts**. The apps are
fine; the instance is starved and the suite's waits time out.

Measured 2026-08-31 on the flows smoke test, same commit, same instance:

| run | competing load | larpinq | opencatalogi |
|---|---|---|---|
| smoke5 | 3 × `npm ci` + `build` in procest | **FAIL** | FAIL |
| smoke6 | none | **ok** | FAIL |

larpinq flipped on load alone. opencatalogi failed both times, so that one is
real — which is the point: the noise hides the signal, and a mixed run cannot
tell you which is which.

**How to apply:** never run installs or builds while an e2e is driving the same
instance. If a verdict changes between runs, suspect load before suspecting the
app, and re-run clean before reporting anything. A FAIL measured under competing
load is not evidence — see [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

Related: [[a-stable-element-that-cannot-be-clicked-is-covered-not-slow]].
