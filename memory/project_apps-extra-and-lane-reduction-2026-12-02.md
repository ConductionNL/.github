---
name: apps-extra-and-lane-reduction-2026-12-02
description: "On 2 Dec 2026 Ruben ordered apps-extra cut back to the apps in use and idle lane checkouts removed: 25 apps-extra clones and 328 lane checkouts were archived to GitHub under archive/2026-12-02/ and deleted; what stays, what could not be pushed and why, and the traps hit."
metadata:
  type: project
  node_type: memory
  hub: dev-environment
  visibility: public
---

**Order (Ruben, 2 Dec 2026):** apps-extra holds too many repositories; keep the apps actually being worked on, push the rest to GitHub and delete the local copies; same for worktrees and lane checkouts not used in the last 3 days.

**Decisions (AskUserQuestion, same day):** keep the clones mounted into running containers and those a live session has as cwd; push every local branch under `archive/2026-12-02/<branch>` (lanes: `archive/2026-12-02/<path-slug>/<branch>`); delete clean idle lane checkouts directly and archive-then-delete the ones with work; run now with a live-process guard before every delete.

**Done:** 25 apps-extra clones gone (all except the 14 mounted apps, tables, dq-caseflow and hydra, which holds the skills and diff-check script every session loads). Lane dirs: 192 + 136 checkouts deleted. Root went from 43 GB to 144 GB free. The tables-lanes checkouts stay: their origin is the upstream nextcloud/tables repo, so archive pushes are refused (each attempt takes ~15 min, so they were set aside).

**Could not be archived, still on disk (Ruben's call):** 3 woo-journey checkouts (round5/dossiq, round6/dossiq, round6/portaliq-steps) rejected by GitHub push protection because the uncommitted work contains secrets; 2 forks of third-party repos with no write access (nl-design-system/themes under sig-lanes/final-build, GPP-Woo/GPP-publicatiebank under memcap-work/woo-round1); 3 with no usable origin (sig-lanes/priv6-decidiq/trial points at a deleted local path, sig-lanes/doc2/webdeps at a deleted GitHub repo, sig-lanes/rw35/tmp/nofloor has none).

**Traps:** apps-extra clones are submodules, so the size lives in `apps-extra/.git/modules/<name>` and must go too (`git submodule deinit -f` first). Several trees had root-owned files from docker bind mounts (`.phpunit.cache`, `vendor/`), so `rm -rf` fails with permission denied; `docker run --rm -v <parent>:/p alpine rm -rf /p/<name>` with literal paths finishes them. hq-bump and hermiq share an origin, so a shared archive namespace collides: use a per-clone namespace. A branch literally named `heads/x` needs the full refname in the refspec. `ls-remote --exit-code` can time out under load and look like a failed push: the script must not stop a repo on the first verify failure. The session scratchpad is wiped by a reboot: keep such scripts and logs under a persistent dir. See [[wsl-root-recovery-levers-2026-11]] and [[the-session-scratchpad-is-shared-by-every-subagent]].

**Round 2 (Ruben, 3 Dec 2026, AskUserQuestion):** the same archive-then-delete rule now covers the 35 other work folders in the home directory (cgc, kvk-demo, or-lanes, lanes, arch-analysis, thematiq-*, baarn, lasuite-messages, deps-work, branching-work, tables-*, sigint, menu-design, oc-tranche*, review-check, oc-worktrees, fix-clones, wd-src, scholiq-goal, workspace-demo, phpcs-fix, conduction-theme, vng-archief, scope-work, portal-design, fd-design, screens-preview, ds-*), namespace `archive/2026-12-03`. The reap passes' own `~/disk-cleanup/entry-notes` tarballs are deleted when older than 14 days (714 files, 20 GB, went on 3 Dec). Stopped containers and named volumes: keep anything used in the last 14 days, remove older. Approved regenerables: truncate hydra/logs, remove the uv, Cypress, headless-Chrome, psalm and Kotlin caches, the bsn-film renders and the db-backups and memcap-work/backups dumps. Hibernation stays on. Not in scope: voice-lab (private), tables-lanes (upstream origin refuses pushes).

## Round 3 (2026-12-10): idle home checkouts, node_modules, pristine clones
Ruben's order "free up the disk space" after / fell from 217 GB free (5 Dec) to 39 GB (10 Dec): ~165 GB of new lane clones (sig-lanes 75 GB, cgc/lanes 59 GB, react19 37 GB, kvk-demo 23 GB). Decisions (AskUserQuestion): node_modules only in folders idle 3+ days; archive-then-delete cgc/lanes and 15 idle >1 GB home folders under `archive/2026-12-10/<slug>/<branch>`; delete the 4 GB :8080 dump of 7 Dec. Result: / 39 → 98 GB, C: 8.7 → 17 GB. Script: `~/disk-cleanup/archive-delete-v3.sh`, log `archive-2026-12-10.log` (persistent, not scratchpad).

Traps that cost a run:
- **`find` on this box is bfs**: `-newermt '3 days ago'` is an invalid timestamp, exit non-zero, empty stdout. A guard written as `[ -n "$(find ... -print -quit)" ] && continue` then silently passes, so node_modules were deleted in 17 folders without the idle check. Compute `SINCE=$(date -d '3 days ago' +%FT%T)` and pass ISO.
- **`tr -c 'A-Za-z0-9._-\n' '-'` yields an empty slug** (`._-\n` parses as a range). Use `sed 's#[^A-Za-z0-9._]#-#g'`; an empty slug made `archive/2026-12-10//wip` invalid and 23 wip commits failed.
- **Pristine clone rule**: ~100 of the "FAIL push" checkouts were read-only clones of other orgs' repos (open-zaak, objects-api, plugin-pdc-base) in cgc scan lanes. A checkout that is clean, has no commits outside its remote-tracking refs (`git log --branches --not --remotes`), and whose HEAD is contained in a remote branch needs no archive push: delete it. This turned 102 keeps into deletes.
- cgc/lanes/build2 (38 GB) stays: a rescan writes there today, so the 3-day rule keeps 115 checkouts. Kept also: snap, deps-work, oc-tranche3 (no git repos, cannot be archived), vng-archief/env and two fixture dirs (no origin), 6 wip-commit failures, 3 push failures.
