---
name: lazy-loader-bypassed-renders-honest-empty-state
description: "A picker whose lazy-load handler is bypassed by the only entry point renders \"nothing exists yet\" — indistinguishable from a genuinely empty instance"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-16T00:26:08.105Z
  hub: evergreen-refs
  visibility: public
---

openbuild's App-settings flow picker was empty for **every real user**, and nothing anywhere reported an error.

`AppSettingsModal` reads `availableFlows`, which `ApplicationDetailActions.onSettingsOpen(open)` fetches lazily from `/apps/openregister/api/flows`. The handler was wired only to the modal's own `@update:open`. The Actions-menu item — **the only way a user can open the modal** — used `@click="settingsOpen = true"`, assigning the flag directly and skipping the fetch entirely.

🔑🔥🔥 **The empty state was HONEST-SOUNDING, which is why it survived.** With `availableFlows: []` and `loadingFlows: false`, the component renders *"No flows exist on this instance yet. Create one in OpenRegister first."* On an instance with 86 flows that sentence is false, but it is not an error, not a warning, and not a blank — a populated instance reported **exactly** what an empty one does.

The e2e saw it only as a 240 s timeout waiting for an option that was never going to arrive, which reads as a slow instance or a bad selector, not as a shipped bug. It took reading the failure SCREENSHOT out of the Playwright report artifact to see the sentence.

**What to check:**
- 🔑 For any lazily-loaded list, grep **every** site that opens the container, not just the handler. A `v-model`/`@update:open` binding does not fire when a sibling assigns the flag.
- 🔑 An "empty" message and an "unloaded" message must not be the same string. If the component cannot tell the two apart, neither can the person reading the bug report.
- The cheap regression test is at the component layer, not e2e: assert the OPEN ACTION triggers the fetch. Verified as a control pair — it fails on `settingsOpen = true` and passes on `onSettingsOpen(true)`. Bind the assertion to a `data-test` hook on the action, not to its position in the overflow menu, and render the `NcActions` slot in the stub or the button never exists and the test passes on absence.

Related: [[ncvue-dashboard-empty-state-vs-bodywidgets]] · [[api-green-is-not-ui-green]] · [[playwright-skips-are-invisible-passes]]
