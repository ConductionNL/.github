---
name: two-branches-bumping-a-schema-to-the-same-version-merge-silently
description: "When two branches bump the same OpenRegister schema (or app) to the same version, git merges them without a conflict and one change loses its version step, so on an instance that imported the other its fields never deploy; re-bump above development after every merge"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

Seen twice in one week:

- **stackiq, 2026-10-01**: #1209 and #1206 both declared `module` 0.3.5. On an instance that had imported one, the other's fields would not deploy, because the importer skips a schema whose version is not above the stored one. #1206 moved to 0.3.6.
- **learniq, 2026-10-03**: development bumped `GradeEntry` 0.3.0 to 0.3.1 for its own change; the branch's `courseName` change made the same bump. The merge was clean and the branch's change no longer had its own version step. Fixed by raising to 0.3.2.

Same family for the app version: Nextcloud runs repair steps and `InitializeSettings` only when `appinfo/info.xml` is greater than the installed one, and PHP's `version_compare` puts `-unstable` BELOW `-beta`, so `0.3.8-unstable.X` is not above development's `0.3.8-beta.Y`.

**How to apply:** after every merge of development into a branch that changes a register, diff each changed schema's version against development's and make it strictly higher; do the same for `info.xml` with the same pre-release word development uses. A clean merge is not evidence the versions are right.

Related: [[annotation-only-schema-change-never-deploys]] [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]]
