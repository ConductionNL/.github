---
name: gate7-sees-guards-only-through-a-typed-collaborator
description: "Gate 7 resolves a delegated guard only through a typed constructor collaborator one level deep: moving HumaniqRoles into a DI bundle ($this->caller->roles) made it report guarded methods as unguarded."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  visibility: public
---

On 2–3 Nov 2026, HM10 bundled the session, HumaniqRoles, the container and the logger into `CallerContext` for humaniq's controllers. Gate 7 (no-admin-idor) then reported delegated guards as missing:
- `PayrollHandoffController::compile` went from 0 to 1 finding (#796).
- `ThirdPartyReportController::assemble` and `statements` went from 0 to 2 (#801).

Gate 7 follows `$this-><typed property>->isHr()` into the collaborator's class. It does not resolve `$this->caller->roles->isHr()`, so the guard inside `allowedCaller()` became invisible to it. Guards it matches by regex inside the method body (`isAdmin(`, `Http::STATUS_FORBIDDEN`) still count.

**Fix that worked:** keep a typed `private readonly HumaniqRoles $roles;` property, assign it from the bundle in the constructor, and call `$this->roles->...`. Gate 7 went back to 0, the same as development.

**Fix that did not work:** keeping all four collaborators as typed properties in every controller. That pushed five controllers to phpmd CouplingBetweenObjects 13 (the limit is under 13). Use the bundle path everywhere, and the typed property only where gate 7 needs it.

**Related trap:** `OpenRegisterGuardContractTest` builds each guarded class without its constructor. It injects SettingsService by property type, then calls `objectService()`. On guarded classes SettingsService must stay a direct property, or one assigned from a bundle.

**How to apply:** run `check_no_admin_idor.py lib/Controller/*.php` before and after any DI bundling, and compare the counts. A rise means a guard got hidden. A drop means the guard detection was fooled; see [[a-gate-that-cries-wolf-gets-its-silences-believed]].

Related: [[a-gate-that-cries-wolf-gets-its-silences-believed]] · [[a-new-constructor-argument-fails-one-slot-later]]
