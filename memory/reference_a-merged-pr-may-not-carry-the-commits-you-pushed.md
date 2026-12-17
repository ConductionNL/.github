---
name: a-merged-pr-may-not-carry-the-commits-you-pushed
description: "A PR merged by someone else can land an older head, silently dropping commits you pushed later, and MERGED tells you nothing about which ones."
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-31T20:01:37.508Z
  hub: hub_ci-stale-world
  visibility: public
---

decidiq #1024 showed `state=MERGED`, and its content was in `development`. Two
of the six commits on the branch were **not**.

The merged `headRefOid` was `ab53677b`, which is not any SHA I pushed; my tip
was `9aced8f8`. Another session assembled and merged the branch, and the squash
carried an earlier state. `MERGED` says nothing about which commits.

One of the dropped fixes left `development` **failing `check:schema-l10n`**.

🔑 **After any PR of yours merges, verify BY CONTENT, per fix:**

```bash
git fetch origin
git show origin/development:path/to/file | grep -c 'the-symbol-my-fix-added'
```

🔑 **`git log --contains` cannot answer this.** A squash merge rewrites the
commits, so every SHA reports `in-development=0` even for the parts that landed
— see [[the-merged-pr-head-sha-settles-a-squash-merged-branch]]. Grep the
content, never the history.

⚠️ **Do not push follow-ups to the old branch.** The branch was deleted on
merge, so a push silently RE-CREATES it, pointing at a tip far behind
`development` — a PR from it would show hundreds of spurious deletions. Cut a
fresh branch from `origin/development` and carry only the missing fixes across.

Related: [[a-refactor-dropped-a-merged-behaviour-change]],
[[a-fix-merged-to-main-is-reverted-by-the-next-promotion]].
