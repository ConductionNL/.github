---
name: a-bundled-require-dev-symfony-console-breaks-every-occ-on-nc35
description: "An app whose vendor/ still carries dev dependencies ships symfony/console 6.x, which wins the autoload race on Nextcloud 35 (core calls addCommand from Console 7) and breaks every occ command on the instance; the fix is packaging --no-dev, not composer replace"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

Measured 2026-09-22 on a fresh NC 35.0.1 RC1 instance.

- Enabling hermiq broke **every** `occ` command, not just hermiq's: hermiq's `vendor/` held `symfony/console v6.4.43`, pulled in transitively by dev tools (psalm, robo, consolidation/*; robo pins `^6`). NC 35 core calls `Application::addCommand()`, which only exists in Console 7, and the app's copy won the autoload race.
- It was fleet-wide: **22 apps in apps-extra bundle symfony/console**, all as require-dev. openregister and openregister-authz did the same once enabled. Any of them shipped with dev deps breaks `occ` on NC 35.
- Local relief: `composer install --no-dev` in each enabled app (run on the host; `www-data` cannot write a host-mounted vendor). Then dump the autoloader: moving the directory aside left 119 classmap entries pointing at it.
- ❌ `"replace": {"symfony/console": "*"}` keeps the instance alive but stops psalm and robo installing at all, so the gate clone could not build. ✅ The real fix is packaging: hermiq had no `krankerl.toml` and no `.nextcloudignore`, so a package carried whatever `vendor/` held; a `krankerl.toml` that builds `--no-dev` fixes it.
- Side effect: a `--no-dev` mounted checkout has no `vendor/bin`, so gates must run in a separate clone with a dev install (see [[the-wrong-phpunit-bootstrap-manufactures-failures]]).

Related: [[ocp-stubs-autoloaded-brick-the-instance]] [[nc35-dev-env-on-nextcloud-docker-dev-stable35]]

**CI-side fix, 2026-10-08 (portaliq #1416, precedent thematiq#712, openregister#3775 hit it too):** where CI installs WITH dev dependencies (so `--no-dev` packaging does not apply), set `"config": {"prepend-autoloader": false}` in the app's `composer.json`. Composer then registers the app's autoloader after Nextcloud's, so NC35's symfony/console 7 wins and `occ` (and the e2e seed) works. Safe when no runtime dependency overlaps Nextcloud's own lock; release builds (`--no-dev`) and Lockfile Sync are unaffected. The same clash also made opencatalogi's CI `nextcloud.log` capture step capture nothing.

Second variant, 15 Oct 2026 (integriq#2433, fixed integriq #2687): integriq had `symfony/console ^7.4` as a RUNTIME require (added by #1182 for nextcloud/ocp ^32), so even the `--no-dev` release shipped Console 7.4. On NC 32 (core ships 6.4) the app's autoloader won and every occ command fataled in the Recommendations app (`execute()` without `: int`). 29 more core-provided packages were shadowed (symfony http-foundation, event-dispatcher, string, uid, guzzle, psr/*, brick/math, pki-framework). Fix: `scripts/prune-core-provided-vendor.php` as last `post-install-cmd`, acting only when `COMPOSER_DEV_MODE=0`, deleting the packages listed in `composer.json` `extra.nextcloud-core-provided` (those nextcloud/3rdparty ships on stable32, 33, 34 and master), cleaning installed.json/php and rebuilding the classmap. Release `v0.4.12-unstable.20261015175726` is the first without it. A `--no-dev` build does not protect you when the dependency is a runtime require.
