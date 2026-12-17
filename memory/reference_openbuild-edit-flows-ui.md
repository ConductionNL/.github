---
name: openbuild-edit-flows-ui
description: "OpenBuild Edit-flows UI (CnEditFlowsModal) authoring x-openregister-flows + the flow engine's live-verify and unit tests"
metadata:
  node_type: memory
  type: project
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_platform
  visibility: public
---

User noticed the OpenBuild edit menu (orange button) lacked an **Edit flows** option, and asked if the flows UI was built + tested. Findings + what was built (2026-06-27):

## State found
- **Engine existed, no UI, no tests.** `openregister/lib/Service/Flow/FlowActionService.php` reads `x-openregister-flows` from a schema's `configuration` and runs actions on object lifecycle; `FlowActionListener` registered on ObjectCreated/Updated/Deleted (Application.php); `x-openregister-flows` in Schema vocab (Schema.php). Actions: `calendar-event`/`agenda-task` + `email`/`mail`. Placeholder regex `/\{\{\s*([A-Za-z0-9_@.]+)\s*\}\}/` (so `{{name}}` and `{{ name }}` both work). Flows never throw into the save path (logged + continue).
- Authoring was JSON-only (paste into schema config) — no visual editor existed.

## Live verify (engine works)
- Create a pet via OR API → log (`[FlowActionService] Flow action executed` ×2 at loglevel 0) shows calendar + email actions ran with interpolation. Email "fails" only because the dev env has no SMTP — the action still runs. loglevel is 2 (warning) by default so info logs hide; set `occ config:system:set loglevel --value=0` to see them, restore to 2 after.

## What was built
- **CnEditFlowsModal** (`nextcloud-vue/src/modals/CnEditFlowsModal.vue`) — form-based editor: schema picker → trigger (created/updated/deleted) → actions (Calendar event / Email) with per-type fields + `{{field}}` hint. Loads the app's register schemas (reads `manifest.pages[].config.register`, GET /api/registers + /api/schemas) and persists via **PATCH /api/schemas/{id}** with merged `configuration`. INTERNAL modal (NOT in the public barrel) — mirrors `CnEditDataModal` (the template I cloned for the load/save plumbing). Decision: built our own on `x-openregister-flows` rather than reuse NC's `OCP\WorkflowEngine` Flow UI (coupled to core, different data model, loses "config travels with the schema").
- Wired **"Edit flows…"** into `CnOpenBuildEditButton.vue` (Sitemap icon, after "Edit data…"); emits `edit-flows`, mounts the modal. ObjectEntity getters are **magic (__call)** so unit tests must use a REAL `new ObjectEntity()` + setters (createMock can't stub them); only `getObject()` is a real declared method.
- Tests: nc-vue `tests/modals/CnEditFlowsModal.spec.js` (6, pass) + jsdoc/eslint/stylelint clean; openregister `tests/Unit/Service/Flow/FlowActionServiceTest.php` (6) + `tests/Unit/Listener/FlowActionListenerTest.php` (4) — 10 pass. Run OR phpunit IN the container (`docker exec -u 33 nextcloud bash -c 'cd /var/www/html/custom_apps/openregister && ./vendor/bin/phpunit <files>'`) — local vendor autoload is broken by the sabre symlink (points into the container).

## PRs
- nc-vue **PR #60** `feat/edit-flows-modal` (base=beta) — modal + button + test + doc.
- openregister **PR #232** `test/flow-engine-unit-tests` (base=development) — the 10 engine tests (engine itself already on development).
- conduction-website **PR #24** Step 10 rewritten to use the visual Edit-flows editor + screenshot (`step10-flows-editor.png`).
- Local demo deploy at openbuild **0.5.48** (Edit flows live; verified loads/edits/saves round-trip on the pet-store `new-pet-vet-inspection` flow).

See [[petstore-review-fixes-2026-06-27]] (top-bar branding + screenshots) and [[openregister-flows-and-mcp-appbuilding]].
