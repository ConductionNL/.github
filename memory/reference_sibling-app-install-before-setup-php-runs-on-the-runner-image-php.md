---
name: sibling-app-install-before-setup-php-runs-on-the-runner-image-php
description: "In the shared quality.yml the PHPUnit job installed sibling apps before Setup PHP, so composer ran on the runner image's own PHP (ext-redis 5.3.7) and integriq's lock (symfony/cache 7.4 needs ext-redis >= 6.1) killed every PHPUnit cell in 9+ apps before a single test ran."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-workflow-wiring
  harvested_from: aa9173a9-58db-4f8a-b9b5-3c70afcd255d.md
  visibility: public
---

2026-09-15: keepiq#706 added integriq as a sibling app and all six PHPUnit cells went red with
`symfony/cache v7.4.14 conflicts with ext-redis <6.1` / `ext-redis is present at version 5.3.7`.
The job stopped at "Checkout additional apps", before any test.

Cause: in `ConductionNL/.github/.github/workflows/quality.yml` the PHPUnit job ran "Checkout additional
apps" (which runs `composer install` for each sibling) ABOVE "Setup PHP", so the install used the
runner image's preinstalled PHP and its extensions. The Newman, Playwright and journeydoc jobs already
had Setup PHP first, which is why integriq's own CI and every Newman job installed the same lock fine.
Fixed in .github#779 (Setup PHP moved above the sibling checkout). 11 of 21 apps list integriq as a sibling.

Lessons:
- A sibling's lock that fails only in one job: compare the STEP ORDER of that job with the jobs that pass before touching the lock. Pinning integriq's symfony/cache to 6.4 would have hidden it for one lock only.
- Callers use `@main`, so a reusable-workflow fix lands fleet-wide on merge. Prove it first with a throwaway branch in one app pointing the `uses:` at the fix branch, read that run once, then merge and delete the probe branch.
- Fixing an install step exposes the tests it was hiding: the same probe run surfaced #706's libxml and locator bugs ([[a-green-local-suite-that-ci-reddens-five-ways]]).

Related: [[hub_gates-workflow-wiring]] [[a-green-local-suite-that-ci-reddens-five-ways]]
