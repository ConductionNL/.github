# ADR-098: The fleet converges on the OR engine for all workflows — and a node can be a person, a group, or an agent

## Status

Proposed — extends [ADR-065](adr-065-flow-engine-and-canvas.md) (which named human tasks "an explicit gap the fleet owns", Decision 3) without altering any of its decisions. Refines [ADR-022](adr-022-apps-consume-or-abstractions.md) for the workflow abstraction, the way [ADR-034](adr-034-ai-chat-companion.md) refined it for AI chat.

## Date

2026-08-22

## Context

ADR-065 established exactly one flow engine (OpenRegister, symfony/workflow Petri net) and one canvas renderer (`CnGraphCanvas`). It deliberately scoped human tasks out: "no persistence, no XML interchange, no timers, and no human tasks" is what symfony/workflow lacks, and OR built the first two of those four.

A four-track research sweep on 2026-08-22 (OR Flow internals · fleet app survey · Camunda/Flowable/Valtimo literature · Dutch municipal case management — full report: artifact "Human Nodes on OR Flow") established:

- **The fleet runs six independent flow/state-machine implementations** (OR Flow, OR lifecycle annotations, procest afhandelflow + CMMN + parafering, decidesk's three disagreeing Decision machines, hrmq declarative lifecycles, pipelinq stages) and **three disconnected human-approval systems** (`AwaitSignalNode` — graph-native, no authorization; OR `ApprovalChain`/`ApprovalStep` — role-gated, not graph-native; openconnector HITL — the only one with `expiresAt`/`onTimeout`/`onReject`). Every app that needed a human step built its own machinery because the engine had none.
- **Five gaps** separate OR Flow from a Camunda-class human workflow engine: definition versioning with instance pinning (runs currently resume against the *live edited* definition — `FlowRunAdvancer` re-resolves per pass), a task service with authorization and an inbox, structured task forms, durable business timers with suspension (opschorting), and notification.
- **Dutch case handling is CMMN-shaped**, not BPMN-shaped: statutory suspendable deadlines, wait-on-citizen (hersteltermijn), committee advice and hearings, four-eyes gates, discretionary tasks a behandelaar adds at runtime. Both open-source Common Ground case platforms pair an engine with a register this way (Dimpact ZAC: Flowable CMMN+BPMN over Open Zaak; Valtimo/GZAC: Camunda/Operaton with the case "document" as durable anchor).
- **Cautionary instances, measured not anticipated:** decidesk's user-drawn `ProcessTemplate` graphs pass fail-closed validation and are then reduced to three scalars at runtime — the drawn states are never installed ("looks user-definable, isn't"); and the hermiq `agentflow` object-mirror drifted from the flow entity, leaving the engine silently executing the previous graph. Both are what building beside the engine, instead of in it, produces.

## Decision

### 1. One engine for the entire fleet — human and automated alike

Every fleet workflow — automated flows, human approval chains, decision lifecycles, case handling — converges on the OR engine. Leaf apps contribute node types (`RegisterFlowNodesEvent`) and consume runs; they do not run their own state-machine runtimes. The convergence targets, by name: procest's `StatusTransitionService`/`WorkflowEngineService` runtime (its editor UI remains as a consumer), procest CMMN (`CaseModelEngine` semantics absorbed per Decision 4), procest parafering (bridge to approval chains already in flight), decidesk's `DecisionTransitionGuard`/`WorkflowService` pair (its vote/quorum/tally machinery remains decidesk domain logic, exposed as contributed node types), openconnector's HITL rule pipeline (its timeout/escalation semantics are harvested into the task service before the legacy runner retires per ADR-065 Decision 1), the OR approval-chain pair (**full migration onto task sequences — decided 2026-08-22; no facade period**), and **hermiq's `agentflow` object store** — hermiq keeps no flow store of its own: it contributes agent node types (`hermiq.workload-step`, `hermiq.workload-collect`) to the one engine's registry and resolves flow definitions from the OR entity only, which retires the measured mirror-drift bug for good. Adding a fourth human-task mechanism instead of converging the existing three is the ADR-065 Decision 6 defect class (two DMN engines, six weeks apart) and a gate failure per ADR-065 Decision 8.

### 2. Tasks and notifications ride Nextcloud's own entities

The engine owns one task table — a **native DB entity** (decided 2026-08-22 over VTODO-as-store and over OR objects: CalDAV objects are ICS blobs with limited indexed properties, so pooled-inbox queries would be slow; a VTODO lives in one calendar so candidate-group pooling doesn't map; DAV objects are user-editable so lifecycle state stored there is untrusted; and whole-object PUT writes make claims racy). The entity is the single lifecycle truth (states per Decision 4, authorization, claim/delegate, audit).

The entity is **fleet-generic, not flow-private** (decided 2026-08-22): a task must stand alone — no run attached — as readily as it hangs off a flow node. `run_uuid`/`node_id` are optional provenance, not identity.

**The fleet inventory ran 2026-08-22 and found 23 distinct task shapes.** It also corrected the premise: "the todo leaf" is the nc-vue **`tasks` integration leaf backed by CalDAV VTODO** (`nextcloud-vue/src/integrations/builtin/tasks.js`, `CnTasksTab.vue`, `CnTasksCard.vue`, served by `openregister/lib/Service/TaskService.php`), and **only decidesk mounts it** — procest's todo is its own OR-backed `task` schema. Two things are being absorbed, not one. The load-bearing findings the entity must resolve:

- **`status` is six incompatible enums** across the fleet (`done` vs `completed`, `cancelled` vs `terminated`, `in_progress`/`in-progress`/`active` all meaning one state). The CMMN set of Decision 4 is the canonical target; every legacy value maps into it.
- **`overdue` MUST be derived, never stored.** Three schemas store it as a status, which makes it unmaintainable-by-clock — and decidesk's `actionOverdue` notification filters on `taskStatus:'overdue'`, so it only fires if something wrote that status.
- **`due_at` (advisory) and `expires_at` (enforcing) are different columns.** openconnector's `expiresAt` auto-transitions a task; every other shape's deadline only notifies.
- **Performer must span** NC uid, uid+group (only pipelinq separates them), group-only candidate pools, role names (approval steps, workflow steps), and the five routing strategies — plus delegation (`actorType: user|delegate`, `onBehalfOf`, `mandate`).
- **The VTODO leaf has no assignee property at all** — it is prose parsed out of `DESCRIPTION`. The native entity ends that; the projection gains a real assignee.
- **Four shapes carry no title** (approval requests, approval steps, parafeeracties, handhavingsacties), so `title` must be nullable or synthesized; and template↔instance must split with a frozen snapshot, as procest's inspection checklists already do.

The inventory also surfaced four live defects to file independently of this programme: procest's `CreateTaskHandler` writes `status:'open'` into a schema whose enum has no `open` (every flow-spawned task is out-of-enum); pipelinq's `task.priority` defaults to `"normaal"`, absent from its own enum; decidesk's `ActionItem` resolves notification recipients from a field held inside a base64 `X-OPENREGISTER-DATA` blob on a read-only projection — the "second store that drifts" hazard this ADR forbids, already live; and `"type": "checklist"` manifest pages in three apps reference a page type that does not exist in `TPageType`.

Delivery and inbox ride Nextcloud's native machinery:

- **`OCP\Notification\INotificationManager`** delivers actionable notifications (offer, claim, due, escalation) with approve/reject actions where the decision is binary — reaching web, desktop and mobile push for free.
- **A CalDAV `VTODO` projection** places the task in the assignee's calendar/tasks apps: `SUMMARY` from the task, `DUE` from the timer service, and the `URL` property deep-linking back to the task's form — "throw the task directly in someone's calendar, with click".
- Projections are exactly that: one-directional truth with an explicit sync contract. Write-back is a **server-side CalDAV plugin listener** (decided 2026-08-22): a VTODO status change immediately calls the task service, which authorizes — an unauthorized completion is reverted in the calendar and the user notified. A second store that can drift is the `agentflow` bug over again; this ADR forbids it.

### 3. A task's performer is `user | group | agent | worker | external`

Human tasks and machine jobs share one work-item model — Camunda's external-task pattern, generalized. A task offered to a candidate set can be claimed and completed by a person, a Nextcloud group member, an AI agent (hermiq, operating under [ADR-095](adr-095-tool-grants-are-a-structure-not-a-string.md) tool grants, [ADR-064](adr-064-credential-custody.md) credential custody, and [ADR-088](adr-088-agent-authored-artefacts-are-marked.md) marking of agent-authored output), or external code via the task API. "Delegate this step to an agent" is therefore a reassignment, not a redesign — and the audit trail records which performer type acted, always. No existing ADR covered agents as workflow performers (verified against ADR-034/035/063/064/088/095); this decision does.

**Amended 2026-08-31: a fifth performer type, `external`.** An external party is a person outside the Nextcloud instance: a resident, an applicant, a supplier contact. They authenticate at portaliq's edge (DigiD, eHerkenning, eIDAS, per the portal trust levels of [ADR-046](adr-046-portal-contribution-contract.md)), never against Nextcloud. They are matched to a task through a case role such as the initiator, resolved server-side against the case object at every read and at completion. The dossiq flow proof forced the choice between extending this performer model and building a portaliq-side projection of tasks; decided: extend the model. A projection would be a second task store that can drift, the `agentflow` defect class Decision 2 forbids, and it could not suspend a run on a resident's answer, which is what a performer is for. The audit records `external` as the performer type, with the portal subject reference as the acting identity.

What an external performer may NOT do is part of the decision, not a hardening backlog: no Nextcloud account, no NC inbox, no notification delivery, no group membership, no candidate pooling, no delegation, and no visibility of any task but the ones matched to their own case role. Delivery and completion travel exclusively through portaliq's contribution surface (ADR-046, ADR-108): the portal renders the task, and the completion returns subject-scoped through the portal's forwarding. No OpenRegister task endpoint is reachable with a portal bearer token.

**Also decided 2026-08-31: an external upload lands on the case object.** A file an external performer submits when completing a task is stored as an OpenRegister file attachment on the case object ([ADR-022](adr-022-apps-consume-or-abstractions.md)), never in a portal-private store. Any dossier folder view of that file is a projection of the attachment, one-directional per Decision 2's projection rule. The case object is the durable anchor of the case layer (Decision 4); a file held anywhere else is evidence the case cannot see.

### 4. CMMN semantics lead the case layer; BPMN 2.0 is the interchange

The execution substrate stays the ADR-065 Petri net — a superset of both models. On top of it:

- The **case layer follows CMMN concepts**: the plan-item lifecycle `available → enabled → active → completed | terminated | disabled` (procest's `PlanItemTransitions` is the fleet's faithful implementation and the reference), stages, sentry-style entry criteria over case-object state, milestones, and discretionary/ad-hoc tasks a caseworker attaches at runtime. The case anchor is the OR object — the role Valtimo had to bolt onto Camunda as its "document", which OR has natively.
- **CMMN's XML notation is not adopted** (no PHP CMMN or FEEL implementation exists; Camunda dropped CMMN — ADR-065 Decision 6 stands). We take the semantics, not the standard's serialization.
- **BPMN 2.0 is the interchange format and is in scope**: the designed `flow-bpmn-interchange` change is implemented as part of this programme, extended with `bpmn:userTask` (mapping the task node, candidate groups, due dates via extension attributes) so the Camunda-ecosystem's models, modelers and tooling round-trip. ADR-065 Decision 7's line holds: BPMN is a format here, never an execution semantic.

### 5. Structured task forms reuse the existing seams

The task-form contract is the lifecycle transition `inputs` contract (`inputs: [{field, required}]`, schema-validated, readOnly-enforced) applied to task nodes; the renderer is nc-vue's existing structured-form family (`CnFormDialog` + `includeFields`, `CnFormPage`, `CnTabbedFormDialog`, `CnFormBuilder`), where the `inputs` contract is already wired (nc-vue #723). `FormLink` (NC Forms) covers citizen-facing/complex forms — the `formId`-vs-`externalReference` split Camunda 8 validated. No new form renderer is built.

### 6. Versioning before humans

No human-task node ships before flow definitions are versioned (procest's proven `draft → published → deprecated` lifecycle: published is immutable, deprecated keeps backing in-flight runs) and runs are pinned to a definition version at queue time. A run suspended for weeks that resumes against an edited live graph is the programme's highest-risk defect, and it is disallowed by construction.

### 7. Streams run simultaneously — parallel/async branch execution is in scope

Concurrency is layered. Two layers exist today: per-item concurrency (`FlowConcurrency`: bounded fan-out, input-ordered results, per-item failure isolation) and coarse branch concurrency via sub-flow fan-out (child runs advance independently under the worker).

The third layer is **in scope for this programme** (decided 2026-08-22): **the streams of a single run execute simultaneously** — independent enabled transitions of one marking advance in parallel rather than one-at-a-time per worker pass, and a branch that blocks on I/O, a timer, or a human task never holds up its siblings. This is what makes a real case behave correctly: an advies request, a hoorzitting and a document check are genuinely concurrent, and modelling them as a sequence misrepresents the work.

Two invariants bound it, both non-negotiable: the marking stays consistent under concurrent writers (per-branch claiming with marking-partition locking in `FlowRunAdvancer`), and the run log stays comparable between two runs of the same flow (ordering by branch, never by completion race — the property `FlowConcurrency` already asserts for items). Because concurrent writers to one run's marking is exactly where silent token loss would live, the locking design gets adversarial review before implementation.

### 8. The canvas rides the Vue 3 fleet — Vue Flow behind `CnGraphCanvas`

ADR-065's Vue 2.7 constraint (its Decisions 4–5) is superseded on that point by [ADR-081](adr-081-vue3-migration.md): the fleet completed the Vue 3 migration (2026-08-04) explicitly to unlock the graph-canvas ecosystem. Decided 2026-08-22: the flow editor adopts **Vue Flow** (`@vue-flow` — the maintained Vue 3 library n8n itself runs), wrapped behind `CnGraphCanvas` so consuming apps keep one API. ADR-065's renderer-not-builder split and the server-driven node config forms (`IFlowNodeConfigForm`) remain the contract.

### 9. Task completion advances the run by a node-configured budget

Completing a task does not always park the run for the worker cadence, nor always run to completion — the **node configures its continuation budget** (decided 2026-08-22): `advance: 0` parks the run for the worker (today's behaviour, right for slow approvals); `advance: N` synchronously advances up to N transitions before parking; `advance: "all"` runs until the next suspension, manual task, or end — bounded always by the engine's `MAX_TRANSITIONS` backstop and the pre-hop oversight checks. The unlimited case is spelled `"all"`, deliberately not `null`: a tri-state where `null` means "unlimited" and `0` means "park" is a falsy-coercion defect factory across PHP/JSON/JS boundaries, and an absent key must keep meaning "default" (0).

## Consequences

- The programme's phasing (artifact "Human Nodes on OR Flow", 2026-08-22): Phase 0 specs → versioning+messaging → task service+forms → timers/SLA/opschorting → consolidation of the three approval systems → CMMN-led case layer + BPMN interchange + branch concurrency.
- Leaf apps lose runtime state machines and gain node types; the anti-pattern gates proposed in `consume-or-workflow-engine-fleet-wide` / `consume-or-approval-workflow-fleet-wide` become enforceable.
- The migration is five tiers, from the inventory: (1) task-identical schemas — procest `task`, pipelinq `task` + `projectTask`, planix `task`, decidesk `ActionItem`, openbuild `onboarding-task`, procest `tenantOnboardingTask`; (2) the human-approval systems of Decision 1, harvesting openconnector's `expiresAt`/`onTimeout`/`onReject` before its runner retires; (3) checklist/subtask consolidation — including procest's **three overlapping inspection-checklist definitions**, which collapse to one template+instance pair; (4) deadline/commitment shapes where only the task aspect moves (decidesk `Toezegging`, shillinq `ContractObligation` with the fleet's only `recurrence`, procest's termijnbewaking services becoming the durable-timer layer); (5) runtime state machines the entity replaces — procest's CMMN plan items in `case.casePlanState` and `workflowTemplate.steps`. The nc-vue task leaf and `TaskService` repoint at the entity, with `TaskService` becoming the VTODO projection writer and CalDAV write-back listener rather than the store.
- decidesk's three-way Decision state disagreement (`withdrawn` in two of three sources) must collapse to one definition during its migration; its inert `ProcessTemplate` graphs become real once the engine executes them.
- Market positioning: the engine registers in the GEMMA Softwarecatalogus as BPM-engine-component / (Generiek) Zaakafhandelcomponent; reference templates (bezwaar, Woo, vergunning) ship with it since GEMMA publishes no importable process models.

## Related

- [ADR-022](adr-022-apps-consume-or-abstractions.md) — the principle this refines
- [ADR-065](adr-065-flow-engine-and-canvas.md) — the engine/canvas foundation this extends
- [ADR-078](adr-078-object-event-work-placement.md) — why triggers record intent and workers execute
- [ADR-031](adr-031-schema-declarative-business-logic.md) — the notification dialect the messaging nodes invoke
- [ADR-034](adr-034-ai-chat-companion.md), [ADR-095](adr-095-tool-grants-are-a-structure-not-a-string.md), [ADR-088](adr-088-agent-authored-artefacts-are-marked.md), [ADR-064](adr-064-credential-custody.md) — the AI/agent governance the agent-performer model rides on
- [ADR-046](adr-046-portal-contribution-contract.md), ADR-108: the portal contribution contract and public-surface placement the `external` performer type (amendment of 2026-08-31) delivers and completes through
- Research artifact: "Human Nodes on OR Flow" (2026-08-22) — full findings, comparison matrices, phased plan
