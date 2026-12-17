---
name: a-first-open-modal-covers-the-canvas-in-every-ci-run
description: "CnSupportDialog is a first-open note dismissed via localStorage — every Playwright context starts empty, so CI meets it EVERY run, centred over the flow canvas."
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-19T10:53:57.885Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

`CnSupportDialog` (nc-vue, present since ≤2.3.0) shows once per browser and
records the dismissal in `localStorage` under
`cn-support-dialog-shown:<appSlug>` (`'1'`). A human sees it once. **Every
Playwright context starts with empty storage, so CI sees it on every run**,
centred over the editor with a focus trap.

**Why it hid for so long — it only covers the MIDDLE.** The sidebar and
palette sit outside its backdrop, so adding a step from the palette kept
working and every sidebar assertion passed. Only a CANVAS interaction meets
it. In openregister's `flow-controls.spec.ts` the canvas assertions were
gated behind a `NEW_EDITOR` feature-detect that was false on every installed
2.3.x — so the first canvas interaction ever to RUN was the one that met the
modal. Symptoms: `locator.click` timed out at 45s, and `locator.press()`
delivered the key to the dialog instead, so no edge was drawn.

🔑 **I spent an hour proving the editor worked** — unit test green, prop
defaults right, handler present, store dialect fine — **because I never
looked at the screenshot.** Playwright attaches one to every failure, plus an
`error-context.md` a11y snapshot. **OPEN THE SCREENSHOT FIRST**; it showed the
modal immediately. See [[patterns]].

Suppress with `page.addInitScript` before `goto`, matching the key PREFIX so a
differing app slug cannot make it silently miss:

```js
Storage.prototype.getItem = function (key) {
  if (key?.startsWith('cn-support-dialog-shown:')) return '1'
  return read.call(this, key)
}
```

Add an `Escape` fallback: the composable also has a server-backed mode that
does not read `localStorage`.

⚠️ This is a fleet-wide hazard — any app embedding the shell gets it, so any
e2e that touches a CANVAS or page centre is exposed, not just openregister.

Related: [[an-expression-of-a-pattern-matches-the-pattern]] — a
gated assertion reports green by never executing.
