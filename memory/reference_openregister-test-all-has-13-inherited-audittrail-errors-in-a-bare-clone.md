---
name: openregister-test-all-has-13-inherited-audittrail-errors-in-a-bare-clone
description: "openregister `composer check:strict` in a bare lane clone (Oct 2026) exits 1 on 13 AuditTrail* test errors 'OC\\DB\\Schema\\Table is not loadable'; they are harness errors that pass with the Nextcloud bootstrap, so compare against development before calling a PR red"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Measured on every openregister PR of the screen review, 2026-10-09 to 2026-10-11 (#4514, #4516, #4520, #4560, #4573, #4585, #4589): in a lane clone outside the Nextcloud server tree, `test:all` (about 25,300 to 25,600 tests) reports 0 failures and 13 errors, all in `AuditTrail*` sqlite tests, because the test database helper cannot load `OC\DB\Schema\Table`. The same 13 error on a clean origin/development checkout and pass with the OC bootstrap. `check:strict` therefore exits 1 even when the PR is clean.

A 14th red that also is not the PR: `MigrationVersionBumpCheckTest` fails when TMPDIR is inside the git clone (see the related memory).

**How to apply:** when an openregister check:strict exits 1, read which tests errored. Exactly these 13 AuditTrail* errors (plus nothing else) is the known baseline; anything more is real. Do not report "check:strict green"; report "exit 1, only the 13 inherited AuditTrail harness errors".

Related: [[a-green-suite-exits-1-without-a-coverage-driver]]
