---
name: a-card-links-accessible-name-is-the-whole-card
description: CnReportsPage wraps title, description and category in one anchor, so getByRole('link', {name: label, exact: true}) matches nothing
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

`CnReportsPage` renders each report card as **one** anchor wrapping three spans:

```html
<a class="cn-reports-page__card" data-testid="cn-report-card" :href="hrefFor(card)">
  <span class="cn-reports-page__card-title">{{ card.label }}</span>
  <span class="cn-reports-page__card-description">…</span>
  <span class="cn-reports-page__card-category">…</span>
</a>
```

So the link's accessible name is **all three concatenated**, and
`getByRole('link', { name: <label>, exact: true })` matches nothing. The click
waits out its full timeout, which reads as a page that never rendered.

🔑 Address the card by `[data-testid="cn-report-card"]` and filter on
`.cn-reports-page__card-title`, or address the anchor by its `href` —
`hrefFor()` is `$router.resolve({name: card.route}).href`, so
`a[href*="/<route>"]` works.

🔑 Always pair it with a liveness control (`cards.first()` visible, or the grid
testid `cn-reports-grid`): a locator matching nothing otherwise reads the same
as a page that never mounted.

Found on stackiq's `page-surfaces.spec.ts` after ADR-112 moved PortfolioReport
from a menu entry to a card — 1 failed, 102 passed. Related:
[[a-count-assertion-cannot-name-what-went-missing]].
