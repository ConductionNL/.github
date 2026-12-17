---
name: a-quiet-push-with-no-upstream-does-nothing
description: git push -q on a branch with no upstream prints only a hint and pushes nothing — and a commit line is not proof of a push
metadata:
  node_type: memory
  type: reference
  originSessionId: 714b42bd-1355-4852-af2e-c00fbec60270
  modified: 2026-08-21T11:03:26.252Z
  hub: hub_git-safety
  visibility: public
---

🔴🔥 **`git push -q` ON A BRANCH WITH NO UPSTREAM PUSHES NOTHING.** It prints a
hint about `push.autoSetupRemote` and exits 0. 2026-08-20, nc-vue: I ran
`git push -q 2>&1 | grep -v ... | tail -1; git log --oneline -1`, saw the commit
line, and reported CI as running. The checks API answered **`422 No commit found
for SHA`** — the only reason I found out.

🔑 **A COMMIT LINE IS NOT PROOF OF A PUSH.** Verify the remote moved:
`git ls-remote origin <branch>`, or `git status -sb` showing a tracking branch.
Use `git push -u origin <branch>` the first time.

⚠️ Filtering push output with `grep -v '^remote:'` throws away the only place git
reports this, because the hint is not on a `remote:` line.

## A superseded check run still shows as a failure

`gh pr checks` and `statusCheckRollup` list **every** run for a sha, including
ones an earlier branch or a cancelled workflow produced. Recreating a PR from a
differently-named branch reuses the same commit, so the old branch's
`branch-protection` failure stays attached to it forever.

🔑 **Compare `started_at` and read the LATEST run per check name.** Measured
twice on 2026-08-21: `branch-protection failure 10:48` (old `feat/*` branch) and
`success 10:56` (new `hotfix/*` branch), same sha. See also
[[pr-merge-gate-reads-stale-and-uncomputed-state]].

## nc-vue: name the branch `hotfix/…` FROM THE START

`beta → main` or `hotfix/* → main`, nothing else. A `fix/*` or `feat/*` branch
fails `branch-protection / check-branch` and **GitHub will not let an open PR
change its head branch** — the only repair is a new branch and a new PR. Cost me
three PR recreations in one session, all avoidable: the rule was already in
memory before I started.

## nc-vue: dependabot can NEVER merge to main

Same rule, systemic consequence. Branch-protection allows only `beta → main`
and `hotfix/* → main`; dependabot names its branches `dependabot/…`, so **every
dependency PR against main fails `branch-protection / check-branch` and can
never merge**. Measured 2026-08-21 on #660: **21 pass, 12 skip, 1 fail — the
fail was the branch name, not the dependency.** Six PRs had accumulated that
way.

🔑 To land one, cherry-pick its commit onto a `hotfix/…` branch off main and
open a fresh PR. The originals close as superseded.

⚠️ **Read the grouped ones' `package.json`, not their lockfile.** A group titled
"17 updates" across tooling directories looked like a security sweep; its
`styleguide/package.json` carried **vue ^2.7 → ^3.5**, vue-loader 15 → 17 and
webpack-dev-server 3 → 5. The lockfile diff is babel patch noise; the majors
hide in the manifest.
