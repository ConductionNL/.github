---
name: an-interrupted-fetch-leaves-zero-length-git-objects-that-block-every-fetch
description: "A git fetch interrupted by a WSL or laptop crash can leave zero-length loose objects and remote refs pointing at them, after which every git fetch in that checkout fails; find them with find -size 0 and let git re-download, without touching the working tree"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: d71d05d7-7669-4ca0-a605-ebc20ff2f143.md
  visibility: public
---

Seen 2026-09-19 in the mounted `apps-extra/openregister` checkout (the one the :8080 instance runs from): every `git fetch` failed. Cause: **49 zero-length objects** under `.git/objects/`, all dated 2026-09-16 (the day of the WSL crashes and an interrupted fetch), plus 4 remote-tracking refs pointing at deleted or empty objects.

Repair that worked, working tree untouched:
1. List them read-only first: `find .git/objects -type f -size 0` and count; the count should match the error, and the dates should match a known crash.
2. Remove only those empty files (they hold nothing), so git treats the objects as missing and re-downloads them.
3. Remove the dangling `refs/remotes/...` entries that `git fetch` names, then `git fetch` again.
4. `git fsck` afterwards; check `git status` is unchanged.

🔑 After a crash, if fetch fails in one checkout only, check for empty objects before suspecting the network or GitHub.
🔑 Never run this in a checkout another session is using ([[two-agents-in-one-checkout-corrupt-each-others-runs]]); the object store is shared by every worktree of that repo.

Related: [[hub_git-safety]]
