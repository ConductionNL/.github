---
name: overlay-breaks-only-clicks-not-visibility
description: "An overlay that doesn't hide content breaks only CLICKS — every visibility assertion still passes, so it presents as a mystery timeout on a visibly-fine control."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-30T21:31:44.155Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

hermiq's chat page: nc-vue's floating AI companion (`cn-ai-companion` / `cn-ai-fab`,
bottom-right) sat directly over the composer's **Send** button. Measured live: FAB at
x1204–1256 / y636–696, exactly where Send renders in a 1280×720 viewport. A user
clicking Send hits "Open AI chat" instead — on the one page where that shortcut is
redundant.

🔑🔥 **The diagnostic shape:** an overlay that does not `display:none` the background
leaves every element **visible and enabled**, so `toBeVisible()`, `toBeEnabled()` and a
DOM snapshot all pass. Only the *click* fails, as Playwright's
`<X> subtree intercepts pointer events` + `retrying click action` until timeout. Read
that message as "something is on top", not "the control is broken". The same page's
first-run **`cn-wizard-dialog`** ("Set up this app") did the identical thing — and does
**not** close on Escape; it needs its `Cancel` button.

🔑 **Root cause was a contract nobody fulfilled.** `CnAiCompanion` self-gates on an
injected `cnAiContext` holder and hides when `pageKind === 'chat'` — its own docblock
promises it "hides on chat pages". But nc-vue only *writes* that holder from
`CnIndexPage` (`applyAiContext()`), so any hand-written view silently never declares
its kind and the gate never fires. Fix in the consuming app:
`inject: { cnAiContext: { default: null } }`, set `pageKind = 'chat'` in `created()`,
and restore it in `beforeUnmount()` — the holder is shared across routes, so leaving it
set suppresses the companion on every page visited afterwards.

⚠️ Verify with `elementFromPoint` / bounding-box overlap, not by reasoning from CSS —
and confirm the fix by counting the FAB (`1 → 0`), not by re-running the click.

Related: [[api-green-is-not-ui-green]], [[iframe-render-gate-race-blocked-load-beats-async-check]].
