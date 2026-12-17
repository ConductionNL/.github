---
name: an-in-place-deploy-from-a-branch-reverts-newer-live-files
description: "Copying 'the files my branch changes' into a shared demo container reverts files other lanes deployed after the branch was cut; take the file list from the branch's own commits and copy from merged development, never from a branch behind it"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

23 Nov 2026, thematiq on the livepass-launchpad stack (:8076): the lane listed its files with `git diff --name-only origin/development HEAD` while the branch was behind development. That list also held `css/workplace-apps/mail.css`, which the mail lane had changed and hot-deployed meanwhile, so the in-place copy put an OLDER mail sheet on the filmed demo. Caught only by comparing every copied file with merged development afterwards (md5 of the clone against the container); restored within minutes and logged in the launchpad ledger.

**Why:** a diff against a moving base lists the base's newer changes too, and an in-place copy has no merge: the last writer wins.
**How to apply:** list files with `git diff --name-only $(git merge-base origin/development HEAD) HEAD` (the branch's own changes), merge development into the branch before copying, and after the copy compare each file with the container (`docker exec cat ... | md5sum`). Keep the container's previous copies (hot.sh orig-<tag>/) so a revert is one `docker cp`.

Related: [[git-commit-takes-the-whole-index-not-your-paths]]
