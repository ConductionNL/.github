# ADR-065: One flow engine in OpenRegister, one canvas in nc-vue — the word "flow" stops meaning five things

## Status
Accepted — partially implemented. See **Status on landing (2026-08-04)** below
for which decisions are in the code today and which are still outstanding.

## Date
2026-07-16 (written) · 2026-08-04 (landed)

## Context

Five unrelated systems in this fleet use the word "flow". They were built
independently, none references another, and the overlap in vocabulary has
already produced one dead feature and one silent data-loss bug.

### What already exists (verified at HEAD / origin refs, 2026-07-16)

| System | Topology | Editor today |
| --- | --- | --- |
| **NC Flow leaf** — `openregister/lib/Db/FlowLink.php` link rows into core's `oc_flow_operations` | flat rule: `entity` + `events[]` + `checks[]` + one `operation` | none of ours; bounces to `/settings/admin/workflow` |
| **`x-openregister-flows`** — `openregister/lib/Service/Flow/FlowActionService.php`, lives in schema `configuration` | `trigger` + `actions[]` | `nextcloud-vue/src/dialogs/CnEditFlowsModal.vue`, form-based |
| **openconnector `flow`** — `lib/Service/FlowRunnerService.php` (~841 LOC) | linear step list keyed by a stable `order` int | `src/views/Flow/FlowDetailPage.vue`, move-up/move-down rows |
| **procest `workflowTemplate`** — `lib/Service/StatusTransitionService.php` | status graph + guarded transitions | `src/views/settings/WorkflowEditor.vue`, a live hand-rolled SVG canvas (722 LOC) |
| **openbuild `Automation`** — `lib/Service/AutomationCompilerService.php` | trigger → condition → actions, compiled away to OR primitives | form dialog |

Plus a sixth: OR's own external-engine abstraction (`lib/WorkflowEngine/`,
n8n + Windmill adapters), which is unrelated to all of the above.

### What the overloaded vocabulary already cost us

- **procest shipped a vue-flow canvas that never ran.** The archived change
  `2026-05-11-visual-workflow-editor` justified the library with "Native
  Vue 2.7 + Vue 3 support via the same package" and "no new framework, no
  migration". **Both claims were false.** `@vue-flow/core` has published
  exactly `0.4.41` and `1.0.0`–`1.48.2`; *every* release declares
  `peerDependencies: {"vue": "^3.x"}`. There has never been a Vue-2 line.
  The build produced 272 errors, the component was unwired, and the change
  was archived-as-done while the code was dead. It has since been deleted
  from `development` — correctly.
- **openconnector's REQ-009 forbids a canvas** ("the editor MUST NOT
  implement drag-and-drop or a node-graph canvas in this version"), which
  was a reasonable v1 scope constraint and is now a fleet-level
  inconsistency once a canvas becomes the standard.
- **`CnEditFlowsModal` silently destroys data.** `FlowActionService::runAction()`
  dispatches `calendar-event`, `email`, `agent`, and `federate-share`; the
  modal's `cleanFlows()` authors only the first two and its catch-all
  `return { type: 'email', ... }` rewrites `agent` and `federate-share` to
  `email` on save. Hand-authored agent flows are lost by opening the editor.

### The forces

1. Every app that wants richer flow editing is currently a candidate to
   grow its own engine — the exact fleet defect ADR-022 exists to prevent.
2. A canvas invites users to draw **parallel splits and joins**.
   openconnector's model cannot express them: `order` is simultaneously
   identity, sequence, and the implicit edge set, and `branches[].nextStepOrder`
   references it *by value*, so a dragged arrow silently invalidates branch
   targets.
3. procest's model and openconnector's are genuinely divergent — a state
   machine and an action pipeline. **Node ownership** is the deeper split:
   procest nodes are separately-persisted `statusType` records that live
   cases point at; openconnector steps are inline array entries. A shared
   *editor* would have to reconcile those. A shared *engine* does not.
4. PHP has no DMN engine and no CMMN anything (see Decision 6).

## Decision

### 1. OpenRegister is the only home for a flow engine

Per ADR-022, apps consume OR abstractions rather than re-implementing them.
The flow engine moves **into OpenRegister** and is consumed by openconnector,
procest, openbuild, and any future app. No leaf app grows a second engine.

openconnector's `flow` / `flow_run` / `flow_run_log` schemas,
`FlowRunnerService`, `FlowAction`, and controllers relocate to OR;
openconnector retains only wiring that points at the OR abstraction.

### 2. The execution core is `symfony/workflow`, not a bespoke runner

`symfony/workflow` 6.4 LTS: MIT, `php >=8.1`, one hard dependency
(`symfony/deprecation-contracts ^2.5|^3`), 46M+ installs, actively
maintained. **OR already requires `symfony/*` at `^6.4` and already vendors
`deprecation-contracts` and `event-dispatcher`** — this adds no new class of
vendor-shadowing risk to a path OR already runs in production. Core NC ships
Symfony 6.4.x and does *not* ship `symfony/workflow`, so there is nothing to
shadow.

It is chosen because a Petri net is a **superset of both fleet models**, and
one component ships both flavours:

- `StateMachine` (single token) → procest: `case.status` is the marking.
- `Workflow` (multi-token) → parallel splits and synchronising joins, which
  a canvas invites and which no current fleet engine can express.

This was verified by running it, not read off package metadata
(spike, 2026-07-16, `symfony/workflow` 6.4.37):

```
A2 enabled for clerk            : reject          # guard filters the list
A4 blocker message              : role_guard: chair required
A5 chair can approve?           : true
B1 marking after fork (parallel): a_pending,b_pending   # true parallel split
B3 join enabled w/ only a_done? : false                 # synchronisation is real
B5 join enabled w/ both?        : true
B6 final marking                : done
```

`getEnabledTransitions()` + `buildTransitionBlockerList()` returns exactly
the shape `StatusTransitionService::getAvailableTransitions()` already
hand-rolls: available transitions plus per-guard failure reasons. The
mapping is near 1:1, not aspirational.

### 3. What symfony/workflow does NOT give us — and we therefore keep

It has **no persistence, no XML interchange, no timers, no human tasks**.
openconnector's run lifecycle is the genuinely valuable asset and is ported
on top of the Petri-net core, not discarded:

- `flow_run` status lifecycle (`running | completed | stopped | dead_letter |
  suspended | failed`)
- `flow_run_log`, **append-only and immutable**, one row per step
- per-step `onError: stop | continue | dead_letter`
- `approval` step suspend/resume via `resumeStepOrder`

The `MarkingStore` is OR-backed; the `Definition` is built at runtime from
the stored OR flow object.

### 4. The canvas is a shared *renderer* in nc-vue — not a shared builder

`CnGraphCanvas` is extracted into `@conduction/nextcloud-vue` from procest's
**live** SVG editor (`src/views/settings/WorkflowEditor.vue`, 722 LOC —
Vue 2.7 native, already working in production). It owns **geometry and
interaction only**: `nodes[{id,x,y}]`, `edges[{id,source,target}]`, node and
edge slots, pan/zoom, drag, connect. It knows nothing about statuses, steps,
guards, or JsonLogic.

It is **not** extracted from the deleted vue-flow component, which was
semantically broken against procest's own schema on independent axes, each
verified against the component before it was removed from `development`:

- It persisted a **`layout`** field (`VisualWorkflowEditor.vue:165,183,280`).
  The `workflowTemplate` schema declares **`nodePositions`** and no `layout`
  at all, so its autosave wrote a field OpenRegister does not know.
- It **keyed nodes by `step.id`** (`step.id || step.status || step-{idx}`,
  `VisualWorkflowEditor.vue:185`) while **keying edges by `statusType` UUID**
  (`source: tr.fromStatus`, `:207–208`). Those are different namespaces, so
  every edge dangled — and on write it persisted `fromStatus: <a step id>`,
  producing transitions `StatusTransitionService` can never match against
  `case.status`.
- Its `decision` / `parallel` node types have no counterpart in the engine,
  which reads only `transitions[]`. The palette's own comment concedes the
  modelling error — "decision → guard-bearing transition" — inventing a
  **node** for something the model expresses as an **edge**.

The live editor is the sounder artifact on every one of these axes: its nodes
*are* fetched `statusType` records, and its `nodePositions` are keyed by
`status.id`.

> **Correction (2026-07-16, same day):** an earlier draft of this ADR claimed
> the dead canvas "could not express the `fromStatus: '*'` wildcard that 5
> seeded VTH templates use". **The count was wrong** — verified against
> `lib/Settings/seed/vth-workflow-templates/`: **zero** of the 6 seeded
> templates (21 transitions total) use the wildcard.
> `SeedVthWorkflowTemplates::resolveTransitions()` *accepts* `fromStatus: '*'`
> ("any status", `:599`), so it is a supported-but-unexercised capability. It
> remains a real constraint on any canvas — an edge with no source node is not
> drawable — but it is a latent modelling gap, not live data. The claim was
> inherited from a research summary and restated without checking; an ADR that
> corrects another document's unverified claims has no business carrying one.

**We do not unify the editors.** The palette, property panels, condition
editors, validators, and persistence rules are ~80% of the code and are
100% app-specific. The canvas shell is the reusable ~20%. Naming this a
"shared flow builder" would be a forced marriage; naming it a shared canvas
is honest.

### 5. Vue 2.7 is the constraint, and we design around it rather than through it

`@conduction/nextcloud-vue` declares `peer vue: ^2.7.0` with **no `^3`
branch**, and 21 apps depend on it. Every fleet app resolves to `vue 2.7.16`
+ `@nextcloud/vue 8.39.0`. NC 33 supports @nextcloud/vue v9, and
`app-versions` already runs Vue 3.5.29 + @nextcloud/vue 9.5.0 + Vite on this
same checkout — *by not consuming the shared lib*. The lib is the blocker,
not the server.

Every actively-developed flow-canvas library is Vue-3-only. `rete.js` +
`rete-vue-plugin/vue2` is the sole verified Vue-2-compatible option (built
and rendered under Vue 2.7.16 + webpack 5 in a spike, ~39 KB gz). **We do
not adopt it now** — procest's hand-rolled canvas already works, and
replacing working code with a dependency buys nothing users can see. Keeping
`CnGraphCanvas` a thin, self-owned component is what keeps a future swap (or
Vue 3 migration) cheap.

> Terminology trap: ADR-036 and the manifest-v2 designs say "nc-vue 3.0
> (target 2026-Q3)". That is the **Conduction library's** 3.0 major
> (currently `1.0.0-beta.*`), the manifest-v1-removal milestone. **It is not
> Vue 3.** No framework migration is scheduled.

### 6. DMN decision tables consolidate into OR (there are already two). CMMN is deferred.

Verified on Packagist/GitHub, 2026-07-16:

- **No PHP DMN engine exists.** The only real hit,
  `steffenbrand/dmn-decision-tables`, was last released **2019-03-18**, has
  0 dependents, and is a *writer* that emits DMN XML for a Java engine — it
  does not parse DMN or evaluate tables.
- **No PHP FEEL parser exists at all.** The real implementations are
  JavaScript (`nikku/feelin`) or Java.
- **No PHP CMMN anything exists.** All 15 Packagist `cmmn` hits are
  substring false positives. Camunda dropped CMMN in v8 — the standard is
  receding.

So nothing can be bought. But we do not need to build either — **the fleet has
already built it twice, independently, and neither implementation knows the
other exists:**

| App | Implementation | LOC | Hit policies | Built |
| --- | --- | --- | --- | --- |
| openbuild | `lib/Service/DecisionTableEvaluator.php` | 416 | any, collect, first, **priority**, unique | 2026-06-05 |
| procest | `lib/Service/Dmn/{DecisionEngine,ExpressionEvaluator,DecisionTableService}.php` | ~1,000 | collect, first, unique | **2026-07-15** |

procest's archived `2026-07-14-dmn-decision-tables` change mentions OpenRegister
only as *object storage*; it never references openbuild's evaluator, which had
been shipping for six weeks. The newer engine is also the **less** capable one —
it lacks the `priority` hit policy openbuild already had.

This is the ADR's own thesis happening in real time, and it is the fleet defect
class: **two implementations of a standard, six weeks apart, in one fleet,
because there was no shared home to put the first one in.** It is the single
strongest argument for Decision 1 — and it is why "which app needed it first"
is the wrong way to decide where a capability lives.

Therefore: **decision-table evaluation consolidates into OpenRegister** as one
shared service; openbuild and procest both become consumers. The consolidation
takes openbuild's `priority` support (a real capability regression otherwise)
and must reconcile two dialects rather than simply relocate one. We do not build
a conformant FEEL implementation — unary tests (`<10`, `[1..5]`, `"a","b"`)
cover the overwhelming majority of real tables, and full FEEL stays out of
scope. Tracked by openregister#466.

**CMMN is deferred**, not planned. Nothing exists to build on, there is no
interop partner to test against, and the standard is in decline.

> **Correction (2026-07-17).** An earlier draft asserted openbuild's evaluator
> was *the* DMN implementation and would simply "move to OR". That was wrong:
> procest shipped a second one two days before this ADR was written, and every
> exploration that fed this ADR read local checkouts **93–220 commits stale**,
> so none of them saw it. This is the third factual correction here, and all
> three share one root cause — **claims inherited from summaries of stale trees
> and restated without checking against `origin/`.** The lesson generalises past
> this ADR: in this fleet, `git show origin/development:<path>` is the source of
> truth, and a local checkout is a cache that is probably wrong.

### 7. XML interchange is ours to write on every path

No package in any category supplies BPMN/DMN/CMMN XML ↔ PHP objects.
`phpmentors/workflower` has the ecosystem's best BPMN importer but is
abandoned (released 2019-12-03, last push 2023-08-18) — **read it as a
reference, do not depend on it.** Parsing DMN XML via `DOMDocument` is
tractable; the engine choice does not change this cost.

### 8. Enforcement

- A leaf app that adds a flow/workflow **execution engine** is an ADR-022
  violation and a gate failure.
- A leaf app that hand-rolls a node/edge **canvas** instead of consuming
  `CnGraphCanvas` is a review failure.
- REQ-009's no-canvas constraint in openconnector's `flow-orchestration`
  spec is rewritten, not left to contradict this ADR.

## Consequences

**Positive**

- The word "flow" gets one engine and one canvas. New apps inherit both
  instead of deciding again.
- Parallel splits and synchronising joins become expressible fleet-wide —
  today **no** fleet engine can do this.
- procest's guard/transition semantics stop being bespoke:
  `buildTransitionBlockerList()` already returns its `failedGuards` shape.
- **The duplication stops.** The fleet built DMN decision tables twice, six
  weeks apart, in ignorance (openbuild 2026-06-05, procest 2026-07-15) — and
  the second attempt shipped *fewer* hit policies than the first. Without a
  shared home, the third one is only a matter of time.
- The canvas is extracted from code that is **built, wired, and shipped**, not
  from the aspirational component that never entered the bundle. (See the
  precision note under Verification — "shipped" is what is evidenced; "works
  end-to-end in production" is currently **not** confirmable.)

**Negative / costs**

- **openconnector gives up its architecture decision.** REQ-009 rejected a
  canvas and rejected the general-DAG model as premature scope. This ADR
  overrides both. That is a real reversal and is taken deliberately for
  fleet uniformity, not because REQ-009 was wrong on its own terms.
- **`order`-as-identity does not survive a canvas.** Migrating openconnector
  flows means giving `order` up as the edge set or accepting that dragging an
  arrow rewrites the field `branches[].nextStepOrder` references by value.
  This is the migration's sharpest edge.
- **procest's `steps`/`transitions` are JSON-encoded strings**, opaque to OR
  validation, and `published`/`deprecated` templates are **immutable** with
  open cases pinned to `workflowTemplate` + `workflowVersion`. Any model
  change needs a new version per template plus a rebind of open cases — the
  work `MigrateWorkflowDefinitions.php` already had to do once.
- A vendored `symfony/workflow` is one more Symfony package in OR's tree.
  The risk is low (core has no `workflow`; OR already vendors 6.4) but it is
  not zero and must be verified on the container's PHP, not just the host's.

**Neutral**

- OR's n8n/Windmill abstraction (`lib/WorkflowEngine/`) is orthogonal and
  untouched: it delegates to *external* engines. This ADR governs the
  *internal* one.
- The NC Flow leaf keeps bouncing authoring to core's admin UI. Authoring NC
  Flow rules ourselves is a separate question this ADR does not decide.

## Verification

- The Petri-net claims are reproducible: build the two definitions in
  Decision 2 and assert `B3 == false` (a join must refuse to fire on one
  token) and `B5 == true`. **Done** — openregister#467, 26 unit tests.
- `symfony/workflow` compatibility must be confirmed on the **container's**
  PHP (OR declares `^8.3`), not only the host CLI. **Done** — the suite runs
  green on the container's PHP 8.4.22, and doing so caught a defect the host
  could not have (a `run()` helper colliding with PHPUnit's final
  `TestCase::run()`).
- Extraction is proven by procest adopting `CnGraphCanvas` and its live
  editor continuing to work — not by the component existing. **NOT DONE**
  (blocked, procest#242 — see below).
- `CnGraphCanvas` itself runs in a **real browser**, not only jsdom.
  **Done** (2026-07-17). Built with the library's own rollup toolchain and
  driven with real mouse/keyboard events:

  | Check | Result |
  | --- | --- |
  | Renders with scoped CSS applied | 3 nodes, 1 edge, 3 handles; `position: absolute`, `left: 60px` |
  | Drag a node | `60,60` → `180,100` — exactly the +120/+40 dragged; grab offset preserved |
  | Draft edge tracks the pointer | present during the drag |
  | Drag-to-connect | `connect` emitted `review→approved`; edges 1 → 2 |
  | Edges follow a moved node | line re-rendered to `x1=280` = moved node's centre (180 + 200/2) |
  | Wheel zoom | 1 → 1.1, clamped |
  | Keyboard (WCAG 2.1 AA 2.1.1) | focus reaches node; `ArrowRight` 340→350; `Shift+ArrowDown` +50; a letter key does nothing |

  This proves the **component**. It does not prove the **extraction**, which
  needs a real consumer — see below.

### Precision note on "the live editor works" (2026-07-16)

This ADR leans on `WorkflowEditor.vue` being the fleet's canvas that actually
works, versus the `@vue-flow` one that never built. Two different claims hide
in that sentence, and only one is evidenced:

- **Evidenced:** the SVG editor is **built, wired, and in the bundle**;
  the `@vue-flow` component was excluded from the bundle by
  `customComponents.js` after 272 build errors and never executed. This is the
  comparison the decision actually rests on, and it holds.
- **Not evidenced:** that the SVG editor **runs correctly end-to-end in a
  browser today**. It could not be reached: `/settings/admin/procest` — the
  only host for the editor — **wedges the browser's main thread** (reproduced
  3/3 sessions, procest#242), while `/settings/admin/openregister` is fine.
  The instance holds only 9 caseType / 28 statusType objects, so this is not
  data volume. The deployed build is **procest 0.3.1** against `development`'s
  **0.3.3**, so it may already be fixed upstream — unverified, because
  redeploying the shared dev instance is out of bounds.

The extraction therefore stands on the source's **structure** (its nodes are
fetched `statusType` records; its `nodePositions` are keyed by `status.id` —
both matching the schema, where the dead component matched neither), not on a
live UI run. Until procest adopts `CnGraphCanvas` on a page that loads, the
component is proven by tests, not by the product — which is precisely the
distinction ADR-060 exists to enforce, and it applies to this ADR too.

## Status on landing (2026-08-04)

This ADR sat unmerged on a local branch for nineteen days while the work it
describes went ahead anyway. Every claim below was re-checked against
`origin/development` at landing — not against a local checkout, which is the
cache this ADR's own 2026-07-17 correction warns about.

**Implemented — the decision holds and the code matches it:**

| # | Decision | Evidence on `origin/development` |
| --- | --- | --- |
| 1 | The flow engine lives in OpenRegister | `openregister/lib/Service/Flow/` — 20 classes incl. `FlowEngine`, `FlowService`, `FlowRunService`, `FlowTriggerService`, `FlowStepDispatcher` |
| 2 | The core is `symfony/workflow`, not a bespoke runner | `openregister/composer.json` requires `"symfony/workflow": "^6.4"` |
| 3 | OR-backed persistence on top of the Petri-net core | `FlowRunMarkingStore`, `FlowRunService`, `FlowSuspension`, `FlowStateHandle`; `FlowDefinitionBuilder` builds the `Definition` at runtime from the stored object, exactly as Decision 3 specified |
| 4 | `CnGraphCanvas` is a shared renderer in nc-vue | `nextcloud-vue` `src/components/CnGraphCanvas/` — present on **both** `origin/development` and `origin/feat/vue-3` |
| 8 | openconnector's REQ-009 no-canvas constraint is rewritten | `openconnector/openspec/specs/flow-orchestration/spec.md` now reads "The **canvas** exclusion is withdrawn — see REQ-009 … the **engine** exclusion stands and in fact hardens: ADR-065 relocates flow execution to OpenRegister" |

**Still outstanding — recorded as open, not quietly dropped:**

- **Decision 4's extraction is still unproven by a consumer.** procest has not
  adopted `CnGraphCanvas`: `origin/development` still carries the hand-rolled
  `src/views/settings/WorkflowEditor.vue` plus `WorkflowNode.vue`,
  `WorkflowPalette.vue`, `WorkflowTransitionArrow.vue`. The Verification
  section's "**NOT DONE** (blocked, procest#242)" is still accurate as written.
  The component remains proven by tests, not by the product.
- **Decision 6's DMN consolidation has not happened.** Both engines are still
  in their original homes — `openbuild/lib/Service/DecisionTableEvaluator.php`
  and `procest/lib/Service/Dmn/{DecisionEngine,ExpressionEvaluator,DecisionTableService}.php`
  — and OpenRegister has no DMN service at all. The duplication this ADR names
  as its "single strongest argument for Decision 1" is still live.
  Tracked by openregister#466.

**Superseded — do not read Decision 5 as current:**

**Decision 5 ("Vue 2.7 is the constraint, and we design around it rather than
through it") is obsolete.** The fleet migrated. Every one of the 21 apps now
resolves `@conduction/nextcloud-vue` to a Vue 3 line on its default branch, and
the library publishes `3.0.0-vue3.5` under the `vue3` dist-tag. Decision 5's
premise — "`@conduction/nextcloud-vue` declares peer `vue: ^2.7.0` with **no
`^3` branch**" — no longer describes the library.

Its embedded terminology-trap note has also inverted and is now actively
misleading in isolation. It warned that "nc-vue 3.0" meant the Conduction
library's 3.0 major and "**It is not Vue 3. No framework migration is
scheduled.**" A framework migration was scheduled two days later (ADR-081) and
has since completed, and the library's actual `3.0.0-vue3.x` line **is** the
Vue 3 line. Read Decision 5 as a record of the constraint as it stood on
2026-07-16, not as guidance.

The forward-looking half of Decision 5 survived the change of premise: keeping
`CnGraphCanvas` thin and self-owned is what made it portable, and it moved to
the Vue 3 runtime unchanged — which ADR-081 in turn cites as its own
build-toolchain proof.

## Related

- [ADR-022](adr-022-apps-consume-or-abstractions.md) — the governing rule;
  the reason the engine belongs in OR and not in openconnector.
- [ADR-031](adr-031-schema-declarative-business-logic.md) — behaviour is
  declared in the schema register.
- [ADR-036](adr-036-universal-widget-manifest.md) — source of the
  "nc-vue 3.0" terminology trap noted in Decision 5.
- [ADR-060](adr-060-test-reality-and-phantom-green.md) — the vue-flow canvas
  is a textbook phantom-green: spec archived as done, code never ran.
- openconnector `openspec/specs/flow-orchestration/spec.md` REQ-009 — the
  no-canvas constraint this ADR rewrites.
- procest `openspec/changes/archive/2026-05-11-visual-workflow-editor/` —
  the archived change whose Vue-2 premise was false.
- [ADR-081](adr-081-vue3-migration.md) — the Vue 3 migration this ADR's canvas
  need triggered two days later. It supersedes Decision 5's Vue-2.7 premise and
  has since completed fleet-wide.
