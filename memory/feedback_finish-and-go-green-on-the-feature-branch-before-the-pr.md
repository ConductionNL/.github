---
name: finish-and-go-green-on-the-feature-branch-before-the-pr
description: Ruben 15 Dec 2026 - work on a feature branch, finish and test it there, and get it green locally with the full check before the PR to main; no PR or MERGE PLEASE while red, PRs on the same file go as one PR
metadata:
  type: feedback
  hub: hub_release-and-branch-protection
  visibility: public
---
Ruben, 15 Dec 2026: "We should work on a feature branch, test and finish that and get that green locally before we PR to main."

- A lane works on its feature branch until the task is finished. Only then does it run the full check once, on the branch with main merged in: `COMPOSER_PROCESS_TIMEOUT=0 composer check:strict` (includes PHPUnit), `npm run lint`, the full vitest/jest suite, and re-recorded goldens and generated docs.
- Green means no failure the branch adds compared with main, so the lane runs main once for the baseline. No PR and no MERGE PLEASE while red.
- One PR per finished task. Two tasks that touch the same file go in one PR. Stacked PRs: only the top of the stack is merged, and the rest are closed as contained.

**Why:** on 15 Dec about 50 small hand-backs were merged one by one with only touched-file tests. main of launchpad and thematiq went red (stale goldens, phpmd, an install-breaking index name), and every squash-merge made the next PR on the same file conflict. About 13 PRs needed a second resolution round.

**How to apply:** the rule is in the RULES block (Verification line) of every `app-lanes/prompts/env-*.md` on sig-pipeline/state. Copy it into every new lane brief. The coordinator does not merge a hand-back that names no full-check result. Related: [[local-verify-then-admin-merge]], [[push-to-development-regularly]].
