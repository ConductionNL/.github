---
name: a-read-only-authorization-block-broke-writes-again
description: Adding a read-only authorization block to a schema silently closed create/update for that schema's own service — caught only by Newman, not by any unit test or gate
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

# A `read`-only authorization block closed writes — again, and only Newman saw it

2026-08-20, decidesk. `model-debt-cleanup-schema` gave
`proxy-authorization` (register.d fragment 63) an authorization block
declaring only `read`. Per OpenRegister/ADR-022 semantics, **a block that
names some actions closes every action it does not name** — so RBAC began
refusing `create` for every non-admin and `update` for every non-owner.
Proxy registration and revoke-by-grantor broke.

**What did NOT catch it:** 1073 PHPUnit tests, vitest, Ajv manifest
validation, phpcs/phpmd/phpstan, all 60 hydra gates. Every one of them
reads files or mocks the object service. **Only the Newman integration
collection, hitting the real endpoint against a real register, failed.**

**The fix that is right:** pass `_rbac: false` on the service's own
`saveObject()` calls — a real parameter on `ObjectServiceInterface`
(`saveObject(..., bool $_rbac = true)`, verify before using) — because
this service already enforces a finer-grained domain rule RBAC cannot
express (self-delegation OR chair/clerk).

**The fix that is wrong:** widening the schema block to blanket `create`.
That would let any authenticated user register a proxy for anyone — a
hole, not a fix. When RBAC blocks a legitimate write, ask whether the
caller already authorized it more precisely, before loosening the schema.

Companion to [[declaring-read-only-authorization-denies-writes]] (same
mechanism, previously found in openregister) — this is the consumer-side
recurrence, so the pattern is now confirmed twice, in two repos.

## Verification done before trusting `_rbac: false` (2026-08-20)

The harness flagged this as a possible security weakening — correctly, it
deserves scrutiny. What was checked, in order:

1. `_rbac` is real: `ObjectServiceInterface::saveObject(..., bool $_rbac=true)`,
   documented "Apply register RBAC". Not an invented parameter.
2. The guards are **invoked**, not merely defined (the orphan-auth trap):
   `register()` calls `validateRegistration()` (which calls
   `isAuthorizedToRegister()`) and returns a rejection BEFORE the write;
   `transition()` calls `isAuthorizedForTransition()` with an early return
   before its write.
3. The substituted rule is STRICTER than RBAC's: grantor-self OR chair/clerk,
   which a static schema block cannot express — the reason the escape hatch
   exists at all.
4. Live curl as a real non-admin user: blocked before, works after.

⚠️ This is the FIRST place decidesk passes `_rbac: false`. Any further use
deserves the same four checks — especially step 2, since a bypass paired
with an uncalled guard is a hole with a comment claiming otherwise.
