---
name: ocp-stubs-autoloaded-brick-the-instance
description: An app autoloading the nextcloud/ocp dev stubs shadows core OCP classes and kills the WHOLE instance with an
metadata:
  node_type: memory
  type: reference
  originSessionId: 0636a502-1c54-4b60-a79a-4e1d23324e7e
  hub: hub_build-deps-e2e
  visibility: public
---

**A `composer install` in one app can brick the entire Nextcloud instance.**

`nextcloud/ocp` is a **require-dev STUB** package — NC API signatures for Psalm/PHPStan, no implementation. If its psr-4 map reaches the RUNTIME autoloader, `OCP\*` resolves to the stubs instead of core, and a version skew becomes a **compile-time fatal**:

```
PHP Fatal error: OC\Settings\Manager::getAdminDelegatedSettings() has #[\Override]
attribute, but no matching parent method exists in lib/private/Settings/Manager.php:339
```

Stubs pinned `^31.0` on an **NC 34** instance → core's NC-34 `Manager` has `#[\Override]` on a method the NC-31 `IManager` predates → PHP 8.3 fatals at compile time.

**Blast radius is the whole instance, not the app:** `occ` dies, `occ app:list` returns **0 apps**, `/apps/<or>/api/*` 404s, other apps 500. Seen 2026-07-12: pipelinq's dashboard lost every KPI/chart because OpenRegister's aggregation endpoints were unreachable.

**The diagnosis trap:** on-disk core is perfectly consistent. `grep` shows `IManager.php` DOES declare the method, and `ReflectionClass` on the file confirms it. CLI opcache is off, so it isn't staleness either (a `docker restart` does NOT fix it — I tried). The interface that *gets loaded* is simply not the one you grepped. Find the real culprit by scanning **generated** autoloaders, not composer.json:

```bash
grep -l "nextcloud/ocp" */vendor/composer/autoload_psr4.php */vendor/composer/autoload_static.php
```

**Two ways it leaks:**
1. 🔴 `autoload.psr-4` maps `OCP\` → live on EVERY install. (openregister had this; fixed → or#346.)
2. 🟡 `autoload-dev.psr-4` maps `OCP\` → **`autoload-dev` IS baked into the generated autoloader by a plain `composer install`** (dev mode). In this dev topology the app checkout IS the served app, so a routine `composer install` re-bricks the instance. **hermiq, launchpad, openregister all still carry this.**

**Immediate unbreak:** `composer dump-autoload --no-dev` in the offending app(s). Verified: occ alive, 95 apps, aggregations 200, pipelinq 0 console errors.

**DURABLE FIX (done fleet-wide 2026-07-12) — register the stubs in `tests/bootstrap.php`, NOT composer.json.** or#346, hermiq#34, launchpad#139.

```php
// tests/bootstrap.php — AFTER the Doctrine stubs (IQueryBuilder's constants
// reference Doctrine\DBAL\ParameterType and are evaluated at parse time).
if (interface_exists(\OCP\IUser::class) === false) {
    $ocpLoader = new \Composer\Autoload\ClassLoader();
    $ocpLoader->addPsr4('OCP\\', __DIR__ . '/../vendor/nextcloud/ocp/OCP/');
    $ocpLoader->addPsr4('NCU\\', __DIR__ . '/../vendor/nextcloud/ocp/NCU/');
    $ocpLoader->register();
}
```

Dev-only mapping in the dev-only entry point. CI still resolves OCP; the served app's autoloader never can, under ANY install mode. (LaunchPad's bootstrap already did this — its composer mapping was pure dead weight.)

**⚠️ The mapping is NOT simply redundant — I got this wrong first.** Static analysis doesn't need it (PHPStan `scanDirectories`, Psalm `<extraFiles>`), so I removed it outright — but **CI PHPUnit runs standalone on `php:8.3-cli` with no Nextcloud** and its bootstrap loads only `vendor/autoload.php`, so `OCP\*` had nowhere else to come from. Removing it without the bootstrap change breaks CI silently (locally everything passes, because the container supplies real OCP).

**How to verify a change here — reproduce CI, don't trust the container:**
```bash
docker run --rm -v "$PWD":/app -w /app php:8.3-cli \
  sh -c 'php -d memory_limit=2G vendor/bin/phpunit --no-coverage 2>&1 | tail -2'
```
Always take a **baseline with the original files** and compare counts — these suites have pre-existing failures (openregister 115 errors/17 failures, hermiq 6/2, launchpad 16), so "it has errors" proves nothing. Identical counts before/after = neutral.

**Rejected alternatives:** *always deploy `--no-dev`* — a discipline fix for a structural problem, and it fights the workflow (you need dev deps to run tests, in the same dir that's served). *Pin `nextcloud/ocp` to the NC major* — makes the leak survivable rather than impossible, and re-bricks on the next NC major unless every app is bumped in lockstep.

**🟠 SAME BUG, DIFFERENT STUB — the OpenRegister variant (seen 2026-07-18, hrmq live-verify).** It is not only `nextcloud/ocp` that leaks. hermiq's `composer.json` has `autoload-dev.psr-4: {"OCA\\OpenRegister\\": "tests/Stubs/"}` — a **fake `OCA\OpenRegister\Db\OrganisationMapper`** for unit tests. Its DEPLOYED `vendor/composer/autoload_classmap.php` was dumped WITH dev deps, so line ~1151 maps `OCA\OpenRegister\Db\OrganisationMapper → tests/Stubs/Db/OrganisationMapper.php`. hermiq (0.1.80) sorts before `openregister` and registers its classloader first → **the stub shadows the REAL OR mapper for the whole instance.** Symptom is NOT a compile fatal — it is a silent `Call to undefined method OCA\OpenRegister\Db\OrganisationMapper::getDefaultOrganisationFromConfig()` during OR's `ConfigurationService` register import, which **silently blocks the register import of EVERY app** (hrmq, doriath, decidesk all warned identically during `occ upgrade`/`occ maintenance:repair`). Schemas silently stay at their old versions (Employee stuck 0.5.0, Stagiair/WntDisclosure absent) — a classic green-but-dead that only a live materialization check catches. **Diagnose the same way:** `php -r 'require "/var/www/html/lib/base.php"; $rc=new ReflectionClass("OCA\\OpenRegister\\Db\\OrganisationMapper"); echo $rc->getFileName();'` → prints the STUB path, not OR's `lib/Db/`. **Unblock without touching the bind-mount:** `occ app:disable hermiq` unregisters its shadowing autoloader (real OR class then loads) → re-run the import → schemas materialize → `occ app:enable hermiq`. Materialized schemas persist in the DB after re-enable; the shadow only re-bites on the NEXT register re-import. 🔑 A stub can target ANY namespace an app mocks, not just `OCP\`.

**✅ FIXED 2026-07-18 — ConductionNL/hermiq#19 (merged to development, mirrored to Codeberg).** Moved all three stub mappings (`OCA\OpenRegister\` psr-4, `OCA\Talk\` psr-4, `tests/Stubs/OC/` classmap) OUT of `composer.json` `autoload-dev` and into `tests/bootstrap.php` (guarded by `interface_exists`/`class_exists`, exactly like the OCP block already there). Critical gotcha the memory warned about and it bit again: **removing the mapping breaks the SA tools that were silently resolving the stubs via the composer classmap** — hermiq's PHPStan went 0→16 "unknown OCA\OpenRegister\ class" errors, Psalm 3→111. Fix: add `tests/Stubs` to PHPStan `scanDirectories` and Psalm `<projectFiles>` (NOT `<ignoreFiles>` — that excludes scanning → the 111 errors) so SA finds the symbols without the runtime autoloader; Psalm then flagged one `UnrecognizedStatement` on a stub interface, suppressed per-directory for `tests/Stubs`. Verified baseline parity: phpstan `[OK]`, psalm 3, phpunit 1110 — and `OrganisationMapper` no longer in the generated classmap. ⚠️ The DEPLOYED checkout only gets the fix once its branch merges development; a WIP branch still on the old `composer.json` re-shadows on `composer install`. ⚠️ Doing this on a bind-mounted app with uncommitted WIP tripped the WIP-preserve hook (committed the WIP to `wip/preserve-<date>` and detached the served checkout to `github/development`) — recover by `git checkout <wip-branch>` then `git checkout <preserve-commit> -- . && git reset` to restore the exact modified+untracked working state. See [[no-branch-switch]] / [[stale-local-checkouts-fake-wip]].

Related: [[apphost-blank-settings-nc34-load-order]] (same family — "never include OR's vendor/autoload.php"), [[opcache-graceful-override-fatal]] (SAME error text, DIFFERENT cause — that one really is stale opcache and a `docker restart` fixes it; if the restart does NOT fix it, you are looking at this bug instead), [[hermiq-bindmount-docker-cp-writes-checkout]] (hermiq's checkout IS the served app).

## Fleet sweep 2026-07-23 — stubs in composer autoload-dev shadow real classes instance-wide
The recurrence: apps mapped REAL cross-app FQCNs under composer.json `autoload-dev` psr-4/classmap (e.g. `OCA\OpenRegister\ => tests/Stubs/`, also `OCA\Talk\`, `Doctrine\DBAL\`, `OC\`). Releases build `--no-dev` (shared ConductionNL/.github release.yml — CORRECT, verified), so the app store is fine; but the shared DEV INSTANCE runs locally-built (with-dev) vendors, so those stubs enter the runtime classmap and shadow the real classes → 500s instance-wide (hermiq stub→OR ObjectService killed all OR data; also broke WebDAV via a separate OR sabre/xml case = or#2036).
Durable fix (landed on development, GH primary + CB mirror): DELETE the cross-app stub psr-4/classmap from composer.json `autoload-dev`; register them at TEST TIME in the phpunit bootstrap(s) via `$autoloader->addPsr4('OCA\\OpenRegister\\', __DIR__.'/Stubs/')` (check BOTH phpunit.xml and phpunit-unit.xml `bootstrap=`). Then a dev `composer dump-autoload` yields 0 stub refs in the classmap → no runtime shadow, while phpunit still resolves the stubs.
🔥🔥 The bootstrap addPsr4 MUST be UNCONDITIONAL. A `class_exists($stubFqcn)===false` guard is POISONED by phpstan's PharAutoloader in a dev vendor (the probe fails through it and the guarded addPsr4 silently no-ops) → suite fails "Class ...ObjectEntity not found". An `instanceof \Composer\Autoload\ClassLoader` guard is fine.
Repos fixed: decidesk #349, hermiq #25 (closes hermiq#21), pipelinq #647, zaakafhandelapp #298, scholiq #242 (GH) + CB #109 (scholiq GH/CB dev had diverged → cherry-picked to CB, never force-pushed). Verify per repo: dev-dump 0 refs + unit suite green (baseline-compare any failure to prove pre-existing). ⚠️ or#2036 (OR sabre/vobject^4.5→sabre/xml shadows core sabre → all WebDAV 500) is the SAME class but OR-side; dev-instance held via runtime `dump-autoload --no-dev` stopgap; durable OR fix still open.
