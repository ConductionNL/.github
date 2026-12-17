---
name: a-green-suite-exits-1-without-a-coverage-driver
description: "A PHPUnit suite with zero failures returns exit 1 when no xdebug or pcov is installed, so the standing verify-by-exit-code rule reads red on a green suite"
metadata:
  node_type: memory
  type: reference
  originSessionId: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc
  modified: 2026-10-05T03:37:35.280Z
  hub: hub_ci-local-verdicts
  visibility: public
---

**This qualifies the standing non-negotiable "verify by EXIT CODE"** ([[local-verify-then-admin-merge]]).
On a fresh clone with no coverage driver, a fully green PHPUnit suite still exits **1**.

Measured on openregister, 05 Oct 2026, with a control rather than a guess. The suite printed
`OK, but there were issues!` and `Tests: 24889, Assertions: 63314, Warnings: 1, Skipped: 25` —
no failures, no errors — and returned `EXIT=1`. `failOnWarning` and `failOnRisky` are both
`false` in `phpunit.xml`, so the exit code was not coming from the tests. Controlled on a
4-test subset that cannot fail:

| run | exit |
|---|---|
| coverage driver absent | **1** |
| `--no-coverage` | **0** |

It is the `No code coverage driver available` runner warning. CI has a driver, which is why CI's
suite step passed on the same commit. A later `--no-coverage` full run returned `EXIT=0`.

🔑 **Run the suite with `--no-coverage` when you intend to judge by exit code**, and otherwise
read the `Tests: …` summary line for `Failures:` and `Errors:` rather than trusting `$?`. A red
exit code is not a red suite on these repos.

Two consequences in the same programme:
- These clones cannot measure coverage at all — no xdebug, no pcov, and no pecl or phpize to
  add one — so a coverage-guard verdict can only be projected arithmetically from the base
  branch's green push run, never confirmed locally.
- A different coverage trap looked like a missing-tests failure and was not:
  [[phpunit-discards-coverage-for-a-test-that-touches-an-unlisted-class]].

Sibling trap found the same day: `TMPDIR` pointed inside the clone fails
`MigrationVersionBumpCheckTest::testANonRepositoryRefusesToGiveAVerdict`, because the test makes
a directory under `sys_get_temp_dir()` and asserts the migration check gives *no verdict* there
on the grounds that it is not a git repository. Put the lane's `TMPDIR` in a **sibling directory
outside** the clone; it isolates the phpstan and pdepend caches just as well.
