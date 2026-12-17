---
name: ncvue-merge-queue-script-squashes-single-commit-prs-with-the-commit-message
description: "The screens nextcloud-vue merge-queue script squash-landed single-commit PRs with their commit message (not the PR title) and never re-examined a PR after a failed check until its head commit changed."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Screens round 12, 16-17 Oct 2026, `~/memcap-work/screens/round6/tools/ncvue-merge-queue.sh` (queue file ncvue-queue.txt, merges on the three required checks).
- I assumed "squash takes the PR title", so a branch commit titled "wip" was harmless. Wrong for a single-commit PR: GitHub's squash default is then the commit's own message, and #1738 landed on development as "wip(detail)". Fix (17 Oct): the script passes the PR title explicitly (`gh pr merge --squash --subject "<title>"`).
- After a failed required check the queue marks the PR and skips it until its head commit changes. A flaky e2e (#1693, `l15-stat-value-fits`) therefore stays parked after `gh run rerun --failed` turns green; clear the mark by hand in the queue file.
- Every library merge rewrites the generated docs pages, the l10n catalogues and (for schema PRs) the schema version line and hash ledger, so each merge knocks several queued PRs into conflict; expect the queue to land a few PRs, then wait on lanes.
**Why:** the coordinator trusted the queue's output (commit subjects, "skipped") without checking how the script decided it.
**How to apply:** before queueing a wip-titled single-commit PR, confirm the script passes the title; after a flake rerun, clear the queue's failed mark; when conflicts cascade, hold the other PRs touching the same file out of the queue until the blocked one lands (done for #1736 on 17 Oct).

Related: [[gh-pr-checks-says-settled-before-a-workflow-registers]] [[screens-board-look-round6]]
