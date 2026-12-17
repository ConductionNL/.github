---
name: procest-visual-flow-builder-2026-07-23
description: Visual drag-and-drop flow builder (n8n-style) for object-CRUD flows — shipped + live on 8080 procest/cases 2026-07-23
metadata:
  node_type: memory
  type: project
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-23T14:21:55.823Z
  hub: hub_programmes
  visibility: public
---

Built a **visual, drag-and-drop flow builder in a large modal** (goal: `localhost:8080/apps/procest/cases`, "create and edit flows based on object crud"). Lives in `@conduction/nextcloud-vue` (`CnFlowCanvas` + `CnFlowCanvasModal`, opened from `CnOpenBuildEditButton` → "Edit flows…", form editor kept behind "Use the form editor instead"). Edits a schema's `x-openregister-flows` via `GET`/`PATCH /apps/openregister/api/schemas/{id}`.

**Phases (all live-verified on the isolated 8090 instance first):**
1. Visual builder MVP — drag trigger/action nodes, config panel, `_layout` persisted, create→edit→add→save→reload round-trip. Fixed the [[ncvue-usemodel-kebab-listener-silently-dead]] NcTextField binding bug.
2. Event-catalog triggers — `EventCatalogService` + `GET /api/flow/event-catalog`; beyond CRUD to object locked/unlocked/reverted/**transitioned** (all real OR-dispatched events). Builder palette driven by the catalog; legacy `created` flows still fire via `aliasesFor()`.
3a. **Deferred** — `OCP\WorkflowEngine` has NO public invoke-operation API → a "run NC op from our builder" block would be dead.
3b. NC Flow interop — `RegisterObjectEntity` (IEntity) + `RunFlowOperation` (ISpecificOperation) + `runNamedFlow()`. **Live-verified e2e: a native NC Flow rule ran an OpenRegister flow** (isolated by giving the flow a non-matching trigger). ⚠️ follow-up 3.5: no frontend operator-settings component yet → flow-name set via the workflows OCS API, not the Flow admin UI.
4. Object-CRUD actions — `object.set-field`/`create`/`delete` + `condition` guard in `FlowActionService::runAction()` (returns bool; loop breaks on false). **Recursion-guarded** (`activeObjects` UUID set) — verified set-field stamped a Case title on update with no loop.

**Shipped:** nc-vue `feat/vue-3` (GitHub+Codeberg); `@conduction/nextcloud-vue@2.0.2` published under the **`vue3` tag** (Vue-2 latest/beta untouched) — incl. build-deps fix (`622e1734`, declared rollup-plugin-vue+sass). OR engine → **PR #2042** to development (6 commits, PHP, Vue-agnostic). openbuild left alone (its development still Vue 2 — coordinated migration pending). OpenSpec `visual-flow-builder` validates clean.

**8080 deploy (bind-mounted `apps-extra/procest`):** migrated the checkout beta190→development (Vue 3, 0.3.3). 🔴 the published-dist prod build CRASHES ([[ncvue-published-dist-vue-runtime-bug]]) → deployed a **LOCAL_LIB source build** instead; flow builder is **live + interactive on 8080** (0 console errors bar the expected event-catalog 404 → legacy-trigger fallback, since OR PR #2042 not yet on 8080's OR).

**Follow-ups ALL DONE (07-23):** (a) dist Vue bug FIXED (vue-demi v3 + commonjs esmExternals) → published **2.0.4** vue3 → procest dep→^2.0.4 PR#677 [[ncvue-published-dist-vue-runtime-bug]]; (b) OR #2042 **MERGED** + flow-engine backend deployed+live-verified on 8080 (7 triggers); (c) RunFlowOperation **operator flow-name input** shipped (hand-written render-fn operator js + Util::addScript in FlowEngineRegistrationListener) → live-verified 8080 → OR PR#2044. ⚠️ Two CONCURRENT sessions ran dual `occ upgrade` on shared 8080 mid-work ([[concurrent-goal-sessions-share-one-instance]]) — I backed off to avoid a 3rd.
