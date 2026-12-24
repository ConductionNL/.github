---
name: hydra-adrs-compacted-into-fifteen-thematic-adrs
description: "ADR compaction programme (Ruben, 30 Nov 2026): 116 hydra ADRs become 15 thematic ones, ADR-126 to ADR-140, tracked in hydra#801; only ADR-126 is merged, the rest and about 40 gate PRs wait on team review"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

**Goal:** one ADR per theme holding only the rules that apply today. The old files stay, marked Superseded with a link. Citations in gates, code comments and specs are retargeted, and that citation list doubles as the worklist of code to change.

**Where:** tracking issue ConductionNL/hydra#801 (stack, gate PRs per theme, "After the review" steps). Local ledger `~/memcap-work/adr-compaction/`: `STATE.md`, `DECIDED.md` (every decision Ruben took per theme), `GATE-PRS.md` (gate, PR, start level, fleet counts), `GROUPING.md`.

**PRs (hydra, base `development`):** 126 menu #800, 127 pages/manifest/widgets #802, 128 data layer #804, 129 AppHost and store #805, 130 app structure #803, 131 frontend #806, 132 security #807, 133 public surface/portal #808, 134 cross-app #809, 135 flows #811, 136 AI #812, 137 UI/i18n #810, 138 onboarding #813, 139 gates/testing #814, 140 specs/licensing #815, and #816 (the `CLAUDE.md` ADR table, merge last).

**State, checked on GitHub 14 Dec 2026:** #800 merged 2 Dec; #802 to #816 open, review required. Reviewers: Thijn (SudoThijn), Robert (rjzondervan), Remko Huisman (remko48), Remco Damhuis (Rem-Dam). The gate PRs in ConductionNL/.github (#971 to #1011) are drafts; the app rollout has not started.

**Why:** every menu item, gate and surface had its own ADR with dated amendments that contradicted each other, so nobody could read off the current rule.

**How to apply:**
- A new org-wide rule goes into the thematic ADR, not into a new single-topic ADR. Until a theme PR merges, its old ADRs are still the accepted text; read `DECIDED.md` for where Ruben is heading.
- Change nothing in the apps for a theme before the team has agreed to its ADR.
- A push to an approved hydra PR dismisses the approval. Process all comments first, then ask for approval once.
- Merge the gate PRs one at a time: they all touch `run-hydra-gates.sh`. Exception ADRs and the template `.gitignore` lines go before the gates that need them (order in #801).

Related: [[app-chrome-seven-items]], [[advanced-foldout-order-and-main-menu-for-daily-work-only]], [[hydra-adrs-101-to-109-are-cited-under-old-numbers]], [[architectural-decisions-belong-in-adrs]]
