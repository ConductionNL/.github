---
name: six-playwright-workers-on-one-php-server-make-a-page-load-cost-20s
description: CI runs Playwright with 6 workers against a single-threaded `php -S`, so one page load costs 13-23s against a 60s budget — a spec has room for about TWO loads, and an abandoned `openApp()` before a deep link is most of the budget spent on a page nothing asserts.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

2026-09-10, pipelinq. Two specs died on `Test timeout of 60000ms exceeded` with
**no locator named**, because nothing was hanging: the budget went to
navigation before the first assertion ran.

Read off the run's `playwright-traces` artifact, attempt by attempt:

```
0.1 → 22.7s  goto /apps/pipelinq/        (inside openApp(), immediately abandoned)
24.2 → 29.2s expect(#app-navigation-vue).toBeVisible()
29.7 → 45.1s goto /apps/pipelinq/export/jobs
46.1 → 59.6s page.reload()
60.9s+       first assertion, already past the deadline
```

## The arithmetic

`workers: 6` against a **single-threaded `php -S`**. Six browsers queue on one
PHP process, so a load that costs ~2s locally costs **13 to 23s** on CI. Against
a 60s per-test budget that is room for **about two loads, and no more**.

🔑 **Every `openApp()`, every `goto`, every `reload()` is one of them.** The
classic waste is `openApp()` (loads the Dashboard, waits for its widgets) then a
deep-link `goto` on the next line, which throws that whole load away. A
`page.reload()` after a `goto` is usually the same waste, left over from an era
of hash routing where the deep link did not reload on its own.

## Why it is so expensive to diagnose

A bare `Test timeout` names nothing. Both instances cost an investigation that a
one-line explicit timeout would have ended:

🔑 **Give every `goto` an explicit timeout.** Then a slow load reports itself and
its URL instead of producing a timeout that points at whatever assertion
happened to be next.

## The tell that it is load cost and not a hang

A sibling test making the identical call passes. And the same spec passes on
retry, because the retry's loads happened to land faster: `19.1 / 15.4 / 17.8s`
versus `22.7 / 15.4 / 13.5s`. **That reads as flake and is not** — it is a test
sitting on the edge of the budget, one slow runner away from red.

Fixed fleet-side in pipelinq#1912 (one spec) and #1914 (a shared
`gotoAppRoute()` across 22 specs, with the measured cost in a named constant).
Every app on the shared `quality.yml` runs the same way, so the arithmetic
carries.

Related: [[a-zero-size-button-in-the-a11y-tree-eats-the-whole-test-budget]] is
the other way a budget disappears with nothing named.

- Local variant (nc-vue integrator, 25 Oct 2026): the full nc-vue Playwright run while another jest run shared the machine gave 49 failed of 464, every one a 30s timeout (flow-messages, flow-ports-and-lines, flow-canvas, nc-widget-proxy and others), although 24t1p's quiet full run passed 464. Rerun on a quiet machine with 2 workers: 81 of 82 passed; flow-canvas alone with default workers fails on development too (6 failures vs 11 on the batch), with one worker 15 of 15 pass. Rule used: rerun only the failed spec files quietly, then the same specs on the development head; if development flakes too, the failure is inherited and no head is dropped. From the 24t1r batch on, the integrator stops local Playwright (kills it by PID) and lets GitHub's Playwright check decide.
