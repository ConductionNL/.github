---
name: zero-pending-is-not-a-complete-check-set
description: "gh pr checks reports only checks that have REGISTERED, so a freshly opened PR can show a few green and zero pending — I merged a stable release on 5 of 36 checks because nothing else existed yet"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-30T11:32:28.499Z
  hub: hub_ci-run-state
  visibility: public
---

2026-08-30. A promotion script merged `portaliq#329` (**beta → main, a stable
release**) on **5 of 36 checks**: 3 SUCCESS, 2 SKIPPED, and 29 that had not
been created yet.

The guard was the usual one and it was not enough:

    pending == 0  &&  failures == 0  &&  total > 0   ->  merge

All three held. Nothing was pending **because nothing else existed yet**.

🔑 **`gh pr checks` enumerates only checks that have REGISTERED.** On a
pull request opened seconds earlier, workflows appear over tens of seconds.
An early poll returns a handful of finished checks and reads as a fully green
PR. "Zero pending" answers *"is anything I can see still running?"*, never
*"has everything that will run, run?"*

This is the same family as *a conflicted PR gets no CI at all* — the tell is
the check **COUNT**, not the colour — but nastier, because the count is not
zero. It is small and plausible.

## The fix

Require the set to be **stable**, not merely unfailing: the same total on two
consecutive polls 90s apart, on top of zero-pending and zero-failing.

    prev=${SEEN[$app]}; SEEN[$app]=$total
    [ "$prev" != "$total" ] && { wait; }   # a set still growing is still arriving

A cheaper sanity bound also works: compare against the check count the same
workflow produces on that repo's other PRs (40–90 here). Five was never
plausible.

⚠️ Two sibling merges the same run got RIGHT, which is what made the outlier
visible: opencatalogi#1238 merged on 74 checks and thematiq#419 on 48. A
count wildly below its siblings is the signal.

**Also:** snap `gh` writes `WARNING: cannot start document portal …` to stderr
FIRST. Capturing `2>&1` and truncating to 100 chars showed only that warning
for 11 refusals, hiding the real reason (*"the merge commit cannot be cleanly
created"*). Always `grep -v 'document portal'` before truncating.

Related: [[a-conflicted-pr-silently-gets-no-ci]],
[[gh-pr-checks-says-settled-before-a-workflow-registers]],
[[a-check-run-can-be-in-progress-and-already-concluded]].

## The SAME commit gets a DIFFERENT check set per target branch (2026-08-30)

⚠️ **"It was green on main" does not transfer.** openregister's docusaurus bump ran
**45 checks into `main`** and **46 into `development`** — and the extra one,
`deploy / Build and validate`, is the only job that builds the docs site. It failed
immediately:

```
Error: Cannot find module 'image-size/fromFile'
```

So the bump was broken the whole time it sat green on `main`. `main`'s check set simply had
no job that could see it: `quality / Frontend Build` builds the *app* frontend, not `docs/`.

🔑 **Before trusting a green PR, ask which jobs its target branch actually runs**, not just
how many passed. A count of 45 looks complete right up until the 46th is the one that
matters. Compare the check NAMES across targets, not the totals.

🔑 Corollary, and it inverts a conclusion I had already reported: the promotion that
overwrote that "fix" on `main` was **accidentally protective**. I had called it a pure
regression → [[a-fix-merged-to-main-is-reverted-by-the-next-promotion]]. For opencatalogi it
was; for openregister the reverted state was the working one.

⚠️ **Two npm instruments lied while diagnosing it.** `npm install --package-lock-only`
reported *"up to date"* on a lock whose `@docusaurus/mdx-loader@3.10.2` demanded
`image-size ^2.0.2` while the tree held `1.2.1`; and deleting the lock to regenerate from
scratch still produced `1.2.1`, while changing 133 other package versions. The real fix was
an explicit `overrides.image-size`, verified by `require.resolve('image-size/fromFile')`
succeeding, not by npm's own say-so.
