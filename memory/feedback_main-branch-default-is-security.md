---
name: main-branch-default-is-security
description: Keeping `main` as the GitHub default branch (while devs work on `development`) is deliberate — do NOT propose flipping it; PRs going through development is the point
originSessionId: dd8520b9-7abd-4b95-9267-39346f76b5f7
metadata:
  type: feedback
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---
Do NOT propose flipping the GitHub `default_branch` from `main` to `development`. Keeping `main` as the default is an intentional security control: it forces every contributor (human or agent) to land work on `development` first, so `main` only ever advances via merge from `development` — never via direct push or accidental fork-default.

**Why:** Combined with `feedback_feature-branches-from-dev.md` (feature branches from `development`, PRs target `development`), the inverted GitHub default makes the wrong action — pushing/PRing to `main` — visible and effortful. A repo where `default_branch=development` would silently route fork PRs and "Open with Codespaces" links onto `main`, defeating the gating layer.

**How to apply:**
- When auditing repo hygiene, do NOT flag `default_branch=main` as a defect
- Do NOT add an "H1 flip default branches" item to action lists
- If asked about it, explain it's intentional: `main` = release / `development` = active work
- Keep applying `feedback_feature-branches-from-dev.md` (PRs target development, feature branches from development) — that's the operational rule
- Surface this only if a contributor seems confused about why their PR-to-main was rejected; clarifying the convention is fine, changing the default is not
