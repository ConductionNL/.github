---
name: page-goto-defaults-to-load-which-nextcloud-never-reaches
description: Playwright's page.goto defaults to waitUntil load, and Nextcloud's notification poll keeps the network busy, so the wait cannot finish and reads as a broken route
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

`page.goto(url)` defaults to `waitUntil: 'load'`. On a Nextcloud SPA the
notification poll keeps the network busy indefinitely, so that wait does not
settle. A loop over several routes then dies partway through:

    page.goto: Test timeout of 40000ms exceeded
    navigating to "…/apps/learniq/competencies/skills-gap", waiting until "load"

🔑 **It reads as a broken ROUTE, not as a wait that cannot finish.** learniq's
`every carded route resolves` timed out on the FOURTH of seven and looked like
that fourth page was dead. An earlier run of the same test failed as
`Protocol error (Runtime.callFunctionOn): Internal server error, session
closed` with an EMPTY url — the same thing seen from the other side, after the
page had been sitting on an unfinishable wait.

🔑 Always `page.goto(url, { waitUntil: 'domcontentloaded' })`, then assert the
MOUNT: the router matched (`toHaveURL`) and the shell rendered. `networkidle`
is worse — it always times out for the same reason.

🔑 Add `test.slow()` when a single test performs several real navigations.

The idiom is already written down in openregister's
`tests/e2e/regression/manifest-pages.spec.ts`; it just had not reached
learniq's `app-chrome.spec.ts`.
