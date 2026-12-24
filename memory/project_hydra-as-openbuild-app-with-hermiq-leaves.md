---
name: hydra-as-openbuild-app-with-hermiq-leaves
description: 2026-07-26 investigation — hydra is bash+Docker+claude-CLI (not an NC app); feasible path = OpenBuild console app over a hydra OR register + hermiq leaves; execution plane stays on host
metadata:
  node_type: memory
  type: project
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-27T09:19:48.119Z
  hub: hub_programmes
  visibility: public
---

# Hydra as an OpenBuild app with hermiq leaves (investigated 2026-07-26, plan NOT yet approved)

**Core finding:** hydra has zero NC-shaped code (no appinfo/composer/package.json) — it's ~600KB bash + Docker + `claude` CLI. Its execution plane (builder with Bash/git/300 turns, docker runs, 5-slot supervisor) **cannot** run inside hermiq's governed runner, which denies Bash/Read/Write/Task by design and does exactly one inference turn per call. So "hydra as an OpenBuild app" = **control plane in NC, execution plane stays on host**.

**What ports cleanly:** hydra's implicit data model Change→Issue→Cycle→Stage→Finding/Decision/Verdict is already well-specified JSON (`hydra.json` schema v2 via `scripts/lib/hydra_record.py`, `reviews/*.json`, verdict JSON, gate stdout contract) → maps 1:1 onto OR schemas.

**The command channel is labels:** hydra is label-driven (forge issue labels = the state machine). Writing a label IS commanding the pipeline — so the console app can control hydra via forge REST (openconnector sync/action or credential-brokered api-call), no bridge daemon needed.

**Key enablers verified:**
- hermiq leaf works declaratively in OpenBuild virtual apps: auto tab in CnObjectSidebar registry mode, or `widgetKey:"integration"` + `props.only:"hermiq-agent"`. mount(el,props) Vue-major fix is on hermiq `origin/development` (commit 06ad9abc, v0.1.94) — NOT on the wip `feat/agent-graph-builder` branch (mid-merge, stale leaf; graph builder lives ONLY there, unmerged).
- Agent runs: manifest `api-call` → `POST /apps/hermiq/api/agents/{id}/run-on-object` (202 async, result via audit-trail/resultField). Needs `x-openregister-agent-context` allowlist on each schema (fail-closed: no allowlist = empty context).
- openconnector `synchronization` is the ONE allow-listed `manifest.schedules[]` action in OR AppHost — exactly the ingestion mechanism needed (forge API + hydra.json → OR objects).

**Hard limits to design around:** virtual apps get no custom Vue/PHP; page-designer writes v1 `config.widgets` while renderer reads v2 `widgets[].widgetKey` → author manifest JSON raw; OpenBuild write-MCP tools slated for removal (Copilot becomes the write path); ADR-065 OR flow engine still a proposal; hermiq pipelines Phase-1 only (linear, no durable resume, `HermiqAgentNode` swallows turn failures to empty string); `cli` execution mode is personal-scope-only (org unattended runs need `http`+API key).

**APPROVED 2026-07-26 with two overrides from Ruben:** (a) base hermiq work on `feat/agent-graph-builder` (NOT origin/development — means the dev merge with the mount-leaf fix must be completed on that branch first); (b) execution plane = EXTERNAL container running the Anthropic CLI with PERSONAL-scope credentials — unattended *personal* pipelines, not org, to adhere to Anthropic ToS (aligns with hermiq `assertPersonalScopeCredential()`).

**🔥 PIVOT 2026-07-27 (Ruben, during deferred-question review):** hydra needs NO mirrored data register — real persistence = forge issues + hydra.json in them; spectr data where app data is needed. All API calls/actions = OpenConnector nodes inside flows; **porting hydra must create NO code, just flows** (OR flow engine + hermiq agent-steps + openconnector nodes); if code seems needed → spec the missing FLOW ABSTRACTION instead. Register/manifest live in OpenBuild's DB (export/import optional, no repo-canonical JSON). Run owner = owner of the dispatching FLOW (NC UID). NEW investigation: add git/gh CLI to the hermiq llm-runner ExApp container as the code-editing seam — potentially converging hydra's builder container onto the governed personal-scope hermiq execution plane. All four ff changes being reworked flows-first.

**REWORK LANDED 2026-07-27 (all 4 changes valid --strict):** Forcing analysis: ONLY the hermiq agent leaf forces OR objects → `hydra-cache` register, 3 schemas (`change`,`cycle`,`finding`), cache-not-truth w/ delete-and-rebuild scenario; everything else endpoint-backed (`endpointSource` on object-table/chart/stat — 🔑 NOT `stats-block`, additionalProperties:false). 🔑 OR flow engine has NO external-API node and NO object-write graph node — "openconnector nodes in flows" is aspirational; zero-code path today = openconnector synchronization. Follow-ups filed: `openconnector-flow-nodes`, `or-flow-object-write-node`, `apphost-schedule-flow-action`, `openbuild-connector-widget-runtime`, `hermiq-runner-git-capability`. 🔥🔥 SECURITY: `openregister.runFlow` MCP tool must NOT be granted to ANY agent until argument-scoped grants exist (grant = run EVERY flow on instance; also unattributed — `FlowRunService::queue()` called w/o `$user`); hermiq change's deliverable = argument-scoped attributed grants at `FacadeToolInvoker`. 🔥 hydra egress allowlist NEVER enforced (`hydra_setup_egress` warns-and-skips w/o NET_ADMIN which nothing grants) + lists github-only despite Codeberg. 🔑 openconnector endpoint dispatch route = `/apps/openconnector/api/endpoint/{_path}` (SINGULAR), `#[PublicPage]`, and an authentication rule with NO config is a silent no-op — spec'd mandatory configured auth. No codeberg/forgejo credential provider exists (catalogue has github/gitlab) → `generic-bearer` inject_only for now.

**SHIPPED 2026-07-27 — all 6 specs in PRs:** hydra#384 (3-change chain), hermiq#52 (agent-leaves), openregister#2160 (`or-flow-object-write-node` — 🔑 patchObject EXISTS at ObjectService.php:4204 with 4 defects incl uuid int-cast + RBAC-flags-to-nowhere; deleteObject has no currentUser param → sessionless delete unattributable), openconnector#1067 (`openconnector-flow-nodes` — source-call + sync-run per-object fan-out). PO overrode 6 of 12 enabler provisionals: delete-in-v1+guards, ObjectService PATCH now, multi-match, write cap, per-object fan-out, node contract.md. 🔑 openspec --strict only sees SHALL/MUST on a requirement's FIRST physical line (hard-wrap trap). Migration spec set now COMPLETE (4 non-blocking follow-ups remain on the ledger).

**Original phases (superseded by pivot, slugs kept):** 1) hydra register schemas + openconnector sync from forge/hydra.json; 2) OpenBuild virtual app "hydra console" (dashboard/index/detail over runs, stages, findings, costs); 3) hermiq triage agent + leaves + label-write commands (base: graph-builder branch); 4) execution-plane container spec — external anthropic-CLI container, personal-scope creds, graph-builder orchestration.

Related: [[or-flow-parity-programme]], [[cross-app-leaf-render-vue-major-bound]], [[swc-register-changes-need-forced-import]]
