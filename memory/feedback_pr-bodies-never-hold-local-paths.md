---
name: pr-bodies-never-hold-local-paths
description: "A PR description that names local paths (~/sig-lanes/..., /home/...) is refused by the permission classifier as Sensitive Information Leakage; write PR bodies with no local paths or local tool output (24 Nov 2026)."
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

On 24 Nov 2026 the thematiq admin dialogs lane's `gh pr create` was refused as "Sensitive Information Leakage". Its body listed local paths under ~/sig-lanes/... (compdiff output folders, screenshots), the way earlier lane bodies had. The coordinator then opened the same ten PRs with descriptions that said what each one builds and how it was verified, with no paths, and they went through.

**Why:** a PR is public; local paths and machine layout are not.
**How to apply:** put "no local paths or local tool output in PR descriptions" in every lane brief. Describe evidence in words ("diff check green, vitest 1944 passed"), never as a path. If a lane is refused for this, opening the PR with a clean body is fixing the content, not routing around the refusal.

Related: [[a-denied-command-may-have-run]]
