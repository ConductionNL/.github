---
name: the-setup-wizard-mask-re-arms-on-every-version-bump
description: "CnSetupWizard's dismissal key contains the manifest setup.version, so a suite green for weeks goes red the moment the app is upgraded."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T10:30:14.735Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

`CnSetupWizard` from `@conduction/nextcloud-vue` renders as
`[data-testid-modal="cn-wizard-dialog"]` and **masks the whole viewport**. It is
NOT Nextcloud's `firstrunwizard`, and dismissing that one does nothing for it.

🔑 **The dismissal key carries the version:**

    cn-setup-wizard-dismissed:<appId>:<manifest.setup.version>

So a suite that has been green for weeks goes red the moment the app is
upgraded or `setup.version` is bumped, **in specs that never touched setup**.
Observed on planninq 2026-09-08 straight after an `occ upgrade` moved it to
0.2.20.

**It reads as a timeout on a locator that was fine**, never as an overlay:

    waiting for … [data-testid="cn-nav-settings"] … button
      - element is visible, enabled and stable
      - <div class="modal-wrapper"> … subtree intercepts pointer events

⚠️ **Only the app ROOT mounts it.** planninq's admin-settings specs stayed green
throughout, because they go to `/settings/admin/<app>` and never load
`/apps/<app>/`. So a partial green is not evidence.

**Fix**: seed the key for every plausible version in `globalSetup` before
`context.storageState(...)` is written, so a future bump cannot re-arm it.
See `planix/tests/e2e/global-setup.ts`.

⚠️ **`larpingapp` declares `setup.version: 1` and handles this NOWHERE**
(measured across all 20 apps 2026-09-08). It dismisses the WALKTHROUGH
(`cn-walkthrough-seen:larpinq`) but not the SETUP WIZARD — two different
components in the same library, and handling one says nothing about the other.

🔑 **DISCONFIRMED, so nobody re-chases it:** I suspected larpinq's 61
existence-only tests were a symptom of this mask eating its clicks. They are
not. All 7 of its "Actions menu opens" specs pass locally against a live
instance, clicks and all. Those tests simply have no `expect` after the click
(`await openActionsMenu(page)` and nothing else). The shape is a
test-writing choice, not an overlay artifact.

Related: [[cnapproot-mounts-a-support-dialog-that-masks-every-click]] is the
same failure mode from a different dialog in the same library.
