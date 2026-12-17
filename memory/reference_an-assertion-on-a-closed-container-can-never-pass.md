---
name: an-assertion-on-a-closed-container-can-never-pass
description: "a Playwright assertion on an element inside a collapsed sidebar fails identically to the feature being broken, so widening the assertion or fixing the feature both look like they did not work"
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-27T13:42:21.218Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**2026-08-27, pipelinq.** One test — `xwiki-integration.spec.ts` "client detail
sidebar exposes the Knowledge base tab" — was **the only failing check across
six open PRs** (#1462, #1475, #1476, #1478, #1479, #1480). Every one reported
`1 failed, 309 passed`.

The tab is a **sidebar** tab, and the sidebar mounts CLOSED:

```js
// CnDetailPage
sidebarOpen: { type: Boolean, default: false }
// "Defaults to closed so the detail content fills the page; the user opens it
//  on demand via the header sidebar-toggle."
```

So the poll waited on an element inside a shut container. **Nothing inside it
could ever become visible.**

## Why it burned three fixes

Each fix was plausible and each failed for the same invisible reason:

1. widening the assertion to accept *"integration unavailable"* — that notice is
   **inside the same closed sidebar**;
2. wiring the tab into the manifest (#1478) — it rendered where nobody looked;
3. making a row click wait for the detail route (#1479) — and a row click cannot
   reach the detail page at all: the manifest index toggles its filter/columns
   sidebar instead of routing, and `showViewAction: false` removes the in-row
   affordance. Navigate by URL from the API instead.

🔑 **The failure message blamed the feature** ("the Knowledge base tab should
render") for what was a test-harness fact.

## The measurement that settled it

On a seeded instance, client detail page:

- before: `.app-sidebar__toggle` present, **zero** `[role=tab]` nodes anywhere;
- after clicking it: the sidebar mounts and renders its manifest-declared tab
  ("History", with audit rows).

And from the failing run's own `error-context.md`, captured at the moment of
failure — proof the step ran, rather than inference:

```
- complementary:
    - button "Close sidebar"      ← reads Close, so it IS open
  - region "History"
```

🔑 **`playwright test` writes `error-context.md` and `trace.zip` per failure.**
The accessibility tree at the moment of failure answers "was the thing even on
screen" directly. Read it before theorising.

🔑 **Seed before believing a UI e2e locally.** `tests/e2e/ci-seed.sh` (BASE_URL /
ADMIN_USER / ADMIN_PASSWORD) completes first-run setup and seeds. Without it the
app showed its **setup wizard**, and my first browser reading described that
wizard's 7 steps as if they were the detail page's tabs — the wrong world
entirely. A `if (row.isVisible())` guard also made the test pass trivially on
an unseeded instance.

Related: [[a-count-snapshot-is-not-a-retrying-assertion]],
[[a-hash-url-in-a-history-mode-spa-lands-on-the-index]],
[[a-long-red-suite-trains-you-to-dismiss-real-defects]],
[[an-e2e-run-over-a-tree-you-are-editing-describes-no-commit]].
