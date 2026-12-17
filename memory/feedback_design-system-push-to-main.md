---
name: design-system-push-to-main
description: In the design-system repo specifically, commit and push to origin/main after every completed task — main IS the deploy branch and the user wants live review
originSessionId: 630ae0ca-e282-4f90-ba27-ca8056929b88
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
When working in the `design-system/` submodule (`ConductionNL/design-system`), commit and push to `origin/main` after every completed user-requested task. No feature branch, no PR — main is the GitHub Pages deploy branch and the user wants the live site updated immediately so they can review at `designsystem.conduction.nl`.

**Why:** Stated explicitly by the user on 2026-04-29: "Lets each time that we are done commit and push our changes online." GitHub Pages deploys from main with ~30s lag, so direct main pushes are the intended review loop for this repo. Branch protection rules exist but the user has admin override and accepts the bypass warnings.

**How to apply:**
- After finishing each user-requested task touching files in `design-system/`, run `git add` for the relevant files, write a commit message matching the existing convention (`Area: short imperative description`), and `git push origin main`.
- No `Co-Authored-By:` trailer (per project CLAUDE.md).
- This **overrides** [feedback_never-push-protected-branches.md](feedback_never-push-protected-branches.md) and [feedback_feature-branches-from-dev.md](feedback_feature-branches-from-dev.md) **for this repo only** — every other Conduction repo still follows the feature-branch + PR rule.
- If a single user message contains several distinct tasks that were each verified separately, a single combined commit at the end is fine; commit per logical change-set, not per file edit.
