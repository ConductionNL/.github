---
name: the-setup-wizard-modal-mask-fails-e2e-suites-wholesale
description: "An unmet setup step opens CnSetupWizard, whose modal mask intercepts every click, so a whole E2E suite fails as click timeouts; fix the seed, never try to dismiss it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-31T04:47:06.408Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

decidiq's development E2E reported **45 failed / 123 passed**. Not 45 defects —
one. Tallying the interception lines in the job log gave 228
`intercepts pointer events` naming
`__modal modal-mask" data-testid-modal="cn-wizard-dialog"`, and
**76 × `locator.click: Test timeout of 20000ms exceeded`**.

**The timeout is the disguise.** A covered element is visible, enabled and
stable, so Playwright waits the full 20s and reports slowness. TALLY the
`intercepts pointer events` lines before believing a timing story —
[[a-stable-element-that-cannot-be-clicked-is-covered-not-slow]].

🔴 **DO NOT WRITE A `dismissWizard()` HELPER.** When a required step is unmet,
`CnAppRoot` renders the wizard with `:cancellable="false"` — no Escape, no
Cancel. A dismissal helper cannot work, and copying one from a passing app is
worse than useless: shillinq's targets `#firstrunwizard` (Nextcloud core's,
which `quality.yml` disables for the **axe** run only), NOT
`cn-wizard-dialog` (Conduction's `CnWizardDialog`, mounted by
`CnSetupWizard`). Match the `data-testid-modal` in the log to the component
before reusing anyone's fix. **The wizard is a symptom; the seed is the bug.**

**The real cause was a renamed action id.** The seed POSTed
`setup/action/skip-demo-data`; ADR-111's step had been renamed
demo-data → example-set, and `SetupController` implements exactly
`load-example-set` and `skip-example-set`, 404-ing everything else. Fixed in
decidiq #1043 by POSTing `setup/config` with `example_profile=none`, which
closes BOTH steps (`status()` derives `example-set.done` from the profile
being set and `load-example-set.done` from it being `NONE_PROFILE`; the skip
action writes only `DEMO_DECIDED_KEY` and leaves the first open — still
enough wizard to mask every click).

🔑 **The seed had printed `-> HTTP 404` on every run.** A comment called the
tolerance deliberate ("an app whose wizard has no demo-data step answers 400,
and that is not a seeding failure"); a 404 from a *renamed* step landed in the
same branch. Tolerance that cannot tell "no such step" from "renamed step" is
blindness. Assert the state — read the steps back — not the status code:
a 200 says the endpoint answered, not that the wizard will stay shut.
Related: [[cnsetupwizard-translated-only-the-heading]], [[the-accepted-grammar-must-be-the-executable-one]].

⚠️ **CI WILL NOT STOP YOU WRITING THE FORBIDDEN HELPER.** Measured 2026-08-31,
nc-vue #879 added exactly the `dismissSetupWizard()` this entry warns against
and came back **26 checks green, 0 failing**, including `Playwright (e2e)`. It
clicks a close control that does not exist and presses a key a
`cancellable="false"` dialog ignores. It passed because its 5 unit tests
**stubbed the locator** — proving the helper's control flow, never that a real
wizard closes — and no e2e exercised an app whose seed was actually broken.
Closed unmerged; the branch was deleted so nobody revives a green-but-dead fix.

🔑 A stub-backed test of a dismissal helper can only ever prove the helper does
what you wrote. To have any value it must face a wizard that is genuinely
non-cancellable. Same class as [[hub_tests-that-cannot-fail]].

## ✅ VERIFIED 2026-08-31 — and what the mask was hiding

decidiq #1043 merged; the next push run measured:

```
[ci-seed] POST setup/config example_profile=none -> HTTP 200
[ci-seed] setup steps report done — the wizard will not mask the suite.
interceptions: 0   (was 228)
45 failed / 123 passed  ->  3 failed / 140 passed
```

So 42 of the 45 were the one seeding bug.

⚠️ **The mask had been hiding a spec/seed contract mismatch, and removing it is
what made the mismatch visible.** The 3 survivors
(`goals-pages`, `process-configuration`, `dashboard-layout`) assert on data
`ci-seed.sh` never creates — it seeds only governance-body, meeting,
participant, agenda-item, decision, minutes. No goals, templates or KPI rows.

🔑 **The tell that it is not fixable by picking a different profile:**
`SEEDED_GOAL_TITLES` demands five titles drawn from DIFFERENT example sets —
`Amsterdam klimaatneutraal` + `Herzien parkeerbeleid vastgesteld`
(municipality), `Duurzame omzetgroei 2028` + `Operationele effectiviteit 2026`
(company), `Digitale dienstverlening leden` (association). No single
`example_profile` yields all five. The spec was written against the old
behaviour where installing planted EVERYTHING, and decidiq #1024
("ask which example set to load, instead of planting on install") is reshaping
exactly that. Seeding around it would collide with that PR.

**A dropping failure count is not the same as a fixed suite.** Report what the
remaining failures actually are, and check whether an open PR already owns them.
