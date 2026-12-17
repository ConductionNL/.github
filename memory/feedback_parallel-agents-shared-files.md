---
name: parallel-agents-shared-files
description: "Never fan out parallel sub-agents that all write the same file (register JSON, manifest JSON, Application.php). Branch off the LATEST merged state, give each agent a non-overlapping file slice, and never trust git's auto-merge of JSON."
metadata:
  node_type: memory
  type: feedback
  originSessionId: bd51303f-b73e-4809-8854-2a848dc47ede
  hub: hub_agent-orchestration
  visibility: public
---

When launching N parallel sub-agents on the same repo, two rules beyond worktree isolation ([[parallel-agent-worktrees]]):

**1. Branch every worktree off the *latest* merged state — not a frozen base.** If you create all N worktrees off `development` *before any of them merges*, each agent works blind to the others. Stage the fan-out: merge wave 1, fast-forward `development`, branch wave 2 off *that*, etc. Or accept that work touching shared files must be serialized.

**2. No two agents may own the same output file.** Assign explicit, non-overlapping file ownership in each brief (agent A = `lib/`, agent B = `tests/` + `package.json`, agent C = `docs/`). The killer case is the OpenRegister register JSON (`lib/Settings/{app}_register.json`) and the manifest (`src/manifest.json`) — every spec wants to add a schema/page, so every agent touches them. If that's unavoidable, route ALL register/manifest edits through *one* agent (or do them yourself), sequentially.

**Why:** 2026-05-12 — scholiq Wave 2 fanned out 5 sub-agents, all created off the same pre-Wave-2 base, all editing `scholiq_register.json` + `manifest.json`. When merged sequentially, git's *line-based* 3-way merge of the JSON couldn't reconcile a ~200-line full `Enrolment` schema vs a ~15-line widget-only stub written by the dashboard agent — it appended both, producing a duplicate `"Enrolment"` key; `json.load()` (and OR's parser) keeps the *last* duplicate, so the stub won. The full `Enrolment` + `Regulation` schemas (lifecycle, calculations, aggregations, notifications, relations, ~12 properties) silently vanished from `development`. Took PR #40 to detect and restore.

**How to apply:**
- Stage parallel waves; re-branch off the merged tip between waves.
- One owner per shared file. Register/manifest edits → serialized, by one agent or by you.
- See [[json-merge-revalidate]] for the safety net when shared-file edits *do* get merged.
