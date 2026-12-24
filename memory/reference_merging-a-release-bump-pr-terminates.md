---
name: merging-a-release-bump-pr-terminates
description: Merging a release version-bump PR does NOT open another one — a guard added 2026-08-21 skips the release job for a chore(release) commit, so closing bumps instead of merging them is what leaves development permanently behind its own tags.
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

**This REVERSES [[merging-a-release-bump-pr-opens-another-one]].** That entry
said "no open PRs" was unreachable by construction and told me to close bumps
rather than merge them. It is wrong, and acting on it cost the fleet real
version drift.

## The guard

`ConductionNL/.github/.github/workflows/release.yml`, added **2026-08-21** in
`6877af2d` — "fix(release): stop the workflow re-releasing its own version bump
(#532)":

```yaml
if: >-
  github.event_name != 'push'
  || !(
    startsWith(github.event.head_commit.message, 'chore(release):')
    || contains(github.event.head_commit.message, '/release/v')
  )
```

A squash merge of a bump PR produces the subject
`chore(release): <version> (#NNNN)`, which the guard matches, so the release job
**skips**. No new tag, no new bump PR. The loop terminates.

## Measured, not read

openregister #3572, 2026-09-10:

```
before: info.xml 2.0.18-unstable.20260907165321   tag v2.1.2-unstable.20260910093145
merge #3572 (squash)
after:  info.xml 2.1.2-unstable.20260910093145    tag v2.1.2-unstable.20260910093145
release run on that commit -> completed/SKIPPED   (unstable/beta/stable all skipped)
open bump PRs -> []
```

One merge closed a **full minor version** of drift and opened nothing.

## What closing them costs

`development` never receives the bump, so its `appinfo/info.xml` stays behind the
tag that was already published from it. Measured the same day, **20 of 21 repos
were behind**: opencatalogi 2.0.11 vs 2.1.4, dossiq 0.3.16 vs 0.4.2, thematiq
1.1.12 vs 1.2.2. I closed ~86 bump PRs across one session on the old advice, each
of which would have closed that gap.

🔑 **MERGE a version bump. Never close it.** The `sync/*` PRs are the opposite
case and usually carry nothing — [[a-release-sync-pr-usually-carries-no-code]].

## Why the old entry was believable

It recorded dossiq #1642 merged 21:28 and #1643 opened 21:30 on 2026-09-01 —
*after* the guard shipped. Two minutes apart looks like causation, and it was a
concurrent push from another session. **Post hoc reasoning from two timestamps,
never re-tested.** The cheap test — merge one and look — settles it in 100
seconds and I did not run it for nine days.

Same family as [[a-live-row-count-beside-an-hour-old-facet]]: a note that was
true when written, outliving the change that falsified it.

## Still true, and unrelated

Auto-merge on these PRs can never fire on its own. The org ruleset
"Development Branch Protection" (id 14128349, all repos) requires
`required_approving_review_count: 1`, and a `github-actions[bot]` PR gets no
review, so it sits at `reviewDecision: REVIEW_REQUIRED` with auto-merge queued
forever. The workflow's own comment names the fix: a bypass actor on the
ruleset, which needs `admin:org`. Until then a human or an `--admin` merge is
what lands them.
