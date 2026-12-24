---
name: a-lifecycle-guard-test-must-resolve-the-guard-through-the-platform-registry
description: "49 of learniq's 52 lifecycle guards had green unit tests yet did not implement OpenRegister's LifecycleGuardInterface, so every guarded transition failed at runtime; test guards by walking the register through the platform registry"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Found 27 Sep 2026 (learniq#983).
- `LifecycleGuardRegistry` (lines 114-122) throws when the `requires` class is not `instanceof LifecycleGuardInterface`; `LifecycleValidationListener` (279-283) does not catch it. Result: transition POST 422, direct PUT/PATCH of the lifecycle field 500; live, a course publish was refused.
- Per-guard tests called each class directly with its old signature, so they could never see it.
- A guard only checks: 17 guards also wrote into the object and had to move to lifecycle actions or ObjectTransitionedEvent listeners (learniq#1005, #1013). A guard cannot redirect the target state (late hand-in got its own `submitLate`, #1008).
- Fix: learniq#1002-#1016. Defence: `LifecycleGuardsImplementInterfaceTest` and `LifecycleTransitionInputsTest` walk every `requires`/`actions` class in the register. That test caught three guards merged on the old signature while the fix was in flight; dropping `implements` on one turned it red, naming the guard.

**How to apply:** any app with `requires` guards needs that register-walk test.

Related: [[a-guard-with-a-full-test-suite-and-no-call-site]], [[a-self-loop-transition-runs-no-guard-and-no-action]]
