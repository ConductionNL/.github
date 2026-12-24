---
name: a-test-stub-extending-ocp-in-the-early-bootstrap-glob-runs-zero-tests
description: "stackiq CI ran ZERO unit tests on every PR for a while: a stub extending OCP\\EventDispatcher\\Event sat one level under tests/Stubs, the early glob loaded it before lib/base.php, and every leg died in the bootstrap (fixed stackiq#1213)"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  harvested_from: e41c3b4a-355a-4017-8780-efa9f001d0f0.md
  visibility: public
---

2026-10-02. All six stackiq PHPUnit legs failed with `Error in bootstrap script: Class "OCP\EventDispatcher\Event" not found` at `tests/bootstrap.php:62`, before any test ran (run 36959707961). Because it failed the same way on development, every PR's red PHPUnit was waved through as "inherited", including #1207 and the Rotterdam CMDB PRs.

- Cause: #1197 added `tests/Stubs/Event/ObjectCreatedEvent.php` extending an OCP class. The early stub glob `Stubs/{,**/}*.php` (line 61) reaches one level deep and runs before `lib/base.php`; `nextcloud/ocp` has no autoload section, so OCP cannot resolve at that point.
- Fix: move the stub two levels deep (`tests/Stubs/OpenRegister/Event/`) and load it after Nextcloud boots, only when `OCP\EventDispatcher\Event` resolves and the real OpenRegister class does not (the pattern integriq's stubs use).
- Once it ran: 1,071 tests, and they immediately exposed two merged PRs (#1209, #1206) disagreeing on whether a usage is public.

**How to apply:** an "inherited" red PHPUnit that dies in the bootstrap is not inherited debt, it is a suite that tests nothing on every PR. Read the first error line; if no test name appears, fix the bootstrap before merging anything else on that repo.

Related: [[phpunit-goes-red-on-risky-only-when-coverage-runs]] a private note
