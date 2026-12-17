---
name: named-args-to-magic-setters-are-no-ops
description: A named argument to a PHP magic setter silently sets nothing — openregister's object locking was a no-op that logged success
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`$this->setLocked(locked: [...])` where `setLocked` is MAGIC (an `@method`
annotation over Nextcloud's `Entity::__call`) **sets nothing**. PHP passes named
arguments to `__call` as an ASSOCIATIVE array, so `$args` arrives as
`['locked' => ...]` and `Entity::setter()` reads `$args[0]` → "Undefined array
key 0" → the property is untouched.

**openregister#2502 (merged 2026-08-15):** `ObjectEntity::lock()` returned
`true` and locked nothing. `LockHandler::lock()` → `MagicMapper::lockObjectEntity()`
then persisted the entity, logged "Locked object in register+schema table" and
dispatched `ObjectLockedEvent` — an audit trail of locks that did not exist.
`unlock()` and soft-`delete()` were broken the same way; `hydrateObject()`
dropped the entire object payload (latent, no caller).

🔑 **A magic method has no signature, so nothing checks how it is called** —
not PHP, not PHPStan, not the tests. The positional call works; only the named
one fails, and it fails quietly.

⚠️ ~100 further `->setX(x: ...)` calls exist under openregister/lib/. Each is a
bug ONLY where that receiver's setter is magic — many receivers declare theirs.
Audit per receiver; a word-based sweep would rewrite correct code.

Found by writing a test for the one branch coverage said was never executed —
see [[read-uncovered-lines-from-the-ci-artifact]].
