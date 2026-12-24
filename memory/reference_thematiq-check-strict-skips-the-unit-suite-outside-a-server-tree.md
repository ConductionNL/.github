---
name: thematiq-check-strict-skips-the-unit-suite-outside-a-server-tree
description: "In a thematiq clone outside a Nextcloud server tree, `composer check:strict` SKIPS test:all (needs ../../lib/base.php), so its result says nothing about the tests; `phpunit -c phpunit-unit.xml --no-coverage` runs the whole unit suite (~2900 tests, 3 min) in a bare clone."
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-local-verdicts
  originSessionId: da32f26e-cac5-4bdc-aea0-5d9ea87a8029
  modified: 2026-11-17T13:28:05.530Z
  visibility: public
---

2026-11-17, thematiq #1713/#1714. Lane clones under `~/thematiq-sync/` are not inside `server/apps-extra`, so `test:all` prints "SKIPPED: the unit suite DID NOT RUN" and check:strict reports only lint and the analysers. That skip is easy to read past in a long log.

The real verdict without a server tree: `php vendor/bin/phpunit --no-coverage -c phpunit-unit.xml`. It ran 2900 tests in about 3 minutes, exit 0 when green. `phpunit.token-sets.xml` is only the token-set subset; `ShippedSetLicencesTest` and the golden tests are NOT in it.

Also inherited on development (Nov 2026): check:strict reds in `lib/` from cs:check (50 files), phpmd, psalm (CustomTokenSetsBundleSection, DesignTokensMapper:430, LoginCopyService) and one phpstan error. A PR that touches no `lib/` PHP inherits all of them.

Related: [[run-phpunit-in-a-worktree-copy-vendor]] · [[openregister-test-all-has-13-inherited-audittrail-errors-in-a-bare-clone]] · [[thematiq-token-sync-and-new-set-checklist]]
