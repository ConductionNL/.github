---
name: repairing-the-box-by-hand-then-testing-on-it
description: "I hand-repaired the dev instance, then \"verified\" a fix against it; the tests passed locally and failed on a clean CI install, because the repair was the thing under test."
metadata:
  node_type: memory
  type: reference
  originSessionId: ecc457a5-7782-4e05-93c5-01a7902a94e9
  modified: 2026-09-03T05:38:19.613Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

🔴 **A BOX YOU JUST REPAIRED BY HAND IS NOT A TEST ENVIRONMENT FOR THAT REPAIR.**

Measured 2026-09-03 on dossiq. Sequence:

1. Found that `x-openregister-calculations` were missing from the live task
   schema, so `isTerminalStatus` never materialised.
2. Fixed the *resolver* bug and, to repair the instance, ran
   `reconcileSchemaDeclarativeConfig()` **by hand** over `php -r`.
3. Wrote e2e assertions for `isTerminalStatus` and `daysUntilDue`. Green locally.
   Merged.
4. The `development` **push** run's E2E job failed on exactly those two tests.

The dev box had the calculations *because I had put them there manually*. A
clean install never would: `SettingsService::loadConfiguration()` called the
schema-KEYS reconciler but never the ANNOTATIONS one, so the blocks declared in
`dossiq_register.json` never reached a live schema on a fresh instance.

🔑 **After hand-repairing state to unblock yourself, ask: what INSTALLS this
normally, and does that path actually run?** Grep the install/import entry point
for the call. If nothing calls it, the hand-repair *is* the missing feature.

🔑 **Reproduce the fresh state before trusting a green test.** The conclusive
check was to strip the schema back and run the real import both ways:

```
import as shipped      -> blocksCase only        (the defect)
import with the fix    -> isTerminalStatus, daysUntilDue, daysOverdue
```

⚠️ **PRs into `development` SKIP E2E; the PUSH run has it.** So this only
surfaced *after* merge. When a change depends on install-time state, check the
push run on `development`, not just the PR's checks. Same family as
[[e2e-lies]] and [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

The redeeming part: the assertions were written against the API and asserted a
NUMBER (`daysUntilDue === -2`), not mere presence. A UI-level or
existence-only check would have passed on CI too and shipped the defect.

Related: [[a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema]].
