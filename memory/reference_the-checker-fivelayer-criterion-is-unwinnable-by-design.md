---
name: the-checker-fivelayer-criterion-is-unwinnable-by-design
description: CommonGroundChecker fivelayer criterion WARNs on every Nextcloud app because it substring-matches paths and README ("ui" in rebuild/Uuid/guide, "rest" in interest); no honest repo change passes it, only a fork fix
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-measurement-errors
  visibility: public
---
The `fivelayer` criterion (`src/lib/checkers/fiveLayer.ts` in the fork, see [[commonground-checker-fork]]) passes only when exactly ONE of the five Common Ground layers is detected, and detects them with raw `String.includes` over every tracked path plus README + publiccode text. No word boundaries, no segment matching, no docs/tests exclusion, no explicit declaration read.

Measured 2026-11-12: openregister main hits all 5 layers (8441 `service` path hits; `ui` matched `StateHistoryRebuildJob.php`, `ObjectUuidTrait.php`, `user-guide/`). All 19 fleet apps on development WARN. Control: README "A register for objects." passes, "Build a register for objects." warns.

Rule: do not spend a lane on making it pass in an app; that is gaming. The fix is in the fork (segment/word-boundary matching, declared layer wins). Write-up with proposed patch: `~/memcap-work/sig/cg/FIVELAYER-CRITERION-BUG.md`. Related: [[the-checker-floor-and-where-it-is-enforced]].
