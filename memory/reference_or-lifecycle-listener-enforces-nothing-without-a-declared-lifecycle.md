---
name: or-lifecycle-listener-enforces-nothing-without-a-declared-lifecycle
description: "OpenRegister's lifecycle listener returns early for a schema that declares no x-openregister-lifecycle, so a direct saveObject of status skips every transition guard, action and status record"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

10 Sep 2026: the dossiq workflow board wrote `case.status` straight to the store (drag and keyboard menu). Its comment said the write was "RBAC-enforced server-side". It was not: the `case` schema declares no lifecycle, so the listener returned before checking anything. Object write permission applied, but the transition authorizer, guard re-evaluation, side-effect actions and the status record were all skipped. The same screen's bulk "Change status" posted to the transition endpoint, which routes.php calls "the single write-path for case.status".

- Fix: route board moves through that endpoint; the test must prove the authorizer is *called*, not just that it answers.
- A set-field action can write `status` through the same shortcut.

**How to apply:** before trusting "the platform enforces transitions", check the schema declares a lifecycle; otherwise every UI write path must call the app's transition endpoint.

Related: [[or-empty-authorization-block-is-open-omission-closes]], [[a-self-loop-transition-runs-no-guard-and-no-action]], [[or-lifecycle-guards-and-actions-run-on-update-only]]
