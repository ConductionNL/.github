---
name: a-count-assertion-cannot-name-what-went-missing
description: "toHaveCount(N) as a no-loss guard reds on ADDING an item, passes on a swap, and never says which item vanished"
metadata:
  node_type: memory
  type: project
  originSessionId: 3359c6cc-2b85-4e73-b5fd-bf13e7aee242
  modified: 2026-09-04T04:24:06.274Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

`rapportage.spec.ts` guarded "no report silently disappears" with
`await expect(page.getByTestId('cn-report-card')).toHaveCount(4)`, and its
comment called that "the assertion that distinguishes regrouped from lost".
It is a weaker claim than it reads as, in three ways:

1. **It reds on an ADDITION.** Moving Forecast and Loyalty onto the Reports
   page took 4 cards to 6 and failed the test. Nothing was lost; two things
   were gained. The failure told me the opposite of what happened.
2. **It passes on a swap.** Delete one report and add another and the count
   is unchanged.
3. **It cannot say which one went missing.** The failure is `expected 4,
   received 3`, so you go read the manifest to find out what you broke.

**The fix is to name them**, and to match on the START of each card's text,
not `hasText`, which is a substring:

```js
const EXPECTED = ['Reporting', 'Contact reporting', /* … */]
await expect(cards).toHaveCount(EXPECTED.length)
const texts = (await cards.allTextContents()).map(t => t.replace(/\s+/g,' ').trim())
for (const label of EXPECTED) {
  expect(texts.filter(t => t.startsWith(label)), `…"${label}"…`).toHaveLength(1)
}
```

🔑 `hasText: 'Reporting'` **also matches "Contact reporting" and "Loyalty
reporting"**, so a substring check still passes with the Reporting card
deleted. A card renders `<label> <description> <category>`, so the label is
its prefix and nothing else's.

⚠️ **I missed this test because I stopped reading the file at line 140 and it
lives at 148.** I had grepped `tests/e2e` for "Reports" and read the hits I
found. Grep the ASSERTIONS too (`toHaveCount`, `cn-report-card`), not only
the prose, and read to the end of a spec file you are about to invalidate.
Related: [[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]],
[[absence-in-the-place-i-looked-is-not-absence]].
