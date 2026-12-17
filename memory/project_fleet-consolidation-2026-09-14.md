---
name: fleet-consolidation-2026-09-14
description: "Fleet consolidation of 14-15 Sep 2026: every local checkout, worktree, stash and branch checked against development; 36 PRs merged, verdicts in ~/consolidation-audit-0914/, closed PRs treated as decided"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: a54bb43a-68ce-4e77-bb93-34813b890467.md
  visibility: public
---

Ruben's goal (2026-09-14): "is all our local work, worktrees etc. committed, pushed and merged to development or higher? if not lets make that so". Done 2026-09-15.

- Scope: 1,606 checkouts and worktrees, about 5,000 branches, 83 stashes, 77 dirty trees. Verdict files kept in `~/consolidation-audit-0914/` (the first audit dir `~/memcap-work/consolidate-0914/` vanished mid-run, probably a disk cleanup).
- Result: 36 PRs merged (17 from the previous week, 16 older items, 4 follow-ups); 375 stale local branches fast-forwarded to upstream; 19 stashes already landed, 64 were snapshots.
- Rule applied, Ruben did not object: a branch whose PR was CLOSED with content not in development (166 of them) is a deliberate decision, listed, never merged.
- Ruben kept `.github` #774 (two warn-only manifest checks a lane admin-merged to main without his approval) after hearing why: warn-only, measured on 20 apps first.

Follow-ups surfaced, not done then:
- hermiq's bespoke GitHub-sync cannot retire onto OpenRegister federated config yet: 8 OR gaps (broker refuses hermiq's credentials, discovery failure becomes an empty list, topics replaced instead of merged...). Spec in hermiq #877.
- OpenRegister flow reaper: a single long step gets no heartbeat, and a running flow briefly reads `queued` mid-run.
- OpenRegister `/transition` drops the partial-transition report, so dossiq's stages widget shows no warning on a partial move.
- WBSO toolkit dry-run traps, see a private note.

**Why:** the raw session is deleted; this is the only record of the method and where the verdicts live.
**How to apply:** for the next consolidation, reuse the method (containment test per branch, then lanes of at most 4 per repo group with local verification) and start from the verdict files. Measure containment with a grep that cannot time out silently: [[grep-reports-no-match-when-it-timed-out-or-saw-a-binary-file]].

Related: [[a-commit-pushed-to-an-already-merged-pr-branch-lands-nowhere]] [[a-new-gate-ships-as-a-warning-first]] [[diff-check-gates-skip-without-hydra-gates-home]] [[federated-config-sharing]]
