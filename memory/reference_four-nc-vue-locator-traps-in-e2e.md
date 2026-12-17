---
name: four-nc-vue-locator-traps-in-e2e
description: Four Nextcloud-component locator traps that make a correct feature look broken in Playwright: NcTextArea's inheritAttrs, NcEllipsisedOption splitting a label, the OCS CSRF header, and pre-v7 toast markup
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

Seven dossiq tests were red against correct application code on 2026-09-08. Four distinct causes, all in how the spec addressed Nextcloud components:

1. **`NcTextArea` sets `inheritAttrs: false`** and merges `$attrs` onto the inner `<textarea>`. So `data-testid` lands ON the textarea, and `getByTestId(id).locator('textarea')` searches *inside* it and finds nothing. Drop the descendant step.
2. **`NcEllipsisedOption` cuts an `NcSelect` label at `length - 10` into two flex spans**, so the computed accessible name gains a space and `getByRole('option', {name})` matches zero. Use `filter({hasText})` instead.
3. **An OCS GET without `OCS-APIRequest: true`** is refused by the CSRF guard with 412, which reads as "no session". This bit two different specs in one day, once in `beforeAll`, where it silently took the file's other tests with it.
4. **`.toast-success` is pre-v7 Toastify markup.** `@nextcloud/dialogs` 7.5.0 renders `role="status"` with CSS-module class names, so the old selector never matches even though the toast appears.

5. **A sidebar facet's accessible name carries its COUNT.** A case-type filter with matches renders as `<name> <n>`, so `getByRole('button', {name, exact: true})` on the bare title matches nothing while the button sits in the snapshot one character group longer. A facet with ZERO matches has no count, so match `^<name>( \d+)?$` rather than making the suffix required. Four dossiq tests, 2026-09-08.
6. **`CnDataTable` renders its "View all" footer ONLY when the table is truncated** (`totalRowCount > effectiveRows.length`, where the total is the rows it HOLDS). `CnWidgetObjectTable` fetches `source.limit + 1` and passes `limit` through, so the control exists only when the fetch returns limit+1 rows. THREE dossiq specs asserted it unconditionally against a window holding two rows, and all three read as a broken locator: `element(s) not found`. Hiding a control when nothing is hidden is correct, so the FIXTURE is what has to change.

**How to apply.** Six now, not four. When a spec fails on an element you can see in the browser, suspect the component's markup contract before the feature. Confirm in the trace or a live probe what the DOM actually is, then fix the locator. Related: [[fix-the-locator-not-the-spec-that-failed]], [[a-widget-inside-a-tab-has-no-aria-label]], [[a-csrf-guarded-get-returns-valid-json-with-none-of-the-fields]].
