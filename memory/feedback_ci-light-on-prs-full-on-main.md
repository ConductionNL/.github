---
name: ci-light-on-prs-full-on-main
description: "Ruben 16 Dec 2026 - CI on pull requests runs only the fast checks; the full matrix (PHPUnit x NC x DB, E2E, Newman, images) runs on main, release and nightly, because PR runs flooded the org's runners and stalled a release"
metadata:
  node_type: memory
  type: feedback
  hub: hub_ci-lies
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-16T10:12:22.184Z
  visibility: public
---

16 Dec 2026: the thematiq 1.3.0-beta.3 release sat in the queue for more than 1.5 hours. The cause was not a broken workflow. The organisation has no self-hosted runners, and about 145 runs were in progress fleet-wide, mostly full PR matrices with about 30 PHPUnit jobs each. I cancelled 85 obsolete runs (closed PRs, superseded main pushes), then, with Ruben's yes, 291 PR runs. The release started within minutes.

Ruben's decision: "PRs light, main full". On pull requests CI runs only the fast checks:
- lint and format;
- phpcs, phpmd, psalm and phpstan;
- unit tests on one PHP and Nextcloud cell;
- hydra gates and l10n.

The full matrix runs on main, release and nightly. A manual dispatch can run the full matrix on a PR. A newer push to a PR cancels its older run. Lane ci-pr-light changes the shared workflows in ConductionNL/.github.

**Why:** merges happen on local and verify-lane verification, so a full PR matrix is duplicate work that crowds out releases.

**How to apply:** when a release is queued without a runner, count in-progress runs fleet-wide first (`gh api repos/<org>/<repo>/actions/runs?status=in_progress`). Pending plus queued with zero org runners means capacity, not a broken job. Related: [[automerge-on-green-verification]], [[local-verify-then-admin-merge]].
