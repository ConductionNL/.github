---
name: a-read-rule-comparing-a-user-id-to-a-profile-uuid-never-matches
description: "learniq records stored learnerId as a LearnerProfile uuid while read rules and field notifications compared it to the signed-in user id, so pupils could not read their own records; Ruben kept the uuid and added learnerUserId"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq round 5, about 2026-10-04 (PRs #1457, #1469). Credential, ExternalTrainingRecord, ExemptionCase and FraudCase stored `learnerId` = LearnerProfile uuid. Read rules and `{"kind":"field"}` notifications compared it with the user id, so pupils could not read their own records and never got granted/rejected/decided notifications.

Ruben's decision: keep the profile uuid and add `learnerUserId` (the profile's `ncUserId`). A write-path listener stamps it (e.g. `ExternalTrainingRecordLearnerUserStamp`, registered in `IntegrityListenerRegistrar`), overwriting what the client sends and setting null when unresolvable (fails closed). Guard test `tests/Unit/Register/SelfMatchNamesAUserIdTest.php` fails on any rule comparing a user id with a uuid / `$ref LearnerProfile` property, with a PENDING ratchet list.

Related trap: a user with no LearnerProfile gets 403 `not_a_learner` on sign-up while the UI only says "Signing up did not work."

**How to apply:** for every self-match rule, check the compared property actually holds a Nextcloud uid.
