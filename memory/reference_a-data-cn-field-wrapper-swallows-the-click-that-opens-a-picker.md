---
name: a-data-cn-field-wrapper-swallows-the-click-that-opens-a-picker
description: "Clicking `[data-cn-field=\"x\"]` in a CnFormDialog e2e never opens the NcSelect inside it, so the run fails 20s later on a missing option instead of at the missed click"
metadata:
  node_type: memory
  type: reference
  originSessionId: c73df97d-c68f-41b8-aba4-2a7b1abbf00e
  modified: 2026-09-02T10:40:14.429Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**`[data-cn-field="<key>"]` is the field WRAPPER `<div>`, not its control.**
`CnFormDialog` puts it on the container so a test can identify a field without
matching its label text (which is the thing under test once labels are
translated). Clicking it does nothing to the `NcSelect` inside.

```js
await dialog.locator('[data-cn-field="caseType"]').click()   // silent no-op
await page.getByRole('option', { name: X }).click()          // times out HERE
```

The failure names the OPTION, twenty seconds later, so the obvious reading is
"the options did not load" — which sends you off measuring the fetch, the
`_limit`, the URL shape and the schema. All fine. The click never happened.

🔑 Drive the control by role, and let the listbox settle before clicking:

```js
const combo = dialog.getByRole('combobox', { name: /Case type/ })
await combo.click()
const option = page.getByRole('option', { name: X })
await expect(option).toBeVisible({ timeout: 20000 })
await option.click()
```

⚠️ **The dropdown TELEPORTS out of the dialog.** Scope the combobox to the
dialog, but look for the option on `page` — a dialog-scoped option locator
finds nothing.

⚠️ **So does `NcDialog`'s footer.** `Create` and `Cancel` live in the `#actions`
slot, a SIBLING of the div carrying `data-testid-modal="cn-form-dialog"`, so a
locator scoped to that testid finds every field and neither button. Scope to
the dialog ROOT instead:

```js
const dialog = page.getByRole('dialog')
  .filter({ has: page.locator('[data-testid-modal="cn-form-dialog"]') })
```

⚠️ **`combo.fill()` on NcSelect hangs** rather than failing: the role element is
not always editable. Use `pressSequentially`, or skip typing entirely when the
option list is small.

Same family as [[a-data-testid-lands-on-the-components-root-not-its-button]]:
a locator that resolves to a real element, receives a real click, and changes
nothing. **When an assertion times out on something that should have appeared,
suspect the interaction before it, not the thing it names.**

See also [[hub_tests-that-cannot-fail]]
