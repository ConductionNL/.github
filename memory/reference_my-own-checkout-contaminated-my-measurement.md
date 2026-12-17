---
name: my-own-checkout-contaminated-my-measurement
description: I ran a config experiment in the same checkout I later used to validate an unrelated change, so phpcs measured against a ruleset I had overwritten. Also — ObjectEntity's accessors are magic __call and cannot be mocked; a leading backslash in a listener registration literal breaks app boot.
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-measurement-errors
  visibility: public
---

planix, 2026-08-18. My merge guard REFUSED the same PR twice, and was right both
times. Three defects, all mine, all in work I had just declared verified.

🔴🔥 **1. I CONTAMINATED MY OWN INSTRUMENT.** I ran a gate-65 experiment that
REPLACED `phpcs.xml` with a centralised ruleset, then — in the SAME checkout —
"verified" an unrelated listener change as phpcs-clean. It was clean against the
experimental ruleset, which the branch does not use. CI found 2 errors instantly.
🔑 **AN EXPERIMENT AND A VALIDATION MUST NOT SHARE A WORKING TREE.** Restore the
config from the branch (`gh api .../contents/phpcs.xml?ref=<branch>`) before
measuring, or use a fresh extract per purpose.

🔴 **2. `OCA\OpenRegister\Db\ObjectEntity`'s `getRegister`/`getSchema`/`getUuid`/
`getObject` ARE MAGIC `__call` ACCESSORS.** `createMock()` cannot configure them
(`MethodCannotBeConfiguredException: ... does not exist, has not been specified,
is final, or is static`). The working pattern — already documented in a comment
in `TaskActivityListenerTest` that I did not read before writing my own — is a
concrete anonymous subclass overriding them. **Read the sibling test before
writing the new one.**

🔴🔥 **3. A LEADING BACKSLASH IN A REGISTRATION LITERAL BREAKS APP BOOT.**
`'\OCA\Planix\Listener\X'` vs `X::class` (which yields NO leading backslash).
`class_exists()` tolerates both; resolution does not. The symptom was NOT local:
**nine PRE-EXISTING tests in another class errored with
`Class "OCA\OpenRegister\Db\ObjectEntity" not found`** — a registration failing
during boot takes the other app's classes down with it, so the failure lands far
from the cause. ⚠️ **Suspect your own boot wiring when unrelated tests lose a
cross-app class.**

✅ **The good half:** a merge guard that compares against the BASE's failing set
and refuses anything new caught all three. Verdict shape that worked:
`REFUSE — new failing job(s): ...`, allowing only the jobs the base also fails.

🔑 **THE GATE'S OWN SOURCE IS THE CHEAPEST ORACLE.** Three gates I had written
off as "decisions, not edits" dissolved on reading the checker: gate-13 wanted a
DIRECTORY (`src/dialogs/`, not `src/components/dialogs/`); gate-54 has a
documented `x-external-register` escape for out-of-register targets; gate-57's
blocker vanished because gate-61 explicitly ALLOWS synchronous writes in `*ing`
(pre) listeners — `ObjectDeletingEvent` exists. **Read the checker before
declaring something needs a human decision.**

Related: [[the-merge-gate-had-four-permissive-defects]] ·
[[stub-must-mirror-the-real-class-method-surface]] ·
[[test-doubles-pinned-to-a-signature-that-moved]]
