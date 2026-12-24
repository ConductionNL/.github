---
name: spectr-automation-loop-capability-assessment
description: 2026-07-25 assessment — does Spectr have the data/pages/actions/automation to spot+assess+spec+build apps autonomously (hermiq/hydra off-load)? Verdict per goal.
metadata:
  node_type: memory
  type: reference
  originSessionId: 77f464f5-fc3a-4a28-8a74-cd276288495d
  modified: 2026-07-25T07:19:31.002Z
  hub: hub_programmes
  visibility: public
---

Assessment of whether Conduction's market-intel loop (Spectr + concurrentie-analyse skills + hermiq + hydra) can run autonomously. **Two structural findings:**

**(1) Spectr = intelligence+REPORTING, almost no ACTION layer.** Data is strong (tenders 92k, competitors 1481, competitor-pricing 724, canonical-features 38k, category-features 442, tender-app-relevance 84k, ecosystem-gaps 69, insights 1117, user-stories 9823, app-specs 1365) BUT: only **2 manifest actions exist, both "download PDF"**; derived tables are THIN (app-proposals=**1 row**, market-sizing=**21/62 apps**, insight-candidates=17); and two of the richest tables (**ecosystem-gaps, app-proposals) have NO page surface** in the 33-page menu. No crowdedness/opportunity/complexity/readiness SCORE materialized — they're derivable but live in 5 separate scripts/tables, never joined into one ranked "build-next" league table.

**(2) Three mature halves, none soldered.** Specter analytical skills (ecosystem-investigate, ecosystem-propose-app, tender-gap-report, readiness-report, specter-research-app, specter-concept) all WRITE to the DB — but are **assistant-in-the-loop Claude-Code SKILL.md files** (need AskUserQuestion/browser-pool/subagents), NOT headless services. hermiq has a full automation spine (cron ScheduleService, ObjectCreated/Updated event triggers via GraphRunRequestedListener+GraphExecutor, webhooks, RBAC/budget/approval/audit) but **ZERO wiring to Specter** (grep concurrentie/specter/intelligence.db in hermiq/lib = nothing; GraphExecutor node types = agent-step/object-write/condition/router, no "run-script" node). hydra container pipeline (supervisor daemon → 39 gates → review → security → applier → yolo admin-merge to development) is **real, battle-tested, ~60-65% wired** — but only for specs a human already push_spec_pipeline.py'd for an EXISTING app; nothing watches ecosystem_gaps to trigger it; new-app design path is AskUserQuestion-gated (no headless variant); dev→main stays 2-human-review.

**Per-goal verdict:** (1) spot apps=PARTIAL (data thin, no ranked output/page) · (2) assess value/features/market/crowd/complexity=PARTIAL (5 dims in 5 tools, no scorecard, market-sizing 21/62) · (3) create specs=PARTIAL (opsx machinery excellent+headless via push_spec_pipeline.py, but human-triggered, not gap-driven) · (4) review competitors=**HAVE** (strongest) · (5) spot opportunities=PARTIAL (tools+data strong; generators never scheduled; insight_candidates has NO consumer) · (6) NC ecosystem gaps=SPOT-have/ACT-gap · (7) run via hermiq=**GAP** (runtime exists, pointed at OR objects not Specter) · (8) hydra off-load=PARTIAL (factory works; trigger-in + new-app-headless + day-1-merge-policy unbuilt).

**Highest-leverage closes:** opportunity-scorecard ranked view (TAM×crowdedness×demand×readiness, same DB-view+page+report pattern as the pricing work) · surface Gaps+Proposals pages · schedule generate_insight_candidates.py/compute_gaps.py/send_competitive_digest.py in weekly-sync (near-zero code) · hermiq MCP tool bridging Specter DB + a run-script graph node · the goal-8 solder (ecosystem_gaps trigger→push_spec_pipeline.py + headless app-pipeline). **Must stay human** (agent-evidenced incidents): dev→main promotion, human REQUEST_CHANGES veto (docudesk#6 bypass incident), semantic-vs-syntactic gate judgment (empty-stub-to-clear-gate), dead-capability detection (shillinq orphan-write), app naming, per-spec yolo eligibility. [[or-flow-parity-programme]] [[docudesk-report-pipeline-for-manifest-apps]]
