---
name: gh-pr-merge-output-false-green
description: "Grepping `gh pr merge` output for \"merged\" reports success on every repo while every PR is still OPEN — the FAILURE message contains the word; always confirm state via the API"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5dba8a13-7a9b-4da6-97a7-34d221206ff7
  modified: 2026-07-30T18:54:15.331Z
  hub: hub_git-safety
  visibility: public
---

A fleet merge script reported **`MERGED` for all 18 repos while all 18 PRs were
still `OPEN`.** The failure message itself contains the trigger word:

```
X Pull request ...#363 is not mergeable: the base branch policy prohibits the merge.
To have the pull request merged after all the requirements have been met, add the `--auto` flag.
```

`grep -iE "merged|squashed"` matches the **hint line**, not a result.

🔑🔥 **Never infer a merge outcome from the command's prose.** Ask GitHub what
the state is:

```bash
gh pr merge "$BRANCH" --squash >/dev/null 2>&1
[ "$(gh pr view "$BRANCH" --json state -q .state)" = MERGED ] || ...
```

Note `gh pr merge` prints **nothing** on success, so "no output" is also not a
signal either way.

🔑 **Then verify the ref actually moved.** After merging, local
`origin/<base>` remote-tracking refs are **stale**, and a plain
`git fetch -q origin development` did **not** update them here — a verification
pass against those refs falsely reported 11 of 18 apps unmigrated. Force the
refspec:

```bash
git fetch origin "refs/heads/development:refs/remotes/origin/development" --force
```

Same family as [[hydra-gate-runner-set-u-abort-reads-as-green]] and
[[api-green-is-not-ui-green]]: the check must observe the *state you
care about*, not a proxy that can be green for the wrong reason.

Also from the same run:

- Branch protection ("base branch policy prohibits the merge") needs
  `--admin`; run the checks locally first
  ([[admin-merge-skips-ci-breaks-tests]]).
- A branch cut from a **stale local `development`** can merge cleanly on 16
  repos and conflict on 2. Don't `rebase origin/development` — it replays
  unpushed local `development` commits that aren't yours. **Cherry-pick your one
  commit onto `origin/development`** in a throwaway worktree instead.
- `git checkout` back to `development` afterwards may fail with "already checked
  out at <path>" when the repo has other worktrees, and `merge --ff-only` fails
  where local `development` has unpushed commits ahead of origin. Both are fine
  to leave alone — origin is the source of truth.
