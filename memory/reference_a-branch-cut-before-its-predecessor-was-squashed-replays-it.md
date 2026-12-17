---
name: a-branch-cut-before-its-predecessor-was-squashed-replays-it
description: "Branch B was cut from branch A before A squash-merged into development. B's diff vs development then replays all of A, and merging development into B produced 14 conflicts. Replay B's own delta onto a fresh branch instead."
metadata:
  node_type: memory
  type: reference
  originSessionId: 47058d1b-133f-40ac-83b6-75a8f1297ca7
  modified: 2026-09-11T08:45:59.668Z
  hub: hub_git-safety
  visibility: public
---

**What happened 2026-09-11.** `lifecycle-auto-transitions` was branched from
`lifecycle-declarative-conditions` while that one was still an open PR. #3601
then **squash-merged**, so `development` gained one commit whose content equals
A but whose sha is not an ancestor of B.

`git diff origin/development...HEAD` on B then showed **62 files and 10,890
insertions**, most of it A's work replayed. Opening that PR would have asked a
reviewer to read the previous change again, and any later divergence between
A-as-squashed and A-as-B-has-it would silently re-apply the older copy.

`git merge origin/development` is the reflex and it was wrong here: **14
conflicts**, every one of them in a file where B legitimately holds a superset
of A. Resolving them by taking "ours" would have dropped whatever ELSE landed on
`development` after A merged, which on this repo is other people's PRs within
the hour. Resolving them by hand is 14 chances to drop one silently.

🔑 **THE FIX: replay only B's own delta onto a fresh branch off development.**

    BASE=<the commit where A ended on B, i.e. B's merge-base with A>
    git diff $BASE..HEAD > ~/delta.patch     # B's own work, A excluded
    git branch -f B-v2 origin/development
    git switch B-v2
    git apply --3way --check ~/delta.patch   # 0 = it will land clean
    git apply --3way ~/delta.patch

It applied with **zero conflicts**, because the parts of those files A had
already changed are identical on both sides. 40 files, 6,816 insertions, which
is the honest size of the second change.

**Rebase is not available**: the rewritten branch needs a force-push, and this
workspace has a hook that blocks force-pushes outright
(`block-fleet-force-push.sh`). Replaying onto a new branch needs no force.

**Afterwards:** delete the old remote branch, or someone merges the version that
replays A. Verify the new branch by re-running the suite there, not by trusting
the patch applied: I got 414 tests green on B-v2 before opening the PR.

Same family as [[squashing-a-promotion-pr-reverts-the-targets-commits]]
and [[the-merged-pr-head-sha-settles-a-squash-merged-branch]]: a squash
merge keeps the content and throws away the ancestry every later tool reasons
with. See also [[hub_git-safety]].

**Addendum 2026-09-30 (portal-edit, portaliq #961).** An archive PR cut from the pre-squash head of its stack conflicted in 23 files once A2 and A3 landed as squashes. The fast, safe resolution: first prove what the late branch changes in code (`git diff <its-base> <its-head> -- src lib tests | grep '^[+-]' | grep -v '@spec'` = 0 lines, so only tag repoints), then take development's side for every conflicted code file and REDO that change as a script over the current tree (75 tags, not the 55 the branch had, because the squashed predecessors added more), and check every resulting anchor resolves to a `### Requirement:` heading. Never hand-resolve 23 files of the same squash echo.
