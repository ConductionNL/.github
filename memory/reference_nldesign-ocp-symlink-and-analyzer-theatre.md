---
name: nldesign-ocp-symlink-and-analyzer-theatre
description: "nldesign vendor OCP symlink must be RELATIVE (../../../../../lib/public) to work in container AND host; composer '|| echo skipping' made phpstan/psalm/phpmd theatre (297 phantom errors, exit 0)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 8567f7d8-76cd-42e0-8782-0a40ca167d08
  modified: 2026-07-23T17:41:45.638Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

🔥 **nldesign `vendor/nextcloud/ocp/OCP` is a SYMLINK, and its target decides
whether static analysis works at all.** Found 2026-07-23 during the market-gap
build wave.

- Original target: absolute `/var/www/html/lib/public` → resolves ONLY inside
  the nextcloud container (bind-mounted app), **dangles on the host** → phpstan
  and psalm resolved zero OCP symbols → **297 phantom "class not found" errors**.
- Nobody noticed because `composer.json` wrapped phpmd/psalm/phpstan in
  `|| echo '... skipping'` — **exit codes swallowed, check:strict = ALL CHECKS
  PASSED regardless** (same theatre class as shillinq `composer test:all`).
- **Fix (applied)**: `ln -sfn ../../../../../lib/public vendor/nextcloud/ocp/OCP`
  — the RELATIVE link resolves in BOTH environments: container
  (`/var/www/html/custom_apps/nldesign/...` → `/var/www/html/lib/public`) and
  host (`workspace/server/apps-extra/nldesign/...` → `workspace/server/lib/public`).
  vendor/ is untracked, so this is per-clone environment state — REDO after any
  `composer install`. There is also an `OCP.bak/` with 931 stubs (nextcloud/ocp
  package); it is NOT what analysis uses.
- composer scripts hardened in-repo (PR #150): analyzers now fail honestly.
  `test:unit`/`test:all` keep their skip-fallback (host has no NC env) — the
  honest test run is **in-container**:
  `docker exec -w /var/www/html/custom_apps/nldesign nextcloud php vendor/bin/phpunit -c phpunit-unit.xml`
- Worktree gotcha: worktrees symlink vendor/node_modules to the MAIN checkout
  (absolute), so in `docker run` the main checkout's vendor must ALSO be
  mounted at its own absolute host path or the autoloader breaks.
- phpstan quirk: "extends unknown class" (HealthController → OpenRegister
  AppHost soft dep) CANNOT be ignoreErrors'd — phpstan mandates excludePaths.

See [[ocp-stubs-autoloaded-brick-the-instance]] (why stubs must never
autoload in the live instance — the symlink scheme is the protection).
