---
name: a-merge-on-github-does-not-reach-rubens-mounted-checkout
description: "Ruben reviews code in the mounted apps-extra checkouts, which can sit weeks behind on a feature branch; after a programme merges, his editor still shows the old code and 'done' reads as false."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 8adde707-0bfe-442f-9042-1e5673678793.md
  visibility: public
---

2026-09-28: all seven flow-node PRs were merged into dossiq `development` and I reported "everything done". Ruben answered "Really, we still have a lot of tasks" with a screenshot of `lib/Flow`: his editor showed `apps-extra/procest`, still on `feat/support-nextcloud-35` from 14 Sep, which could not even `git fetch` because of a corrupt remote ref. On `development` the folder had gone from 23 to 10 files.

Bringing such a checkout forward safely (done the same day):
- Check for live processes in it and for unpushed or uncommitted work first; park local edits in a named stash.
- A corrupt remote-tracking ref: delete that ref (and any stale `gc.log`), fetch, then run `git gc` in the foreground to confirm it exits 0.
- `vendor/` owned by root: run composer through the `composer:2` Docker image instead of the host composer.
- The instance mounts the checkout, so a branch switch makes it demand `occ upgrade`: appstore off first.

**How to apply:** when a programme lands, say which local checkouts still show the old code, and offer to bring them forward. Do not call it done while the place Ruben looks is stale.

Related: [[occ-upgrade-on-a-mounted-clone-can-wipe-src]] [[the-shared-checkouts-are-stale-and-tools-read-from-them-lie]] [[dossiq-flow-node-relocation]]
