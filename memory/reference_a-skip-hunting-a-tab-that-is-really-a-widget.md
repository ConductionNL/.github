---
name: a-skip-hunting-a-tab-that-is-really-a-widget
description: "16 decidiq e2e tests across 6 files skipped permanently blaming deploy drift, because they clicked sidebar tabs that the manifest declares as inline widgets; three detail pages ship exactly one real tab (History)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-09-06T08:21:34.428Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

decidiq's `resolution-minutes.spec.ts` had five tests that skipped with
"Deploy drift: the deployed decidiq predates minutes-ui-v1 (no Approval tab)".

**There was never a tab.** `src/manifest.json`'s `MinutesDetail` page declares
`minutes-approval` and `minutes-documents` as `type: "custom"` **widgets** in
`config.widgets`, wired through the page's own `slots` map, so both render
INLINE. Dumped off the live page, `getByRole('tab')` returns `[]` while
`minutes-approval-tab` and `minutes-document-tab` are both present and visible.

🔑 **The helper's fallback is what made it invisible.** It was

```ts
page.getByRole('tab', { name }).or(page.getByRole('button', { name, exact: true }))
```

The `.or(button)` branch matched on some runs and not others, so the five tests
skipped **NONDETERMINISTICALLY**: CI skipped all five, while a local run of the
SAME commit skipped four and FAILED the fifth. That is the tell I nearly missed
— a skip count that differs between two runs of one commit is not flakiness to
retry, it is a guard whose predicate is not measuring what it claims.

## Two real defects it was hiding

1. **`aria-label` replaces text content when the accessible name is computed.**
   The button renders the text `Accept` but carries
   `:aria-label="t('decidiq','Accept correction')"`, so
   `getByRole('button', { name: 'Accept', exact: true })` could NEVER match.
2. **Three of the five exceed CI's 20s per-test budget.** Measured: they fail at
   20s on whichever click is in flight when the budget expires, and pass at 90s.
   `test.slow()` triples one test's budget instead of raising it for all 252.
   ⚠️ A "Test timeout of 20000ms exceeded" followed by `locator.click:` names the
   click, not the cause: the budget expired, the click was merely in flight.

## It was SIX files, not one

`MinutesDetail`, `GovernanceBodyDetail` and `MeetingDetail` each declare exactly
**one** sidebar tab, `History`. Every other surface is a widget. 16 tests across
resolution-minutes, admin-settings, agenda-management, meeting-management and
meeting-efficiency skipped on the same wrong premise, and one helper
(`openSidebarTab()`) could never return true for its whole life.

⚠️ **A third defect surfaced only when they ran:** the statutory-ALV test
expected `Kascommissie report` while the rule label had been anglicised to
`Audit committee report`. Same shape as
[[a-change-claiming-to-be-the-last-of-its-kind-is-not-a-measurement]]: a rename
moved the label and left the assertion behind, invisible because the test
skipped several lines earlier.

## The rule

**Before writing a skip for an absent UI surface, ask the manifest what shape
that surface is.** A widget is not a tab, and a locator for the wrong shape
fails identically to a missing feature. Then prefer asserting: the surface is
declared in the shipped build, so its absence is a regression to report, not a
deployment to excuse.

Same family as [[a-skip-cannot-tell-absent-from-broken]] and
[[a-change-claiming-to-be-the-last-of-its-kind-is-not-a-measurement]]; the
inverse-the-test rule is [[a-retired-surface-leaves-a-stale-e2e-and-a-dead-layout-key]].

## What unskipping them then exposed: an empty state IS a row

Unskipping reddened `development` on one test, and my first reading of that
failure was WRONG. It ran 20.5s against CI's 20s budget while its four siblings
took 8.9-11.5s, so it looked like a slow test. It is not:

🔑 **`test.slow()` is a diagnostic, not just a fix.** Given 60s it failed
IDENTICALLY, on the same locator. A timeout that survives a tripled budget is
not a timing problem, and that one run separated the two hypotheses for good.

`CnObjectList` renders its empty state **as a `tbody tr`**. Measured live:

```
tbody tr count : 1
row text       : "No members linked to this body yet."
buttons in row : 0
```

So `rows.count() > 0` is TRUE with zero members, and the row-action click then
waits forever for a button that does not exist. Count rows that carry what you
are about to use (`rows.filter({ has: page.getByRole('button') })`), never bare
`tbody tr`.

⚠️ And the false branch of that `if` asserted NOTHING, so the test passed
identically whether the members widget worked or rendered nothing at all. Give
such a branch the opposite assertion (the empty state is visible) or the
conditional is a hole. See [[hub_tests-that-cannot-fail]].

