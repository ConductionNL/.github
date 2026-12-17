---
name: page-evaluate-before-goto-runs-on-about-blank
description: "A Playwright helper that runs page.evaluate(fetch('/index.php/...')) before any page.goto runs on about:blank, where a relative URL has no origin, and the error reads like a bad path"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

11 Sep 2026, shillinq roster spec: the helper probed the API before navigating. Playwright reported `Failed to parse URL from /index.php/...`, naming the URL, not the missing navigation.

- Fix: navigate first; record the ordering constraint in the helper's docblock.
- Alternatively use the `request` fixture or absolute URLs.

Related: [[a-function-does-not-survive-page-evaluate]]
