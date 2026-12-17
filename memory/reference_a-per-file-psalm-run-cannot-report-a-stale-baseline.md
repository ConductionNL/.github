---
name: a-per-file-psalm-run-cannot-report-a-stale-baseline
description: Psalm's UnusedBaselineEntry only ever appears on a FULL run, never on a per-file one, so verifying a refactor file-by-file reports green and the development push then goes red. Cost openregister PR #3532 a red psalm job on 2026-09-08.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

**What happened (2026-09-08).** openregister #3532 refactored ~40 classes off the global container. Its verification ran `psalm --no-cache <touched files>` and `phpmd <touched file>` per file, all exit 0. The `development` push run went red on both. psalm had been green on the five commits before it.

**Why the per-file run could not see it.** Four of the five psalm errors were `UnusedBaselineEntry`: twenty baselined `UnusedParam` entries the refactor made unnecessary. Psalm can only call a baseline entry extra after analysing **everything** the baseline covers. Given one file it has no idea whether another file still needs the entry, so it says nothing. **A per-file psalm run is structurally incapable of reporting a stale baseline.**

The fifth was `UndefinedClass` on `\OC_App::loadApp()`, code that predated the PR: the branch had been unreachable to psalm because the container lookup above it was untyped, and injecting `IAppManager` made psalm analyse it. Fixed with `@psalm-suppress UndefinedClass <reason>` on the METHOD docblock, not inline: phpcs rejects an inline `/** */` ("Inline doc block comments are not allowed").

phpmd's was different in kind but same lesson: `SearchTrailMapper` crossed `ExcessiveClassLength` at 1015 of 1000 lines because the PR added a method. 74 classes in that repo already carry `@SuppressWarnings(PHPMD.ExcessiveClassLength)`; adding it with the reason is the idiom, not a baseline entry.

**How to apply.** Per-file analysis is a fast inner loop, not a verdict. Before opening a PR that touches many files, run psalm and phpmd over the WHOLE tree once, with `--memory-limit=2G` so they are not OOM-killed into a false pass (see [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]]). Budget ~150 s for openregister-sized psalm at 823 MB. See also [[a-half-booted-test-bootstrap-autowires-a-di-cycle-until-ram-runs-out]].
