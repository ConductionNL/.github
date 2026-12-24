---
name: a-mutant-that-drops-a-recursion-guard-can-oom-the-machine
description: "1 Nov 2026 global WSL OOM: a mutation run removed a re-entry guard, the golden recursed without end, phpunit hit 13 GB and killed both coordinators and every lane; -d memory_limit is NOT a cap because phpunit.xml <ini> overrides it - use prlimit --as"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-that-cannot-fail
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  visibility: public
---

**What happened (1 Nov 2026, 12:34):** a SIG lane mutation-checked opencatalogi's CatalogScopePendingListener. The mutant removed the `self::$running` re-entry guard, and the golden case "backfill fires the event again" then recursed without end. One phpunit reached 13 GB RSS. The kernel OOM-killed Chrome, and with it the coordinator session and all 13 lanes died; 4.5 hours were lost. It nearly happened again at 17:10 on the re-run.

**The trap inside the fix:** `php -d memory_limit=512M` does NOT cap a phpunit run when phpunit.xml carries `<ini name="memory_limit" value="2G"/>`, which dossiq has: PHPUnit applies the `<ini>` at runtime and overrides `-d`. `prlimit --as=<bytes>` limits the address space from outside and cannot be raised.

**Rule:** run every mutant and every golden re-run as `prlimit --as=1610612736 timeout 120 php -d memory_limit=512M vendor/bin/phpunit ...`. A mutant killed by the cap counts as killed. Mutating recursion guards, loop bounds and cycle-detection state is exactly the case that runs away. It is in `~/sig-lanes/shared/BRIEF.md`.

Related: [[pkill-by-name-kills-other-sessions-runs]], [[phpunit-goes-red-on-risky-only-when-coverage-runs]].
