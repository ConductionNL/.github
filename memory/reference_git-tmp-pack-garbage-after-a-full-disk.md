---
name: git-tmp-pack-garbage-after-a-full-disk
description: "After a full-disk event, clones hold zero-byte loose objects and all-zero remote refs, every fetch fails at index-pack and leaves a tmp_pack, and VS Code auto-fetch repeats it every 3 minutes until .git garbage outgrows the workspace (41 GB in 18 repos, 16 Oct 2026)."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

A full disk (ENOSPC) writes zero-byte files into `.git/objects/xx/` and 40-zero
remote-tracking refs. From then on every `git fetch` in that clone fails with
`object file ... is empty` / `fatal: fetch-pack: invalid index-pack output` and
leaves its download behind as `.git/objects/pack/tmp_pack_*`. VS Code's
`git.autofetch` (180 s, in every sub-repo it discovers under the opened folder,
461 git dirs under `~` on 16 Oct 2026) retries forever, so an idle clone grows
by one tmp_pack every 3 minutes.

Measured 16 Oct 2026: 18 repos, 19,924 tmp_pack files, 41 GB. One nextcloud-vue
clone had 4.85 GiB garbage against a 414 MiB real pack. `du` of the workspace
did not explain `df` because the garbage sits inside `.git`.

**Diagnose:** `git --git-dir=<g> count-objects -v | grep size-garbage` over every
`.git` found with a `find -xdev` that prunes `node_modules`, `vendor` and
`*/.git/*`. Confirm the cause with one manual `git fetch`.

**Repair, per repo, in this order:**
1. `find .git/objects -type f -empty -not -path '*/pack/*' -delete`
2. delete loose refs under `.git/refs/remotes` whose content is 40 zeros, plus
   their `.git/logs/refs/remotes/...` entry (`git for-each-ref` plus
   `git cat-file -e` finds any that survive in packed-refs)
3. `git fetch origin` (the remote re-sends the missing objects)
4. only after a green fetch: delete `.git/objects/pack/tmp_pack_*`
A tmp_pack younger than an hour may be a live fetch; leave it. A repo that is
another session's cwd stays untouched. `git gc --auto` may still say
`failed to run repack` right after the fetch; a plain `git gc` then succeeds.

**Result:** 21 GB → 68 GB free on `/` with no clone deleted. `npm cache clean
--force` and `rm -rf ~/.pdepend` gave the first 10 GB.

**Lasting fix (Ruben's call, Windows user settings):** set VS Code
`git.autoRepositoryDetection` to `"openEditors"` or `git.autofetch` to false,
because the auto-fetch is what hammers hundreds of idle clones.

Related: [[a-full-disk-stalls-agents-with-no-visible-error]] ·
[[c-drive-loss-is-wsl-vhdx-bloat]] · [[pdepend-cache-grows-to-tens-of-gigabytes]] ·
[[the-npm-cache-was-6-5-gb-of-the-full-disk]] · [[parallel-du-over-home-crashed-wsl]] ·
[[wsl-disk-cleanup-levers-2026-07]]

## Addendum 2026-12-12: a store that balloons to 181 packs, and a repack that refuses
The apps-extra openregister submodule store (`apps-extra/.git/modules/openregister`) grew from 1.5 GB to 59 GB in two days: 181 packs of ~570 MB, one every 10 to 15 minutes during work hours, 38.9 M objects in-pack against 12,565 remote-tracking branches (4,453 `cloud/*`, 2,131 `app-lane/*`). The lane sessions fetch this shared store from worktrees (one lives under `~/memcap-work/screens/round6/.../ctl/openregister`), and every fetch lands a near-complete pack. `git repack -a -d` collapsed it to 3 GB in two packs, 56 GB back.
Trap: the repack ran twice and reported exit 0 while doing nothing, because `tail` ate the exit code and the real error was `fatal: bad object refs/remotes/origin/app-lane/...`: two remote-tracking refs pointed at objects a full-disk fetch never wrote. `git for-each-ref` only warns "ignoring broken ref" and `git update-ref -d` cannot delete them either. Remove the loose ref file under `$G/refs/remotes/...` (or the packed-refs line) by hand, confirm `for-each-ref` prints no "broken" warning, then repack. Check `size-pack` and `packs:` in `git count-objects -vH` on every disk tick, not only `size-garbage`: 180 redundant packs show zero garbage.
