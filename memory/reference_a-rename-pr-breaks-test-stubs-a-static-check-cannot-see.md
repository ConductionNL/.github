---
name: a-rename-pr-breaks-test-stubs-a-static-check-cannot-see
description: Fleet "names only" PRs passed php -l and name-exists checks yet 3 of 7 broke their own tests; stub namespaces and bootstrap paths need a real run against the branch plus a control
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---
6 Nov 2026, openregister Files and Mcp moves. Seven fleet caller PRs were "verified" by `php -l` and "every new name exists on the branch". Running their touched tests against the branch found three broken:

- filinq: `fleetmove.py` rewrote the first `namespace` of a multi-class stub file, moving 7 unrelated stubs; other stub files kept old names.
- opencatalogi: a moved stub's relative `ObjectEntity` now resolved inside the new namespace.
- integriq: `tests/bootstrap.php` built a stub path from a string list, so no test could start.

Also #6017: a golden built a controller name from a prefix and a hand-picked test list missed it.

**How to apply.** Pick tests by `grep -w` on changed class names. Run each app twice, with its own stubs and with the real openregister tree prepended to the autoloader, and compare against the app's development base: hermiq's 128 stub-only failures were identical there, so they were not the PR's. Use the config's own bootstrap (`phpunit-unit.xml`), and `--filter` rather than a file list, so helpers load. Tools: `~/sig-lanes/arch5/tools/fleet-or.py`, `stubcheck.py`, `stubold.py`. Related: [[hub_tests-doubles-and-fixtures]].
