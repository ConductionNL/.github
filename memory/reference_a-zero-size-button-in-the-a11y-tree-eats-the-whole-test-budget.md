---
name: a-zero-size-button-in-the-a11y-tree-eats-the-whole-test-budget
description: getByRole matches zero-size elements, so .first() can pick an unclickable one; an untimed click then waits out the whole test budget and the error surfaces from the NEXT call as "Target page, context or browser has been closed". Diagnosed on integriq flows-editor.spec.ts:153, red for days.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

**The symptom that misleads.** A spec times out at its full budget and reports `Error: locator.count: Target page, context or browser has been closed` from a line that looks innocent. That reads as a hung page or a flaky instance. It is neither: the test had already exhausted its budget somewhere EARLIER, Playwright tore the context down, and the pending call rejected with that message. **The named line is the victim, not the cause** (see [[fix-the-locator-not-the-spec-that-failed]]).

**The actual cause (integriq, 2026-09-08).** `error-context.md` in the `playwright-traces` artifact showed four buttons named "Actions": three inside the flow canvas with no `ref`, and the real one in the sidebar with `[ref=e328] [cursor=pointer]`. The helper matched all four by accessible name and clicked `.first()`, a canvas one. Clicking a non-actionable element waits for actionability, and the click carried no timeout, so that wait WAS the 60s test budget.

**Why `display:none` does not reproduce it.** Playwright's role engine already excludes `display:none` and `aria-hidden` elements, so a naive fixture passes with the buggy code and proves nothing. The shape that reproduces it is **zero-size**: `width:0;height:0;overflow:hidden`. Those stay in the accessibility tree (so `getByRole` matches them) while having no bounding box (so they are never actionable). My first fixture used `display:none`, both versions passed, and it took a second attempt to get a fixture that could fail.

**The fix, and the verification that is worth having.** Scope the selector to the region that holds the real control, filter every candidate with `.filter({ visible: true })`, and give each click an explicit short timeout so a wrong trigger costs seconds instead of the run. Measured on the fixture: old helper exceeded a 15s budget, new one opened the menu in 191ms.

**How to apply.** For any E2E timeout, download the run's `playwright-traces` artifact and read `error-context.md` FIRST; its page snapshot settles "the control is missing" versus "the control is there and the click hung" in one look. There is no `unzip` on this box, so use python's `zipfile`. A `ref` in the snapshot means interactable; a bare `- button "X"` line means present but not. See [[an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire]] for the sibling failure where an inner assertion timeout equals the test budget.

## The follow-on failures, and why three rounds were needed (2026-09-08)

Fixing the zero-size button did not make `flows-editor.spec.ts` pass. It moved the
failure forward twice more, and each move was the evidence the previous fix was
right as far as it went:

1. 60s timeout, hidden canvas button eats the click budget. Fixed by scoping the
   trigger and `filter({ visible: true })`.
2. 60s timeout, the toolbar Save click intercepted by the settings dialog left
   open, reported as `<div class="modal-wrapper"> from <div role="dialog">` after
   96 retries. Fixed by dismissing the dialog.
3. **20.7s**, not a timeout: `toBeHidden` watched the dialog resolve visible 24
   times. **Escape does not dismiss an NcDialog here.** Fixed by clicking its own
   `button "Close"`.

**A duration change is signal.** 60s means a budget consumed by waiting; anything
shorter means a real assertion failed. That distinction told me round 3 was
different in kind from rounds 1 and 2.

`error-context.md`'s page snapshot named the answer in ALL THREE rounds, including
`button "Close"` by name, and I reached it third. Read the snapshot before
theorising about the cause.

## NcActionButton puts data-testid on the `<li>`, not the `<button>`

From apps-extra-e8, who hit it in openregister#3521. `data-testid` is a fallthrough
attribute on `NcActionButton`, whose root element is the `<li>`; the click handler
sits on the `<button>` inside it. Playwright's `.click()` is safe because it
resolves to a clickable descendant. A **dispatched** event is not: `clickThemed`
fired at the `<li>`, nothing listened, and the snapshot showed the menu open with
`menuitem "Publish"` sitting there unclicked. Any themed-click or
`dispatchEvent` helper must target the `<button>`.
