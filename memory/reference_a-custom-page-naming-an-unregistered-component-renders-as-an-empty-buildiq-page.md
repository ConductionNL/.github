---
name: a-custom-page-naming-an-unregistered-component-renders-as-an-empty-buildiq-page
description: "learniq 2026-09-25: 14 manifest custom pages name a nextcloud-vue component (CnDataMatrix, CnWizardDialog, CnExportWizard...) that src/registry.js never registers; the page renders 'This page is empty, open the Buildiq editor' with zero console errors. Attendance marking, gradebook, bulk enrol, QTI import, audit-pack export are dark."
metadata:
  node_type: memory
  type: reference
  originSessionId: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f
  modified: 2026-09-25T12:49:17.360Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**What happened.** Reading learniq at `76a4a05` for the competitor capability map, an agent found that 14 pages of `type: custom` carry a `component` string (`CnDataMatrix`, `CnWizardDialog`, `CnRichSubmitDialog`, `CnExportWizard`, `CnSignatureCapture`, `CnTimelineView`, `CnStructuredDocReview`, `CnRelationshipGraph`) that exists in `@conduction/nextcloud-vue` 2.37.0's dist but is not registered in `src/registry.js`, which is the only place `CnPageRenderer` resolves page components (the `customComponents` prop is deprecated and learniq no longer ships it). I opened `/cohorts/<id>/timetable` on :8080 and got the Buildiq empty-page note, no error, no warning about the component. Pages affected: MarkAttendanceView, GradebookView, BulkEnrol, ImportQtiModal, SubmitExcuseModal, SubmitWorkModal, AuditPackExport, CoursePackageExport, RequestExportModal, SignPlanModal, SignPokModal, CohortTimetable, OsoDossierReviewView, LearningPlanEditor.

**Why it matters.** The manifest gates (route-reachability, custom-page count) see a valid page. The spec says shipped. Nothing red anywhere. It is the same class as dossiq's inert leaf tabs and the "guard with a full test suite and no call site": a declaration without a binding. Related: [[a-guard-with-a-full-test-suite-and-no-call-site]], [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]].

**How to apply.** For any manifest-driven app: `python3` over `src/manifest*.json` collecting every `component` of `type: custom` pages, minus the `kind: page` keys exported by `src/registry.js`; a non-empty difference is a dark page. Rate such a page `partial (unregistered component)` in a capability map, never `yes`. A gate for this belongs in hydra (manifest component must resolve in the registry); it does not exist as of 2026-09-25.
