---
name: a-soft-reset-onto-a-moved-state-branch-deletes-other-workers-files
description: "Committing to sig-pipeline/state after `git reset --soft origin/...` from an older index removes every file other workers added since (a live lease vanished on 18 Dec 2026); reset --hard, re-apply your files, commit only those, and check `git show --stat` before the push lands"
metadata:
  type: reference
  hub: hub_git-safety
  visibility: public
---
On 18 Dec 2026 I added two lane rows to `accounts/LANES.tsv` on ConductionNL/openregister `sig-pipeline/state` in a retry loop that did `git reset --soft origin/sig-pipeline/state` and then `git add` of my files. A soft reset keeps the OLD index, so the commit recorded the tree as my clone last saw it: every file a worker had added in between was deleted, here a live lease (`leases/pool-tables-proto-w9.lease`, worker rc-8). It showed only in the `--stat` after the push. I restored it within minutes; a second clue was that my sparse checkout did not include `leases/`, so the first restore attempt silently wrote nothing.

🔑 For a shared state branch: `git reset --hard origin/<branch>`, copy your files back in from outside the clone, `git add` exactly those paths, then read `git show --stat HEAD` BEFORE pushing: it must list only your files. With a sparse clone, `git sparse-checkout add <dir>` any directory you need to write. See [[two-agents-in-one-checkout-corrupt-each-others-runs]].
