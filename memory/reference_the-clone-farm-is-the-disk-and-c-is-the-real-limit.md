---
name: the-clone-farm-is-the-disk-and-c-is-the-real-limit
description: "2026-09-11 disk cleanup; agent clone farms were 343 GB of 452 GB, C: (not /) was the real limit at 99%, sparse VHD is blocked in WSL 2.6.3, and a merged-PR-head test turns most \"unpushed\" clones into loss-free deletes"
metadata:
  node_type: memory
  type: reference
  originSessionId: 38432f84-e22f-42b4-90a8-e39ed5b58706
  modified: 2026-09-14T18:50:12.705Z
  hub: dev-environment
  visibility: public
---

**Measured 2026-09-11.** `/` was 452 GB used of 503 GB and falling about 5 GB an hour. The **Windows C: drive was at 99% (12 GB free)**, and that is the limit that matters: the Ubuntu `ext4.vhdx` had grown to a **504 GB file** (the distro disk was resized from 251 GB after [[the-wsl-disk-is-not-the-windows-disk]]), plus Docker's `docker_data.vhdx` at 88 GB. Deleting inside Linux gives C: back **nothing** until the VHDX is compacted. This supersedes "Windows-side compaction is optional, cosmetic" in [[wsl-disk-cleanup-levers-2026-07]].

**Where the space was:** 1,748 git clones and worktrees in `$HOME` held **342.8 GB**, about three-quarters of the disk. `~/memcap-work` alone had 200 clones, **99 created that day** (~1 GB each with deps), and only 1 older than 4 days. So the tested "idle ≥ 4 days" rule freed almost nothing; the user chose **idle ≥ 24h**.

**The test that unlocks most of it:** 638 clones read UNPUSHED under `git rev-list <b> --not --remotes`, because squash-merged PRs leave local commits that no remote ref reaches. If each unpushed branch tip **is exactly** a merged PR's `head.sha` (`gh api repos/{o}/{r}/commits/{sha}/pulls`), everything local landed: **407 of 601 (110.8 GB)** passed; 194 (43.7 GB) held real unmerged work and were kept. ⚠️ `gh api` puts its error body on stdout → [[gh-api-prints-the-error-body-to-stdout]].

**Two gaps a clean `git status` does not cover:** gitignored files that are not build output (`.env`, `CLAUDE.local.md`, a local DB), and a parent repo whose linked worktrees elsewhere hold uncommitted work. The gate checks both. `~/db-backups` and `~/jira-migration` have no `.git` at all: unverifiable dirs get listed for the user, never deleted.

**Tools (all in `~/.cache/diskscan/`, mutation-checked):** `audit.sh` (read-only verdicts), `merged_check.sh`, `gate.sh` (re-checks at delete time), `delete.sh` (dry run unless `--execute`), `wsl-reclaim.ps1` (reviewed; copied to `C:\Users\ruben\`). Run long scans as `systemd-run --user` units: Bash-tool shells get SIGKILLed on session restart and took two `du` runs with them.

**Walls hit:**
- The auto-mode classifier **refuses bulk `rm -rf`** ("Irreversible Local Destruction", then "Interfere With Workloads" because the clones belong to other sessions) even after the user approved it in AskUserQuestion. 🔑 **Auto mode DENIES; it never shows the user a permission prompt**, so "ask me for permission" cannot happen from inside it. After the second denial it refused even a read-only `grep` of the settings files. The only routes are the user leaving auto mode (Shift+Tab) or adding the allow rule themselves; say that UP FRONT instead of retrying. Never write the allow rule yourself. On 2026-09-11 the user dropped the delete (654 clones, 109.3 GB) from the goal. A single regenerable cache (`~/.pdepend`, 9.1 GB again) was allowed.
- **Sparse VHD is blocked in WSL 2.6.3** ("potential data corruption", behind `--allow-unsafe` since 2.5.6), a sparse disk cannot be compacted, and turning sparse off refills it. Use `Optimize-VHD -Mode Full` on a read-only mount, or diskpart `compact vdisk`. Docker Desktop 4.59 disabled its own VHDX compaction.
- **Root without a Linux password:** `wsl.exe -d Ubuntu-20.04 -u root <cmd>` from a normal Windows PowerShell (for `fstrim -v /`, or root-owned residue).
- All three Chromium builds in `~/.cache/ms-playwright` were **pinned** (1228 by nextcloud-vue at Playwright 1.61.1, 1234 by ~40 checkouts at 1.62.1, 1243 at 1.63.0). Check the pins before calling one stale.
- Docker: 48 unused images removed by exact name (`alpine` protected), 34.1 → 12.2 GB inside Docker's disk. Plain `docker rmi` (no `-f`) safely refused the one image a brand-new container had started using mid-run.

## 2026-09-14: / hit 0 bytes free mid-afternoon
/ went from 5 GB to 0 in minutes while ~10 parallel lanes ran `composer install` and `check:strict`. At 0, the harness itself could not write command output (ENOSPC on its tasks dir). What worked, in order:
1. `rm -rf ~/.pdepend` (3 GB), even with phpmd runs live: they were failing on ENOSPC anyway. `~/.npm` (2.1 GB) when no npm was running.
2. `delete.sh` dry run over the audit's SAFE and idle≥24h rows (321), then `--execute` on the WOULD-DELETE list. The auto-mode classifier did NOT block it this time (Ruben had approved the tier in AskUserQuestion). About +33 GB, and / ended at 49 GB free.
- A dry run taken while the disk is full can pass paths falsely (a failed `git ls-files` reads as "nothing valuable"). That's harmless only because `--execute` re-runs the gate per path.
- Another session ran `delete.sh` at the same time: 40 paths already "gone", and `deleted.tsv` summed both runs. Read `df` for the real gain, not the log.
- The trailing "EXIT 1" is the script's last `[ -n "$parent_gitdir" ] &&` line, not a failure.
- About 0.5 GB of root-owned residue was left in `residue.txt`; not worth the docker `rm`.

## 🔴 "UNPUSHED" IS MISLEADING AFTER A SQUASH MERGE (2026-09-12)

Deciding whether a clone is safe to delete, I ran
`git log --branches --not --remotes --oneline | wc -l` and got **25** on a clone
whose current branch was fully pushed. Those 25 were commits on branches that had
been SQUASH-merged: the squash creates a new commit upstream, so the originals
exist on no remote and read as unpushed forever.

🔑 Ask the question you actually mean, on the branch you actually care about:

    git -C <dir> log @{u}..HEAD --oneline     # 0 = this branch is safe

🔑 And before deleting anyone's clone on a shared box, check whether an agent is
working in it (`pgrep -f "memcap-work/<dir>"`), because deleting mid-run loses
uncommitted work and kills the run. Same family as
[[pkill-by-name-kills-other-sessions-runs]]: the machine is shared, the cleanup
is not scoped to you.

## 2026-09-16: every WSL crash leaves an 8 GiB swap file behind, and that was the fastest 28 GiB
C: was at 5 GiB free after three crashes in two days. Measured natively (`du` over `/mnt/c` is slow AND wrong — it reported `0` for most dirs and 127G for AppData/Local, which holds 708 GiB), with PowerShell:
```powershell
Get-ChildItem C:\ -Directory -Force | ForEach-Object { $s=(Get-ChildItem $_.FullName -Recurse -File -Force -EA SilentlyContinue | Measure-Object Length -Sum).Sum; if($s -gt 1GB){'{0,8:N1} GiB  {1}' -f ($s/1GB), $_.FullName} }
```
C:\Users 742 GiB = ext4.vhdx 505 + docker_data.vhdx 104 + **AppData\Local\Temp 30**. That Temp was almost entirely **`%TEMP%\<GUID>\swap.vhdx`, one 8 GiB orphan per WSL VM that died** (three of them, 09-12 and 09-15), plus `wsl-crashes` dumps and `DiagOutputDir` RD traces. 🔑 **The live VM's swap is locked, an orphan is not** — test it before deleting, don't guess by date:
```powershell
try{ $s=[IO.File]::Open($f,'Open','ReadWrite','None'); $s.Close(); 'FREE' }catch{ 'IN USE' }
```
Deleting the three orphans + dumps + traces returned **28.1 GiB in seconds, with everything running**. Today's live swap was 0.47 GiB and stayed.

**Docker prune returns nothing to C: but is still worth it**: `docker volume prune -f` (anonymous only — plain prune does NOT touch named volumes like `openregister_db`; `-a` would) 20.3 GB + `docker image prune -a -f` 8.4 GB = 28.7 GB freed INSIDE `docker_data.vhdx`, which raises what a later compaction returns to ~85 GiB. I deliberately skipped `container prune`: 0.9 GB, and the stopped containers belong to other sessions' setups.

⚠️ **Windows 11 Home has no Hyper-V, so `Optimize-VHD` does not exist** (checked with `Get-Command`). Compaction is `diskpart` → `select vdisk file=...` → `compact vdisk`, with the owner stopped (Docker Desktop, or `wsl --shutdown` for ext4.vhdx — which ends every Claude session too). Potential: ~85 GiB (docker) + ~78 GiB (ext4 slack). Related: [[wsl-stale-bind-mount-kills-postgres]] (what to do when the containers come back exit 127).
**Same day, 11:15: the LIVE swap file is the other half.** C: fell 34 → 27 GiB in six minutes and looked like a runaway. Neither vhdx had grown (ext4 505.17, docker 103.65 GiB); the live VM's `%TEMP%\<GUID>\swap.vhdx` had gone 0.47 → 8.00 GiB since boot. It is capped by `swap=8GB` in `C:\Users\ruben\.wslconfig` (with `memory=24GB`), never shrinks while the VM lives, and is orphaned when the VM crashes. 🔑 So a fast C: drop is not necessarily a leak: measure the two vhdx files AND the live swap before hunting further. Budget 8 GiB per WSL boot on C:, plus 8 GiB per crash until the orphan is deleted. Lowering `swap=` halves both; it takes effect only after `wsl --shutdown`.

Addendum (c16bbb9a): early Oct 2026 C: had 13 GB free; the throwaway Nextcloud on :8090 ran with data on the Linux disk, no image pulls, and a stop rule below 10 GB on C:, because Docker had already died once when C: filled (WSL crashes on disk write errors when C: fills, 2026-10-05 17:42). Resume notes `~/memcap-work/lq-throwaway/RESUME.md`. On 2026-10-09, with Ruben's OK, 165 of 166 clones in `~/gate19-worktrees` and `~/fleet-work` were removed after backing up unpushed commits, stashes and uncommitted/untracked files to `~/memcap-work/cleanup-bundles/` (README explains restore, about 46 MB).

## 2026-10-28/29 run: / at 1.1 GB free
Scan of 949 clones as a `systemd-run --user` unit (the plain `find` over `$HOME` timed out at 5 min); dry run 326 PASS (85.5 GB). The classifier DENIED `delete.sh --execute` until Ruben approved the tier in AskUserQuestion; then it ran: 309 deleted, 17 kept by the at-delete re-check (16 had gained unpushed work, 1 a linked worktree). / went 1.1 → 62 GB free. C: separately: three stale WSL `swap.vhdx` files in `%TEMP%` (8.6 GB each, older than the last WSL restart) gave C: +24 GB. 🔑 The block-polling hook rejects `until … sleep` waits: watch the unit with Monitor on `journalctl --user -f -u <unit>` and match `Consumed|Failed`.

**2026-11-07 repeat:** ten parallel reviewer agents each made a full openregister clone (~1.2 GB incl. vendor) and kept it; `/` hit 87 MB free mid-run and a reviewer could not clone. Fix that held: reviewers clone `--filter=blob:none` and delete their own clone in the same brief (`~/sig-lanes/shared/closeout/REVIEW-BRIEF.md`). Never `du` over `~` to find the rest ([[parallel-du-over-home-crashed-wsl]]).

## 2026-11-30: Docker Desktop crashed at C: 100% (7.2 GB free)
Docker's socket answered 500, the docker CLI died with a bus error mid-pull, containers went to Exited (255). Measured: Ubuntu `ext4.vhdx` = 548 GB on C: with 423 GB used inside (~125 GB slack), `docker_data.vhdx` = 161 GB with ~100 GB used (~60 GB slack). Pruning Docker images or deleting Linux files would have given C: NOTHING. Two 8.6 GB crash swap files appeared in `AppData\Local\Temp`; the stale one was gone again by 13:30 (12 GB free), the remaining one belonged to the running WSL. Ruben chose to run `wsl-reclaim.ps1` himself that night. 🔑 Before any compaction: make sure agent branches are pushed, because the shutdown stops every session.

## 2026-12-02: Docker cleanup with Ruben's OK, C: at 5 GB
With Ruben's approval per group: removed 22 stale containers (demo-movie, livepass-dossiq2, livepass-launchpad, vng-demo, cmp-minio, conduction-eurooffice, hermiq-*, kvk-local) and the images only they used (old Euro-Office 9.3.7, OpenProject 17, XWiki LTS, Nextcloud 35.0.3, GreenMail 2.1.2, ...). Images went 36 to 20.7 GB, build cache 16.5 to 0.7 GB: about 31 GB freed INSIDE docker_data.vhdx, and C: stayed at 5.1 GB until compaction. Plain `docker rmi` (no -f) correctly refused images other stacks still use. Check the shared KvK build lock (`flock -n ~/kvk-demo/measure/measure.lock true`) before touching kvk stacks. Left: about 22 GB of unused volumes (approval needed), and the compaction itself (`wsl --shutdown` + `C:\Users\ruben\wsl-reclaim.ps1` as admin).
