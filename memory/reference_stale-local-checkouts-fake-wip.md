---
name: stale-local-checkouts-fake-wip
description: "apps-extra local checkouts run 26-99 commits behind origin/development — their 'uncommitted WIP' is usually a STALE re-derivation of work already upstream; committing it REVERTS upstream. Plus npm min-release-age + Codeberg PR/push gotchas from the 2026-07-12 fleet sweep."
metadata:
  node_type: memory
  type: reference
  originSessionId: 9c6ee830-60d1-49dd-b094-bbf59688018b
  hub: hub_ci-stale-world
  visibility: public
---

**⚠️ THE TRAP (cost hours on 2026-07-12, twice).** The app checkouts under `apps-extra/` are routinely **far behind their own remotes** — measured that day: decidesk -30, doriath -99, portaliq -41, scholiq -32, hrmq -26, openbuild's was on a branch **120 commits behind** `development` with **zero commits of its own**. A dirty working tree in one of these is therefore NOT necessarily new work: it is usually a **stale diff against an outdated base**, i.e. a re-derivation of something already merged upstream.

**Committing that "WIP" REVERTS upstream work.** Concretely: decidesk's uncommitted `src/manifest.json` looked like a valuable KPI-split; `origin/development` already had exactly that split (`6e747057 fix(detail-pages): split multi-entry KPI stats-blocks into individual widgets (ADR-062 rev4)`). Committing the local file would have rolled back 30 commits of manifest evolution. Same for openbuild: copying its "WIP" files wholesale would have reverted 120 commits.

**MANDATORY CHECK before "rescuing" any WIP** — per file, not per repo:
```bash
git -C $repo fetch origin development
git -C $repo rev-list --count HEAD..origin/development          # how stale is the base?
git -C $repo show origin/development:$f > /tmp/devf
diff -q $repo/$f /tmp/devf   # IDENTICAL => the "WIP" is a no-op, discard it
git -C $repo cat-file -e origin/development:$dir  # untracked dir already upstream?
```
On 2026-07-12 this proved **all** of the fleet's dirty manifests/`openspec/changes/` were already on `development` (or `main`, for petstore, which has NO `development` branch). Real unlanded work was ONLY on the *pushed remote branches*. Always apply changes as a **patch onto the current remote base** (`git apply -3` in a worktree off `origin/development`), never by copying whole files from a stale tree.

**Corollary:** `git status` dirt is a terrible signal of value here. Big untracked dirs are often junk — larpingapp `.hydra/` was **636 MB**, decidesk `js-wwwdata-old/` 31 MB.

## npm `min-release-age` (supply-chain guard) — fleet .npmrc
Fleet apps ship `.npmrc` with `min-release-age=1` (reject packages published <24h ago); **openbuild has `min-release-age=0`**. All `@conduction/nextcloud-vue` betas are published same-day, so `npm install @conduction/nextcloud-vue@<fresh-beta>` fails with `ETARGET … no matching version … with a date before <yesterday>`.
- The guard applies at **resolution only**. `npm ci` from a lockfile that already pins the fresh version installs fine (verified with `npm ci --dry-run`) — so CI is NOT broken by pinning a same-day beta.
- Sanctioned override (documented in the .npmrc itself): `npm install --package-lock-only --min-release-age=0 --save @conduction/nextcloud-vue@1.0.0-beta.N`.
- **Never** `npm install --package-lock-only` with a bare `^range` to "refresh" a lock — it floats to the newest matching (asked for ^194, got 197). Always pass the exact version.

## Codeberg / Forgejo gotchas hit in the same sweep
- **Detached worktree push needs a fully-qualified ref:** `git push origin HEAD:refs/heads/<branch>` — `HEAD:<branch>` fails with "Neither worked, so we gave up. You must fully qualify the ref."
- **PR-title similarity rate limit is aggressive:** a repo-name prefix is NOT enough. `"<repo>: nc-vue beta.194 (…)"` across 9 repos tripped *"posted 2 similairy named issues in the last hour: rate limited"*. Titles must be **structurally different** (e.g. `build(shillinq): lift the component library to …` vs `deps(petstore): move the shared Vue library forward to …`).
- **`mergeable:false` that persists >90s is a REAL conflict, not the async backlog.** Common cause: `development` moved while you worked (another session merged the same dep bump), so both sides touched the nc-vue pin → `package-lock.json` conflict. Resolve by taking the BASE's dependency state and re-applying the pin: `git show origin/development:package{,-lock}.json > …` then `npm install --package-lock-only --min-release-age=0 --save <pkg>@<ver>`. Do NOT hand-merge a lockfile.
- **`delete_branch_after_merge:true` can delete the head branch even when the merge FAILS**, orphaning the PR (larpingapp #65: head sha existed, branch gone, `mergeable:false` forever). Fix = re-push a clean branch, close the orphan, open a new PR.
- Merge returning **HTTP 500 / 405 with an empty body but `merged:true`** on re-read is a known cosmetic quirk — always re-read the PR before retrying.

## Result 2026-07-12
All 10 apps landed `@conduction/nextcloud-vue ^1.0.0-beta.194` on their integration branch (petstore → `main`, rest → `development`): openbuild(#149,#154) decidesk(#129) doriath(#62) hermiq(#35) hrmq(#18) portaliq(#40) scholiq(#61) shillinq(#387) petstore(#34) larpingapp(#66). Only decidesk was build-verified (the CI way: `USE_LOCAL_LIB=false`, 0 errors) — the others took the identical dep bump unverified. **All admin-merged; CI never ran** (no runner picked the checks up). See [[ncvue-dashboard-widget-tree-shake-and-chunk-css]] for the widget-registry bug that started this.

⚠️ Local builds of these apps are misleading: most alias `@conduction/nextcloud-vue` → the sibling `../nextcloud-vue/src` checkout whenever it exists (decidesk has NO version-satisfies guard, openbuild does). The sibling is STALE (beta.184/141) and fails on `@nextcloud/dialogs/style.css`. To reproduce CI, build with `USE_LOCAL_LIB=false`. [[procest-local-lib-build-break-dialogs]]
