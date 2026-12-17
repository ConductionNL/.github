---
name: a-fix-can-invalidate-a-test-that-encoded-the-bug-as-correct
description: "integriq had a POSITIVE CONTROL asserting a deep link IS swallowed to the Dashboard. Fixing the swallow turned that test red. The test was not wrong: it encoded the old truth, and the fix invalidated its premise."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-01T19:40:34.253Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

🔴🔥 **A test going red right after your fix does not mean the fix is wrong. It
can mean the test encoded the OLD behaviour as correct.** Read the test before
touching either side.

integriq's `tests/e2e/regression/spa-root-resolution.spec.ts` carried a
deliberate **POSITIVE CONTROL**: `/apps/integriq/sources` under the "wrong"
prefix MUST be redirected to the app root. That was true and worth asserting
while the router base came from `generateUrl('/apps/<id>')`, which returns only
one of the two URL forms Nextcloud serves — so the other form fell outside the
base and was swallowed to the Dashboard.

The control existed so tests 1 and 2 could not pass vacuously on an instance
where the two prefixes are indistinguishable. Good test. Then
[[moving-off-hash-routing-silently-hollows-the-e2e-suite]]'s `routerBase()` fix
made BOTH forms resolve, and the control failed — on the push run, after merge,
because PRs into `development` skip E2E.

🔑 **The distinguishing question: does the test assert a BEHAVIOUR the user
wants, or a LIMITATION that happened to be true?** A limitation-encoding test is
correctly invalidated by a fix. Invert it, do not delete it: here it became
"both prefixes keep their route", which still guards the real regression (the
silently swallowed deep link) rather than guarding nothing.

⚠️ **Look for the author's own instruction first.** This one carried:

> "If this assertion ever fails, the prefix distinction has stopped mattering
> and `appRoot.ts` can be simplified — do that rather than deleting this test."

They predicted the exact situation. Deleting it would have thrown away a guard
whose author had already told me how to keep it.

🔑 A whole helper can become non-load-bearing the same way: `appRoot.ts` (203
lines) existed only to pick the right prefix. It is still CORRECT after the fix,
just no longer necessary — so leave it and say so, rather than folding a
6-spec-file refactor into a bug fix.

Also: a fix that removes a failure mode may make a *fleet* of workarounds
obsolete. Note them; do not rip them out in the same PR.
