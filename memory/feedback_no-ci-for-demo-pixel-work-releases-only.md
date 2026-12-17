---
name: no-ci-for-demo-pixel-work-releases-only
description: "Ruben 1 Dec 2026: the KvK/Zuiddrecht/La Frankendesk pixel lanes must not use GitHub Actions; CI is reserved for releases. Commits and squash merges carry [skip ci], no measure PRs, verify in the cloud box or locally"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 1 Dec 2026 ~14:00Z: "let's make sure we don't use ci/cd from this work but test everything locally or in the cloud tracks. We need the ci/cd for releases right now."

**Why:** the lanes had about half the org's Actions queue: draft "measure" PRs on kvk-demo/zuiddrecht/frankendesk to get Image runs with compdiff, plus PR checks on every lane branch. Releases were queued behind them. I cancelled 44 lane-caused runs (demo repos + pull_request runs on lane branches), leaving Release / Sync to Beta / Publish to npm and other people's runs alone.
**How to apply:** every lane commit and squash merge ends with `[skip ci]` (`gh pr merge --admin --squash --subject "... [skip ci]"`); no measure/build PRs, no workflow_dispatch, no reruns; verify with local tests/builds in the cloud box, and pixel-measure against a stack started in the box (PX's LOCAL-MEASURE.md on openregister `kvk-demo/state`). Pushes to the state branch trigger nothing (checked). Cancel only runs you can tie to the lanes' branches. Related: [[demo-differences-are-configuration]], [[local-verify-then-admin-merge]].
