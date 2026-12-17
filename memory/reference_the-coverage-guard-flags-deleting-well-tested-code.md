---
name: the-coverage-guard-flags-deleting-well-tested-code
description: A change that DELETES well-covered methods from a surviving file fails the coverage guard even though no surviving line lost coverage; deletion-neutral only neutralises whole files.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴 **`FAIL: coverage of the code this change KEEPS or ADDS dropped by X%` can mean
you deleted well-tested code, not that anything got less tested.**

The guard runs `--deletion-neutral` and says so
(`attributed by method name (head 3 file(s), base 39 file(s), ...)`), but that
appears to neutralise **whole files only**. Methods removed from a file that
SURVIVES still shrink the numerator faster than the denominator.

🔑 **Prove it with pcov rather than arguing.** Measured 2026-09-03 on
openregister #3382:

| file | base | head | delta |
| --- | --- | --- | --- |
| ImportHandler.php | 2245/2561 | 2085/2401 | **-160 stmts, -160 covered** |
| ConfigurationSettingsHandler.php | 557/581 | 536/560 | **-21 stmts, -21 covered** |

Covered count fell by exactly the number of statements removed, and a per-method
diff of the two clover reports showed **zero** methods covered at base and
uncovered at head. Airtight: nothing surviving lost coverage.

**Recipe** (the container has no driver by default):
- `pecl install pcov && docker-php-ext-enable pcov`
- `php -d pcov.enabled=1 -d pcov.directory=lib vendor/bin/phpunit --coverage-clover /tmp/clover-head.xml <suites>`
- measure base by SWAPPING the app dir: `tests/bootstrap.php` requires the app to
  sit at `custom_apps/openregister`, so a copy under another name fatals.
- parse `<line type="method">` counts from both clover files and diff.

⚠️ **Do not add tests to unrelated methods to move the number.** That is gaming a
gate, and it buries the finding. Post the arithmetic, and admin-merge if the
gate is measurably wrong for the change.

Related: [[a-stale-vendored-gate-package-invents-failures-and-hides-one]] — same
family: the gate, not the code, was the thing that was wrong.
