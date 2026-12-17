---
name: a-fix-proven-on-five-apps-must-travel-with-the-rollout
description: "I fixed the wizard-mask e2e regression on 5 apps, then rolled the same feature to 9 more WITHOUT the fix and turned their development red — PRs into development skip E2E, so nothing warned me."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

ADR-111's setup step is OPTIONAL, and `CnAppRoot` opens the wizard as a full
modal mask while any optional non-info step is outstanding. I had already
diagnosed this (58 red specs on shillinq), and fixed it in 5 apps by settling
the decision in `ci-seed.sh`.

Then I rolled the same feature out to 9 more apps **and shipped none of them
the seed fix**. Every one went red on development the moment it merged. The
call log is unmistakable and identical each time:

    locator resolved to <button ...>  - attempting click action
    <ol class="cn-wizard-dialog__progress"> from <div role="dialog" aria-modal>

The element is found; the click never lands.

🔑 **The rollout, not the first app, is the unit of work.** Fixing an instance
and then re-shipping the same feature elsewhere re-ships the defect →
[[fixing-one-instance-of-a-defect-class]].

## Why nothing warned me

**PRs into `development` do not run E2E** (`!(pull_request && base_ref ==
development)`). So all 9 PRs were green on 35-46 checks, and the FIRST
execution of the e2e tier happened after the merge, on the shared branch. A
green PR here says nothing about the tier that matters.

⚠️ Corollary that bit twice more in the same hour: **the same merge is the
first run of any NEW spec too.** My demo-data spec had never executed on 6 of
the apps that carried it.

## Two more discovery traps in the same rollout

- **openregister runs a DIFFERENT playwright config in CI** —
  `tests/e2e/ci/playwright.config.ts`, an explicit allow-list where "nothing
  runs unless named here". I read the ROOT config, concluded the spec would
  run, and it has never executed. → [[a-check-that-reads-the-source-cannot-see-the-artifact]]
- **a hand-edited l10n `.js` catalogue can never satisfy `--check`**, because
  the check REGENERATES it from the `.json` and compares. Run the repo's own
  `scripts/build-l10n-js.js`; my near-identical hand edit still read "Stale".

## And one instrument that lied in my favour

`test.use({ storageState })` copied from openregister (whose default project
uses Basic auth) into learniq, which writes its state to a DIFFERENT path.
The whole describe failed in **2ms** on ENOENT — before any assertion. A
sub-10ms "failure" is a setup fault, never a real one.
