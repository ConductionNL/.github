---
name: a-fails-without-the-change-check-can-wipe-uncommitted-work
description: "Proving a new test fails without the change by reverting the source (git checkout HEAD -- <file>) wipes an uncommitted edit in that file; commit first, revert from the commit, restore (17 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-assertions-and-mutation-checks
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-17T06:17:53.800Z
  visibility: public
---

Screens round 12, 17 Oct 2026 (nextcloud-vue lane L32): to show a new spec fails without the change, the lane ran `git checkout HEAD -- src/<file>` and then the spec. The file held an uncommitted edit, so the checkout threw it away and it had to be rebuilt.

**Why:** `git checkout HEAD -- <file>` restores the committed version; anything not yet committed in that file is gone with no undo.

**How to apply:** commit the change first, then revert the source from that commit (`git show HEAD~1:src/<file> > src/<file>` or `git stash`-free: `git checkout HEAD~1 -- src/<file>`), run the spec, and restore with `git checkout HEAD -- src/<file>`. Or run the check in a throwaway worktree. Related: [[pgrep-f-matches-the-shell-that-runs-it]].
