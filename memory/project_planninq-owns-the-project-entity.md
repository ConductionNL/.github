---
name: planninq-owns-the-project-entity
description: "2026-09-04: the project WBS moved pipelinq -> planninq (9 PRs, 4 repos). Planninq owns project/projectPhase/task/timeEntry; pipelinq reads them through a requiredApp widget; shillinq's dangling ProjectAssignment.projectId now resolves."
metadata:
  node_type: memory
  type: project
  originSessionId: cf0490cd-c7d0-4f66-8315-904cf1e22538
  modified: 2026-09-04T07:26:45.887Z
  hub: hub_programmes
  visibility: public
---

✅ **Completed 2026-09-04.** Pipelinq had grown a four-level WBS
(`project` → `projectPhase` → `projectTask` → `projectActivity` + its own time
entries) beside the `project`/`task`/`timeEntry` planninq already owned. A schema
slug is GLOBAL, so the pairs could answer for each other: the dev instance
carried `project` as schema **102 AND 147**, `task` as **52, 146, 173**.

**Planninq keeps them.** Pipelinq shed 6006 lines.

## The merged set

| repo | PR |
|---|---|
| .github | #675 (record the move), #678 (record it finished) |
| planninq | #560 (owns the WBS), #562 (referenceType), #564 (leaves bundle) |
| pipelinq | #1757 (hands it over), #1761 (e2e precondition) |
| shillinq | #1481 (ProjectAssignment.projectId) |
| openregister | #3404 (LeafScriptListener + gate-57 cleanup) |

## Decisions worth remembering

- **Only what was missing was added.** pipelinq's `estimatedHours`/`deadline`/
  `assignee` ARE planninq's `estimatedDuration`/`dueDate`/`assignedTo`;
  duplicating them repeats the same mistake a level down.
- `project.status` gained `cancelled` only. Planninq shows progress on the
  BOARD, so a project-level `in_progress` says nothing the columns do not.
- **pipelinq reads via a `requiredApp` widget, NOT the leaf** — the leaf's JS
  half was never loaded → [[a-cross-app-leafs-js-half-was-never-loaded]]. Fixed in openregister#3404,
  but the widget is what works on a released nc-vue.
- shillinq's `ProjectBudget.projectId` is deliberately UNTOUCHED: it `$ref`s
  shillinq's own AnalyticalDimension (a cost dimension), not a delivery project.
  Only `ProjectAssignment.projectId` was dangling.

## Debt found while doing it

- 18 `@spec` anchors in pipelinq pointed at a change dir that never existed
  (archived under a dated name; tags never followed).
- pipelinq schema-l10n baseline **1973 → 1913** (removal, so it went DOWN).
- planninq schema-l10n baseline **107 → 135** (the new fields; the 8 UI strings
  ARE translated in all 36 locales, the schema strings are not).
- openregister's vendored hydra-gates was v1.10.0 with manifest schema 2.25.0 —
  gate-22 failed on page `type: flow`, which 2.29.0 allows → [[a-stale-vendored-gate-package-invents-failures-and-hides-one]].
- openregister gate-57: `DeleteFileHandler::deleteFiles()` was an unreferenced
  DUPLICATE of the loop inside `FileBatchHandler::executeBatch()`. ⚠️ I first
  reported the batch endpoint as unbuilt — it is complete (routes.php:904 ->
  FilesController::batch()); my grep used `head -12` and the route is line 904.
  → [[absence-in-the-place-i-looked-is-not-absence]]. Removed the duplicate instead.

## E2E, on a throwaway NC 34 (openregister + planninq + pipelinq)

`/home/rubenlinde/projects-e2e-instance/compose.yaml`, port **8098**.
- planninq ENABLED  -> 1 passed, client page shows the seeded project
- planninq DISABLED -> 1 failed in 17s, naming planninq
- `planninq-leaves.js` IS enqueued on a pipelinq page, and is NOT on Files,
  Dashboard or planninq's own page.
🔑 A rebuilt bundle is served from CACHE until the app VERSION changes —
`occ maintenance:theme:update` is not enough. Bump `<version>` in info.xml.

Related: [[a-cross-app-leafs-js-half-was-never-loaded]] · [[referencetype-must-be-the-integration-id]] ·
[[local-verify-then-admin-merge-when-ci-is-bottlenecked]]
