---
name: codeberg-pr-api-and-merge-tree-gotchas
description: "Codeberg/Forgejo bulk PR-create + admin-merge gotchas, and this git's missing merge-tree --write-tree"
metadata:
  node_type: memory
  type: reference
  originSessionId: daf3471a-7fe4-4d1b-9804-26d202faf66d
  hub: hub_git-safety
  visibility: public
---

Bulk PR create + admin-merge across the ~28 Codeberg app repos (Forgejo API, PAT at `~/.codeberg-token`, base `https://codeberg.org/api/v1`, owner `Conduction`).

**PR creation rate limits (429):** Forgejo counts PR creation as issue creation. Two limits hit during a fleet run: "17 issues in under 5 minutes" and "2 similarly-named issues per hour". Fixes: give every PR a UNIQUE title (prefix with repo name, e.g. `"<repo>: merge <branch> into <base>"` — generic `"Merge <branch>"` collides across repos sharing a branch name like `chore/rename-mydash-to-launchpad`), and space creations ≥25s (≈12 per 5min, under the 17 cap). This is separate from the git-push IP governor (≥75s between pushes) — see [[codeberg-ip-abuse-governor]].

**Mergeability backlog:** right after create/update, `pulls/{n}` returns `mergeable:false` and merge returns `{"message":"Please try again later"}` while Forgejo computes async. Poll+retry with ~12s gaps. To force it: `POST pulls/{n}/update?style=merge` (server-side merge of base into the PR branch) then merge. `force_merge:true` bypasses failing status checks but NOT real conflicts and NOT "out of date".

**"merge push out of date" that never clears:** if `mergeable:true` but merge keeps returning `"merge push out of date"` for a specific repo through every style (merge/rebase/squash), close/reopen, a fresh branch, AND `force_merge` — it's a server-side glitch on that repo's base ref, not fixable via API. Merge via the web UI or wait for their cache to reset. (Seen 2026-07-09 on zaakafhandelapp#50→development while every other repo merged fine.)

**Integration branches:** default_branch is `main` everywhere, but apps integrate via `development` (nextcloud-vue via `beta`; conduction-website/.github/tilburg-woo-ui via `main`). Don't trust `default_branch` for the PR base.

**This git lacks `merge-tree --write-tree`** (errors `fatal: unknown rev --write-tree`, rc=128) — silently looked "clean" and gave false negatives on conflict detection. Use legacy `git merge-tree <merge-base> <ours> <theirs>` (grep "changed in both"/"added in both"), or do a real merge in a throwaway worktree and read `git diff --name-only --diff-filter=U`. The authoritative conflict signal is the server's `update?style=merge` (real merge) — trust it over local heuristics.
