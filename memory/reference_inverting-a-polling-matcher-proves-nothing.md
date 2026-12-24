---
name: inverting-a-polling-matcher-proves-nothing
description: "Inverting toHaveCount(0) to toHaveCount(1) passed too, because the matcher polls and catches the transient state; disable the ACTION instead."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T10:30:44.566Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

To prove a new assertion is load-bearing, I inverted it. Both directions passed.

    await expect(rows.filter({ hasText: doomed })).toHaveCount(0)   // passes
    await expect(rows.filter({ hasText: doomed })).toHaveCount(1)   // ALSO passes

🔑 **Playwright's `toHaveCount` POLLS until the condition holds or the timeout
expires.** After the delete is dispatched the row is still present for an
instant, so `toHaveCount(1)` matches immediately; the row then disappears, so
`toHaveCount(0)` matches a moment later. Both are true at some point in the
window, and neither inversion discriminates.

**The control that works is to disable the ACTION, not to flip the assertion.**
Comment out the confirm click, keep `toHaveCount(0)`, and require the test to
FAIL. That is the only version that answers "does this assertion depend on the
behaviour happening".

Generalises to every retrying matcher — `toBeVisible`, `toHaveText`,
`toHaveURL`, `expect.poll`. An inversion is only evidence when it inverts to
something that can NEVER hold at any instant in the polling window
(`toHaveCount(2)` where only 0 or 1 is reachable), and working that out is
harder than just removing the action.

Found 2026-09-08 on planninq's label-delete test, which had ended on a click
with no assertion at all.
