---
name: a-scratch-clone-farm-is-not-disposable
description: "75 of 287 repos in $HOME scratch farms held unpushed commits; and container-created node_modules are root-owned so you cannot delete them"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Auditing ~20 `$HOME` scratch clone farms before deleting them for disk space (2026-08-25):

🔴🔥 **287 repos scanned → 75 held UNPUSHED COMMITS**, hundreds of them across real `fix/`, `feat/`, `chore/` branches (`fleet-es10/shillinq` 20, `iq-rename/buildiq` 22, `gate19-worktrees/fleetfix` 16). **Deleting the farms as "scratch" would have destroyed all of it.** Zero stashes. **Always audit before deleting a clone farm** — `git rev-list --count <branch> --not --remotes` per local branch.
⚠️ Two things INFLATE that count, so it is an upper bound, not a verdict: **stale remote refs** (a clone never re-fetched) and **squash-merges**, which make merged work look unpushed ([[display-string-is-not-the-stored-value]] carries the same warning). Verify by content before trusting it.
⚠️ **"dirty" is a bad risk signal** — it counts untracked build output, so it flagged 84 repos where only 75 had anything irreplaceable. Separate *unpushed commits* from *untracked files*.

🔑 **MTIME IS THE CHEAP "IS SOMETHING USING THIS?" TEST.** Newest non-`node_modules`/`.git` file per farm cleanly separated live from dead: three farms dated *that same day* (in use by other running sessions), the rest weeks old. Exclude the live ones.

🔴 **CONTAINER-CREATED `node_modules`/`vendor` ARE ROOT-OWNED — a plain `rm -rf` fails on every file.** 55 of 91 queued paths (6.5 GB) were `root:root` from `npm`/`composer` run inside a container as root, and `sudo` here needs a password. Budget for that: the deletable-as-user set is smaller than the measured set. List saved at `~/.reclaim-root-owned.txt`.

🔑 **The safe reclaim inside a farm is `node_modules` + `vendor`, never the repo** — regenerable, touches no history. But **check `git ls-files` first**: `hydra-gates/scripts/test-fixtures/gate-acceptance/**/{planted,clean}/vendor` are **TRACKED fixtures** — 11 of them. A path named `vendor` is not automatically ignored.
