---
name: a-retired-surface-leaves-its-css-behind
description: A component that moves a feature elsewhere often leaves the old BEM classes as dead CSS, so an e2e selector still matches a rule and the failure reads as a rendering fault rather than a retirement.
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

🔴🔥 **A RETIRED SURFACE LEAVES ITS CSS BEHIND, AND THAT IS WHAT MAKES THE
FAILURE LIE.** openregister's E2E was red all day on two specs, both waiting 15
seconds for `.cn-flow-sidebar__palette` and reporting "the step palette did not
render".

It rendered. It moved. nextcloud-vue 2.40.0 says so in the component's own
header:

> ⚠️ THE PALETTE IS NOT HERE ANY MORE. A live instance serves SIXTY-FIVE step
> types, and a one-per-row list that long in a 300px column is a scroll rather
> than a chooser. It is `CnFlowStepPickerModal`, opened from the toolbar. With
> it went the Steps tab, and with that the tab strip.

Only the `.cn-flow-sidebar__palette*` **style rules** stayed behind. Nothing in
the failure pointed at a retirement, because the class still existed.

🔑 **THE PAGE SNAPSHOT SETTLES IT IN ONE READ.** Playwright writes
`error-context.md` beside the trace with an accessibility snapshot of the page
at the moment of failure. It showed the sidebar carrying a heading and a Runs
region and nothing else, and the toolbar carrying "Add a step". Read that before
reading any component source.

🔑 **THE NETWORK IS THE OTHER HALF.** `/api/flow/node-catalog` answered 200 with
24 KB of steps on the same run, which rules out "the data never arrived" before
any time is spent on it. Read `*.network` out of the trace zip with python
zipfile.

⚠️ **READ THE VERSION THE APP RESOLVES, NOT A SIBLING CHECKOUT.** A local
worktree had 2.37.0, where the palette IS still in the sidebar, and reading that
source would have "confirmed" the spec was right. `package-lock.json` said
2.40.0. `npm pack @conduction/nextcloud-vue@2.40.0` gets the exact source in
seconds. See [[the-local-nc-vue-checkout-is-not-what-apps-run]].

⚠️ **THE PR CANNOT PROVE THE FIX.** `quality / E2E Tests (Playwright)` is
`skipping` on a pull_request and runs only on the development PUSH. An e2e fix
is verified after merge or not at all.

Fixed in ConductionNL/openregister#3508.
