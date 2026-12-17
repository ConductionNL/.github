---
name: a-test-stub-without-__call-answers-only-what-it-declares
description: "dossiq's tests resolve OpenRegister classes to local stubs; a stub that omits a field the real class has fails loudly in tests and works in production, so the test can never reach the code."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

`tests/Stubs/` shadows the real classes. `OCA\OpenRegister\Db\Organisation`
resolves to `tests/Stubs/Db/Organisation.php`, and a `ReflectionClass` in the
test bootstrap says so plainly.

The real `Organisation extends Entity`, and Entity's `__call` synthesises a
setter for **every declared property**. The stub has no parent and no
`__call`, so it answers only to the accessors it writes out by hand. On
2026-09-01 it carried 7 fields; the real class carries 40-odd.

So `PartnerMigrationService` calling `setType()` died with
**`Error: Call to undefined method`** in the test while being perfectly valid
against the real class. The tests were measuring the stub.

🔑 **The failure mode has two directions, and the quiet one is worse:**
- stub MISSING a real field → fatals in tests, fine in production (loud, cheap)
- stub HAVING a field the real class lost → green tests, fatal in production

🔑 **Verify against the callee's source, not the stub**:
```
grep -E 'protected \?[a-z]+ \$<prop>' <or>/lib/Db/<Class>.php
```
Do this for every property before writing the mapping, then mirror it into the
stub with a note saying it was verified.

⚠️ **A `php -r` probe that requires `vendor/autoload.php` does NOT reproduce the
test environment** — it loads the REAL class and disagrees with the suite. Use
`require 'tests/bootstrap.php'` to probe what the tests actually see.

⚠️ Some real setters are EXPLICIT rather than `__call`-synthesised
(`setGroups`, `setActive` on Organisation) and therefore carry no `@method`
annotation. Absence of `@method` is not absence of the setter — grep for
`public function set…` too.

Same class as [[a-fake-that-agrees-with-the-caller-cannot-fail]] and the
FlowNodeResumeState stub gap found the same day (real class had `set()`,
`isResuming()`, `clear()`; the stub had none).

Related: [[hub_tests-that-cannot-fail]], [[fixing-one-instance-of-a-defect-class]].

## Four instances in one day (2026-09-01), and the fourth was the worst

| stub | divergence | how it showed |
|---|---|---|
| `FlowNodeResumeState` | missing `set()`, `isResuming()`, `clear()` | latent; nothing in lib/ called them yet |
| `Db/Organisation` | missing `setType()` and 6 more | `Error: Call to undefined method`, loud |
| `Event/ObjectCreatedEvent` | declared `getObject(): array`; real returns `ObjectEntity` | **not loaded at all**, so tests SKIPPED |
| `Db/ObjectEntity` | `jsonSerialize()` omitted the top-level `id` | **a correct listener looked broken** |

🔑 **The fourth is the shape to fear.** The real
`ObjectEntity::jsonSerialize()` sets `$object['id'] = $this->uuid` under a
comment reading *"Ensure id is always accessible at top level (not just in
@self)"*. The stub wrote only `@self`. `VergunningaanvraagCreatedListener`
reads `$object['id']`, correctly, so **against the stub it silently returned
early** — the test said the listener was broken when the listener was right.

🔑 **A skip is not a pass, and it hides the next defect too.** Those tests
guarded on `class_exists(ObjectCreatedEvent::class)` and skipped because no
stub was loaded. Adding the stub un-skipped two tests, which immediately found
the `setSchema()` gap, which once fixed found the top-level-`id` gap. Three
defects stacked behind one silent skip.
🔑 `tests/bootstrap.php` loads stubs by explicit `include_once`. A stub file
that exists but is not listed there is not loaded — check the bootstrap, not
just the directory.

Related: [[a-skip-cannot-tell-absent-from-broken]] in
[[hub_tests-that-cannot-fail]].

## The mirror: MOCKING a class that relies on `__call` answers nothing

Same root cause, opposite direction, and it only shows up in CI. buildiq 2026-09-02:

```
MethodCannotBeConfiguredException: Trying to configure method "getChainKey"
which cannot be configured because it does not exist
```

`TaskSequence` / `Task` extend Nextcloud's `Entity`, whose accessors are served
by `__call` and never declared. `createMock(TaskSequence::class)` therefore has
no `getChainKey()` to configure, and **PHPUnit refuses**, failing all six matrix
cells.

🔑 **Fix: build the REAL entity and set its columns.**

```php
$sequence = new TaskSequence();
$sequence->setChainKey($chainKey);          // __call, on a real object: fine
$sequence->setAnchorObjectUuid($objectUuid);
```

This works in BOTH worlds — the local stub declares the same protected columns,
so `__call` serves the same accessors there.

⚠️ **Only CI can show it.** Out of container the stub set loads (and the
bootstrap dies earlier for unrelated reasons); in CI the REAL OpenRegister
classes are on the autoload path, which is what makes the mock refuse. A local
green proves nothing about this class of failure.

🔑 The pair to hold in mind: a **stub** without `__call` answers only what it
declares; a **mock of** a class that depends on `__call` answers nothing at all.
Neither is visible until the other environment runs it.
