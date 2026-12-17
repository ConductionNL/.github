---
name: or-flow-parity-programme
description: "OpenRegister flow engine is the fleet's single flow engine — n8n-parity programme, decisions taken, and the issue map"
metadata:
  node_type: memory
  type: project
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-25T20:55:34.139Z
  hub: hub_git-safety
  visibility: public
---

**2026-07-24.** OpenRegister owns the fleet's only flow engine. The engine
(`lib/Service/Flow/`, symfony/workflow Petri net, ADR-065) is **merged to
`development`** as PR#2064. Goal: apps offload business logic to OpenRegister
flows so clients are never locked into n8n.

**Six systems were called "flow"** — NC Flow, `x-openregister-flows`,
openconnector's `flow`, procest's `workflowTemplate`, openbuild's `Automation`,
and hermiq's `GraphExecutor` (which I shipped in hermiq#30 — the sixth). All
become consumers; hermiq keeps only the `agent-step`.

🔑 **The data channel is an item LIST, not one object** — `FlowItems`,
`{json, binary, pairedItem}`. `dispatch(step, items, context): array`.
`context` is run-level metadata and is explicitly NOT the data channel
(anything per-record put there stops being per-record on the first fan-out).
`$subject` survives but only carries the Petri-net marking. This was amended
into #2064 **before merge** on purpose: changing it afterwards breaks every
dispatcher in the fleet at once.

Decisions taken with the user:
- **JSONLogic only, no in-process Code node.** `jwadhams/json-logic-php` is
  already a dep — in **openconnector** (`SynchronizationService`,
  `EndpointService`), not OR. Promote/share it rather than adding a second
  expression language.
- Arbitrary code goes in an **optional Node sidecar ExApp** (#2066), never
  in-process. That is the only route back to Code-node parity.
- **Do not vendor integrations.** A GitHub-distributed integration network,
  like agent skills (#2065).

**MERGED to development so far** — #2064 engine+items · #2074 node contribution
(apps add step types via `RegisterFlowNodesEvent`; discovery event NOT the
info.xml scan) · #2078 run persistence (`flow_run` table, suspend/resume/queue/
retention; marking on the RUN not the subject) · #2079 JSONLogic expressions +
Filter + Wait · #2083 MCP discovery onto the same registration event (alias
scan kept 1 release; migrate 5 apps then remove) · #2080 npm-ci EOVERRIDE
(one devDep line was failing 5 CI checks fleet-wide). **In review** — #2091
dashboard resilience (#2087) · #2095 flow logic (If/Switch conditional edge
selection + Stop/StopAndError). 🔑 **routing lives on the EDGE `condition`
(JSONLogic), not a node** — any node branches; unconditioned edge = default;
no-match+no-default ends the run.

**2026-07-25 — the parity spine + follow-ups are ALL MERGED to `development`,
live-verified together on 8080** (palette = 9 nodes incl `openregister.sub-flow`
+ `hermiq.agent-step`; 7 object triggers; engine/runs/triggers/resolvers/MCP all
resolve via DI). Core issues: #2103 Merge/Loop (per-place item buffers) · #2104
NC-native triggers · #2105 execution tooling (history+retry) · #2106 MCP surface
(flows as MCP tools — decided NOT to build an MCP **Client** step: hermiq's agent
node already reaches MCP, so it was redundant). Follow-ups: **#2110 sub-flows**
(`openregister.sub-flow` — wait=run+return items / fire-and-forget=queue; reuses
FlowRunService; recursion guard via `context.flowStack` + depth 16) · **#2112**
wired the 4 declared-but-DEAD object triggers (locked/unlocked/reverted/
transitioned — catalog declared them, no listener fired them; all 4 ARE
dispatched by MagicMapper/RevertHandler/TransitionEngine) · **#2114 pin data**
(n8n pin: `context.pins`>`flow.pins`, step name→items; pinned step NOT
dispatched, side effect skipped, traced `pinned`; held `run()` CC at baseline 12
by extracting `outcomeForFailedStep()`). **hermiq#40 MERGED** (agent node +
resolver — hermiq consumes OR's engine; GraphExecutor deletion DEFERRED, two
coexist; hermiq CI has no OpenRegister so phpstan/psalm/phpmd RED by design =
same accepted precedent as HermiqToolProvider, phpcs passes).

🔑 **CI merge reality**: OR **and** hermiq `development` are systemically red
(Newman/api-test-coverage, Features Check=#2101 broken gate, composer-audit was
stale-lock=fixed by #2107, phpstan). Merge on **local-verification strength**:
phpcs clean on changed files + phpunit green in `nextcloud:34.0.0-apache` +
live-verified on 8080. `composer audit` reads the stale symlinked **vendor/**
not the lock — use `--locked`. phpcs.xml scans `lib` only (tests exempt).

**2026-07-25 (cont.) — the 3 remaining big items are ALL MERGED, live-verified
together on 8080** (10 nodes incl `openregister.route`; 12 triggers = 7 object +
3 file + 2 user; OR resolver + native listener resolve). **#2118 per-item
routing** = the last #2067 gap DONE (option-2 from the closed design #2115): item
gets optional `output` tag (present only when set → ordinary item shape
unchanged); `advanceItems` distributes per-output, untagged BROADCASTS to all
(the no-regression guarantee a parallel split relies on), tag STRIPPED on
delivery; `RouterNode` (`openregister.route`) tags per JSONLogic rules,
first-match-wins, `default` fallback, unmatched dropped. SwitchNode (whole-batch,
edge-condition) AND RouterNode (per-item) BOTH stay = n8n's two branch kinds.
**#2120 OR-native flow store** — `OpenRegisterFlowResolver` (registered via the
resolver event) resolves flows stored as OR OBJECTS in a configurable
`flow_register`/`flow_schema` (default `flows`/`flow`); non-flow-shaped obj→null,
absent store→null/[] so it composes with hermiq's. 🔑 OR shipped NO resolver of
its own before this = the engine could only run LEAF-app flows. `ObjectService::
find(id)` resolves cross-table (register/schema optional). **#2121 non-object
triggers** — file (Node created/written/deleted) + user (created/deleted) events
→ `file.*`/`user.*` triggers; subject EMPTY (a file has no register/schema →
matches on trigger-id alone), event details ride on `context.payload`,
`FlowRunWorker` seeds a subjectless run's first item FROM that payload (the
mechanism share/tag/calendar/scheduled will reuse).

**Per-item routing IS BUILT** (was #2115 design → implemented #2118). #2115 closed.

**2026-07-25 (cont.2) — follow-up pass + VISUAL TEST.** **#2123 share+tag
triggers** merged (share.created/deleted, tag.assigned/unassigned — reuse #2121
payload mech; ⚠️ `OCP\SystemTag\TagAssignedEvent`/`TagUnassignedEvent` are NEWER
than OR's composer test stubs → can't `createMock` in the harness, live-verify
instead; `OCP\SystemTag\SystemTag` FQCN doesn't exist → use an anon ISystemTag
impl or the real event with []). 🔑 **OR ships NO flow store by default** — I
created `flows` register (id 2487) + `flow` schema (5076, props name/enabled/
trigger/nodes/edges) on 8080 via `RegisterService::createFromArray` +
`SchemaMapper::createFromArray` + link via `register->setSchemas()`, then a demo
flow OBJECT (2 set-fields steps) → resolved through the OR-native resolver + ran
to `completed` with correct output. **VISUALLY TESTED** (browser-1, admin:admin,
localhost:8080/index.php/apps/openregister, hash routes `#/registers` `#/tables?
register=&schema=`): OR UI clean (0 console errors), Flows register + Flow schema
selectable, flow object shows "1 of 1" with real edge JSON (openregister.set-
fields). 🔑 **Playwright MCP screenshots save to the browser container's bind
mount** `/mnt/wsl/docker-desktop-bind-mounts/Ubuntu-20.04/<hash>/`, NOT my cwd.

**2026-07-25 (cont.3) — flow-store SHIPPED + first PLAYWRIGHT E2E (#2125).**
`lib/Settings/flow_register.json` (flows register + flow schema) imported by a
new `ImportFlowRegister` Repair step (info.xml install+post-migration; via
`ConfigurationService::importFromApp()` idempotent, mirrors
ImportCredentialBrokerRegister) → the OR-native flow store now ships out of the
box (OpenRegisterFlowResolver defaults to it). 🔥 **`FlowRunController` was NOT
API-callable** — its endpoints lacked `#[NoCSRFRequired]` → 412 to any non-
browser client (ALL of OR's 120 API controllers use it); added to index/show/
retry/test. **E2E: `tests/e2e/api-direct/flow-engine.spec.ts` — 7 Playwright
tests ALL PASS** (store shipped · flow-as-object runs to completion · run-from-
here skips upstream · pin skips step+uses stored output · router splits items
per-item · unknown=404 · run persisted trigger=test) = FIRST e2e coverage of the
engine. 🔑 **E2E harness**: api-direct specs are gate-19 EXCLUDED from the
chromium project (→Newman); run via an ad-hoc `playwright.flow.config.ts` (basic-
auth admin, testDir api-direct, no globalSetup) — `npx playwright test --config`.
`npm ci` needed first (deps weren't installed). ⚠️ **deploying a changed
info.xml/new-Repair to 8080 flips the instance to "needs upgrade" (503)** →
`occ upgrade` (ran hermiq→0.1.92 too, ~mins); ALSO left `maintenance:mode` on
once → `occ maintenance:mode --off`. Opcache serves stale controller attrs →
`apachectl -k graceful` after docker cp. Host python/openssl broken → parse JSON
via `php -r` or inside the container.

**2026-07-25 (cont.4) — scheduled trigger BUILT + a CRITICAL bug fix (#2126,
hermiq#45).** 🔥🔥 **`flowsForTrigger` used the WRONG findAll key** →
`ObjectService::findAll` scopes via `config['filters']['register'|'schema']`, NOT
`config['register'|'schema']` (see `prepareFindAllConfig`). Both resolvers
(`OpenRegisterFlowResolver` #2120, `HermiqFlowResolver` #40) had it → returned
ZERO → **EVERY event trigger silently queued nothing** (object/file/user/share/
tag ALL dead). Never caught earlier because trigger verification tested listener→
fire(), never `flowsForTrigger` vs real ObjectService. Fixed both. **Scheduled
trigger**: `FlowScheduleService.fireDueFlows(now)` (cron dueness via
`Cron\CronExpression`, last-fire in APP CONFIG keyed by uuid = flow object never
rewritten, epoch baseline = fires once on first sight) + `FlowScheduleWorker`
TimedJob 5-min (info.xml). 🔑 **TimedJob gotcha**: base `Job` has `protected
$time` → do NOT promote `private readonly ITimeFactory $time` (fatal "cannot
redeclare"); pass plain param to parent, use inherited `$this->time`. 🔑 **schema
strips undeclared fields** — `cron` was DROPPED on save because shipped schema
5077 (v1.0.0) lacked it (#2075 re-import won't add props to existing schema);
descriptor now ships `cron` (fresh installs OK), added manually to 5077 for the
test. **E2E**: `flow-schedule.spec.ts` ticks the REAL worker via
`docker exec occ background-job:execute <id> --force-execute` (find id by parsing
`background-job:list`) then asserts a `schedule` run in history — 2 tests, all 9
flow e2e pass. 🔑 background job NOT registered without an app-version bump →
register once via `IJobList->add(cls)` for testing.

Still open — calendar trigger (DAV app events) (needs a polling TimedJob + per-flow cron dueness + extend the
cross-app resolveFlow contract to expose `cron`; dragonmantank/cron-expression
IS in OR) · calendar trigger (events live in the DAV/calendar app, not core OCP)
· #2065 integration network · #2066 code sidecar · flow builder UI (pins/router-
outputs/run-from-here/canvas — flows editable as objects today) · ship the `flow`
schema as an install migration (I created it live on 8080 only) · #2077 remove
MCP alias scan after migrating 5 apps · ⚠️ #2087 ROOT (schema.org markers as
cross-app inheritance; resilience half fixed).

n8n gap NOT worth closing: the 200+ app nodes — MCP reachability is the cheap
answer. See [[hermiq-graph-builder-local-lib-path-and-bindmount]] for
builder build/deploy traps.

5 Nov 2026 follow-up: FlowScheduleService::isDue() measured a never-fired flow from the epoch, so every newly enabled scheduled flow in any app fired on the first 5-minute tick (dossiq planned follow-ups opened real cases 2026-4887/4888; 15 disabled flows on :8080 in humaniq, pipelinq, opencatalogi would have fired at once). Fixed in openregister#5421 (merged). Until a fix is in the running build, never enable a scheduled flow on :8080 as a test.
