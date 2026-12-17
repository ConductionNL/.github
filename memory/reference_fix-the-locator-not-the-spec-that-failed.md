---
name: fix-the-locator-not-the-spec-that-failed
description: A bad selector is usually copied across several spec files; fixing only the one CI named leaves the rest red and makes the fix look ineffective.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

🔴🔥 **FIX THE LOCATOR, NOT THE SPEC THAT FAILED.** keepiq's E2E failed on a
strict-mode violation in `tests/e2e/workflows/vault-unlock.spec.ts`. I fixed that
file, merged it, and reported keepiq green. The very next run — on a tree
**containing** the fix — failed identically in
`tests/e2e/spec-coverage/lock-screen.spec.ts`, which carried a byte-identical
locator.

CI names ONE failing spec. A selector is copy-pasted.

🔑 **The last step of any locator fix is `grep -rn '<the locator>' tests/`.**
Do it before opening the PR, not after the next red run.

🔑 **Grep does not mean patch.** The same regex appeared twice more in
`_workflow-helpers.ts` under `.count()` and `.first().textContent()`, neither of
which is strict-mode sensitive. Those were correct and left alone. Read each
hit; a blanket replace is its own defect
([[a-slug-rename-hides-in-array-keys-and-decoy-vocabularies]]).

⚠️ **THE SAME SHAPE ACROSS APPS.** nextcloud-vue 2.40.0 moved the flow palette
out of the sidebar; the stale locator existed in openregister, integriq AND
hermiq. hermiq's lockfile pinned **2.39.0**, where the old surface still exists
and its E2E passed 50/50 — patching it would have BROKEN a working app. Check
the version each app RESOLVES (`package-lock.json`) before treating a shared
pattern as a shared bug. See [[a-retired-surface-leaves-its-css-behind]].
