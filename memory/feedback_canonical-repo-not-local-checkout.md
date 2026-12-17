---
name: canonical-repo-not-local-checkout
description: "For fleet operations on Conduction apps, verify each apps-extra/<slug>/'s git remote points at the canonical ConductionNL/<repo> before treating it as the source of truth; local checkouts may have personal-fork remotes or non-standard layouts."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9f3ddd22-0fd9-4706-a71a-d1c2d2e11d2e
  hub: hub_git-safety
  visibility: public
---

When doing fleet-wide work (PRs across the 17 per-app Conduction repos), do NOT trust the `apps-extra/<slug>/` directory layout or its `git remote -v` as canonical without checking. Three of seventeen sites silently misdirected the AI-baseline rollout agents:

- `apps-extra/larpingapp/` had `origin` pointing at `rubenvdlinde/RapidApplicationDevelopment.git`, not the canonical `ConductionNL/LarpingNextApp.git`. The agent skipped the repo because the local layout didn't match the docs/-on-development convention.
- `apps-extra/openconnector/`'s `docs/` was legacy GitBook content; the actual Docusaurus site lives in `docusaurus/`, with an in-flight migration PR (#690). The agent skipped because it only checked `docs/`.
- The local fleet of apps-extra/ submodules can hold stale submodule pointers, branch checkouts that differ from `origin/development`, or unmerged work that confuses route-existence checks.

**Why:** apps-extra/ is a workspace, not a deployment-source repo. Submodules drift, personal forks get attached, layout conventions vary across apps. The canonical truth is `ConductionNL/<repo>` on GitHub.

**How to apply:**
- Before applying any change to a per-app repo, run `git remote -v` inside `apps-extra/<slug>/` and confirm `origin` is `https://github.com/ConductionNL/<RepoName>.git`. If not, either fix the remote OR fresh-clone the canonical repo to `/tmp/` for the operation.
- Before assuming `docs/` is the Docusaurus location, check via the GitHub API: `gh api repos/ConductionNL/<RepoName>/contents/docs?ref=development` and look for `docusaurus.config.js`. If it's missing but the site is live, also check `docusaurus/`, `documentation` branch, and any `chore/migrate-docusaurus*` branches.
- For fleet agents, explicitly list each repo's full canonical name (case-sensitive: `LarpingNextApp`, `OpenConnector`, etc.) and the Docusaurus directory path. Don't let agents discover these via the local checkout.

Related: [[journeydoc-rollout]] (the fleet convention), [[no-branch-switch]] (don't switch branches in apps-extra submodules), [[parallel-agent-worktrees]] (worktree pattern for fleet PRs).
