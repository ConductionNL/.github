---
name: ui-rounds-merge-on-local-green-and-pixel-diff
description: "Ruben 10 Oct 2026 for the screens/board-look round: verify locally (lint, touched tests, build, pixel diff vs the board) and admin-merge on local green without waiting for CI; CI reds that show up later are fixed in the next PR"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-10T15:23:37.937Z
  hub: hub_git-safety
  visibility: public
---

On 10 Oct 2026 Ruben said: "if we are waiting for github we cant we just test locally, also your job is ui foccused so you could just locally look with playwright and compare until pixel perfect". When the auto-mode classifier then blocked my lane message as "CI Bypass", I asked him explicitly (AskUserQuestion) and he chose: **admin-merge app and library PRs on local green, and fix any CI red that appears afterwards in the next PR.**

**Why:** in the board-look round every PR waited about 30 minutes for CI and every lane ran full test suites before each push; nine heavy jobs queued on the shared lock and the machine crashed four times. The work is UI, so the measure that matters is the screen against the board, not a full suite per iteration.

**How to apply:** for screens/board-look work, local green = eslint/stylelint/prettier on changed files + the unit tests of what was touched + one build + the pixel diff (`~/memcap-work/screens/round6/tools/screens-diff.mjs`, board vs live per region). No local full suites; CI runs them and its reds go into the next PR. State this decision (with its date) in the lane brief and in the merge message, because the classifier will otherwise read the merge as a CI bypass. It does not extend to other programmes, to major versions ([[a-major-version-needs-the-users-explicit-permission]]) or to `_rbac`/security changes ([[grep-a-public-path-pr-for-rbac-false-writes-before-merging]]). Related: [[styling-before-technical-verification]], [[push-to-development-regularly]], [[the-drawn-boards-are-the-ui-canon]].

**Sequel (11 Oct):** a too-narrow local green broke app development three times in one day (dossiq #3720 base-manifest spec, portaliq #1479 six placement specs, pipelinq #2409 two specs whose nextcloud-vue mocks lacked the new components); another session's merge train found the first. Touched + manifest-reading specs are not enough for apps: local green for an APP PR includes the FULL app unit suite (a few minutes). The full-suite exemption holds only for nextcloud-vue (13k tests, its 3 required checks gate it anyway).
