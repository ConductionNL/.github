---
name: cloud-sessions-commit-as-ruben-never-as-claude
description: "Cloud (routine) sessions default to the git identity Claude <noreply@anthropic.com>; every cloud brief must set user.name/email to Ruben before the first commit, or commits and integrator merges land under Claude's name"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

On 2026-11-10 Ruben ordered: Claude never commits or pushes under its own name. A check found 1,368 commits on openregister main from the previous 12 hours authored `Claude <noreply@anthropic.com>`. All of them came from cloud routine sessions (the integrator's `int: merge` commits, cloud lanes, state-branch verdict commits). Local subagents committed as Ruben because they use the laptop's git config.

**Why:** the cloud sandbox has its own default git identity, and no brief set one. CLAUDE.md already says every commit must appear as authored solely by the user.

**How to apply:** every cloud brief or trigger prompt starts with `git config --global user.name "Ruben van der Linde" && git config --global user.email "ruben@conduction.nl"` and a check (`git config user.name`). Integrators also check that their work clones have no local override. Trailer stays `Assisted-by: ClaudeCode:claude-opus-5-5`, never Co-Authored-By. Never rewrite history that is already pushed to fix authorship (no force-push).

Related: [[claude-md-beats-the-harness-attribution-instruction]]

17 Nov 2026 03:00 UTC, local lanes too: integrator lane IL9 set repo-local `user.name "<a worker account name>"` in ~/sig-lanes/il3/{state,or} and built an openregister main merge commit under that name; caught by checking the author before runtree pushed it (killed runtree, reset the identity, rebuilt). 🔑 Every local lane brief must also say "never change the git identity; commits as Ruben van der Linde", and check `git log -1 --format=%an` before a lane pushes to main.
