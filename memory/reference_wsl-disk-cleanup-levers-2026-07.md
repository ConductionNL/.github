---
name: wsl-disk-cleanup-levers-2026-07
description: "Disk-cleanup levers for this box: Docker Desktop = SEPARATE VHDX (/dev/sde) so docker prunes don't help /dev/sdd; the real distro levers are ollama models, /tmp/claude-1000, git-lfs prune, gate19-worktrees (with the clean+pushed+idle test)"
metadata:
  node_type: memory
  type: reference
  originSessionId: c33236ae-3f5a-4d77-9f87-59fed40167c9
  modified: 2026-08-09T15:20:28.744Z
  hub: dev-environment
  visibility: public
---

⚠️ **2026-08-09 — I had this file and did not read it, and wasted a cleanup
cycle pruning Docker.** `docker image prune -af` reported **"16.8GB reclaimed"
and `df /` did not move by one byte.** Proof it's the wrong filesystem:
**`du -sh /var/lib/docker` = 16K** on this distro (the CLI talks to Docker
Desktop's daemon, and `docker info` reports the daemon's *own* root dir, which
is inside the Windows-side VHDX). 🔑 **Two numbers for one measurement means one
came through a channel that cannot see the thing you're measuring** — before
believing a reclaim, check `df` on the filesystem you actually care about.
⚠️ It also deleted `alpine`, which is the image the root-owned-residue recipe
below depends on — and `docker pull` was broken at the time, so that recipe
became unavailable.

**2026-08-09 repeat of lever 1 (the one that works): 9.5GB → 18GB free.**
108 of ~405 worktrees passed the safe test; **8.8GB**. The test correctly
protected both live session worktrees. 14 more were blocked by root-owned
container residue (`.phpunit.cache` owned by root, no passwordless sudo).

2026-07-27 cleanup: /dev/sdd 97%/9GB-free → 79%/51GB-free. What actually worked:

🔑 **Docker here is Docker Desktop — its storage is a SEPARATE VHDX (`/dev/sde`,
docker-desktop distro), NOT the Ubuntu distro's `/dev/sdd`.** `docker system
prune`/`builder prune`/volume deletion frees Docker's own disk (relevant for
the Postgres-PANIC-at-disk-0 risk; it was 36% after pruning) but does NOT
move `df /` in the distro. Check Docker's own fill with
`docker run --rm alpine df -h /`.

**Distro (/dev/sdd) levers, in freed order:**
1. **gate19-worktrees (~17GB freed, was 45GB total, 144 worktrees).** Safe
   removal test per worktree: idle ≥4 days AND `git status --porcelain`
   empty AND its OWN branch fully on a remote —
   `git log --oneline <branch> --not --remotes` empty. ⚠️ the naive
   `git log --branches --not --remotes` false-flags EVERYTHING as unpushed
   (scans all shared-repo local branches). 53/62 old worktrees passed;
   dirty/unpushed kept. Root-owned vendor/ files (written by containers over
   bind-mounts) block user rm — clean residue via
   `docker run --rm -v .../gate19-worktrees:/wt alpine rm -rf /wt/<dir>`.
   Afterwards `git worktree prune` in each parent repo (derive parent from
   the worktree's `.git` file gitdir line).
2. **Ollama models (11GB).** `ollama rm qwen3.5-optimized qwen3.5 qwen3:8b`
   — aligned with the hermiq-not-Ollama decision; kept
   `nomic-embed-text` (274MB) since OR vectorize may reference it.
3. **/tmp/claude-1000 (10.5GB).** Old session scratchpads; delete session
   dirs with NO file newer than 3 days (`find "$d" -type f -newermt '3 days
   ago' -print -quit`). Never blanket-rm: active parallel sessions live here.
4. **git lfs prune (4.5GB)** in the concurrentie-analyse module
   (`--verify-remote`) — the module accumulates old 400-600MB pgdump
   versions per weekly commit.

**Docker-side (VHDX) actions taken:** builder prune 11.1GB; 36 anonymous
dangling volumes + composer caches + `openregister_{exapp-,}ollama` +
`openregister_tgi-models` removed. ⚠️ `spectr-spike_spectr_spike_{db,nc}`
ARE dangling — a blanket `docker volume prune` WOULD delete them (memory
rule confirmed live). ~55 named project volumes (kiss/govapp/baserow/
directus/ocdemo/oc-fed*/nc_app_*) left untouched — no pressure there.
Windows-side: the VHDX keeps its high-water file size until compacted from
Windows (`Optimize-VHD`) — optional, cosmetic for the Windows host only.

Still available if needed later: ~/.npm cache 4.6GB, ~/.cache 3GB (contains
Playwright browsers — pool needs them), ~/.claude 3.5GB (transcripts+memory
— don't touch memory).

## 2026-08-16 re-run — the levers are mostly SPENT, and the test was broken

Yield this round: **~1.3GB** (1.9GB → 2.6GB free), not the 8-17GB of previous
rounds. What changed:

🔴🔥🔥🔥 **THE IDLE PREDICATE WAS BROKEN AND WOULD HAVE DELETED THE LIVE
SESSION** → [[find-is-bfs-newermt-silently-empty]]. `find` here is
`bfs`, which rejects `-newermt`; the error goes to stderr and the empty stdout
reads as "nothing recent". It reported **365 of 365** session dirs idle.
`-mtime -3` gives the real answer: **39**. The worktree test survived only
because it happened to use `-mtime`.

**Lever status on this box now:**
1. **gate19-worktrees — mostly unavailable.** 290 worktrees but only **10**
   passed the safe test: 127 were ACTIVE (<4 days), 49 DIRTY, 27 UNPUSHED.
   Yield 523MB. The box is far busier than in July.
   ⚠️ **73 dirs have NO `.git`** (2.2GB excl. `PRIVATE`) — leftovers whose git
   admin is gone, so they CANNOT be checked for unpushed work. Unverifiable ⇒
   do not delete; ask. ⚠️ `PRIVATE` (2.6GB) is a CONTAINER holding a live
   worktree (`PRIVATE/or-qd-final`), not a worktree — never remove it.
2. **Ollama — spent.** Down to 2.6GB total (qwen2.5:3b/0.5b + nomic-embed-text).
3. **/tmp/claude-1000 — small now.** 39 genuinely idle dirs = **125MB**.
4. **git lfs — not present.** No concurrentie-analyse checkout, no `.git/lfs`
   store >100MB anywhere.

✅ **NEW LEVER: stale Playwright browser builds (~640MB).**
`~/.cache/ms-playwright` accumulates one chromium + one headless-shell per
Playwright major. Check what is actually pinned before deleting:
`npx playwright install --dry-run chromium` prints the Install location
(portaliq @1.62.1 → `chromium-1234`), so the `-1223` pair was stale.
**Non-destructive** — Playwright re-downloads on demand. Verified e2e green
after removal.

⚠️ **node_modules in idle worktrees is NOT a lever here** — ~1MB each, so they
are not real installs.

⚠️ **The disk moves under you**: it went 4.3GB → 1.9GB free *during*
measurement from another workstream's build, then back to 2.6GB as deletions
landed. Measure `df` before AND after, and do not attribute the delta to your
own actions.

⚠️ `du -xm -d2` over `nextcloud-docker-dev` + `gate19-worktrees` **exceeds 600s**
and gets killed — size specific subtrees with short timeouts instead.
