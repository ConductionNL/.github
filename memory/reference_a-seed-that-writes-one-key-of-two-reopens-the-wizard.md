---
name: a-seed-that-writes-one-key-of-two-reopens-the-wizard
description: buildiq's CI seed set demo_data_decided and not demo_dataset, so the setup wizard masked every click and 36 specs across 7 files failed on locator.click timeout
metadata:
  type: project
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

Converting the demo-data step from one run-action into a **choice + load** pair
made `status()` report the choice done from `demo_dataset`, not from
`demo_data_decided`. buildiq's and shillinq's `tests/e2e/ci-seed.sh` write the
appconfig **directly** and only ever set `demo_data_decided`.

So the choice stayed outstanding, `CnAppRoot` opened `CnSetupWizard`, and its
`modal-mask` swallowed every click. **36 specs across 7 unrelated spec files**
failed with `locator.click: Test timeout of 30000ms exceeded`.

🔑 **The tell is in the call log, not the failure line**:

    <div ... data-testid-modal="cn-wizard-dialog" class="dialog__modal modal-mask">…</div>
    subtree intercepts pointer events

🔑 **URL-navigation tests pass throughout.** Only click-driven ones fail, so it
reads as seven separate broken features rather than one open dialog. shillinq's
own seed comment already records the same shape costing 59 failures across 18
files.

Apps whose seed **POSTs `skip-demo-data`** were never affected: that action
writes both keys itself. Only the ones writing appconfig directly needed
fixing — buildiq#683, shillinq#1490. decidiq sets `example_profile=none` for
the same reason.

Related: [[the-demo-data-e2e-never-made-the-choice-it-asserted]],
[[a-cross-app-leafs-js-half-was-never-loaded]].
