---
name: stub-must-mirror-the-real-class-method-surface
description: A test stub whose method surface drifts from the real class is green locally and red only in CI — PHPUnit picks addMethods/onlyMethods on exactly that difference
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-15T18:40:45.876Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥🔥 **A MAGIC METHOD BECOMING A REAL ONE BREAKS EVERY TEST DOUBLE BUILT ON IT
— IN OTHER REPOS, WITH NO COMMIT IN THEM.**

2026-08-15: OpenRegister published its `ObjectService`/`ObjectEntity` interfaces
(`#2498`, `#2502`). `getUuid()`/`getRegister()`/`getSchema()` went from
`OCP\AppFramework\Db\Entity::__call()` routing to really-declared methods.
PHPUnit chooses its builder on exactly that distinction:

- `addMethods()` throws `CannotUseAddMethodsException` if the method **exists**
- `onlyMethods()` throws `CannotUseOnlyMethodsException` if it **does not**

Fallout, measured: **opencatalogi** 42 errors across 6 PHPUnit cells;
**decidesk** 1. 13 apps mock `ObjectEntity`; only these two went red, because
`getId()`/`getSlug()`/`setObject()` stayed magic. **A mock can legitimately need
BOTH builders** (opencatalogi's `PublicationsControllerTest`).

🔑🔥 **CI installs sibling apps from their OWN branch, so another repo's merge
reddens yours with nothing to bisect locally.** Both apps' `development` went
red on commits that had passed hours earlier.
🔑 **The control that proves it: re-run the app's own last-green workflow run,
unchanged (`gh run rerun <id>`).** Same commit, no diff — if it now fails, the
cause is external. This exonerated 19 dependency PRs in one step.

🔴 **A local stub of the real class must MIRROR ITS METHOD SURFACE, not its
behaviour.** opencatalogi's `tests/Stubs/.../ObjectEntity.php` deliberately kept
the getters magic; once the real class declared them the stub disagreed, and a
stub/class disagreement is **green locally, red only in CI** — the stub's own
comment recorded that trap in the opposite direction and it still bit. When the
real class moves, move the stub in the same commit.

⚠️ **A stub's declared return type must coerce** (`?string` casting non-null):
the `__call()` path it replaces returns whatever was stored, uncoerced, so a
test storing an int TypeErrors against a typed stub getter but not against magic.

## Not every failing assertion is a broken test

decidesk's `testGetSchemaIsMagicButReadable` asserts `getSchema()` **must stay
magic**, with a comment saying that if it ever flips, *"the guard this resolver
replaced would have been correct and this class is redundant"*. 🔑 **That is a
TRIPWIRE, and it fired correctly — flipping it green deletes the signal.** Read
the comment before "fixing" a red assertion; some exist to go red exactly once.

Related: [[test-doubles-pinned-to-a-signature-that-moved]],
[[openregister-contract-programme]].

Concrete case (c16bbb9a, learniq #1274, 2026-09-29): OpenRegister's `AuditTrailMapper::findAll($limit, $offset, $filters)`; the local stub put `$filters` first, green locally, red in CI.
