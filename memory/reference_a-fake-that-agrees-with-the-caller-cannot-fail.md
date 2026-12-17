---
name: a-fake-that-agrees-with-the-caller-cannot-fail
description: "A hand-written test fake whose signature was copied from the calling code, not the real callee, accepts the caller's bug as correct; five dossiq deletes 500'd for months under a green suite."
metadata:
  node_type: memory
  type: reference
  originSessionId: 14950059-ee3a-4cc5-9545-e85698e9eb4f
  modified: 2026-08-31T05:40:43.168Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

When you write a fake by looking at the call site, you encode the call site's
assumptions. If the call is wrong, the fake is wrong in the same direction and the
test passes on the bug.

**dossiq, 2026-08-31.** OpenRegister's real signature is
`deleteObject(string $uuid, $register = null, $schema = null, ...)`.
Five services called `deleteObject($register, $schema, $id)` — all three arguments
transposed. Every delete 500'd on a live instance with *"Did expect one result but
found none"* against `openregister_registers`, because it looked up a register whose
id was really a schema's. A sixth passed `id:` as a **named** argument; there is no
`$id` parameter, so it raised `Unknown named parameter` into a swallowing catch.

`AdvisoryBodyServiceTest` declared its fake as
`deleteObject(string $register, string $schema, string $id)`. Green forever.

⚠️ **One fix is not the class.** `InspectionChecklistService` already carried a
docblock describing this exact defect, found the same way against a live instance
("no checklist has ever been deleted through the UI"). That one instance was fixed
and the class was never swept. Five more were still broken.

🔑 A hand-written fake's signature must be copied from the **callee's source**, and
re-checked when the callee is another app's (nothing type-checks across apps).
🔑 Prefer named arguments at cross-app call sites: a transposition then fails loudly
instead of silently.
🔑 Assert *which slot* a value arrived in, not merely that the collaborator was
called.

Related: [[fixing-one-instance-of-a-defect-class]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
