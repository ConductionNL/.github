---
name: a-golden-that-records-default-args-breaks-on-a-dependency-bump
description: Golden/characterization tests that record a collaborator call with all its DEFAULT parameters (via reflection) go red in CI when the dependency adds a parameter; record only the passed args, by name.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---
On 2 Nov 2026, learniq #1935 and #1936 passed locally but failed CI PHPUnit. Their goldens recorded OpenRegister `saveObject` calls with every default parameter filled in by reflection. CI ran a newer openregister that had added `_validation: true` and `_dedupOverride: false`, so the recorded call no longer matched. The diff showed only those two extra keys. The PRs sat unmerged for hours, and the merge pass just reported them as RED.

**Why:** the fixture had become coupled to the dependency's signature rather than to the behaviour under test. Any upstream release that adds an optional parameter breaks every such golden at once.

**How to apply:** record collaborator calls by the names of the arguments actually passed, and skip defaults (the pipelinq goldens did this from the start). When a lane's PR is red only in CI, read the failing job's diff before blaming flakiness. Related: [[hub_tests-doubles-and-fixtures]].

**Two more ways a golden can be green locally and red in CI (hermiq, 2 Nov):**
- **Stub vs real class:** the local test stub of OR's ObjectEntity::getObject() returned the bare payload, but the real one prepends `'id' => uuid`. CI loads the real class and local runs load the stub, so 94 recorded cases differed by one key. Make the stub mirror the real entity, or run once with the real classes (hermiq has `tools/bootstrap-real-or.php` in the H3 lane).
- **Seeded randomness drifts with test order:** PHPUnit names each new mock class with `mt_rand()`, so a golden seeded with `mt_srand()` draws different values depending on how many mocks earlier tests created. It passes alone and fails in the full suite. Seed a private `Random\Randomizer(new Mt19937($seed))` per case instead.
