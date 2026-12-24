---
name: a-symlinked-vendor-autoloads-the-other-clones-lib
description: "A lane clone with vendor symlinked to another clone's vendor runs PHPUnit against the OTHER clone's lib/: composer's autoload_psr4 $baseDir resolves through the symlink (29 Oct 2026, dossiq lanes)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-local-verdicts
  visibility: public
---

On 29 Oct 2026, to save disk, many screens-round lanes symlinked `vendor` from an integration clone (`R20/DQ-C5/dq/vendor -> R20/INT-DQ-b60/dossiq/vendor`). Composer's `vendor/composer/autoload_psr4.php` builds paths from `$baseDir = dirname($vendorDir)` and `$vendorDir = dirname(__DIR__)`; PHP's `__DIR__` is the symlink's REAL path, so `OCA\Dossiq\` resolved to `INT-DQ-b60/dossiq/lib`. Every PHPUnit run in such a lane tested the integration clone's code, not the lane's change: a "red first, then green" claim proves nothing. DQ-C6 noticed when its new repair class stayed "missing".

**How to apply:** share `vendor` with a hard-link copy (`cp -al <other>/vendor vendor`, no extra disk), never a symlink; node_modules symlinks are fine. Check with `php -r '$m=require "vendor/composer/autoload_psr4.php"; print_r($m);'` that the app namespace points into the clone itself. Treat earlier lane PHPUnit verdicts from symlinked clones as unverified; the integrator's own-clone check:strict is the real one. Same family: [[the-instrument-answers-about-something-adjacent]].


Again 4 Nov 2026 (SIG close-out): reviewers symlinked vendor/ from lane clones; pipelinq#3100 merged on mutants that ran pq15's lib/. The trap is now in ~/sig-lanes/shared/closeout/REVIEW-BRIEF.md: put it in every brief that runs tests, since the memory existed and still did not reach the agents.

Hit again 2026-11-12 (FLEETFIX lane, portaliq: 291 "class not found" errors in a diff check). Copy vendor with `cp -a` and run `composer dump-autoload` after every branch switch; node_modules can stay a symlink.
