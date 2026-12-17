---
name: a-stub-whose-path-and-namespace-disagree-never-loads
description: "A PSR-4 test stub filed at a path that does not match its namespace never loads, so every test needing it dies on \"class not found\" — and the stub's presence makes it look covered."
metadata:
  node_type: memory
  type: reference
  originSessionId: bd5c0ce0-33d2-48cd-9649-94b91e3e1842
  modified: 2026-08-20T11:50:39.814Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

**A STUB THAT EXISTS, IS COMMITTED, AND IS DOCUMENTED CAN STILL NEVER HAVE
LOADED ONCE.** scholiq/learniq (2026-08-20):

- file: `tests/Stubs/Service/AppHost/GenericActionAuthService.php`
- namespace it declares: `OCA\OpenRegister\AppHost\Service`
- bootstrap: `$autoloader->addPsr4('OCA\\OpenRegister\\', __DIR__ . '/Stubs/')`
- ⇒ PSR-4 looks for `tests/Stubs/AppHost/Service/GenericActionAuthService.php`

The two path segments were **swapped**. 12 unit tests died on
`Class "OCA\OpenRegister\AppHost\Service\GenericActionAuthService" not found`,
and the failures were read for weeks as "the local box just lacks openregister"
— a plausible story, because that gap is real for *other* classes. Moving the
file to the PSR-4 path took the suite from **12 errors → 0** (952 tests pass).

🔑 **A stub's DIRECTORY PATH is part of its contract, not filing preference.**
Derive the expected path from the registered prefix + namespace and `ls` it;
do not conclude a stub works because the file is there and reads correctly.

⚠️ **`psalm.xml` may reference the stub by its old path.** After moving one,
grep the analyser configs — psalm fails hard with `Cannot resolve stubfile path`,
which is at least loud. Nothing warns you about the autoloader.

⚠️ **Do not move a stub into `composer.json` `autoload-dev`.** A dev-built
`vendor/` then bakes stubs into the RUNTIME classmap, shadowing the real
OpenRegister/Talk classes instance-wide and 500-ing every app
(openregister#2036). Registering them in `tests/bootstrap.php` keeps them
test-only, and `addPsr4` appends, so a correctly-placed stub still cannot
shadow a real class.

Sibling failures, same family — a test double that is present but inert:
[[a-stub-never-fires-when-the-real-class-is-cloned]] ·
[[stub-must-mirror-the-real-class-method-surface]] ·
[[a-check-that-did-not-run-looks-like-one-that-passed]].
