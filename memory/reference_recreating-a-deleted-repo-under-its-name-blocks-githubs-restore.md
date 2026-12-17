---
name: recreating-a-deleted-repo-under-its-name-blocks-githubs-restore
description: "Re-creating a deleted GitHub repo under the same name and pushing a local clone blocks the org's 90-day restore, and brings back code only, not issues, PRs, releases or settings."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: 185ad489-73e3-4b70-9ede-170c8faa6a06.md
  visibility: public
---

2026-10-05: `ConductionNL/keepiq-extension` (Thijn's browser extension, 7 commits) was deleted on GitHub and returned 404. Two full local clones existed: `~/memcap-work/kq-ext/repo` and `~/memcap-work/kq-ext/old` (both at `origin/development` 1d9f719, `main` 1e2b59e, no tags). On Ruben's word it was re-created PRIVATE and both branches pushed back.

- A deleted repo can be restored by an org owner under Organisation settings > Deleted repositories for 90 days. That restore brings back issues, PRs, releases, settings and access; a push from a clone brings back only commits, branches and tags.
- Creating a new repo under the same name BLOCKS that restore. To restore the original later, rename or delete the new one first.
- A re-created repo has default visibility, team access, branch protection, secrets and webhooks. Say which defaults differ (here: visibility guessed as private).
- Before answering "is it gone", check the exact repo name: the first question (keepiq) was a false alarm, `ConductionNL/keepiq` was intact; the user meant keepiq-extension.

**How to apply:** offer the org restore first and push from a clone only when restore is impossible or the user chooses it. `~/memcap-work` clones are the usual last copies, see [[memcap-work-folders-get-deleted]].

Related: [[memcap-work-folders-get-deleted]]
