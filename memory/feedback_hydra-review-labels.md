---
name: hydra-review-labels
description: Add ready-for-code-review and ready-for-security-review labels to PRs to trigger automated Hydra pipeline reviews
metadata:
  type: feedback
  node_type: memory
  hub: hub_platform
  visibility: public
---

Always add `ready-for-code-review` and `ready-for-security-review` labels to PRs that contain manually written or merged code, to trigger Hydra automated reviews.

**Why:** Hydra is our automated review pipeline that catches quality and security issues. Manually merged code (especially combined/bulk PRs) benefits from this automated scrutiny before human review.

**How to apply:** After creating or updating a PR with code changes, run:
```
gh pr edit <number> --repo ConductionNL/<repo> --add-label "ready-for-code-review,ready-for-security-review"
```
