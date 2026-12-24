---
name: a-first-run-overlay-breaks-every-e2e-that-clicks-behind-it
description: "Fixing an overlay so it finally OPENS breaks every e2e spec that clicks the app behind it — the modal-mask intercepts pointer events and the failure reads as a missing element, not as an overlay"
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

Measured 2026-08-27 on dossiq, fixing `CnAppRoot`'s non-gating setup wizard.

**Making an overlay work is a breaking change to every suite that never had to
account for it.** Before the fix, `optionalSetupPending` short-circuited on the
server's `completed` flag, so the wizard *could not open at all*. No spec in the
fleet had ever seen it. The moment it opened, `navigation.spec.ts` — which
clicks sidebar links and dismisses nothing — timed out:

```
<div ... data-testid-modal="cn-wizard-dialog"> subtree intercepts pointer events
```

🔑 **The failure names an ELEMENT, not the overlay.** Playwright reports
"waiting for locator(…) — element is visible, enabled and stable" and then a
30s timeout. It reads as a broken selector or a missing feature. The
`subtree intercepts pointer events` line is the only tell, and it is buried in
the retry log.

🔑 **Dismissing it in the nav helper is not enough.** That only covers specs
routing through `navTo` / `dismissSupportDialog`. Specs that click directly
still die.

**The fix is one place: seed the dismissal into the persisted `storageState` in
`globalSetup`**, alongside whatever already suppresses the walkthrough:

```js
window.localStorage.setItem('cn-walkthrough-seen:<appId>', '999.0.0')
for (let v = 0; v <= 20; v++) {
  window.localStorage.setItem(`cn-setup-wizard-dismissed:<appId>:${v}`, '1')
}
```

Seed a RANGE of `setup.version` values, not the current one — the key is
per-version, so a later bump silently re-arms it.

⚠️ **The spec that TESTS the overlay must clear those keys and reload**, or it
asserts against something suppressed before it could open — a test that cannot
fail. Same shape as [[a-skip-cannot-tell-absent-from-broken]].

**Blast radius**: every app adopting the library change. Any app whose e2e
clicks the app behind a first-run wizard times out identically. Flagged on the
release PR rather than discovered six times.

Related: [[an-e2e-spec-that-depends-on-ambient-state]],
[[an-e2e-run-over-a-tree-you-are-editing-describes-no-commit]].

## 2026-08-28: the completion key is an OUTPUT, so seeding it closes nothing

New mechanism, and it will recur on every app that gains an optional setup step.

🔴🔥**`SetupController::status()` RECOMPUTES each step from its own evidence and
only then WRITES the completion key.** So `setup_completed_version` is an
**output** of that computation, never an input to it — a seeder that sets it
closes nothing.

🔴🔥**Since nextcloud-vue 2.21, an OUTSTANDING OPTIONAL step is enough to open
the wizard** (nextcloud-vue#806 stopped it short-circuiting on `completed`).
Before that, `completed: true` suppressed the dialog and undone optional steps
were harmless.

Two changes landing the same day combine into a fleet-wide break:

    an ADR-111 `demo-data` step is added   -> a new OPTIONAL step, initially undone
    nextcloud-vue reaches 2.21             -> an undone optional step opens the wizard

**shillinq: 59 failures across 18 unrelated spec files**, every one
`locator.click: Test timeout`. buildiq the same, fixed in buildiq#523.

🔑**The tell is the SPREAD, not the message.** Specs sharing nothing except that
they click are an overlay, never 18 separate bugs.
🔑**Seed each step's OWN evidence key**, read from `status()`:

    country/organisation/rgs  <- legal_country / legal_region / rgs_template non-empty
    administration            <- administration_id non-empty
    seed                      <- setup_seed_done === '1'
    demo-data                 <- demo_data_decided non-empty   <-- the one that bites

`demo_data_decided` is a DEALT-WITH flag, not "objects exist" — writing
`skipped` is what a declining operator leaves, and avoids seeding data the specs
do not expect.

⚠️**The seeder's own guard had the same blind spot**: it computed `undone` and
then tested only `completed`, so it printed "first-time setup complete" while
the wizard was up. **A guard must assert the thing it computed.** Fixed in
shillinq#1324 to fail when ANY step is undone — without that, the next optional
step reproduces this silently.

**Two more lessons (2026-10-04, portaliq palette e2e):** (1) A dismissal helper must never WAIT for the overlay: on an instance already set up the wizard never opens, and waiting the default 90 s per test turned its absence into a failure of every step after it and made one run cost 15 minutes. Look for it briefly and return at once if absent. (2) Close-button names are localised: on a Dutch instance "Close" never appears; try close/sluiten/afsluiten/overslaan/skip, aria-labels, `icon-close`, then Escape, and name what was looked for when giving up. A signed-in admin can get TWO overlays stacked (portaliq's walkthrough tour plus the setup `CnWizardDialog`, which has no close while a step loads); turning both off at source via the manifest's per-user completion flags is what finally worked (see [[a-scoped-css-hash-names-the-component-not-the-app]]).
