---
name: nextcloud-interfaces-gained-types-in-nc35
description: "Some Nextcloud interfaces changed between 32-34 and 35 (ICache params typed only in 35, IRegistrationContext gained a method in 35), so a test double written against one version is a fatal error on the other and every PHPUnit cell dies before running a test"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Two cases from October 2026, both looking like "all 8 PHPUnit cells red" with zero tests run:
- **dossiq (2026-10-15, #3940):** a test cache helper implementing `OCP\ICache` declared `string $key` etc. NC 32 to 34 declare those parameters untyped; only NC 35 types them. PHP lets an implementation accept more than the interface, never less, so loading the file was fatal on 32-34 and all 8657 tests never ran. Fix: drop the parameter types (keep types that are identical in every version) and document why.
- **OpenRegister (#4499):** NC 35 added `IRegistrationContext::registerAccountScopedSearchProvider`; a test fake implementing the interface lacked it and both NC 35 cells crashed.

Also: a local stub of an OpenRegister class (pipelinq `tests/Stubs/`) hid a changed method signature, so tests passed locally and crashed in CI against the real class. Verify by running the test inside a container with real Nextcloud and OpenRegister classes (`docker exec -u www-data -w /var/www/html/custom_apps/<app> <container> php vendor/bin/phpunit -c phpunit.xml <file>`).

**How to apply:** when every CI cell of one NC version fails at load, read the first fatal, then diff the interface across the NC versions in the CI matrix before touching the test.

Related: [[a-rename-leaves-its-coverage-annotation-behind]]
