---
name: a-half-booted-test-bootstrap-autowires-a-di-cycle-until-ram-runs-out
description: "openregister's PHPUnit run took 19 GB + 6 GB swap because tests/bootstrap.php loaded the workspace's UNINSTALLED lib/base.php, caught \"Not installed\", and kept running with a half-built OC::$server; code calling \\OC::$server->get() then autowired a MagicMapper->SettingsService->ValidationOperationsHandler->ValidateObject cycle with no cycle detection. Fixed 2026-09-08 in openregister PR #3523 (d8127188a)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 267eb13e-c2e5-4717-bae0-2b9c91a967f9
  modified: 2026-09-08T07:00:26.384Z
  hub: dev-environment
  visibility: public
---

**What happened (2026-09-08).** A sibling session ran `phpunit tests/Unit/Search tests/Unit/Service/Object` in openregister from `apps-extra/`. One test (`SaveObjectTest::testHandleObjectCreationReturnsUnpersistedWhenPersistFalse`) grew to 19 GB RSS + 6 GB swap and stalled the whole 24 GB WSL VM. CLI php.ini has `memory_limit=-1` on every PHP version, so nothing stopped it.

**Mechanism, three parts.**
1. `tests/bootstrap.php` walked up to the workspace `server/`, found `lib/base.php`, loaded it; base.php declared `OC` and built `\OC::$server`, then threw `Not installed` (workspace `config/config.php` is a 0-byte file). The catch printed "falling through to pure-unit mode" but `OC::$server` is a typed static that cannot be unset: the process kept a server container with NONE of the app's registrations.
2. `SaveObject`, `ObjectService`, `ObjectsController`, `EntityRecognitionHandler` did `\OC::$server->get(SomeAppService::class)`. Without the app's factories, NC's `SimpleContainer` autowires by reflection and registers only AFTER construction, so a constructor cycle recurses forever (829 levels per 2 s). Inside a booted NC, `Application::registerSettingsServices` breaks the cycle with a factory, so production never sees it.
3. No memory cap in phpunit.xml.

**How I found it.** Per-file sweep with `/usr/bin/time -f RSS=%M` and `-d memory_limit=1G`: 12 of 1,335 files blew the cap, everything else ~60 MB. Then `pcntl_alarm` + `debug_backtrace()` via `-d auto_prepend_file=` printed the live resolution chain from inside phpunit (no xdebug needed). `zend.max_allowed_stack_size` did NOT catch it (PHP-level recursion).

**Fix (openregister #3523).** Bootstrap only boots a root whose `config.php` says `installed => true`; explicit root that can't boot => `exit(1)`. `phpunit.xml` `<ini name="memory_limit" value="2G"/>` (suite peaks 454 MB). The four classes use their injected `ContainerInterface`. Tests that registered services on the fake `OC::$server` now register on the container mock; two had been living off registrations LEAKED from earlier tests in the same process.

**Still open.** 107 `\OC::$server->get()` sites in 26 openregister lib files; 20 of 21 fleet apps have no phpunit memory cap; 19 of 21 boot NC from the workspace in their test bootstrap (opencatalogi/procest die loudly, openconnector/decidesk/hrmq/pipelinq catch and continue). `NoLegacyServerAccessorsSniffTest` is skipped and the sniff does not exist.

**How to apply:** when a phpunit process balloons, `ps --sort=-rss` first; the "88% RAM" after a sweep is mostly page cache (`free -h` buff/cache), which Windows counts inside vmmem until WSL reclaims it. See [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]] and [[a-green-development-may-simply-not-have-run]].
