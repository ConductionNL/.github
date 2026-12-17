---
name: a-green-local-suite-that-ci-reddens-five-ways
description: "Five ways a PHPUnit/E2E suite reads green locally and red in CI, all found in the 2026-09-15/16 fleet green-up: libxml loader, risky-under-coverage, stub-resolved double drift, reflection-built promoted properties, anchored row locators"
metadata:
  node_type: memory
  type: reference
  originSessionId: aa9173a9-58db-4f8a-b9b5-3c70afcd255d
  modified: 2026-09-16T10:16:33.428Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Found turning 21 apps green on development, 2026-09-15/16. Each one passed on a developer machine and failed every CI cell, so a local green proved nothing about any of them.

1. **`simplexml_load_file()` / `DOMDocument::load()` return false under the Nextcloud bootstrap.** `lib/base.php:624` installs `libxml_set_external_entity_loader(static fn () => null)`, and that resolver also resolves the primary document. Read the bytes and use `simplexml_load_string()` / `loadXML()`. The connection-registry rollout copied a `ConnectionsDeclarationTest` doing this into 14 apps, plus a `ConnectionReportJobTest` in two; openregister had it in PRODUCTION (`MdtoElementCatalogue`, archival catalogue unreadable on real instances). 🔑 grep the whole clone for the call, never trust a file list; `scripts/coverage-guard.php` is standalone and fine.

2. **Risky tests fail the cell with zero failing assertions.** `failOnRisky="true"` + `beStrictAboutCoverageMetadata="true"` + CI collecting coverage: a test executing a class it neither `@covers` nor `@uses` is risky. `check:strict` runs `--no-coverage` and CANNOT see it, and this box has no xdebug/pcov/phpize. 🔑 read the class list from the CI log's "There were N risky tests:" block, add `@uses` lines, and verify each name resolves (a typo is silently ignored). Never flip `failOnRisky`. An extraction refactor creates new risky tests (portaliq#570 → #572).

3. **A test double of an openregister class dies with a PHP fatal when openregister adds a parameter** (`saveObject()` gained `$_dedupOverride`: 16 doubles in hermiq). The LOCAL suite stays green when `tests/bootstrap.php` resolves the class from the app's own stub. CI fatals on whichever file loads first, so fixing one per cycle takes N cycles. 🔑 compare every double's parameter list against openregister development programmatically, fix all at once, include the shared stub.

4. **`newInstanceWithoutConstructor()` leaves a promoted `?Foo $bar = null` UNINITIALISED**, and `?->` does not save it: PHP throws "must not be accessed before initialization". Set the property explicitly in the test helper (stackiq#1051).

5. **`getByRole('row', { name: /^Title\b/ })` can never match a table row whose first cell is a "Select row" checkbox**: the row's accessible name starts with the checkbox. Match through the cell: `getByRole('row').filter({ has: getByRole('cell', { name: title, exact: true }) })` (keepiq#717). Copied into opencatalogi, stackiq, learniq. 🔑 prove it offline with an HTML replica of `error-context.md` in headless Chromium.

Also learned:
- **An openregister import that drops a schema still answers 200.** The reason is only in the `nextcloud-log-e2e` CI artifact (`[ImportHandler] ... REJECTED by the schema import phase (...)`). Reproduce offline by running openregister's own `PropertyValidatorHandler` / `RelationAnnotationValidator` from development over the register file (an spl autoloader that fetches classes via `gh api` works). Two fleet breakers in one day: #3737 vocabulary, and a repurposed `x-openregister-relation` (buildiq's `{target, type}` shape; canonical is ADR-062 `$ref`).
- **diff-check counts untracked files as changed**: a lane-private `TMPDIR` inside the clone made a 1-file change report 921 files and 82,852 phpcs findings. Keep `TMPDIR` outside the repo.
- **prettier's rewrap can trip `vue/new-line-between-multi-line-property`**; `eslint --fix` on those files reorders imports and fights prettier. Add the blank line by hand.

Related: [[hub_tests-that-cannot-fail]], [[hub_ci-lies]], [[or-gotchas]], [[diff-check-gates-skip-without-hydra-gates-home]].
