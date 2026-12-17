---
name: the-wrong-phpunit-bootstrap-manufactures-failures
description: Running phpunit with --bootstrap overriding the one phpunit.xml declares invented ~109 failures that looked like regressions
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴 **`--bootstrap` OVERRIDES the one `phpunit.xml` declares, and the wrong one manufactures failures that look exactly like regressions.** Measured 2026-09-23 on hermiq: I read 128 failures as "the branch is red" for most of a day. With the bootstrap the config actually declares, the same 2,191 tests give **18 errors and 1 failure**, every one an absent `--no-dev` package.

**What the wrong bootstrap did.** `tests/bootstrap.php` maps `OCA\OpenRegister\Service\Capability\` to the REAL openregister source and registers the `OCA\Integriq\` stubs. `tests/bootstrap-unit.php` does neither. So 99 tests resolved `ToolGrantResolver` from hermiq's own ANALYSIS STUB, which refuses on purpose ("a stubbed grant grammar would make every authorization test pass against a fake"), and 8 more failed on a missing Integriq stub. 109 of 128 failures were the harness, not the code.

🔑 **The control that settles it in one run:** run the same paths against the OTHER bootstrap. If the failure set changes, the harness is the variable. Do this BEFORE reporting anything as a regression.

🔑 **Why an override was needed at all:** hermiq's `vendor/` is a `--no-dev` install (krankerl packaging), carrying neither `phpunit/phpcs` nor `nextcloud/ocp`. The working recipe is a sibling app's binary plus a SHIM that registers OCP and then hands over to the repo's own bootstrap:
`php ../decidesk/vendor/bin/phpunit -c phpunit.xml --bootstrap <shim> --no-coverage <paths>`
The shim must `require` the declared bootstrap, not replace it.

🔑 Same family as [[shared-analyser-caches-lie-under-parallel-lanes]]: the tool answered honestly about a topology I had built wrong.
