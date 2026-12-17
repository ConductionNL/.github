---
name: an-or-lifecycle-transition-needs-the-callers-update-right
description: "OpenRegister's TransitionEngine::resolveTransitionSubject loads the subject with the caller's rights and requires update, so a user who may only submit cannot run the submit transition; Ruben chose a system-context transition (decision 63)"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

5 Oct 2026, learniq #1715 ("My evaluations" always empty): to let a learner submit, the lane gave every signed-in user read and update on draft course-evaluation-response rows (holds through submit because `checkSavePermissions` checks the stored draft row). The next lane found the hole: the guard checked only the campaign, and drafts left by crashed requests stayed readable and changeable by anyone. learniq #1723 pinned courseId/cohortId/academicYear/period and added a 15-minute job deleting drafts older than `evaluation_draft_max_age_seconds` (3600).

Ruben, 5 Oct (decision 63): build transition-as-system in OpenRegister: a server-side entry point no client can trigger, with the audit trail recording the real caller; learniq then drops the draft rule.

**How to apply:** when a role must fire a transition it may not edit, do not widen update rights; use a system-context transition after the app's own check.

Related: [[or-system-operation-context]]
