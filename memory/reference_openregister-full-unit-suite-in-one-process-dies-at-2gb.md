---
name: openregister-full-unit-suite-in-one-process-dies-at-2gb
description: "openregister's whole 'Unit Tests' suite run as one phpunit process dies on PHP's 2 GB memory limit after ~3 h with exit 255 and no summary; it is not a usable gate locally"
metadata:
  node_type: memory
  type: reference
  hub: hub_quality-coverage-and-tests
  originSessionId: 62e319a7-daf0-4874-a9f5-f2d6ed76fcc0
  modified: 2026-12-08T10:40:41.821Z
  visibility: public
---

On 2026-12-08 `vendor/bin/phpunit --no-coverage --testsuite "Unit Tests"` on openregister main ran about 3 hours and then died with `Allowed memory size of 2147483648 bytes exhausted` inside a mock (ObjectWriteConfigGoldenTest), exit 255, no `Tests:` line. With `--no-progress` nothing is printed until the end, so the run looked alive the whole time.

The integrator shards the suite for this reason. Locally, gate a batch of PRs on: php -l, phpstan on changed lib files, the touched tests plus tests named after changed lib classes, `ComponentDependencyRulesTest`, `ComponentDefinitionTest`, `DataProvidersAreAttributesTest` and `tools/sig/modularity_check.py --check`. That is `~/or-lanes/shared/land_batch.sh`.

Also: a test file that passes with "OK, but there were issues!" prints a `Tests:` line instead of `OK (...)`; treat only `Failures`/`Errors` as red.

Related: [[a-green-suite-exits-1-without-a-coverage-driver]] · [[openregister-has-two-architecture-checks-the-modularity-ratchet-misses-component-edges]]
