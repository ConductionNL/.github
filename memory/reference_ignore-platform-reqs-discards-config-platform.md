---
name: ignore-platform-reqs-discards-config-platform
description: "composer --ignore-platform-reqs also discards config.platform.php, so the solver stops respecting the app's declared PHP floor and can write a lock that cannot install in CI"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-12T18:41:01.685Z
  hub: hub_build-deps-e2e
  visibility: public
---

`composer update --ignore-platform-reqs` does **not** only ignore the *local*
machine's PHP version. It also discards **`config.platform.php`** from
`composer.json` — the very thing that pins resolution to the app's declared floor.

Measured 2026-08-12 on `nextcloud-app-template` (declares `<php min-version="8.3"/>`,
`config.platform.php = 8.3`, local PHP 8.2):

- **with** the flag: solver moved `symfony/string v7.4.15 → v8.1.2`, whose
  `require.php` is `>=8.4.1` → a `composer.lock` that **cannot `composer install` on
  the PHP 8.3 CI legs**
- **without** it: exactly **one** package moved, the intended one

🔑 The flag was reached for to work around a local PHP older than the app's floor —
but `config.platform.php` **already** covers that case. The flag was never needed, and
it swapped a loud failure (exit 4, "lock file is not up to date") for a silent one
that only appears on the CI leg matching the declared minimum.

⚠️ I put `--ignore-platform-reqs` in a written recipe and handed it to four subagents.
One measured it, refused it, and reported back. The other three had to be corrected
mid-flight. **A recipe repeated at scale is a defect multiplied at scale.**

✅ Before regenerating a lock, run
`composer validate --no-check-all --no-check-publish` — it names the actual
constraint violation (e.g. *"is in the lock file as `dev-<branch>` but that does not
satisfy your constraint `^1.0`"*) instead of the generic staleness warning, which is
often a different and much smaller problem than "the lock is stale".

✅ After regenerating, **read the lock back** and assert: the packages you named moved
as expected, and **no package now requires a PHP newer than the app's declared floor**.

Related: [[conduction-vs-nextcloud-cicd]] ·
[[my-briefs-amplify-agents-narrow]] ·
[[dependency-bump-no-build-exercises]]
