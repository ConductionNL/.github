---
name: cnapproot-mounts-a-support-dialog-that-masks-every-click
description: CnAppRoot mounts CnSupportDialog on first open by default, and its modal mask eats every click; adopting the shell cost launchpad 62 of 147 specs
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

`CnAppRoot`'s `supportDialog` prop **defaults to `true`**. It auto-mounts
`CnSupportDialog` as a first-open note, and like every nc-vue dialog it renders
a `modal-mask` whose subtree intercepts pointer events:

    <div data-testid-modal="cn-support-dialog" class="dialog__modal modal-mask">
    subtree intercepts pointer events

launchpad adopted `CnAppRoot` (`launchpad-manifest-tier-3`) and its next
development push run went **62 failed / 85 passed** — 118 `locator.click`
timeouts across a dozen unrelated spec files. The same dialog had broken one
shillinq spec hours earlier and was misread there as a one-off.

🔑 **Dismissal persists per USER**, through the app's own
`/api/preferences/support-dialog-seen` endpoint with a `localStorage` fallback
keyed `cn-support-dialog-shown:<appId>`. So set it ONCE in the Playwright
`globalSetup`, beside `dismissFirstRunWizard`. Without that the suite is also
order-dependent: whichever spec runs first wears the dialog and the rest inherit
a dismissed one — the walkthrough sentinel in the same file already documents
that exact trap for ADR-043's tour.

🔑 **Do NOT pass `:support-dialog="false"`.** That removes a real feature from
real users to make tests quiet. Two other off-switches exist and are equally
wrong for this purpose: `manifest.support.enabled === false`.

⚠️ **A PR being green says nothing here.** The E2E leg is `skipping` on pull
requests and runs only on the development PUSH. The adoption PR was green on
every check, and `app-chrome.spec.ts` survived the push run only because it
happens to dismiss `[data-testid="cn-modal"]` in its own `beforeEach`.

Related: [[a-seed-that-writes-one-key-of-two-reopens-the-wizard]],
[[collecting-a-spec-is-not-running-it]].
