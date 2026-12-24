---
name: a-data-testid-lands-on-the-components-root-not-its-button
description: "A data-testid on a wrapper component falls through to its ROOT element, not the inner interactive one — el.click() on NcActionButton's <li> is a silent no-op and the spec fails four lines downstream."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-08-31T14:51:08.496Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

🔴🔥 **A `data-testid` you put on a component lands on that component's ROOT element,
not on the button inside it.** Vue attribute fallthrough puts unrecognised attrs on the
root node. `NcActionButton`'s root is an **`<li>`**; the `<button>` carrying the click
handler is a child. So:

```ts
await page.getByTestId('secret-detail-move').evaluate((el) => el.click())
```

dispatches a click on the `<li>`. Nothing is listening there. **Silent no-op.**

🔑 **The failure names a node four lines away from the bug.** `getByTestId` resolved
fine — the element genuinely exists — so the click step PASSED and only the next
assertion timed out:

```
Error: expect(locator).toBeVisible() failed
Locator: locator('.move-form')
Error: element(s) not found
> 285 | await expect(page.locator('.move-form')).toBeVisible({ timeout: 10_000 })
```

This reads as "the dialog is broken". The dialog is fine; it was never asked to open.
⚠️ When a native-click step is followed by a timed-out assertion, **suspect the click,
not the assertion** — a click that lands on the wrong node reports nothing at all.

**How to settle it in one command,** without running the e2e:

```bash
grep -oE 'createElementBlock\("[a-z]+"' node_modules/@nextcloud/vue/dist/chunks/NcActionButton.mjs | head -1
# createElementBlock("li"    ← the root, and where your testid went
```

Also check the component does not set `inheritAttrs: false` (NcActionButton does not).

**Fix — ask the ACCESSIBILITY TREE, do not guess a node from the markup:**

```ts
await page.getByRole('menuitem', { name: 'Move' }).click()
```

`NcActionButton` exposes itself as `menuitem "<label>"` whatever element it happens to
render, so this survives the next restyle, and Playwright's own `.click()` runs the
actionability checks instead of a blind dispatch.

⚠️ **Descending to the inner button (`.getByTestId('x').locator('button')` +
`.evaluate(el => el.click())`) works but is the fragile version** — it re-encodes today's
markup, which is the same mistake one layer down. It made keepiq's suite 69 passed / 1
failed (keepiq#571), and was then replaced with the `getByRole('menuitem')` form in
keepiq#573 by a parallel session. Prefer the role query; keep a native dispatch only where
Nextcloud's themed buttons genuinely swallow the synthetic click.

🔑 **Check the CLASS, but expect it to have one member.** Measured on keepiq: of the four
testids its specs click natively, only `secret-detail-move` sat on an `NcActionButton`.
`secret-detail-share` is an `NcButton` (root IS `<button>`) and `secret-detail-more-info`
is a native `<summary>` — both fine. The rule is **root vs interactive element**, not
"testids are unreliable".

⚠️ **`eslint src` never lints `tests/`.** Two real eslint errors sat in this spec and CI
was green, because keepiq's lint script is literally `eslint src`. A green lint cell says
nothing about test files. (Both were repo-wide conventions the config disagrees with —
extensionless helper imports in all 15 specs — so "fixing" one file would have created
inconsistency, not quality.)

Found 2026-08-31: keepiq's `folder-sharing.spec.ts` had failed on `development` since
PR #479 introduced the detail sidebar; that PR correctly updated the spec to drive the new
"Secret actions" menu and still hit this. keepiq#571 fixed the move test (69 passed / 1
failed, the remaining failure a different spec); keepiq#573 then replaced the selector with
the `getByRole('menuitem')` form above.

🔑 **Two sessions diagnosed this independently within the hour** and wrote the SAME
sentence about the symptom — "a click that lands on the wrong node looks exactly like a
dialog that refuses to open". Cheap to rediscover, expensive to debug. Check
`git log origin/development -5 -- <spec>` before starting.

Related: [[a-stable-element-that-cannot-be-clicked-is-covered-not-slow]] (the other
"the click did not land" shape — there the element is covered, here it is the wrong node),
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
