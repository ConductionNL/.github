---
name: pipelinq-deep-research-build-2026-07-12
description: 2026-07-12 pipelinq market deep-research → 6 evidence-backed OpenSpec changes built + admin-merged to development (incl. shillinq leaf); market position + remaining gaps
metadata:
  node_type: memory
  type: project
  originSessionId: 2fc74a26-5249-4d3a-9514-8d6cf82d6f6f
  hub: hub_programmes
  visibility: public
---

**Autonomous cycle 2026-07-12 (goal-hook session):** deep research on pipelinq (competitors / user wishes / flows / NC ecosystem) → all persisted to Specter DB (~76 sources, ~49 insights, 110 competitor-feature rows, 18 user stories, 12 leaf-ownership `architecture` insights) → 6 ff changes spec'd (opus), built (sonnet), locally verified CI-way (php:8.3-cli, zero new failures rule), archived and admin-merged:

| Change | App | PR |
|---|---|---|
| crm-mcp-tool-surface (2→11 MCP tools) | pipelinq | #379 |
| lead-scoring-win-probability (declarative calc, config-only) | pipelinq | #377 |
| marketing-email-open-click-tracking (signed tokens, flag `blast.first_party_tracking` default OFF) | pipelinq | #378 |
| klantbeeld-360-activation (summary service + endpoint + manifest widgets) | pipelinq | #383 |
| time-billing-handoff-emit (UUIDv5 batches → shillinq) | pipelinq | #380 |
| time-expense-invoice-intake (`POST /apps/shillinq/api/billing/time-intake`) | shillinq | #389 |

Leaf pattern proven: shillinq endpoint spec'd+built+merged FIRST, then pipelinq emit built against the merged contract. Spec PRs: pipelinq #376, shillinq #386. Follow-up issues: pipelinq #381 (MCP winProbability alias vs declarative calc), #382 (blast.totals → aggregations), shillinq #390 (expenses passthrough + Newman), nc-vue #190 (CnObjectListWidget filter → CnFormDialog initialData/lockedFields).

**Market position (from research):** pipelinq's wedges = (a) sovereign BYO-LLM AI at no per-seat premium (rivals gate AI at $100–330/seat; Twenty 2.0 ships native MCP server — agent-addressable CRM is 2026 table-stakes), (b) light-POS+CRM+KCC bundle nobody else has, (c) openDesk/Rijkscloud sovereign-workplace adjacency (those suites ship NO CRM). **Procurement gate:** VNG Klantinteracties / OpenKlant-2 integration (KISS interop) — NOT yet built; biggest remaining strategic gap. Other open gaps: auto email/calendar activity capture (NC Mail/Groupware), visual workflow builder (openregister workflow-engine leaf), mobile. Appointment-booking ownership is fragmented across pipelinq/shillinq/procest (risk insight in DB).

**Process notes:** deferred-question adjudication by orchestrator worked well; every builder baseline→after diff (pre-existing failures exist in shillinq, pipelinq unit suite is green); CHANGELOG conflicted on EVERY second merge — union-resolve, then ALWAYS `grep -c '<<<<<<<\|>>>>>>>'` (one marker slipped through once and got pushed); build-container `vendor/` dirs are root-owned → worktree removal needs a scoped `docker run alpine rm -rf` on the exact dirs. Specter pgdump NOT committed (weekly Sunday automation covers it). [[no-bulk-docker-container-ops]] happened this session.
