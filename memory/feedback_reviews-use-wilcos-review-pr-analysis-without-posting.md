---
name: reviews-use-wilcos-review-pr-analysis-without-posting
description: "Agent PR reviews run the analysis of Wilco Louwerse's hydra review-pr skill (gates, constructor-safety, checklist, learnings, verify-claims) non-interactively, but never post comments or reviews on GitHub; the verdict goes to the coordinator's own ledger"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-08T09:39:29.546Z
  visibility: public
---

Ruben, 2026-11-08 (openregister SIG closeout, ~100 held [access] PRs): "Wilco louwerse made a review skill for Conduction as part of the hydra project" → chose "Analysis in, no GitHub posting".

The skill is `review-pr` in ConductionNL/hydra (`.claude/skills/review-pr/`, ~50 commits by WilcoLouwerse). It adds what a home-made brief misses: Step 5c mechanical hydra gates on the PR diff (`scripts/run-gates-on-pr.sh <owner> <repo> <pr> <base>`), `references/constructor-safety-checks.md`, `references/review-checklist.md`, `learnings.md`, and Step 6.5 verify load-bearing claims before a blocker.

**Why:** it is Conduction's shared review standard and catches gate-level findings our own brief skipped; posting ~100 reviews/inline comments from Ruben's account is outward-facing and noisy.

**How to apply:** when agents review PRs, have them clone hydra FRESH (the local checkout under apps-extra/hydra was 2 months stale) and follow review-pr with strictness Thorough for access PRs / Standard otherwise, skipping every AskUserQuestion step, Step 5c (mechanical gates) and Steps 8, 8b, 9 (no inline comments, no formal review, no GitHub writes). Map 🔴 → BLOCK, 🟡/🟢 → APPROVE plus follow-ups. Ask Ruben before ever enabling the posting steps. Related: [[a-review-filter-keyed-on-words-misses-refactors-of-access-code]].

Refinement the same day (Ruben): "does it make sense to apply the hydra gates during review? it slows us down and we can also apply and fix at the end of our refactor when we go from development to beta" → per-PR gate runs dropped; run the hydra gates ONCE over development before the dev→beta promotion and fix there.

2026-11-08 addendum: the skill renumbers its steps (the old 2a/4a/5c/8/8b/9/6.5 are now 6/9/16/23/24/25/20, and old "Step 9" would now mean sensitivity classification). Reviewer briefs name steps by HEADING, never by number. One reviewer also skipped the checklist references entirely and still approved; a report that lists what it did not read is what caught that, so ask for it in every brief.
