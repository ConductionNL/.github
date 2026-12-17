---
name: github-conflicts-on-l10n-that-a-local-merge-resolves
description: dossiq PRs can show merge conflicts on GitHub while merging clean locally, because the merge-l10n driver only runs locally; merge development into the branch locally, don't resolve by hand
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

6 Nov, dossiq wave of 32 PRs: a union of all heads had 0 conflicts, yet GitHub refused #5255, #5264 and #5274 after 15 merges. Locally they merged clean, because `merge-l10n` runs there and not on GitHub; only #5254 had a real conflict.

**How to apply:** when a batch merge stops on "merge conflicts", merge origin/development into the branch in a clone with the driver, push, and carry on. Merge independent PRs meanwhile. A union check also doesn't replace full vitest on the real development head afterwards. Related: [[check-for-a-parallel-fix-before-building-one]].
