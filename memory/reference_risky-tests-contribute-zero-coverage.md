---
name: risky-tests-contribute-zero-coverage
description: "With beStrictAboutCoverageMetadata=true, a PHPUnit 10 test whose @covers class calls an unlisted class is risky and its coverage is discarded; fix with @uses, not new tests"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---

Found 2026-11-12 by lane ORCOV-B on openregister: phpunit.xml sets `beStrictAboutCoverageMetadata=true`. A test with `@covers`/`#[CoversClass]` that executes any lib class not listed in `@covers`/`@uses` is marked **risky**, and PHPUnit 10 **drops all coverage of a risky test**. In tests/Unit/Controller alone, 1,039 of 9,781 tests were risky. Example: ObjectRelationsController showed 14/242 lines covered while 5 test files exercised it.

The fix is metadata only: add `@uses` (or `#[UsesClass]`) for each class named in the risky message. Script: `~/sig-lanes/orcovb/fixuses.py <phpunit.log> <repo> [--write] [--only-prefix tests/Unit/X]`. The risky check only fires when a coverage driver (pcov/xdebug) is active, so a run with `--no-coverage` never shows it.

**Fleet run, 2026-11-12 (lane CGC):** 17 of 20 fleet apps set the flag (not integriq, larpinq, versioniq). Metadata-only gains, measured with pcov over lib/: dossiq 70.62 -> 79.92 (765 risky), stackiq 52.16 -> 57.94, hermiq 80.06 -> 82.41, decidiq 80.96 -> 82.49, learniq 90.99 -> 91.87, buildiq 81.96 -> 82.40, humaniq 91.38 -> 93.04. Run the script twice: the first fix makes a few more tests visible as risky. Locally, measure with `~/sig-lanes/cgc/tools/measure-ocp.sh APP TAG` (pcov.so plus the OCP autoload shim via PHP_INI_SCAN_DIR); without the shim, apps whose tests load OCP interfaces abort with `Interface "OCP\...\" not found`.

**How to apply:** before writing new tests to lift a coverage figure, count risky tests in a coverage run and fix their metadata first. New tests need @uses for every real (unmocked) class they touch.

Related: [[a-green-suite-exits-1-without-a-coverage-driver]] · [[ci-runs-npm-test-before-test-unit-so-jest-hides-vitest]]

- 2026-11-23 launchpad: 162 risky tests in 59 classes hid 5 points (89.76% to 94.83%; lib/Mcp read 22%, lib/Dashboard 15%). Fixed in launchpad#1656 by adding the @uses that PHPUnit's own risky report lists, in passes until 0 risky. Also: an awk that maps "returned with error code" to the last `=== step ===` header blames test:all for check:strict's own final error line; test:all was green.
