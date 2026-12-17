---
name: a-repair-step-without-an-identity-migrates-nothing
description: A migration runs during occ upgrade where there is NO session, so OpenRegister sees 'Anonymous' and refuses every create — and $output->warning() does not fail the upgrade, so it still says "Update successful"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **A repair/migration step that writes through OpenRegister without `runAsSystem()` migrates NOTHING, and says so only in a warning nobody reads.** `occ upgrade` has no user session, so OR resolves the actor as `Anonymous` and refuses `create`.

Measured on decidiq 2026-08-24 — all 14 legacy templates failed:

```
Repair warning: Failed to migrate process-template 20ac9a95-…:
  User 'Anonymous' does not have permission to 'create' objects in schema 'DecisionTemplate'   (×8)
Repair warning: Failed to migrate vve-decision-template e2e93cb6-…: …same…                     (×6)
...
Update successful
```

🔑 **`$output->warning()` DOES NOT FAIL AN UPGRADE.** The step's own summary then read *"0 migrated, 14 skipped"* — a sentence that is true, undramatic, and scrolls past. Every instance that ran this upgrade still has the legacy objects and none of the new ones.

**The fix**: wrap the WHOLE traversal in `$objectService->runAsSystem(fn)` — not each save, or the index build happens outside the identity scope.

🔑🔴 **THE TEST FAKE IS WHY NOBODY CAUGHT IT.** 16 tests asserted the field mapping in detail and were green throughout, because the anonymous `ObjectService` fake simply had no `runAsSystem()` and nothing required it to. **A fake that does not model the contract cannot fail when production violates it** — the wrapper could be deleted and the suite would stay green while every real upgrade migrated nothing. Add the method to the fake so removing the wrap breaks the suite.

⚠️ **Related self-inflicted trap, same day**: killing `occ maintenance:repair` mid-flight (a `timeout N docker exec …`) leaves the instance in **maintenance mode → every request 503**, on a SHARED box. `occ maintenance:mode --off` may report "already disabled" while the real cause is a half-finished upgrade — the tell is `occ status` still saying *"You may use … occ upgrade"*. `occ upgrade` completes it and restores service.

Related: [[a-catch-that-returns-the-legitimate-value-hides-the-bug]] · [[the-instrument-reported-success-four-times]] · [[a-guard-that-cannot-be-set-is-always-off]]

---

## The fleet sweep, 2026-08-25: the gate is UNIVERSAL and three solutions are in use

🔑 **The identity gate is not app-specific.** A safe probe — attempt a create with a deliberately INVALID payload and read WHICH gate answers, so nothing is ever created — returned `IDENTITY-GATE` for all five registers tried (decidiq, shillinq, trust-configuration, stackiq, dossiq). Every one refuses `Anonymous` BEFORE validation. So any step creating objects on upgrade without an identity is broken.

🔴 **`_rbac: false` IS NOT AN EXEMPTION, and it looks exactly like one.** 30 of 45 candidates pass it. shillinq's `InitializeSettings` had **6 write sites and 6 `_rbac: false`** — apparent full coverage — and still produced **8 live failures** that a `runAsSystem()` wrap took to 0. The refusals arrive from writes FURTHER DOWN THE CALL CHAIN, inside services the seeder delegates to, where no per-call flag reaches.

✅ **`currentUser: $adminUser` IS a valid third solution.** shillinq's `RematerialiseConvertedCalculations` documents it as live-verified ("without this, 173 real objects failed to re-save"). Leave those alone — wrapping a proven fix adds risk, not safety.

🔑 **Prefer the scope to the flag**: a per-call flag must be remembered at every write site including ones the step does not make itself; one scope cannot be half-applied and covers a write added later.

⚠️ **A step that SKIPS is indistinguishable from one that SUCCEEDED.** On a seeded instance most report `(0 new)` and never attempt the failing write — so absence of failures on a populated box proves nothing. `app:enable` does not run repair steps at all; `maintenance:repair` enables maintenance mode where NO APPS ARE LOADED, so it only ever runs CORE steps. Repair steps run on `occ upgrade`, or via DI directly.

⚠️ **`IOutput` mixes typed and untyped signatures** (`debug(string): void` but `info($message)`) — a stub must match each exactly.

🔴 **AN INVENTED `@spec` IS WORSE THAN A MISSING ONE.** I tagged a new trait `openspec/specs/repair-steps/spec.md`, a plausible path that resolves to nothing; gate-46 caught it. A missing tag fails loudly, a plausible one reads as traceability that is not there.

Fixed: 26 steps across decidiq/dossiq/shillinq/pipelinq/hermiq. Remaining 18 → .github#574.
