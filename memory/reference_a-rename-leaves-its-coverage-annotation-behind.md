---
name: a-rename-leaves-its-coverage-annotation-behind
description: "A renamed class leaves its @uses/@covers annotation pointing at the old name; PHPUnit's strict coverage metadata turns those tests risky and failOnRisky reddens the whole suite, visible only in the one CI cell that runs with coverage"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-that-cannot-fail
  originSessionId: a2e60d1a-3f96-4267-9c36-db609fd6c69e
  modified: 2026-10-16T07:55:39.481Z
  visibility: public
---

# A rename leaves its coverage annotation behind

**Measured 2026-10-15, dossiq.** `phpunit.xml` sets `beStrictAboutCoverageMetadata`
and `failOnRisky`. So a test whose docblock names a class that does not exist is
**risky**, and one risky test reddens the entire suite.

A rename is what breaks it. The class moves; its callers, imports and tests move
with it; and the annotation in a docblock is **the one reference no compiler, IDE
or static analyser follows**. Three renames in one day each left one behind:

- `Service\Termijn\CaseNumberReader` → `Service\CaseNumberReader`
- `Woo\WooWrittenCase` → `Service\Intake\WrittenCase`
- `Service\IntakeConfirmation`, deleted outright

**Why it costs so much.** The strict check only runs in the single CI cell that
has a coverage driver. No local container here has pcov or xdebug, so
`vendor/bin/phpunit` is green on a file CI will reject. Each one was found by a
CI run that had already burned half an hour.

**The guard** is `tests/Unit/Support/UsesTargetsExistTest.php` (dossiq #3969): it
scans every annotation in `tests/` and asserts the target resolves to a file
(`OCA\<App>\Tests\…` under `tests/`, everything else under `lib/`). Milliseconds,
no coverage driver, names the file and the target.

🔑 **Two traps inside the fix itself:**

1. **The guard refused itself.** Its docblock explained the problem by writing the
   annotation out in a sentence. PHPUnit reads one *anywhere* in a docblock, so
   the guard became the thing it refuses. Spell it without the at-sign in prose.
2. **The guard cannot catch a MISSING annotation**, only a dangling one. New tests
   keep arriving without any (7 more the same afternoon, after 49 were fixed).
   Only the coverage cell sees those.

**How to apply:** when you move or delete a class, `grep -rn '@uses.*<OldName>' tests/`
before you push. Derive the list of needed annotations from the failing run's own
report ("executed code that is not listed as code to be covered or used"), never by
guessing. See [[a-green-suite-exits-1-without-a-coverage-driver]] for the sibling
trap in the same area.
