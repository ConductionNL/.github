---
name: an-unscoped-list-item-selector-matches-the-nextcloud-user-menu
description: "`.list-item` unscoped matches Nextcloud's global header user-menu entries, which are attached but never visible, so waitFor(attached) passes on the wrong element and the click can never become actionable"
metadata:
  node_type: memory
  type: reference
  originSessionId: 14950059-ee3a-4cc5-9545-e85698e9eb4f
  modified: 2026-09-03T05:29:27.014Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**An unscoped row selector in a Nextcloud app can resolve to the PLATFORM's
chrome, not your app's list.** dossiq 2026-09-02, `related-case-linking.spec.ts`.

```js
// WRONG
const row = page.locator('.viewTableRow, tr[role="row"], .list-item').first()
```

Measured on `/cases`: that selector matched **9 elements, every one a Nextcloud
user-menu entry** ("admin View profile", "Set status", "Appearance and
accessibility") and **not one case row**. `.viewTableRow` and `tr[role="row"]`
matched nothing at all; only `.list-item` hit, and it hit the global header.

🔑 **Scope to your own list**: `page.locator('tbody tr, .viewTableRow').first()`.

## Why it failed so confusingly

The menu entries are **attached but never visible**, which defeats both guards
in opposite directions:

1. `row.waitFor({ state: 'attached', timeout: 8_000 })` **passed in ~50ms** on
   the hidden element, so the "is the list empty?" gate said yes-there-are-rows.
2. `row.click()` then **never became actionable**. Measured with a 180s budget:
   156s elapsed, URL unchanged, no error. Playwright waits for actionability and
   a `display:none` element never gets there.

So each test burned its ENTIRE budget and died reporting
**"Target page, context or browser has been closed"** — which is the *teardown
artifact* of the test timeout, not a crash. That message sent me chasing browser
instability and memory pressure (`free -g` showed 16GB available) before I
measured the selector.

🔑 **"Target page, context or browser has been closed" from a `waitForTimeout`
means the TEST timed out, not the browser crashed.** Look for what the test was
waiting on, not at the host.

⚠️ **Raising the timeout is the wrong fix and proves it**: at 90s it still timed
out, 6 times. A budget increase cannot rescue a locator that can never resolve.

## The companion trap in the same file

A second guard failed the other way. The tab locator was scoped to
`aside.app-sidebar`, which after the case-detail rewrite holds **ZERO** tabs (all
nine moved to the body strip). That fed a `test.skip` blaming a stale
deployment, so with the row selector fixed the file went from hanging to
**skipping 3 of 3 while reporting green**.

🔑 A `test.skip` fed by a locator is a place a wrong locator hides as "no data".
Check the skip rate, not just the failure count:
`3 skipped` on a 3-test file is a file that ran nothing.

Related: [[a-removals-waiver-is-not-permission-to-delete-the-page]] ·
[[hub_tests-that-cannot-fail]]
