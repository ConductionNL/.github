---
name: a-github-re-run-replays-the-old-workflow-snapshot
description: "I merged a fix to the shared quality.yml, re-ran the failing job, and it ran the OLD runner: a re-run cannot prove a reusable-workflow fix."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T13:34:33.719Z
  hub: hub_release-and-branch-protection
  visibility: public
---

I fixed the Newman runner in `.github` `quality.yml` (#714), merged it to
`main`, then ran `gh run rerun <id> --failed` on the buildiq PR that needed it.
**The job failed again, identically, and the fix was on `main` the whole time.**

🔑 **A GitHub re-run replays the workflow definition the ORIGINAL run resolved.**
Apps call the shared workflow as
`uses: ConductionNL/.github/.github/workflows/quality.yml@main`, and `@main` is
resolved to a commit **once, when the run is first created**. Re-running replays
that snapshot. The three-minute gap between the merge and the re-run was
irrelevant.

⚠️ **It is invisible unless you look for it.** The job log is a normal Newman
run. What gave it away was the reconciliation line:

    Ran 19 of 19 discovered collection(s).      <- OLD wording
    Ran 19 and skipped 1 of 19 ...              <- what #714 prints

and `grep -c "newman exclude"` over the job log returning **0**: the skip logic
was not in the script the runner executed.

✅ **To prove a shared-workflow fix, create a NEW run: push a commit.** Not
`rerun`, not `rerun --failed`. Closing and reopening the PR may work if the
workflow lists `reopened`, but a push always does.

🔑 **Always give a changed CI step a CHANGED OUTPUT LINE.** The only reason I
caught this in one look is that #714 reworded the summary from `Ran X of Y` to
`Ran X and skipped Y of Z`. A fix that prints exactly what the old code printed
is a fix you cannot tell ran.

Related: [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]] is the same
`@main` resolution from the other side: there, a merge takes effect fleet-wide
immediately on NEW runs, which is precisely why re-running an OLD one is
different.
