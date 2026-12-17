---
name: feature-branches-from-dev
description: Create feature branches from `development`, ALWAYS named `feature/<slug>` (not `feat/<slug>` — Branch Policy CI rejects `feat/`)
originSessionId: 2cc7a29b-55ea-4599-97fd-2417b67585a1
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
Always create feature branches from the `development` branch — and the branch name MUST start with `feature/` (or `hotfix/`). Common abbreviation `feat/` is REJECTED by the org Branch Policy CI workflow.

**Why:** The team uses `development` as the integration branch. Each repo runs a `Branch Policy` GitHub workflow (`.github/workflows/branch-policy.yml`) that hard-fails any PR whose head branch doesn't match `feature/*` or `hotfix/*` against `development`. PRs with `feat/*` branches sit in the merge queue blocked indefinitely. Discovered the hard way on three mydash PRs (#126/#127/#128) — all three had to be re-opened against `feature/...` branches after rename, losing the original PR comment history.

**How to apply:**
- Branching: `git checkout -b feature/<descriptor>` from `origin/development`. NEVER `feat/...`.
- PR target: `development` (unless explicitly told otherwise).
- The exception is `nextcloud-vue` which uses `beta` as its integration branch (see `feedback_nextcloud-vue-uses-beta-branch.md`).
- If you ever need to rename a branch on a remote with an open PR, use the GitHub branch-rename API (`POST /repos/{owner}/{repo}/branches/{old}/rename`). The rename auto-CLOSES the original PR — open a new PR from the renamed branch rather than expecting the old PR to follow.
