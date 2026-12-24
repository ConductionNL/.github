---
name: a-stubs-parameter-names-are-a-contract
description: "when callers use PHP named arguments, a test stub whose PARAMETER NAMES differ from the real class passes every local test and fails only in CI, where the real app is installed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-27T13:42:01.120Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

**2026-08-27, learniq #657.** `tests/Stubs/Service/Deferral/DeferredListenerContext.php` declared

```php
public function __construct(private readonly array $entries = []) {}
```

Canonical openregister declares

```php
public function __construct(?string $userId, ?string $orgUuid, array $entries)
```

Eighteen job tests passed locally. **All six PHPUnit cells plus psalm failed in CI** with

```
Argument #1 ($userId) must be of type ?string, array given
```

## Why this is a whole class, not a typo

learniq maps `OCA\OpenRegister\` at `tests/Stubs/`, so the SAME code resolves to
two different classes: a unit run loads the stub, CI installs the real app and
loads that. The asymmetry is the hazard.

🔑 **PHP named arguments bind by NAME.** A stub with the right types and the
wrong parameter names is invisible locally and fatal in CI. Types alone are not
the contract — the names are.

⚠️ **The CI error names the STUB's fiction, not the caller's mistake.** It said
`$userId` must be `?string` given `array`, which reads like a bad call site; the
call sites were fine.

## The guard

`tests/Unit/Stubs/StubSignatureParityTest.php` compares each stub file's
parameter names against the real class. Two paths, both non-vacuous:

- **real app installed** (CI): reflect the loaded class.
- **stub is what loaded** (local): read canonical off disk by walking up for an
  `openregister/` checkout.

It cannot silently verify nothing:
- resolving to the stub while `getenv('CI')` is set is an explicit **failure** —
  that means CI is not testing parity at all;
- a local checkout with no openregister nearby **skips loudly** rather than
  passing.

Mutation-checked by reintroducing the exact bug — the test fails naming `userId`.

## Also, separately

Psalm scans `lib` plus declared stubs and **never sees the sibling app**, so any
cross-app class needs a `<referencedClass>` entry in psalm.xml's `UndefinedClass`
suppress list. Their absence — not the stub — was the psalm failure.

Related: [[a-fake-validates-the-query-you-wrote]],
[[moving-a-class-out-of-an-app-that-stubs-its-new-namespace]],
[[a-mock-validates-your-fixture-not-your-sql]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

- Variant (12 Oct 2026, pipelinq #2458): a test fixture declared integriq's real `CallEvent` class inline. It passed locally because integriq was not installed. CI installs integriq, so the run died with a fatal redeclare. Load cross-app stubs only through the autoload map or behind `class_exists`.
