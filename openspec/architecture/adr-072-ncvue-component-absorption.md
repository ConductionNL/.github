# ADR-072: Component Absorption Pipeline — Hand-Rolled in Two Apps Means It Moves to nc-vue

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

The sweep found ~20 component families hand-rolled in ≥2 apps, some
byte-identical, some copy-diverged into thousands of lines of drift:

- **Object-modal family ×3**: `src/modals/object/` in openregister (11
  files), opencatalogi (13), softwarecatalog (16); `ViewObject.vue` alone is
  ~2,700 lines with >4,000-line inter-app diffs. openconnector proved
  deletion works by consuming the lib.
- **Pagination ×3** (247/249/320-line forks) and **facet panel ×3**
  (openregister 1,394 ln vs opencatalogi 388 ln vs softwarecatalog's third).
- **Kanban board ×5** (procest workflow-board, pipelinq pipeline, decidesk
  ActionItemDeckBoard, planix, scholiq).
- **Condition/rule builder ×3** (pipelinq SegmentBuilder, openbuild
  VisibleWhenBuilder/DecisionTableEditor, procest decision tables) and
  **workflow/state-machine graph editor ×2** (procest 722-line
  WorkflowEditor, decidesk StateMachineEditor).
- **Activity timeline ×3** (procest, pipelinq, zaakafhandelapp);
  **version-history panel ×2** (procest 223 ≈ doriath 231);
  **calendar ×3**; **status chip ×5** (petstore/portaliq StatusBadge
  byte-identical); **EmailField.vue byte-identical ×3**;
  **action-auth matrix admin UI ×2** (launchpad+scholiq near-identical);
  **administration switcher ×2** (hrmq+shillinq).

Byte-identical copies mean fixes don't propagate; diverged copies mean the
same UX bug is fixed N times differently.

## Decision

1. **The absorption rule**: a component hand-rolled in ≥2 apps is absorbed
   into nc-vue. The app copies become consumers of the lib version within
   one release wave of absorption; keeping a local fork requires an
   app-local exception ADR.
2. **Absorption backlog (priority order, seed app in parentheses)**:
   1. Object-modal family → lib generic object modals (openconnector-style
      consumption; delete ~40 app files)
   2. `CnPagination` + `CnFacetPanel` (opencatalogi's 388-line facet as seed)
   3. `CnKanbanBoard` (decidesk's as cleanest seed)
   4. `CnStatusChip`, `CnEmailField` (byte-identical already)
   5. `CnActivityTimeline` (procest seed)
   6. `CnConditionBuilder` (openbuild's as most general)
   7. `CnVersionHistoryPanel`, `CnCalendarView`, `CnActionAuthMatrix`,
      `CnAdministrationSwitcher`, workflow graph editor (procest seed)
3. **Adoption-gap enforcement**: where the lib already provides the
   capability (CnMassImportDialog/CnMassExportDialog, stats-block/chart
   widgets, CnIndexPage export action), new hand-rolled equivalents are
   review-blocking; existing ones join the remediation register.
4. **Absorption mechanics**: component lands in nc-vue with stories + vitest
   + a visual baseline; the donating app's PR replaces its copy in the same
   wave; other apps follow by dependency bump. The custom-widget ratchet
   (gate-29) keeps counts from regrowing.
5. **docudesk's `Dd*` parallel design system** is a standing violation of
   this ADR's principle — tracked for migration onto lib built-ins
   (see ADR-071's violations list).

## Consequences

- nc-vue grows a substantial component surface; its release cadence and
  semver discipline (beta-pin drift is already a problem — see ADR-073)
  must keep up.
- Every absorbed component deletes 2–5 app implementations; the fleet's Vue
  3 migration (ADR-073) shrinks proportionally because less app code must be
  ported.

## Related
ADR-017 (component composition), ADR-026 (stores), ADR-071 (runtime), ADR-073
(Vue 3 line), gate-29 (custom-widget ratchet), share-the-contract lesson.
