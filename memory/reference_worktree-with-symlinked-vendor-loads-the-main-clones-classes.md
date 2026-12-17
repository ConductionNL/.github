---
name: worktree-with-symlinked-vendor-loads-the-main-clones-classes
description: "A git worktree whose vendor/ is a symlink to the main clone's vendor runs the MAIN clone's classes (composer's autoloader resolves paths through the symlink): tests pass or fail against the wrong code. Copy vendor instead (30 Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Found by dossiq build lane dq-build-4 on 30 Oct 2026: to save disk it symlinked `vendor/` from the main clone into a second worktree. Composer's generated autoloader maps `OCA\Dossiq\` to a path relative to `vendor/composer/`, which resolves through the symlink to the MAIN clone's `lib/`, so PHPUnit in the worktree exercised the other branch's classes.

**How to apply:** in a worktree, `cp -r` (or `composer install`) vendor, never symlink it; if a test result surprises you in a worktree, check `composer dump-autoload` output / `realpath vendor`. Put it in build-lane briefs. Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]] (same family: a run that silently tests something adjacent).

**Recurred 30 Nov 2026 (thematiq KVK lane G3):** a worktree with `vendor -> ../thematiq/vendor` ran a new TokenReferenceService test green against the main clone, which lacked the feature. Fixed with `cp -a vendor` + `composer dump-autoload` in the worktree; `php -r` with `ReflectionClass::getFileName()` then printed the worktree path. Reconciled advice: copy (`cp -a`) or `composer install` in the clone, never a symlink, and verify the autoload path before trusting a verdict.
