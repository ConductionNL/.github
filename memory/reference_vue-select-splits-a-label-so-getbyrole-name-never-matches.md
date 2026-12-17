---
name: vue-select-splits-a-label-so-getbyrole-name-never-matches
description: "vue-select renders an option label as adjacent spans; Playwright's accessible-name computation joins them with a SPACE, so getByRole('option', {name}) never matches while the option is plainly on screen"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

**`getByRole('option', { name: 'Foo Bar 4944' })` can miss an option that is
visibly on screen.** vue-select (NcSelect / CnResourceSelect) renders a label as
ADJACENT SPANS. Playwright's accessible-name computation joins element children
with a **space**, so:

```
label in the data:      E2EZAAK-mtk1zli9-4944 Subsidie
accessible name:        E2EZAAK-mtk1zli9-494 4 Subsidie
                                            ^ inserted
```

The exact match never hits. The failure reads `element(s) not found`, which
sends you to the fetch, the filter, the `_limit`, the schema — anywhere but the
matcher.

🔑 **The tell is already in the snapshot, and it looks like a typo.** Every
dropdown option renders this way:

```yaml
- option "Omgevingsv ergunning"
- option "Cultuursub sidie 2026"
- option "Leverancie r mutatie"
```

Read those as a rendering artefact and you walk past the bug. They ARE the bug.

🔑 **Match on TEXT, not on accessible name.** `textContent` concatenates the
spans with no separator:

```js
const option = page.getByRole('option').filter({ hasText: LABEL })
```

⚠️ **A short label can match by luck** when the split happens to fall on a real
space, so a spec can pass for months and then fail the day someone seeds a
longer name. That is exactly how this surfaced: the mock `Voorbeeld Title 1`
options matched fine while a prefixed fixture name did not.

## The sibling defect in the same spec

`expect(String(answers[0].value)).toBe('50000')` read back `'Sport'`. Both
answers HAD been written (an enum default is a legitimate answer) and the
OpenRegister collection API promises no order. **Name the row, never index it:**

```js
const row = answers.find((a) => String(a.propertyDefinition) === ceilingDefId)
```

Indexing turned a working feature into "the answer was never written".

See also [[a-data-cn-field-wrapper-swallows-the-click-that-opens-a-picker]] ·
[[hub_tests-that-cannot-fail]]
