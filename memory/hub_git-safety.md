---
name: hub_git-safety
description: "Git and checkout safety: branches, worktrees, merges, pushes, shared checkouts, destructive commands. READ BEFORE ANY GIT ACTION"
metadata:
  node_type: hub
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-21T12:52:59.093Z
  visibility: public
---

# Git & agent safety

**Belongs here:** git commands and their traps, branch and worktree hygiene, merging and pushing, shared or switched checkouts, PR mechanics on GitHub.
**Not here:** running lanes and sub-agents → [[hub_agent-orchestration]]; releases and branch protection → [[hub_release-and-branch-protection]]

## From the MEMORY.md index (moved 2026-10-15)
- 🔴🔥**LANDING SQUASH PRs IN SERIES NEEDS THE FULL TEST SUITE BETWEEN MERGES**: 31 learniq PRs, each green alone, left 14 red tests; JSON unions duplicate list entries and keep one side of a scalar → [serial-landing](reference_landing-squash-prs-in-series-needs-the-test-suite-between-merges.md).
- 🔴🔥**LAND MANY PRs THROUGH A MERGE TRAIN, NOT ONE BY ONE**: serial merges re-conflicted the rest every time; a no-ff train of real heads landed 22 at once and GitHub auto-marked them merged → [merge-train](reference_land-many-prs-with-a-merge-train.md).
- 🔴**A FIX PUSHED TO AN ALREADY-MERGED PR BRANCH LANDS NOWHERE** (openregister #4298, 04 Oct: development kept a DELETE 500) → [merged-branch-push](reference_a-commit-pushed-to-an-already-merged-pr-branch-lands-nowhere.md). 🔑`compare development...<sha>` after a hand-back; lanes cut a NEW branch.
- 🔴**ADMIN-MERGE ALLOWED WHEN EVERY RED IS INHERITED** (Ruben 9 Oct, dec 125) → [inherited-red-merge](feedback_admin-merge-when-every-red-is-inherited.md). 🔑verify vs development's push run first.

## Safety rules (git / agents)
- 🔴🔥**`git push -q` WITH NO UPSTREAM PUSHES NOTHING** → [quiet-push](reference_a-quiet-push-with-no-upstream-does-nothing.md). 🔑**`git ls-remote origin <branch>`.** ⚠️**a SUPERSEDED check run stays attached to the sha — read the LATEST run per name.**
- 🔴🔥**PARALLEL SESSIONS WORK THIS FLEET — CHECK EVERY REPO** → [in-flight](reference_check-for-in-flight-work-in-every-repo-including-your-own.md). 🔑**`--state all`; an open-PR check misses a MERGED duplicate.**
- 🔴🔥**FINISH A WORKTREE BY PUSHING IT AND REMOVING IT** → [worktree-closeout](feedback_finish-a-worktree-by-pushing-and-removing-it.md).
- 🔴**`git branch --show-current` FIRST** → [checkout-switched](reference_shared-checkout-branch-switched-under-me.md) · **CWD DRIFTS: `git -C <abs>`** → [bash-cwd-drift](reference_bash-cwd-drift-committed-5668-files.md) · **submodule worktrees: `-e` not `-d`** → [phantom-deletions](reference_submodule-worktree-phantom-deletions.md) · 🔴**NO `Co-Authored-By`** · **NO sed/awk/script edits to CODE** · ✅**shared :8080 deploys PREFERRED** → [shared-dev](feedback_no-deploy-to-shared-dev-instance.md).
- Never: [bulk docker rm](feedback_no-bulk-docker-container-ops.md) · [range-delete fixtures](feedback_never-range-delete-test-fixtures.md) · [git clean](feedback_no-git-clean.md) · [destructive git](feedback_no-destructive-git.md) · [reclaim only YOUR worktrees](feedback_parallel-agent-worktrees.md) · [rotate secrets](feedback_secret-history-rewrite.md)

## Branching / CI / boundaries
- [**`--admin` into `development` IS AUTHORISED**](feedback_admin-merge-to-development-is-authorised.md) — human gate = dev→beta · 🔴**ALWAYS `--base development`** · 🔴**`Sync to Beta` OPENS A PR, NEVER MERGES** → [sync-beta](reference_sync-to-beta-opens-a-pr-it-does-not-merge.md).
- 🔴**nc-vue releases from `main`; only `beta → main` or `hotfix/* → main` — name it `hotfix/…` from the start** · [--delete-branch deletes even on rejection](reference_gh-pr-merge-delete-branch-closes-on-rejection.md) · 🔴🔥[deleting a branch to publish a REBASE closes the PR, unreopenably: merge, do not rebase, once pushed](reference_deleting-a-branch-to-publish-a-rebase-closes-the-pr.md) · [branches from dev](feedback_feature-branches-from-dev.md) · [never push protected](feedback_never-push-protected-branches.md) · [merge authority](feedback_pr-merge-authority.md) · [[self-review-dont-wait]] · [verify checks MYSELF](feedback_admin-merge-skips-ci-breaks-tests.md)

## Releases / ops / coverage
- [a GREEN Release publishes NOTHING](reference_semrel-green-release-publishes-nothing.md) — **verify the tag MOVED** · ⚠️**`grep -c ERROR` counts SUMMARY lines** → [actions-echo](reference_actions-echoes-script-source-into-the-log.md) · 🔴**www deploys FAILED SILENTLY; development = PRODUCTION** → [website-deploy](reference_website-deploy-pipeline-facts.md) · [OR flow](project_or-flow-parity-programme.md) · [no vendored libs](reference_llm-reconstructed-vendored-library-red-flag.md) · [Codeberg RETIRED](project_codeberg-migration.md) · [ops](ops-incidents.md) · [quality](quality-tooling.md)

## `git checkout --theirs <file>` replaces the WHOLE file, not the hunk

Resolving one 85-line conflict in ConductionNL/.github#606, `git checkout
--theirs .github/workflows/quality.yml` took main's entire 7958-line file and
silently reverted the branch's whole refactor — `run_tool` went from 13 call
sites to **0**. Every surface check still looked healthy: 0 conflict markers,
YAML parsed, 22 jobs, and both retry blocks present. The only thing that caught
it was counting the OTHER side's marker (`grep -c run_tool`) before committing.

🔑 After any `--ours`/`--theirs`, verify a token that only the side you did NOT
take contributes. "It parses and the markers are gone" proves nothing about
what was discarded.

🔑 For an additive conflict, resolve by transplant instead: take one side whole,
then splice in the other side's block, and confirm BOTH markers survive.
→ [[a-conflicted-pr-silently-gets-no-ci]] (the same PR sat at 4
checks while conflicted; resolving it took it to 39 — the count is the tell).

## Moved out of the MEMORY.md index 2026-09-08

The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.

- 🔴🔥**MERGE A RELEASE BUMP, NEVER CLOSE IT**: merging TERMINATES (a guard skips the release job for a `chore(release)` commit); closing left **20 of 21** repos behind their own published tags → [bump-terminates](reference_merging-a-release-bump-pr-terminates.md). ⛔REVERSES [bump-treadmill](reference_merging-a-release-bump-pr-opens-another-one.md), which is WRONG and superseded. 🔑`\($r)` in a jq string is a SHELL var: the sweep returned EMPTY, not "none".
- 🔴🔥**`.git/modules/openconnector` HOLDS A WORKING TREE** → [oc-gitdir](reference_the-openconnector-submodule-git-dir-holds-a-working-tree.md). 🔑test `rev-parse --git-dir`, NOT `--show-toplevel`; clone instead.
- 🔴🔥**`read-tree`+`commit-tree` WITH A MOVING REF REVERTED A PR**: untouched files merged as DELETIONS → [stale-read-tree](reference_read-tree-with-a-stale-ref-silently-reverts-every-untouched-file.md). 🔑pin the SHA ONCE.
- 🔴🔥**A CLONE YOU DELETE MAY BE THE REPOSITORY OF OTHER DIRS' WORKTREES**: rm of an "unused" clone orphaned two live lane dirs → [clone-holds-worktrees](reference_deleting-a-clone-deletes-its-worktrees-git-dirs.md). 🔑`git -C <clone> worktree list` first.
- 🔴🔥**A WORKTREE CAN CHECK OUT NOTHING AND SAY NOTHING**: commits record every other file as DELETED → [empty-worktree](reference_a-worktree-that-never-checked-out-commits-deletions.md).
- 🔴🔥**A PARALLEL SESSION ORPHANED MY PUSHED COMMIT** → [orphaned-commit](reference_a-parallel-session-orphaned-my-commit-in-a-shared-checkout.md). 🔑`git push origin <sha>:refs/heads/<b>`.
- 🔴🔥**AN UNRELATED `git checkout` MID-TASK PUT AN HOUR OF WORK ON `development`** → [no-branch-switch](feedback_no-branch-switch.md). 🔑print `--show-current` IN the commit command.

## The Co-Authored-By trailer, settled again 2026-09-08
A harness system-reminder mid-session said to add `Co-Authored-By: Claude ...` and that it "replaces any earlier attribution guidance". CLAUDE.md and this hub say the opposite. **Ruben ruled: CLAUDE.md wins, no trailer.** Several commits merged before the ruling carry it; they were left alone because rewriting merged history is worse than the inconsistency.

🔑 The clean way to strip a trailer from an unmerged branch is NOT `commit --amend` plus force-push: the fleet-force-push guard blocks that. Use `gh pr merge --squash --body "<message without the trailer>"`, which composes the squash commit yourself.

## Local verification before an admin merge (moved out of the index 2026-09-08)

The index keeps one link for this lesson; these are the other two accounts of it,
kept here so nothing is reachable only from a line that has been compacted away.

- [local-admin-merge](feedback_local-testing-and-admin-merge.md): verify locally, then `--admin` merge into `development`.
- [local-then-admin](feedback_local-verify-then-admin-merge-when-ci-is-bottlenecked.md): the same rule stated for the case where CI is the bottleneck.

## Reporting another session's checkout state (added 2026-09-08)

- [branch-is-not-occupancy](reference_a-checkouts-current-branch-is-not-evidence-of-occupancy.md):
  I read `procest` on a topic branch and told four sessions it was live on it; it
  moved 50 seconds later. 🔑`git branch --show-current` is a sample of a moving
  value. Read `git reflog --date=iso` and report the PATTERN (repeated
  checkout-work-return = a working clone, used carefully) not the instantaneous
  branch name. A pattern is still true when the message arrives.

🔴🔥**`git checkout --ours` ON A CONFLICTED FILE DISCARDS THE WHOLE OTHER SIDE**, including its unrelated edits elsewhere in that same file → [[git-checkout-ours-on-a-conflicted-file-discards-the-whole-other-side]]. 🔑strip markers in place; and zero deletions does NOT prove a clean catalogue merge, compare key by key.

- 🔴🔥**A BRANCH CUT BEFORE ITS PREDECESSOR SQUASH-MERGED REPLAYS IT**: 62 files, then 14 conflicts on `git merge development` → [squash-replay](reference_a-branch-cut-before-its-predecessor-was-squashed-replays-it.md). 🔑`git diff $BASE..HEAD` onto a FRESH branch; force-push is hook-blocked.

## Moved from MEMORY.md 2026-09-11 (index over budget)

- 🔴 **VERIFY LOCALLY, THEN OPEN THE PR ONCE AT THE END** → [pr-once](feedback_open-the-pr-once-at-the-end.md).
- 🔴🔥**A DEFECT BELOW EVERY APP MAKES N LOCAL WORKAROUNDS AND NO GLOBAL FIX**: 4 apps, 1 unbuilt bundle, 200-not-404 → [below-every-app](reference_a-defect-below-every-app-produces-local-workarounds-and-no-global-fix.md). 🔑the tell is the SAME workaround in repos whose teams never spoke; the guard often already exists, scoped one app too narrowly.

- 🔴 **Auto mode denies `gh pr merge --admin` on a PR without an approving review ("Merge Without Review"), even after Ruben said merge** (2026-09-14) → [admin-merge-denied](reference_auto-mode-denies-admin-merge-of-someone-elses-pr.md). Flag it up front; never self-approve to get round it.

## `git checkout -- <file>` to revert a mutation SILENTLY DISCARDS uncommitted work in that file (2026-09-22)

A lane mutation-testing `CnCapabilityTable` reverted each mutation with
`git checkout -- <file>`. On one file that also held **uncommitted fixes**, the
checkout took those with it: an import-order fix, a `clip` → `clip-path` fix, and an
entire feature (rendering `providerHow`) vanished. It only surfaced because eslint
reddened on the import order; two of the three would have shipped as silent losses.

🔑 **Revert a mutation from a `cp` BACKUP, not from git, unless the file is committed.**
`cp file file.bak` before mutating, `cp file.bak file` after, and verify with
`diff -q` or sha256 that the restore is byte-identical. Several lanes did exactly that
tonight and reported the sha256 match as evidence.

The general shape, which is this file's subject: **a revert is a destructive write**, and
`git checkout --` cannot distinguish "undo my experiment" from "throw away my work". It
has no undo of its own.

- 🔴🔥**NEVER `git worktree add` FROM A SUBMODULE**: DESTROYS the git dir, silently, done TWICE → [submodule-worktree](reference_a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir.md) · [again 09-06](reference_i-destroyed-a-submodule-git-dir-with-worktree-add-again.md). 🔑`rev-parse --git-dir` on the PARENT.

- 🔴🔥**`git add <file>` THEN `git commit` COMMITS THE WHOLE INDEX** → [index-trap](reference_git-commit-takes-the-whole-index-not-your-paths.md). Use `git commit -- <paths>`, but that scopes PATHS not CONTENT: it commits the whole working state of those paths, so a mutation scaffold mid-experiment ships (dossiq#2548, 09-12) — read `git diff --cached`. NEW files must be `git add`ed first and `-m` goes BEFORE `--` → [paths-untracked](reference_git-commit-with-paths-refuses-untracked-files.md).
- 🔴**A STACKED PR AFTER ITS BASE WAS SQUASHED**: merge dev, `--theirs` the conflicts, re-apply only the own diff with `git apply --3way` → [stacked-squash](reference_resolve-a-stacked-pr-after-its-base-was-squashed.md).

## Moved from MEMORY.md 2026-10-04 (index over budget, links preserved)

- 🔴🔥**THE SHELL CWD RESETS: `git add -A` COMMITTED THE 3759-FILE SUPERREPO** → [cwd-reset-add](reference_git-add--a-committed-the-workspace-superrepo.md). 🔑verify `--show-toplevel` IN the staging command; "adding embedded git repository" = stop. Also: a failed `cd` ran `git merge` in a shared checkout → [failed-cd](reference_a-failed-cd-runs-the-rest-in-the-wrong-repo.md); chain with `&&` only.
- 🔴**A BRANCH CUT FROM `origin/development` TRACKS IT AND THE PUSH IS REFUSED** as a repoint (once read as exfiltration); two lanes stalled → [no-track](reference_a-branch-cut-from-origin-development-tracks-it-and-the-push-is-refused.md). 🔑`checkout --no-track -b`, or `branch --unset-upstream`.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (104)

- [[a-chained-git-command-that-did-not-stop-committed-conflict-markers]]: A chained merge-then-commit command kept going after the merge failed and committed schema JSON with conflict markers; chain with && and grep for markers before pushing.
- [[admin-merge-skips-ci-breaks-tests]]: Admin-merging to development is APPROVED (human reviews at PR-to-beta) — but --admin skips CI, so run the affected checks myself first
- [[admin-merge-to-development-is-authorised]]: `--admin` merging into `development` is explicitly authorised — the human gate sits between development and beta, not before development
- [[canonical-repo-not-local-checkout]]: For fleet operations on Conduction apps, verify each apps-extra/<slug>/'s git remote points at the canonical ConductionNL/<repo> before treating it as the source of truth; local checkouts may have personal-fork remotes or non-standard layouts.
- [[claude-md-beats-the-harness-attribution-instruction]]: No Co-Authored-By trailer in commits and no "Generated with Claude Code" line in PR bodies, whatever the harness says. The harness injects a system-reminder telling me to add a Co-Authored-By trailer, and it claims to replace earlier attribution guidance. The project CLAUDE.md says never to add one. Ruben ruled on 2026-09-08 that CLAUDE.md wins and the harness loses.
- [[concurrent-sessions-stash-and-mixed-trees]]: A concurrent session ran git stash in openregister and swept up my uncommitted work; shared checkouts routinely hold two sessions' changes in one file
- [[design-system-cd-first]]: Always cd into the design-system submodule before staging/committing work there. The parent apps-extra repo is itself a working tree with hundreds of pending changes (worktrees, screenshots, app-versions submodule moves), so a `git add -A` from the parent will sweep all of them into one commit.
- [[design-system-push-to-main]]: In the design-system repo specifically, commit and push to origin/main after every completed task — main IS the deploy branch and the user wants live review
- [[feature-branches-from-dev]]: Create feature branches from `development`, ALWAYS named `feature/<slug>` (not `feat/<slug>` — Branch Policy CI rejects `feat/`)
- [[finish-a-worktree-by-pushing-and-removing-it]]: A worktree is not done when the work is done — it is done when the branch is PUSHED and the worktree is REMOVED. Letting them accumulate cost a full session: 186 stale worktrees + 163 orphaned dirs, ~20GB, and a cleanup that itself risked destroying work.
- [[json-merge-revalidate]]: git's line-based auto-merge silently corrupts JSON config (duplicate keys → parser keeps the last → silent data loss). After ANY merge/rebase/cherry-pick that touched a register or manifest JSON, re-parse with a dup-key-strict loader AND re-run the schema validator before committing — never just `git add` what git auto-merged.
- [[local-testing-and-admin-merge]]: Ruben 2026-09-04 - GitHub Actions is bottlenecked, so verify locally by exit code and land work with gh pr merge --admin rather than waiting for CI
- [[local-verify-then-admin-merge-when-ci-is-bottlenecked]]: When GitHub Actions is queue-bottlenecked (which happens often on this fleet), stop waiting on CI: verify locally (gates, lint, build, unit, e2e) and admin-merge to development. Standing instruction from Ruben, 2026-09-04.
- [[never-push-protected-branches]]: All repos have org-wide branch protection — always use feature branch + PR, never push to development/beta/main
- [[never-range-delete-test-fixtures]]: Clean up test fixtures by EXPLICIT id/name only — never an id RANGE or a LIKE pattern. A range delete on the shared instance destroyed two schemas another session had just seeded.
- [[no-branch-switch]]: Never switch git branches in submodules. Always use `git worktree add` for branch-specific work. This rule has been violated in practice; enforce strictly.
- [[no-bulk-docker-container-ops]]: NEVER pipe docker ps into rm/kill/stop — a subagent wiped ALL containers on the shared host (2026-07-12); scope docker cleanup to exact recorded names only
- [[no-deploy-to-shared-dev-instance]]: SUPERSEDED 2026-08-15 — deploying to the shared :8080 dev instance is now the PREFERRED way of working. The mechanical hazards below are still real and still apply.
- [[no-destructive-git]]: Never use git reset, rebase, clean, checkout ., or any bulk file operation on repos shared by multiple agents
- [[no-git-clean]]: git clean destroys untracked files created by other agents running in parallel — lost 28 OpenRegister specs
- [[open-the-pr-once-at-the-end]]: Ruben — verify locally first and open the PR to development ONCE at the end; every push to an open PR re-runs the whole suite
- [[parallel-agent-worktrees]]: When launching parallel subagents that modify the same repo, each must use a git worktree to avoid branch conflicts
- [[pr-bodies-never-hold-local-paths]]: A PR description that names local paths (~/sig-lanes/..., /home/...) is refused by the permission classifier as Sensitive Information Leakage; write PR bodies with no local paths or local tool output (24 Nov 2026).
- [[pr-merge-authority]]: Rules for which PRs may be admin-merged without user review; covers markdown-only PRs and apps not yet in production
- [[push-to-development-regularly]]: Ruben wants work landed on development in small, frequent merges (nc-vue and apps), not long-lived branches, so colleagues do not hit conflicts
- [[secret-history-rewrite]]: git-filter-repo recipe for stripping committed secrets blocked by GitHub push protection. Always scan ALL files for the same pattern + isolated /tmp clone + rotate the secret regardless.
- [[self-review-dont-wait]]: For my own PRs on these repos, self-approve via `gh pr review --approve` rather than waiting for another reviewer; admin-merge only when explicitly authorized
- [[ui-rounds-merge-on-local-green-and-pixel-diff]]: Ruben 10 Oct 2026 for the screens/board-look round: verify locally (lint, touched tests, build, pixel diff vs the board) and admin-merge on local green without waiting for CI; CI reds that show up later are fixed in the next PR
- [[codeberg-migration]]: RETIRED (2026-08-19): Forgejo/Codeberg support dropped entirely — GitHub (ConductionNL) is the single forge again. Historical migration state below is superseded.
- [[or-flow-parity-programme]]: OpenRegister flow engine is the fleet's single flow engine — n8n-parity programme, decisions taken, and the issue map
- [[a-branch-cut-before-its-predecessor-was-squashed-replays-it]]: Branch B was cut from branch A before A squash-merged into development. B's diff vs development then replays all of A, and merging development into B produced 14 conflicts. Replay B's own delta onto a fresh branch instead.
- [[a-branch-cut-from-origin-development-tracks-it-and-the-push-is-refused]]: 2026-09-26: `git checkout -b X origin/development` sets X's upstream to origin/development, and the harness classifier then refuses `git push -u origin X` ('[Remote Repoint]', once read as '[Data Exfiltration]'). Two lanes lost their push; one found the fix: `git branch --unset-upstream` or cut with `--no-track`.
- [[a-checkouts-current-branch-is-not-evidence-of-occupancy]]: I broadcast "procest is live on #2013's branch" to four sessions; it had moved 50 seconds after I read it, and the reflog I never opened held the real answer.
- [[a-commit-pushed-to-an-already-merged-pr-branch-lands-nowhere]]: A lane pushed a defect fix to a PR branch after the coordinator had merged that PR; GitHub shows the PR MERGED and the fix is on no base branch. Check `compare development...<sha>` after every late push.
- [[a-defect-below-every-app-produces-local-workarounds-and-no-global-fix]]: openregister's frontend bundle was never built on CI, and four fleet apps independently wrote local workarounds instead of one global fix; the countermeasure already existed, scoped one app too narrowly
- [[a-failed-cd-runs-the-rest-in-the-wrong-repo]]: A cd to a deleted clone failed, and the rest of the command merged development into ANOTHER session's shared checkout; `set -e` did not stop it either
- [[a-file-level-merge-check-misses-content-loss]]: After resolving merge conflicts with --theirs, 'no files were lost' is true and INSUFFICIENT — content inside resolved files is lost silently. Compare SYMBOL COUNTS across old-branch / merged / source, not file lists.
- [[a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir]]: git worktree add inside a submodule makes --show-toplevel resolve to .git/modules/<name>, so a later git checkout writes the working tree INTO the git dir and wipes HEAD/objects/refs.
- [[a-merge-loop-selected-by-title-merges-stale-prs]]: A merge loop that picks PRs by title prefix (feat(screens)) also merged month-old open PRs out of order (design-system #199, #219, 3 Nov 2026); merge from an explicit number list
- [[a-merge-retry-loop-on-a-busy-state-branch-never-wins]]: With 30+ cloud workers pushing sig-pipeline/state, a fetch+merge+push retry loop lost 100+ tries in a row; reset to origin, re-apply the one change, push at once (won on try 4).
- [[a-new-file-under-a-gitignored-build-dir-never-reaches-the-pr]]: thematiq ignores /js/* (build output), so a hand-written js/admin-config-source.js was never committed and prettier skipped it; local vitest passed against a file the PR did not contain.
- [[a-parallel-session-orphaned-my-commit-in-a-shared-checkout]]: Another session checked out a different branch in the same app dir and my pushed branch silently reverted to development, orphaning the commit.
- [[a-quiet-push-with-no-upstream-does-nothing]]: git push -q on a branch with no upstream prints only a hint and pushes nothing — and a commit line is not proof of a push
- [[a-revert-on-one-branch-silently-drops-the-commit-from-another]]: A lane that reverts a commit it picked up through a merge (e.g. an integration branch it was based on) will silently undo that commit when both branches are merged into the same batch: git sees the original as already applied and keeps the revert, with no conflict (dossiq batch 6, 18 Oct 2026)
- [[a-silenced-git-push-hides-a-rejected-push]]: `git push -q ... 2>/dev/null` followed by `git log -1` reports success even when the push was rejected as non-fast-forward; two state-branch brief changes sat unpushed for 20 minutes (23 Nov 2026).
- [[a-single-branch-clone-never-updates-origin-main]]: `git clone -b X --depth N` implies --single-branch: `git fetch origin main` then only writes FETCH_HEAD and `origin/main` stays frozen, so a merge/restore 'from origin/main' uses a stale main (thematiq, 12 Dec 2026)
- [[a-soft-reset-onto-a-moved-state-branch-deletes-other-workers-files]]: Committing to sig-pipeline/state after `git reset --soft origin/...` from an older index removes every file other workers added since (a live lease vanished on 18 Dec 2026); reset --hard, re-apply your files, commit only those, and check `git show --stat` before the push lands
- [[a-stacked-pr-merged-after-its-base-landed-never-reaches-main]]: 12 Nov 2026: design-system #1159 was stacked on feat/boards-a-apps-1 and merged into that branch AFTER #1158 had already taken the branch into main; its 3 boards (DqZaakNotities and two more) never reached main, and both PRs read MERGED
- [[a-wip-save-with-git-add-u-drops-new-files]]: Saving a killed lane's worktree with `git add -u` commits modified files but not NEW untracked ones; the pushed branch then calls classes it does not contain
- [[a-worktree-that-never-checked-out-commits-deletions]]: git worktree add -q can produce an EMPTY working tree silently; committing a path there records every other file as deleted, and merging that deletes them for real.
- [[actions-echoes-script-source-into-the-log]]: GitHub Actions echoes a step's SOURCE into the log, so every conditional ::error/::warning it COULD emit appears — grepping the log invented a defect that never fired
- [[an-interrupted-fetch-leaves-zero-length-git-objects-that-block-every-fetch]]: A git fetch interrupted by a WSL or laptop crash can leave zero-length loose objects and remote refs pointing at them, after which every git fetch in that checkout fails; find them with find -size 0 and let git re-download, without touching the working tree
- [[auto-mode-denies-admin-merge-of-someone-elses-pr]]: 2026-09-14: auto mode refused `gh pr merge --squash --admin` on a colleague's two green nextcloud-vue PRs as \"Merge Without Review\", even though Ruben had chosen \"Review and merge both\" in AskUserQuestion and I had reviewed the diffs
- [[bash-cwd-drift-committed-5668-files]]: Bash cwd persists between calls and drifts silently; a git add -A on the drifted path committed 5,668 files to another workstream's branch. Always use git -C.
- [[check-for-in-flight-work-in-every-repo-including-your-own]]: Parallel sessions work the same fleet. I checked for in-flight work in the repos I thought were 'theirs' and skipped the check on the repo I thought was 'mine' — and duplicated a fix that had already merged, then closed my own PR.
- [[closing-keywords-do-not-close-issues-on-a-merge-into-development]]: GitHub only auto-closes issues named by `Fixes #N` / `Closes #N` when the PR merges into the repo's DEFAULT branch, so fleet PRs merged into development leave every linked issue open.
- [[codeberg-embedded-token-rot]]: Some repos have stale Codeberg tokens embedded in their remote URL → push fails 'Credentials incorrect'; strip to plain URL so the git credential store (valid tokens) takes over
- [[codeberg-pr-api-and-merge-tree-gotchas]]: Codeberg/Forgejo bulk PR-create + admin-merge gotchas, and this git's missing merge-tree --write-tree
- [[deleting-a-branch-to-publish-a-rebase-closes-the-pr]]: The fleet-force-push guard blocks force-push, so delete-and-repush looks like the only way to publish a rebase; it CLOSES the open PR, and GitHub refuses to reopen it once the old head commit is gone
- [[deleting-a-clone-breaks-every-clone-that-references-it]]: A git clone made with --reference (or --shared/alternates) borrows the other clone's object store; deleting that \"merged, unused\" clone silently breaks every lane clone that pointed at it
- [[deleting-a-clone-deletes-its-worktrees-git-dirs]]: A lane dir that looks like several clones can be one clone plus worktrees; rm -rf of the "unused" main clone left the live dirs with a .git FILE pointing at nothing (ORB2, 3 Nov 2026)
- [[deleting-a-shared-clone-breaks-its-dependants]]: Lanes cloned with --shared or --reference keep their objects in a sibling clone (.git/objects/info/alternates); the 1 Nov 2026 reaper and archive run removed sources of 17 R20 lanes, which kept their files but lost all history and every git command fails with unable to normalize alternate object path.
- [[dot-git-is-a-file-in-worktrees-so-d-test-skips-fetch]]: `[ -d $repo/.git ]` is FALSE in a git worktree (.git is a FILE) — my fleet loop silently skipped fetch --prune in 5 of 8 repos and I analysed STALE refs; the giveaway was 'remote ref does not exist' on delete
- [[empty-credential-helper-silent-push-failure]]: nextcloud-vue's LOCAL git config sets credential.helper to an EMPTY value, which per git semantics RESETS the helper list and wipes the global `store` helper — every push fails, and a push that never happened looks like a push that did until you re-fetch.
- [[gh-pr-merge-delete-branch-closes-on-rejection]]: A rejected `gh pr merge --delete-branch` still deletes the branch, closing the PR unmerged and making it unreopenable — recover via the git refs API from the orphaned head SHA.
- [[gh-pr-merge-output-false-green]]: Grepping `gh pr merge` output for \"merged\" reports success on every repo while every PR is still OPEN — the FAILURE message contains the word; always confirm state via the API
- [[git-add--a-committed-the-workspace-superrepo]]: The shell cwd resets to apps-extra between commands, so git add -A staged 3759 workspace files including the VNG client repo
- [[git-checkout-ours-on-a-conflicted-file-discards-the-whole-other-side]]: resolving a conflict with git checkout --ours takes the entire pre-merge blob, silently discarding every unrelated change the other side made elsewhere in that same file
- [[git-commit-takes-the-whole-index-not-your-paths]]: In a shared checkout, `git add <file>` then `git commit` swept 19 of another session's staged renames into my commit
- [[git-commit-with-paths-refuses-untracked-files]]: `git commit -- <paths>` errors on any path git does not already track, and `-m` must come before `--`
- [[git-mv-k-on-untracked-files-does-nothing-and-exits-0]]: `git mv -k` on an untracked file silently skips it and still exits 0, so a `git mv -k ... || mv ...` fallback never runs and the file stays where it was
- [[git-stash-pop-without-index-unstages-your-adds]]: git stash then git stash pop without --index brings staged changes back unstaged, so the next commit silently carries only part of the change
- [[github-conflicts-on-l10n-that-a-local-merge-resolves]]: dossiq PRs can show merge conflicts on GitHub while merging clean locally, because the merge-l10n driver only runs locally; merge development into the branch locally, don't resolve by hand
- [[gitignore-references-pattern-swallows-preferences]]: A `**/*references*` line in hermiq/decidiq/openregister/planninq .gitignore silently skips any file or folder named *preferences*; hermiq change personal-preferences never reached development (30 Oct 2026)
- [[global-git-identity-is-the-release-bot]]: ~/.gitconfig names \"Conduction Release Bot\" (since 2026-08-27), so every fresh clone outside the workspace commits as the bot; set a repo-local identity in every clone
- [[i-destroyed-a-submodule-git-dir-with-worktree-add-again]]: SECOND occurrence — ran git worktree add from softwarecatalog, a submodule, which overwrote .git/modules/softwarecatalog with a checkout; recovered by re-cloning and re-pointing core.worktree.
- [[judging-whether-a-branch-is-really-unmerged]]: Four ways a branch LOOKS like unmerged orphan WIP and isn't — squash merges, wrong base, local-only branches, closed PRs; 198 of 252 were false positives
- [[keep-both-conflict-resolution-drops-shared-context-lines]]: Resolving an append-append conflict by 'keep both sides' (a regex over the markers) silently drops lines git treated as shared context: a trailing '}' and a leading '/*' banner (portaliq site-theme.css, 5 Dec 2026). An unanchored '=======' pattern also matches inside comment banners.
- [[land-an-integration-pr-with-a-merge-commit-so-its-parts-close-as-merged]]: To land many PRs through one integration PR, merge their branches into an integration branch and merge THAT with a merge commit, not squash: GitHub then marks every constituent PR as merged; for design-system, regenerate the built files instead of hand-resolving them
- [[land-many-prs-with-a-merge-train]]: Landing 20+ PRs that bump shared version files one by one makes every remaining PR conflict; build one integration train instead (11 Oct 2026, dossiq#3718)
- [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]]: learniq 2026-09-27: 31 lane PRs squash-landed in series with a script that re-ran only check:register and the l10n checks between merges; the final tip had 14 PHPUnit failures and a phpmd finding. JSON union resolvers DUPLICATE list entries and keep ONE side of a scalar both sides rewrote; tests that pin an index or an exact count break as soon as a sibling appends.
- [[llm-reconstructed-vendored-library-red-flag]]: A subagent 'vendoring' 1758 lines of a third-party algorithm 'verbatim from upstream' is a training-data reconstruction — never merge it
- [[merge-x-ours-drops-the-other-sides-appended-lines]]: `git merge -X ours` on an append-only file such as COORDINATOR-QUEUE.md silently replaces the other session's appended line with yours; append conflicts must keep both sides
- [[merging-a-release-bump-pr-opens-another-one]]: The release workflow opens a version-bump PR on every push to development, so merging one is itself a push and opens the next; "zero open PRs" is not a reachable state.
- [[merging-branches-across-a-wholesale-reformat]]: After the Nextcloud coding-standard adoption reformatted every PHP file, branches opened earlier conflict on brace placement alone. The triage that works: per conflicted file, ask whether development touched it OUTSIDE the adoption commit. Format-then-merge does NOT help — it doubles the conflicts.
- [[parallel-bash-calls-cwd-race]]: Parallel Bash tool calls interleave the shared shell cwd — always cd/git -C explicitly in the SAME call; never git stash with parallel agents (stash is shared across worktrees)
- [[parallel-nextcloud-vue-prs-conflict-on-changelog-and-the-shared-e2e-harness]]: Parallel nextcloud-vue library lanes kept re-conflicting because every PR wrote CHANGELOG.md and added a block to the same e2e harness file; dropping CHANGELOG entries and giving each lane its own test page stopped the loop.
- [[parallel-prs-bumping-one-hardcoded-count-merge-clean-and-fail-together]]: Two parallel PRs that each add a registry entry and bump the same hardcoded assertCount make the identical one-line change, so git merges them cleanly and the combined tree fails one short
- [[read-tree-with-a-stale-ref-silently-reverts-every-untouched-file]]: Building a commit with `git read-tree <ref>` + `commit-tree -p <ref>` reverted another PR entirely, because the ref moved between the two calls; the branch diff and 3 green CI runs all looked clean.
- [[recreating-a-deleted-repo-under-its-name-blocks-githubs-restore]]: Re-creating a deleted GitHub repo under the same name and pushing a local clone blocks the org's 90-day restore, and brings back code only, not issues, PRs, releases or settings.
- [[resolve-a-stacked-pr-after-its-base-was-squashed]]: after the PR below is squash-merged, merge development into the stacked branch, take development's side, then re-apply only the branch's own diff with git apply --3way
- [[salvage-unmerged-round12-pipelinq-branches-before-rebuilding]]: Pipelinq's round-12 board work (16-17 Oct 2026) sits on about ten remote branches that never got a PR; grep the remotes for the board name and salvage before building a Pq board.
- [[security-fix-commit-messages-in-public-repos-must-be-neutral]]: 1 Nov 2026: I told a lane to say in its commit that a fix also closed an existing access hole; the public openregister commit then described the exploit in detail and could not be rewritten without a force-push
- [[semrel-green-release-publishes-nothing]]: Two ways a semantic-release pipeline reports success while shipping nothing — branch missing from the workflow push trigger, and fixes bundled under a chore/refactor commit type
- [[shared-checkout-branch-switched-under-me]]: A parallel session in the shared apps-extra checkout can switch its branch OR pull away your uncommitted edits; the app dirs are submodules, so the recovery is a clone, never a worktree
- [[sign-a-branch-on-its-own-base-not-on-origin-main]]: A push script that adds sign-offs with `git rebase --signoff origin/main <branch>` moves the branch onto a newer main, so its tree changes and the \"tree unchanged\" check stops the run; sign on the branch's own merge-base.
- [[submodule-worktree-cross-wire]]: git worktree add on apps-extra submodules can check out the WRONG repo's content (LarpingApp); clone fresh to /tmp instead
- [[submodule-worktree-phantom-deletions]]: In a worktree of a SUBMODULE, git rev-parse --show-toplevel can resolve to .git/modules/<name> instead of the worktree — so git status reports every file as deleted and `git add -A` stages hundreds of phantom deletions
- [[submodule-worktrees-inherit-core-worktree]]: In apps-extra submodules, EVERY git worktree inherits the shared core.worktree pointing back at the main checkout — so `git status` in a worktree reports every tracked file as DELETED. I read that as '39 worktrees are already-emptied shells' and nearly used it as a disk-cleanup safe-test.
- [[sync-to-beta-opens-a-pr-it-does-not-merge]]: Sync to Beta creates/updates a PR rather than merging, so beta sits at the scaffold commit and the dev→beta PR's diff-scoped gates measure the WHOLE app — a structural red that is not a regression
- [[text-auto-eol-lf-silently-rewrites-vendored-crlf-files]]: A repo with * text=auto eol=lf normalises CRLF files on commit, so vendored files meant to stay byte-identical (openregister BPMN XSDs) are altered without warning
- [[the-openconnector-submodule-git-dir-holds-a-working-tree]]: apps-extra/.git/modules/openconnector already has a checked-out tree inside it, the submodule-worktree trap, already sprung.
- [[union-merge-register-drops-modifications]]: jq union-merging a register JSON conflict silently drops MODIFICATIONS to existing schemas — only new schemas survive
- [[website-deploy-pipeline-facts]]: How www.conduction.nl deploys, why its CI deploys failed silently for days, and the preset release path that was broken by a workflow rename.

<!-- MEMBERS:END -->
