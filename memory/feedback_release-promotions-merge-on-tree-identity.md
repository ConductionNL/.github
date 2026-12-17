---
name: release-promotions-merge-on-tree-identity
description: "A development→beta or beta→main release PR whose tree equals the CI-tested development tree is admin-merged at once, not after CI re-runs (Ruben 16 Oct 2026)"
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-16T12:37:11.555Z
  visibility: public
---

Ruben, 16 Oct 2026, on waiting 10-20 min per nextcloud-vue release step: "cant we test quality locally?". Yes: a release promotion carries a tree that every PR in it already passed (3 required checks per PR, plus a local full suite).

**Why:** CI on a release PR re-runs the same tree; each step cost a Quality Report wait for zero new information, two steps per release.

**How to apply:** before `gh pr merge <n> --merge --admin` on a promotion, check `git rev-parse origin/beta^{tree}` (or the head) equals `origin/development^{tree}` at a commit whose own PRs merged green; then merge without waiting, then watch npm for the publish. Feature PRs on nextcloud-vue still keep the ruleset's 3 required checks as the floor ([[local-verify-then-admin-merge]], merge queue `tools/ncvue-merge-queue.sh`). If the trees differ (a version-bump drift, see [[a-promotion-conflicts-until-the-merge-base-moves]]), look at the diff before merging. Compare the MERGE result, not the branch head: `git merge-tree --write-tree origin/main origin/beta` vs `origin/development^{tree}`. On nextcloud-vue (16 Oct) beta→main always differs by main-only `.github/workflows/deprecate.yml` + `retag.yml` (#1245-#1247, never on development): main's own files, not library code, safe.

**15 Nov 2026 (2.181.0):** release.yml has NO concurrency group, so merging beta→main 2 min after development→beta ran both Release runs in parallel. Both went green: beta published 2.56.0-beta.78, main 2.181.0, distinct tags, no notes clash. So there is no need to wait for the beta run before merging main. The whole promotion (dev→beta→main, both publishes) took 10 minutes. The registry answered "version not found" for several minutes after the log's `+ pkg@version` line ([[nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases]]).
