---
name: a-self-loop-transition-runs-no-guard-and-no-action
description: "An OpenRegister transition whose from-state equals its to-state runs no requires guard, no lifecycle action and no transition-level authorization, because both lifecycle listeners return early when the value is unchanged"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

27 Sep 2026, learniq#983 lane: `LifecycleValidationListener` (lines 149-155) and `LifecycleActionListener` (123-128) at openregister d611a366 both return before doing anything when the lifecycle field is unchanged. So a self-loop transition (learniq `recordMunicipalityFeedback`, `check-threshold`, `substitute-teacher-in-progress`) skips its guard, action and `authorization` list (evaluated after the same early return).

- 8 of learniq's 65 guarded transitions are self-loops; MunicipalityFeedbackGuard and SessionChangeGuard role checks never ran.
- Filed openregister#4074 (product decision for Ruben). learniq#1005 moved the self-loop writes into ObjectTransitionedEvent listeners.

**How to apply:** never put an access check on a transition that keeps its state; use a pre-save listener on ObjectUpdatingEvent.

Related: [[a-transition-listener-behind-a-default-off-flag-is-dark]], [[or-lifecycle-guards-and-actions-run-on-update-only]], [[a-lifecycle-guard-test-must-resolve-the-guard-through-the-platform-registry]]
