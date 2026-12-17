---
name: adopting-cnapproot-brings-a-setup-wizard-that-masks-every-click
description: Rooting an app on CnAppRoot opens the manifest setup wizard, whose dialog intercepts every click, even when the setup reports itself completed
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

`CnAppRoot` opens `CnSetupWizard` while ANY step is outstanding, optional or not
(nextcloud-vue#806). An app that did not previously root on `CnAppRoot` has never
met its own wizard, so nothing in its e2e accounts for one.

⚠️ **`completed` is not `settled`.** launchpad's `GET /api/setup/status`
answered `"completed": true` while still reporting
`steps: { "demo-data": { done: false }, "load-demo-data": { done: false } }`.
The wizard opened on a setup that called itself complete.

`cn-wizard-dialog` is an `aria-modal` that INTERCEPTS POINTER EVENTS, so every
click lands on the dialog and the failure names a button the same log calls
visible, enabled and stable.

**Measured 2026-09-05 on a clean local instance:** wizard up, dashboard-sharing
failed 4 of 4; choice recorded, runtime-shell-canEdit and add-widget-modal went
to 10 passed, 0 failed.

**How to apply:** settle it ONCE in `globalSetup`, by recording the CHOICE
(`POST /api/setup/config` with the step's `configKey`), not by writing the
completion key. The choice is what marks both the choice step and its dependent
`run-action` done. Settling per spec makes the suite order-dependent, because the
marker is per user.

Related: [[cnapproot-mounts-a-support-dialog-that-masks-every-click]],
[[a-seed-that-writes-one-key-of-two-reopens-the-wizard]],
[[a-runtime-manifest-that-replaces-the-bundled-one-blanks-the-app]].
