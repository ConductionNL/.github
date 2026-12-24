---
name: push-to-development-regularly
description: Ruben wants work landed on development in small, frequent merges (nc-vue and apps), not long-lived branches, so colleagues do not hit conflicts
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
Push and merge to `development` regularly: one small PR per item or per group of 5-10 screens, merged as soon as it is green; start the next item on a new branch from fresh `origin/development`. Never stack a programme's work on one long branch.

**Why:** Ruben, 9 Oct 2026, during the board-look round: colleagues work on nextcloud-vue and the apps at the same time; a big late merge collides with their work (the round already hit schema-version and docs conflicts between its own six lanes).

**How to apply:** put "small PR per item, SendMessage the coordinator the url, new branch from fresh development for the next item" in every lane brief; the coordinator validates and merges each increment immediately instead of batching. Related: [[local-verify-then-admin-merge]], [[styling-before-technical-verification]].

**Exception for SIG score work (Ruben, 3 Nov 2026):** non-REVIEW score fixes go in ONE batch PR per app per round (cap ~2,000 changed lines), touched tests while building, one full suite + gates at the end, because the 4-5 heavy test slots, not agent count, were the bottleneck (23 runs queued). REVIEW items (access, money, secrets, personal data) stay small and separate. Rule text in ~/sig-lanes/shared/BRIEF.md "BATCH PER APP".
Same day, updated: NO size cap; one lane per app covers PHP+JS+TS+Vue non-REVIEW work in one batch PR per run, tested once; REVIEW items stay separate.
