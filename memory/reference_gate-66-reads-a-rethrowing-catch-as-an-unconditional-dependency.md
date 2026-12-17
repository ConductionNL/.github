---
name: gate-66-reads-a-rethrowing-catch-as-an-unconditional-dependency
description: "Hydra gate-66 (openregister-dependency-shape, ADR-083) fails a container lookup behind a catch that rethrows; it accepts an isInstalled('openregister')-style guard or a catch that degrades, and it is file scoped so one guard per file clears every lookup"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

opencatalogi #1736 (2026-10-05) failed gate-66 with 5 ADR-083 violations: OpenRegister container lookups in `TermRoll.php`, `StatutoryTerm.php` and `WooRequestStore.php`, each wrapped in a `catch` that rethrew. The checker (`check_openregister_dependency_shape.py`) treats that as an unconditional dependency dressed as a conditional one: the app must boot with OpenRegister absent.

Guard forms it accepts: `IAppManager::isInstalled('openregister')`, `isEnabledForUser`, `getInstalledApps()`, `class_exists('OCA\OpenRegister...')`, a local `isOpenRegisterAvailable()`, or a catch that DEGRADES (returns a fallback) instead of rethrowing.

**How to apply:** ask `isInstalled('openregister')` first and refuse by name with the class's own typed exception (pattern in opencatalogi `PublicSearchRunner.php:65`, `ServiceCatalogueService.php:126`). The checker is file scoped: one guard per file clears every lookup in it, and a second guard on a path that always passes the first is an uncoverable branch. Constructor injection of OpenRegister's `ObjectService` is not the answer until ADR-084's `ObjectServiceInterface` exists.

Related: [[a-bundled-require-dev-symfony-console-breaks-every-occ-on-nc35]]
