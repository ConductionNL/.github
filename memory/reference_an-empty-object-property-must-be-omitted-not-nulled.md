---
name: an-empty-object-property-must-be-omitted-not-nulled
description: "OpenRegister refuses {}, [] AND null for a non-required object property; only OMITTING the key is accepted, and its own error message advises the null that fails."
metadata:
  node_type: memory
  type: reference
  hub: or-gotchas
  visibility: public
---

A property declared `type: object` and NOT required accepts exactly two shapes.
All five were posted to a running register and read back, 2026-09-08:

    omitted   accepted
    {"x": 1}  accepted
    {}        refused, "expects object but got empty ({})"
    []        refused, the same message
    null      refused, "should be type 'object' but is 'null'"

🔴 **THE REFUSAL OF `{}` NAMES A FIX THAT ALSO FAILS**: "For non-required object
properties, set this to null to clear the field." dossiq #1941 followed that
advice for `statusRecord.evaluatedGuards[].details`, and **every status
transition in the app answered 500** from that merge until #2008 omitted the key
instead. Two rules contradict each other and the message points at the wrong one.

⚠️ **A UNIT TEST CANNOT TELL THE TWO APART.** `GuardSnapshotDetailsTest`
asserted `details` was null and passed on the broken code for as long as it
shipped: it named the shape the fix chose, not the shape the register accepts.
🔑 The register is the authority — POST the shape and read it back.

The controller caught `Throwable` and answered a static 500, so the validation
message reached the log and nothing else; the UI showed a transition dialog that
never closed. Related: [[a-gate-finding-is-a-question-not-an-instruction]],
[[a-guard-test-must-be-mutation-checked]].
