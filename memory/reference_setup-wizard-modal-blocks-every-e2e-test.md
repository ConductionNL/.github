---
name: setup-wizard-modal-blocks-every-e2e-test
description: "CnAppRoot auto-opens the setup wizard as a modal-mask whenever an OPTIONAL setup step is unmet; fresh Playwright contexts never carry the dismissal flag, so it covers the app in EVERY test — and it reads as \"the sidebar is broken\""
metadata:
  node_type: memory
  type: reference
  originSessionId: 62006e25-8bbc-4e3a-89d5-a641e6a874e7
  modified: 2026-08-02T16:45:23.475Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

`CnAppRoot.optionalSetupGating` (REQ-SETUP-NV-012) opens `CnSetupWizard` whenever
every REQUIRED step is met but **at least one OPTIONAL step is not**:

```js
optionalSetupGating() { return requiredUnmet.length === 0 && optionalUnmet.length > 0 }
// watch, immediate: true -> if (gating && !setupWizardDismissed) setupWizardOpen = true
```

"Non-gating" describes the app PHASE, not the DOM — it still renders a full
`dialog__modal modal-mask` over the shell.

**Why it never clears in tests:** dismissal writes
`cn-setup-wizard-dismissed:{appId}:{setup.version}` to **localStorage**. Every
Playwright test gets a FRESH context, so the flag is never present and the wizard
opens in *every single test*. Fix = pre-set the flag in `page.addInitScript`
(`suppressSetupWizard()` in openbuild's `tests/e2e/support/appFixture.ts`).
`dismissOverlays()` also works, which is why specs that call it pass and specs
that don't are mysteriously blocked — check which helper a failing spec uses.

🔑🔥 **One modal produced two symptoms I chased as separate defects:** the sidebar
toggle was "visible but NOT actionable" (mask on top, z-index 1001), and
`getByRole('tab')` "found nothing" (a modal marks the background `aria-hidden`,
so roles vanish from the a11y tree). I wrote and COMMITTED "the sidebar refuses to
open — a UI defect to chase on its own" and "these are not ARIA tabs". Both false.

🔑🔥 **Identify what is ON TOP before theorising about why a click fails:**
`document.elementsFromPoint(x, y)` names it in one probe. I burned an afternoon on
three wrong theories (viewport width, per-user sidebar state, `useSupportDialog`
server-vs-localStorage persistence) first.

⚠️ OpenBuild's `store` step declares NO `required` key — the word "optional" lives
only in its **title string** — and `useSetupStatus` reads `s.required === true`, so
it is optional and `optionalUnmet` is non-empty FOREVER (nobody configures a remote
template store).

⚠️ The local `nextcloud-vue` checkout did NOT contain `optionalSetupGating` at all.
The deployed behaviour was only visible by reading the INSTALLED
`node_modules/@conduction/nextcloud-vue/dist/` — see [[ncvue-published-dist-vue-runtime-bug]].

Related: [[or-application-schema-drops-unknown-write-fields]].
