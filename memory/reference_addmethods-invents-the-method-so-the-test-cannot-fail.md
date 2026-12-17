---
name: addmethods-invents-the-method-so-the-test-cannot-fail
description: "PHPUnit's addMethods() mocks a method the class DOES NOT HAVE. Four archival test files used it to stub findByUuid on a mapper without that method, so the suite was green while every production call raised Call to undefined method."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-31T17:40:00.000Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

🔴🔥 **`->addMethods(['foo'])` is PHPUnit's API for mocking a method the class does
NOT have.** `->onlyMethods(['foo'])` fails loudly when `foo` is missing. So reaching
for `addMethods` on a method that is supposed to be real converts "this call is
impossible" into a green test.

**openregister, found 2026-08-31.** Five endpoints in `ArchivalController` and one
path in `DestructionService` called `$this->objectMapper->findByUuid($id)`.
`MagicMapper` has no such method: fourteen OTHER mappers define `findByUuid`, which
is exactly what makes the call read as correct, but `MagicMapper` is not one of them,
`AbstractObjectMapper` declares only abstract `find`/`findAll`/`findMultiple`/
`findBySchema`, and there is no `__call` and no trait.

Four test files had to write `->addMethods(['findByUuid'])` to stub it. **The mock
documented the defect** and it read as ordinary setup for months.

## Why it was worse than a 404

Every call site was wrapped in

```php
} catch (\Exception $e) {
    return new JSONResponse(['error' => '... not found'], 404);
```

`Call to undefined method` raises a PHP **`Error`**, and `Error` does not extend
`Exception` — they only share `Throwable`. So the catch never fired and the endpoints
answered with an uncaught fatal instead of the 404 they were written to return
→ [[an-error-handler-that-throws-hides-the-error-it-was-formatting]].

🔑 **`catch (\Exception)` cannot catch a PHP `Error`.** Any handler meant to be a
backstop wants `\Throwable`.

## How to find it

```
grep -rn "addMethods(\[" tests/
```
Then, for each, ask whether the method is supposed to exist. Two of the four here
were pure dead invention: `LegalHoldServiceTest` and
`DestructionCertificateContentTest` stubbed `findByUuid` on a service that never
called it.

🔑 The fix is `onlyMethods([... 'find'])` plus repointing the `->method('findByUuid')`
expectations. Doing that turns the suite from green-on-a-lie into a real check: it
now fails if `find` ever disappears.

⚠️ **Expect the first CI run after the fix to go red, and read it.** Switching the
production call to the real `find()` made 14 tests error with *"Typed property
MagicMapper::$logger must not be accessed before initialization"* — the partial mock
no longer stubbed the method being called, so the REAL method ran. That is the
correct signal, not a regression: it says the test was never exercising this path.

Same family as [[a-stub-swallows-the-move]] and the rest of
[[hub_tests-that-cannot-fail]].
