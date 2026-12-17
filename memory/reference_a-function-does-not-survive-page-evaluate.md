---
name: a-function-does-not-survive-page-evaluate
description: "A function inside an object returned from Playwright page.evaluate is lost crossing into Node, so a typeof x.mount check in Node can never pass; compute typeof inside the page"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

About 20 Sep 2026 the decidiq e2e reported that the approval-chain leaf "declares renderMode mount and exposes no mount". Wrong: across the bridge the keys still list `mount` but `typeof mount` is `undefined`; inside the page it is `function`. So `expect(typeof leaf?.mount).toBe('function')` in Node could not pass whatever shipped.

- Fix: compute every `typeof` inside the page (decidiq#1355 `readLeaf()`).
- Control: nextcloud-vue `register()` refuses a `renderMode:'mount'` descriptor without mount, so an incomplete leaf is absent from `list()`, never present and broken.

**How to apply:** treat a browser-only e2e finding about function-valued properties as suspect until reproduced inside the page.

Related: [[page-evaluate-before-goto-runs-on-about-blank]]
