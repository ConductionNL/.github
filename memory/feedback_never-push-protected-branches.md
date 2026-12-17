---
name: never-push-protected-branches
description: All repos have org-wide branch protection — always use feature branch + PR, never push to development/beta/main
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

Never push commits directly to `development`, `beta`, or `main` branches. All ConductionNL repos have org-wide branch protection rulesets requiring reviews (dev: 1, beta: 1, main: 2).

**Why:** The user's Git credentials have admin bypass rights, so direct pushes technically work — but they skip the review process. This happened once with PHPCS/ESLint quality fixes pushed directly to pipelinq development.

**How to apply:** Always create a feature branch (e.g. `fix/quality-fixes`), commit there, create a PR to the target branch, and let it be reviewed. Even for "trivial" fixes like linting or formatting — the process matters.
