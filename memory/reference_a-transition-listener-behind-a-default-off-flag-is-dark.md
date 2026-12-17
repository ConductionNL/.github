---
name: a-transition-listener-behind-a-default-off-flag-is-dark
description: "OpenRegister transition events carry numeric register/schema ids unless transition_event_slug_contract=yes (default no), so learniq listeners comparing slugs exited silently; Ruben chose to make listeners match slug or id"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found 2026-09-30 when no europass credential was issued on enrolment completion.
- `TransitionEngine::transitionEventScope()` puts register/schema slugs on `ObjectTransitionedEvent` only when app config `openregister / transition_event_slug_contract` = `yes`. Default `no` (unset on :8080), so events carry numeric ids (register "24", Enrolment schema "323").
- About 10 learniq listeners compared slugs and exited without a log line: CredentialIssuanceHandler, GradeRollup, PointAward, ReportCardComposer/PdfTransitionListener, LearnerMerge, ItemAnalysisRecompute, LearningPlanEvaluation, CourseEvaluationResponseSubmitted; later also `AttendanceSummaryListener` (figure cards never updated after roll-call).
- learniq has its own unset gate `listener_slug_contract` (`lib/Service/ListenerSlugContract.php`).

**Ruben's decision:** do not flip the OpenRegister flag; every learniq transition listener matches by slug OR numeric id (learniq #1527), via `ListenerSchemaResolver::guardSchemaSlug()` (resolves ids to slugs whatever the flag, '' for another app's register). Listeners switch to system writes only where the actor's write would be refused (#1529).

**How to apply:** test listeners with real OpenRegister event classes and numeric ids; mocks with slugs passed while production was dark.

Related: [[a-handler-that-listens-for-an-event-name-nothing-emits]], [[openconnector-cloudevent-guard-compared-ids-to-slugs]]
