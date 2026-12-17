---
name: aborting-a-test-bootstrap-on-a-mid-boot-failure-reddens-a-green-suite
description: Making a test bootstrap exit(1) when lib/base.php throws part-way turned all six PHPUnit legs red on humaniq, a suite that passes. The installed-tree check is the real guard; a mid-boot failure must warn and continue.
metadata:
  type: feedback
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

**The distinction that matters.** Two different things can go wrong before a suite runs, and they deserve opposite treatment.

1. **A BARE SOURCE TREE is loaded.** `lib/base.php` declares `OC`, builds `\OC::$server`, then throws `Not installed`. Every later container lookup autowires from scratch and can recurse until memory runs out. This is the 19 GB incident. **Refuse: skip base.php and run pure-unit.** Gate on `config/config.php` declaring `installed => true`.
2. **An INSTALLED tree fails PART-WAY through booting.** On CI humaniq dies on `Undefined constant Doctrine\DBAL\ArrayParameterType::BINARY`, a Doctrine version disagreement between the app's vendor and the server's. **Warn and continue.**

**What I got wrong (2026-09-08).** I treated case 2 like case 1 and called `exit(1)`, reasoning that a half-built container cannot be undone. True, but the trade is wrong: reaching that container needs an autowiring lookup, the fleet now has zero of those in `lib` (a phpcs sniff enforces it), and the 2G phpunit cap bounds a runaway anyway. Aborting turned **all six PHPUnit legs red on humaniq, whose suite is green**. Fixed in humaniq #392, then swept across 18 apps.

**The check that catches it, and why the obvious fixture does not.** Build a fake tree whose `lib/base.php` does nothing but `throw`, with `config/config.php` declaring `installed => true`. An agent found three refinements worth keeping: give the fake base.php a MARKER it defines before throwing, so the probe can tell "entered base.php and it failed" from "skipped base.php entirely" rather than reading the message; run the PRE-FIX bootstrap through the same fixture as a negative control (it must exit 1), or an all-green result proves nothing; and beware a predicate that ALSO needs `dbtype`/`dbhost` (keepiq), which silently takes the not-installed path so the branch under test never runs.

**Also learned:** in filinq and stackiq, `\OC_App::loadApps()` sat AFTER the try/catch, reachable only because the catch used to `exit(1)`. Removing the exit alone would fatal on a class a failed boot never declared. Those calls belong INSIDE the try.

See [[a-half-booted-test-bootstrap-autowires-a-di-cycle-until-ram-runs-out]].
