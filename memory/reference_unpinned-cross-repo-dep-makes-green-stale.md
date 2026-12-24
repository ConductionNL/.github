---
name: unpinned-cross-repo-dep-makes-green-stale
description: "OpenRegister is installed unpinned at CI time — it can red a whole app's suite with NO commit there, and every green badge predating the change is meaningless"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T08:33:01.638Z
  hub: hub_ci-stale-world
  visibility: public
---

**A fleet app's CI installs OpenRegister from its own branch at run time,
unpinned. So OpenRegister can break another repo's entire test suite without a
single commit in that repo — and the breakage surfaces only on whichever PR
happens to run next.**

Observed 2026-08-15: a **docs-only** opencatalogi PR (`openspec/` only, zero
PHP) failed **all six PHPUnit matrix cells**, 42 errors. `development` was
green. So were all other open PRs.

🔑 **The timestamps were the tell**, not the diff:

| | last PHPUnit run | result |
|---|---|---|
| `development` | 2026-08-14 21:10Z | ✅ |
| every other open PR | earlier still | ✅ |
| the docs-only PR | 2026-08-15 07:57Z | ❌ 42 errors |

Every green badge on that repo predated the OpenRegister change. **A change
that CANNOT break tests breaking tests means the ground moved.**

## The specific defect class: a double pinned to a signature that moved

OR declared `getUuid()`/`getRegister()`/`getSchema()` for real on
`Db\ObjectEntity`; they had been magic via `Entity::__call()`. So:

- `addMethods([...])` → now throws `CannotUseAddMethodsException`
- fix is `onlyMethods([...])` — **but `getId()` is STILL magic** and must stay
  in `addMethods()`; moving all three fails the other way
- 🔴 **TWO things move, not one.** Being really declared also gives a
  **return type** (`?string`). Under `addMethods()` there was no signature so
  an `int` return was accepted; after the fix PHPUnit throws
  `IncompatibleReturnValueException`. The second only appears once the first
  is fixed.

## Verifying a fix like this

🔴 **`php -l` + a grep are SYNTAX checks. Neither runs a test** — that is how
the return-type half reached CI on my first attempt.

🔑 **LOCAL and CI resolve DIFFERENT OpenRegisters.** A local run against an
older checkout fails the OPPOSITE way (`CannotUseOnlyMethodsException`).
opencatalogi's `tests/bootstrap-unit.php` honours `OPENREGISTER_PATH`:

```
docker run --rm -v "$PWD:/app" -v /path/to/CURRENT/openregister:/openregister:ro \
  -e OPENREGISTER_PATH=/openregister -w /app php:8.4-cli \
  php vendor/bin/phpunit -c phpunit-unit.xml
```

⚠️ A worktree needs a **copied** `vendor/`; `.phpunit.cache/` is gitignored yet
**tracked**, so a local run dirties the tree and rides along on `git add -A`.

Related: [[test-doubles-pinned-to-a-signature-that-moved]].
