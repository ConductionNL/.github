---
name: a-count-snapshot-is-not-a-retrying-assertion
description: "expect(await locator.count()) takes one snapshot and cannot retry, so it measures the pre-fetch DOM — I replaced a positional flake with this and produced a new flake"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-26T21:25:00.656Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

🔴🔥**`expect(await locator.count()).toBe(0)` IS NOT A PLAYWRIGHT ASSERTION — IT
IS A NUMBER COMPARISON.** The `await` resolves once, so `expect` receives an
integer and has nothing to retry against. `expect(locator).toHaveCount(0)` and
`expect(locator).toBeVisible()` DO retry until their timeout.

2026-08-26, pipelinq. I replaced a genuinely flaky positional loop

    for (let i = 0; i < count; i++)
        await expect(rows.nth(i)).toContainText(/request/i)

with a snapshot count — and shipped a NEW flake. Clicking a quick-filter tab
starts a fetch; the snapshot ran before it landed and measured the UNFILTERED
list:

    Error: the Contactmomenten tab filters ticketType=interaction,
           so no request or complaint row may appear
    Expected: 0
    Received: 14        <- the whole unfiltered page

…then passed on retry. 🔑**"fails once, passes on retry" is a TIMING budget
problem, never evidence about the feature.**

## The same signal read three ways in one session

| symptom | what it actually meant |
|---|---|
| assertion fails at `nth(10)` one run, `nth(4)` the next | **order-dependent** assertion |
| fails attempt 1, passes retry, across *unrelated* PRs | **timing budget too tight** |
| a wait that returns instantly | waiting on a locator the PREVIOUS page also satisfies |

That last one bit me too: after clicking a row the spec waited for
`#content-vue` to be visible — but the INDEX satisfies that locator, so the wait
returned immediately and the poll burned its budget on the wrong page. Wait for
the **route** (`page.waitForURL(/#\/clients\/[^/]+/)`), not for a container that
exists on both pages.

## And a wrong turn I nearly shipped

I read `src/manifest.json`, found ClientDetail's `sidebar.tabs` contained only
`audit`, found the only xwiki widget on a DIFFERENT page, and concluded the
"Knowledge base" tab did not exist — about to file an unimplemented requirement.
🔑**The retry passes disproved it: the tab is injected by the integration
registry at RUNTIME, which static analysis of the manifest cannot see.**
Checking two already-merged PRs showed fail-then-pass on that same spec in both,
which is what corrected me.

🔑**Before concluding a surface is missing, check whether the test has EVER
passed.** A green retry is proof of existence.
