---
name: pdepend-counts-mixed-as-a-coupled-class
description: "phpmd CouplingBetweenObjects (via pdepend) counts a `mixed` type hint as a class dependency, so typing a controller helper `mixed` can push a class from 12 to 13 and redden phpmd; narrow the value to a scalar first"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-phpmd
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

buildiq #1035 (2026-10-07, wizard `loadAction` rollout): `SetupController` hit CouplingBetweenObjects 13 because pdepend counted the `mixed` parameter type of a new helper as a coupled class. Fix: a `postedDataset()` helper reads the posted id and turns it into a string before `refuseDataset(string)` sees it; coupling back to 12. Return types count too (pipelinq's `DemoSeedService` went 12 to 13 from a new constructor argument plus its return type).

Two related phpmd notes from the same programme:
- A clean phpmd fix for one method can trade one rule for another: replacing a boolean flag with a static factory produced StaticAccess findings (only a partial list was reported).
- A shared `~/.pdepend` cache reported a file as 1001 lines after it was cut to 988; rerun with a private cache before trusting a phpmd count.

Related: [[a-new-static-helper-reddens-development-through-phpmd]] [[shared-analyser-caches-lie-under-parallel-lanes]]
