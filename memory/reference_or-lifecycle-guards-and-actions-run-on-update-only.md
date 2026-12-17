---
name: or-lifecycle-guards-and-actions-run-on-update-only
description: "OpenRegister's LifecycleValidationListener and LifecycleActionListener return early when there is no old object, so on create no requires guard and no lifecycle action runs"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

28 Sep 2026: the learniq#182 design wanted an `issue` transition to sign a credential on create; it would never have fired.

Working pattern (learniq #1178): sign before saving. `CredentialSigningService::sign()` mints a v4 uuid and signs; the caller saves with `saveObject(uuid:)`; when signing fails nothing is saved (handler logs, controller 409).

**How to apply:** anything that must happen at creation goes in the creating service or a pre-save listener on ObjectCreatingEvent, not in a transition. Guards must never write.

Related: [[a-self-loop-transition-runs-no-guard-and-no-action]], [[openregister-validates-before-the-creating-event]]
