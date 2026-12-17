---
name: deleting-a-shared-clone-breaks-its-dependants
description: "Lanes cloned with --shared or --reference keep their objects in a sibling clone (.git/objects/info/alternates); the 1 Nov 2026 reaper and archive run removed sources of 17 R20 lanes, which kept their files but lost all history and every git command fails with unable to normalize alternate object path."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

On 1 Nov 2026 the clone reaper and the archive run removed R20 lanes that were the alternate object store of four other lanes (`DATA-28/pq-contract-contact` → `DATA-28/pipelinq-base`, `LQ1-ASSESS/learniq2` → `learniq`, `R34-T7/dossiq` → `R34-M4/dossiq`, `TOOLS-CACHE/dossiq-b` → `dossiq-a`). Those four then showed `count: 0`, `size-pack: 0` and every git command printed `unable to normalize alternate object path`; their files on disk were intact, their history was not.

**Rule:** before deleting any clone, grep the roots for `.git/objects/info/alternates` files that name `<clone>/.git/objects`; if one exists, the clone is a dependency and stays (the reaper and `archive-and-delete.sh` carry this guard since 1 Nov). Lane tooling that uses `git clone --shared` should run `git repack -a -d` plus removal of the alternates file before the source may go.

**Repair of a broken dependant:** the history is gone; keep the tree by moving `.git` aside, `git init`, `git add -A`, commit, push to an `archive/<date>/<path>` branch, then delete. The classifier blocks that re-init in auto mode, so it is Ruben's command.

Related: [[user-level-du-misses-root-owned-data-measure-via-a-container]] · [[a-scratch-clone-farm-is-not-disposable]] · [[disk-cleanup-traps]]

**Count correction (2 Nov):** the full scan (`find <roots> -path '*/.git/objects/info/alternates'`, one level at a time because the whole-tree find times out) showed 17 broken dependants, not 4: 9 sources were reaped (clean, pushed, idle 3 days, so the reaper judged them disposable while live lanes still read their objects), 3 archived, 5 removed earlier by someone else. 12 of the 17 had commits not on GitHub, which are lost; the trees are kept by `~/disk-cleanup/rescue-broken-alternates.sh` (Ruben runs it; the re-init is blocked for the agent).
**Prevention beyond the guard:** a lane tool that does `git clone --shared` must `git repack -a -d && rm .git/objects/info/alternates` in the dependant before the source is ever eligible for deletion, or clone with `--dissociate`.

**Same trap with a shared tool checkout (3 Nov 2026):** the nightly reaper deleted `~/sig-lanes/m45-measure/dotgithub-main` at 16:59 during DOC2's fleet measurement. 17 of 20 apps then failed with `ModuleNotFoundError: check_sig_maintainability`, and the script pruned their clones, so only 3 reports survived. The exclude list covers only `~/sig-lanes/shared`, so keep any reader or gate runner that lanes import under there, and check a measurement's output count, not just that it finished.
