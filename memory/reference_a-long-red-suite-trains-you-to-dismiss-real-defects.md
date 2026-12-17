---
name: a-long-red-suite-trains-you-to-dismiss-real-defects
description: "11 e2e specs were red for so long I called them pre-existing noise three times — every one was correctly reporting a broken v-model, and the same day a licence gate's control had been shouting the same way"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6e50700b-8d3d-410f-8fa4-6d28df516b4e
  modified: 2026-08-27T11:13:19.153Z
  hub: hub_ci-probe-design
  visibility: public
---

**2026-08-27, nextcloud-vue.** I labelled 11 failing Playwright specs "pre-existing"
and moved on. Three times. I even *proved* it — reverted my work, reproduced the
identical 6-failed/5-passed on clean `development`, and treated that as
permission to ignore them.

**Pre-existing is a statement about WHEN, not about WHETHER.** The control I ran
established only that I had not caused it. It said nothing about whether the
tests were right, and they were:

🔴 **Ten components had a `v-model` that did nothing.** In a Vue 3 library
`props: { value }` + `emits: ['input']` is the Vue 2 contract; Vue 3 compiles
`v-model` to `:modelValue` + `@update:modelValue`, so the prop never arrives and
the emit is never heard. No warning. Every red spec asserted a round trip —
*"clicking a tile emits the MDI value into v-model"*, *"typing round-trips through
v-model"*. They had been naming the defect precisely the whole time.

The tell was in the test NAMES, which I could have read in ten seconds at any
point. I read the failure output instead, saw "expected X received null", and
filed it as flaky.

## The same day, the same shape, twice more

- **A licence gate had stopped gating.** `bundles no package under a non-OSI
  licence` iterated an EMPTY list and passed while 53 packages shipped. Its
  control — *"the tarball really does redistribute third-party code"* — had been
  failing with `Expected: > 10, Received: 0`, which is as clear as a message
  gets. I had scrolled past it twice. See [[the-instrument-reported-success-four-times]].
- **A dialog-stacking spec** measured two masks tied at 9998 and its own comment
  explained why that is a race. Also filed as noise. Also real.

## What to do instead

🔑 **Read the test NAME before the diff.** "emits the value into v-model" is a
claim about the product, not about the test.
🔑 **A suite red for a week is not a suite with a flaky test — it is a suite
nobody has read.** The count stops carrying information; only the names do.
🔑 **Fix the noise or delete it.** A permanently-red gate is worse than a missing
one: it costs the same to run and trains everyone to look away. `13 red` and
`14 red` are indistinguishable at a glance, so the next real failure lands
invisibly.

Result once actually read: **11 → 0**, and the suite is green for the first
time (81 specs, 6752 unit tests). Related: [[a-verification-step-that-only-warns-is-not-a-check]],
[[fixing-one-instance-of-a-defect-class]].
