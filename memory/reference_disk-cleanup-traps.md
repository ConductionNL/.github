---
name: disk-cleanup-traps
description: "Backing up and deleting scratch clones (memcap-work, ~/*) to free disk; six traps hit on 2026-10-09 and the toolkit in ~/disk-cleanup"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5d6034ad-0ea9-4aa6-84a8-836f0819f260
  modified: 2026-10-09T21:03:42.041Z
  hub: dev-environment
  visibility: public
---

On 2026-10-09 the WSL disk hit 100% (1 GB free). Cleanup went to 105 GB free by archiving
stale (>=3 d) clones to GitHub as `archive/2026-10-09/<entry>/<clone>/<branch>` (and
`.../uncommitted` snapshots via a temp index + `commit-tree`), then deleting. Toolkit and logs:
`~/disk-cleanup/` (inspect.sh, backup.sh, delete-safe.sh, review.sh, recover.py, *.tsv results).

Traps, each one hit that day:
1. **A clone's `origin` can be a sibling clone on disk** (`portaliq-base` -> `../portaliq`). The
   "backup" landed in a folder about to be deleted, and `ls-remote origin` confirmed it. Resolve
   local-path origins to the GitHub URL and push/verify THERE. See [[the-instrument-answers-about-something-adjacent]].
2. **Pushing clones does not back up the entry's own files.** Ledgers next to the clones
   (`portal-design/STATE.md`, site-parity, keepiq-issues...) were deleted unarchived. Rebuilt from
   transcripts with `recover.py` (replays Write/Edit/full Read in time order), but anything written
   by shell after the last full Read is lost. Archive non-clone files before `rm`.
3. **"Busy" must include Docker bind mounts**, not only process cwds: deleting `memcap-work/rdam`
   pulled three apps out from under the running `rdam2-nextcloud`. Also the inventory counted 0 clones
   in rdam for reasons never found, so "non-git" now needs an unbounded `find -name .git` (timeout = keep).
4. **`pkill -f '<pattern>'` killed its own shell** because the pattern was in that command line.
   PID only, always ([[pkill-by-name-kills-other-sessions-runs]]).
5. **`find -size -1M` matches only EMPTY files** (rounds up to MiB). Use `-size -1024k`.
   The first notes tarball held 162 zero-byte files and looked fine by count.
6. **Partial clones (`--filter=blob:none`) lazy-fetch on `cat-file`**; git 2.43 has no
   `GIT_NO_LAZY_FETCH`. Fetch GitHub heads into a private namespace (`refs/ghcheck/*`) instead,
   and take a no-fetch fast path when origin is GitHub, tree clean, every local-only branch has a merged PR.

Outcome (Ruben, 2026-10-09): 270 of 273 archive branches deleted from GitHub after review (all landed,
superseded or junk); the 3 with unlanded work became launchpad#824, openregister#4519, opencatalogi#1879.
All three merged the same evening; GitHub then held 0 `archive/2026-10-09/*` branches.
Full local copies of every deleted branch: `~/disk-cleanup/review/*.git` (1.3 GB, blobs backfilled), removed
by the user timer `disk-cleanup-expire.timer` on 2026-10-16 09:00. The notes tarballs and `recovered/`
(only copies of deleted ledgers) stay. `C:\Users\ruben\compact-wsl-disks.ps1` compacts the vhdx files
(needs admin + ends every WSL session); sparse VHD deliberately NOT enabled (WSL 2.6 gates it behind --allow-unsafe). A blobless clone is NOT a backup: its
contents vanish with the remote branch, so backfill (`fetch --refetch --filter=blob:limit=200m`) first.
`git push <url> :ref` must run inside a repo (`git -C`), or it fails and deletes nothing.

7. **The "no-fetch fast path" trusted stale remote-tracking refs.** A branch deleted on GitHub keeps its
   `refs/remotes/origin/*` locally, so "0 commits not in --remotes" passed for commits GitHub may no longer
   have. Entries deleted via the fast path on 09 Oct were never re-checked. Use `FORCE_SLOW=1` (fetch GitHub
   heads into refs/ghcheck) for anything you delete; the fast path is only a pre-filter.
8. **Re-running the backup re-pushes branches you already reviewed and deleted** (28 came back). Review
   decisions must be applied to the re-run's pushes too, or the archive refills.

Also: stale snapshots must be deterministic (pin GIT_AUTHOR/COMMITTER_DATE to HEAD's) or a rerun is a
non-fast-forward. Root-owned files from containers block `rm`: list in `~/disk-cleanup/root-owned-leftovers.txt`.
Freed space in WSL/Docker only returns to C: after compacting the vhdx.

**2026-10-11 run (`~/disk-cleanup/2026-10-11/`, 658 clones -> 648 SAFE, 6 genuine KEEP):**
9. **The full GitHub fetch fails on big shared repos**: 43 design-system worktrees each fetched every branch and timed out (GHFETCH-FAILED). `light-verify.sh` instead asks `gh api repos/R/commits/<sha>` per branch tip (worktrees: HEAD only) and pushes what GitHub lacks; a control with a fake sha proved the lookup can say no.
10. **"SNAPSHOT-FAILED" on a worktree with only `.git` (no index, no files) is spurious**: there is no uncommitted work. 11 screens-round app copies; light-verify marks them `empty-worktree`.
11. **GitHub push protection (GH013) refuses snapshots that contain secrets**: correct, never bypass; those clones stay local (woo-journey dossiq/portaliq-steps).
12. **A generated delete script must re-check at RUN time**: the user ran the first one hours later and it stopped after 17 of 81. `gen-delete.py` now writes a `del()` that skips a folder when a process cwd is inside it or any file changed after the backup started (`find -newermt`); the dry run caught 8 such folders from a live session.
13. I cannot `rm -rf` under ~ (built-in safety check, ~ is a working dir): hand the user the generated script.

14. **(30 Oct 2026) a recency check on `.git/index` or the `.git` dir mtime sees your own audit.** `git status` and `git worktree remove` touch both, so every repo the audit had just read looked "modified in the last 6 hours" and was skipped. Safe direction (only kept repos), but it silently stalled the cleanup. Check recency on the working tree plus `.git/HEAD` and `.git/logs/HEAD` only. Also: keep per-path removal lists inside the lane dir, not the session scratchpad under /tmp, which a WSL restart wipes (the 30 Oct lists for screens and sig-lanes were lost that way). That run freed ~60 GB (14 → 74 GB) from clean, pushed clones in ~/memcap-work/screens/round6 and ~/sig-lanes; report in ~/memcap-work/build-all/coverage/DISK-CLEANUP-2026-10-30.md.
