---
name: a-parallel-session-orphaned-my-commit-in-a-shared-checkout
description: "Another session checked out a different branch in the same app dir and my pushed branch silently reverted to development, orphaning the commit."
metadata:
  node_type: memory
  type: reference
  originSessionId: 72b7dfd3-103d-4c12-a467-30c0343465d0
  modified: 2026-08-31T21:32:22.272Z
  hub: hub_git-safety
  visibility: public
---

**A parallel session working in the SAME app directory moved my branch ref out from under me, and `gh pr create` was the only thing that noticed.**

2026-08-31, larpingapp. I created `fix/duplicate-refresh-action`, committed, and pushed it (`* [new branch]`). Minutes later `gh pr create` refused: **"No commits between development and fix/duplicate-refresh-action"**. The branch ref pointed at a release commit, and `origin/development` still carried the defect, so nothing had been merged. My commit `05aad5bb` existed but **no ref pointed at it**.

The branch reflog held ONE entry, `branch: Created from origin/development`, and the HEAD reflog told the story: another session did `checkout fix/duplicate-refresh-action -> development`, `pull --ff-only`, then `checkout chore/rename-skill-slug`. A `checkout -B` recreated my branch name at development.

🔑 **The tell is `gh pr create` saying "No commits between X and Y" on a branch you just pushed.** Believe it: verify with `git log -1 --oneline origin/<branch>` before assuming gh is wrong.

🔑 **Recover without touching their working tree.** The commit is still reachable by SHA. Do NOT check it out (that fights the other session for the index):

```bash
git log -1 --oneline <sha>                       # confirm it survived
git log -1 --format=%P <sha>                     # parent
git merge-base --is-ancestor origin/development <sha> && echo FF-OK
git push origin <sha>:refs/heads/<branch>        # push BY SHA, no checkout
```

⚠️ A force-push would be the instinct here and it is blocked by the `block-fleet-force-push` hook, correctly: on a shared branch it would overwrite whatever the other session pushed. The by-SHA fast-forward is the safe move.

⚠️ Same session, same day: `procest` had another session's uncommitted work in the tree, so `git checkout -b <branch> origin/development` **aborted** on `appinfo/info.xml`. Branch from local `HEAD` instead and commit only your own paths with `git commit -- <paths>`.

Related: [[check-for-a-parallel-fix-before-building-one]] · [[hub_git-safety]] · [[git-commit-takes-the-whole-index-not-your-paths]]
