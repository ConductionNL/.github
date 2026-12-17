---
name: openregister-dark-suites-programme
description: "🚧 Green openregister's ~2,024 never-run tests (Service/Db/Integration), THEN gate them in CI. Ruben chose 'green then gate' 2026-09-11. Measured baseline, waves, results dir."
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

# openregister dark suites: green them, then gate (started 2026-09-11)

**Decision (Ruben, 2026-09-11):** "Green them, then gate." Not advisory-first,
not delete-the-rest. Fix the suites until they pass inside a real Nextcloud, then
add them to CI as a BLOCKING leg.

**Why they were dark:** `phpunit.xml` sets `defaultTestSuite="Unit Tests"` and CI
runs `phpunit -c phpunit.xml`, so only `tests/Unit` ever ran. See
[[hub_tests-that-cannot-fail]] (defaultTestSuite entry).

**Baseline, measured inside `conduction/nextcloud:34.0.0-apache-soap` + pg16:**

| Suite | Tests | Pass | Fail | Err | Skip |
|---|---|---|---|---|---|
| Integration | 10 | 4 | 0 | 4 | 2 |
| Database | 574 | 424 | 6 | 142 | 2 |
| Service | 1440 | 830 | 27 | 581 | 2 |

Failures: 701 rot, 51 environmental, 6 real defects, 2 unclassified. Raw data:
`~/memcap-work/suites-results/` (categorisation.txt, per-suite logs, junit,
isolated/ per-file runs, leak-proof log).

**Waves:**
1. **Product defects** (lib/): SearchTrail lost `publishedOnly` so
   `GET /api/search-trails` 500s once a trail exists; `DeleteFileHandler.php:88`
   casts a Node to string before its instanceof check (object merge with files
   breaks); the OAS 3.1 meta-schema check rejects valid documents and leaves
   `{keyword}` placeholders unfilled; `deleteObjectsByRegister` is a stub routed
   as `POST /api/bulk/{register}/delete-register`, so it always throws; a stray
   0-byte `--help` file in the repo root.
2. **Cheap test wins** (tests/ only): 12 tearDown `deleteObject($uuid, false,
   false)` calls to named args (~136 tests, whose bodies already passed); reset
   the admin session ActivityProviderIntegrationTest leaks into every later file
   (10); a strong test password (39, password_policy); `Ddn\Sapp` vs `ddn\sapp`
   case in AnonymisationFlow's skip.
3. **Tests aimed at deleted classes** (308): MappersIntegrationTest (103,
   StatisticsHandler), BulkAndHandlers (109, OptimizedBulkOperations),
   SaveObjectHandlers (96, BulkOperationsHandler). Rewrite where the behaviour
   still exists, delete where it does not, per file, stated in the PR.
4. **Hand-constructed controllers** (~160): Controllers (101), ObjectsController
   (59) build controllers with stale constructor args; resolve from the container.
5. **Remaining per-file fixes** (RenderObject, SaveObject, ObjectHandlers, ...).
6. **Gate:** `ConductionNL/.github` quality.yml `phpunit` job (~L3115) already has
   an installed Nextcloud with openregister enabled when phpunit runs, so pass the
   suite list; the merge-base coverage step must use the SAME list; ~9 extra min
   against the 45-min cap.

**How to apply:**
- Every wave needs a real Nextcloud to measure. Agents stand up their own
  isolated instance (never :8080), kill by PID only
  ([[pkill-by-name-kills-other-sessions-runs]]), commit+push after every step.
- Watch for session-order effects: 12 ImportService tests pass ONLY because of
  the admin leak (10/22 alone), so fixing the leak turns them red. Expected.
- MagicRbacHandler's 3 "fail closed as anonymous" tests predate a 2026-06-10
  CLI-no-user bypass (`MagicRbacHandler.php:331`): decide whether the tests or
  the bypass is right before "fixing" either.

## Progress (2026-09-12)

| Wave | State | Outcome |
|---|---|---|
| 1 product defects | ✅ merged #3647 | search-trails 500, Node-cast in DeleteFileHandler, OAS meta-schema rejecting valid docs, bulk delete-register stub, stray `--help` file |
| 2 cheap wins | ✅ merged #3655 | Service 836 → **1,022** passing, errors 576 → 399. tearDown rot was 138 sites, not 136. The admin-session leak was **eleven** files, not one; closing it exposed 15 tests that passed only because of it |
| 3 removed classes | ✅ merged #3658 | only 60 of the 308 named a dead class; the rest were dark because setUp resolved one. Rewrote where behaviour survived, deleted where retired. Found a real defect: `MagicStatisticsHandler` memoised the table list and never cleared it, so a register created later counted zero |
| 4 hand-built controllers | 🚧 `fix/dark-suite-controllers` | 101→98 and 59→55 passing via a container-resolution helper; found `CacheSettingsHandler` reading an `entries` key `getStats()` never had, always reporting `cleared: 0` |
| 5 remainder | 🚧 `fix/dark-suite-remainder` | Database suite is the untouched block (424/574; SchemaMapper and RegisterMapper hold most errors) |
| 6 gate | ⏳ blocked on 5 | **Design settled: it is a ONE-LINE repo-local change**, not a shared-workflow one. Delete `defaultTestSuite="Unit Tests"` from openregister's `phpunit.xml` and `phpunit -c phpunit.xml` runs all four suites. Suite NAMES differ per repo, so passing a `--testsuite` list from the shared workflow would break other apps. Costs ~9 min against the 45-min cap |

🔑 Two agents editing the same test file in different hunks is fine and happened twice; tell each which files the other owns, and merge `origin/development` plus `occ upgrade` before measuring, or a `needsDbUpgrade` instance reddens ~26 unrelated tests.
