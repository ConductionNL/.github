---
name: daily-release-window-replaces-no-ci
description: "Ruben 7 Dec 2026: the fleet stays [skip ci], except one daily release window with one CI-running push per app that needs a release"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Since 2 Dec 2026 every lane commit and merge carried [skip ci] (NO CI AT ALL). On 7 Dec 2026 Ruben approved a **daily release window**: once a day the laptop coordinator does one CI-running push per app that needs a release (merge a queued PR, or an empty `chore(release): release window` commit, WITHOUT [skip ci]). Everything else stays [skip ci]. Lanes ask with `RELEASE WINDOW <repo> <why>` on the state branch.

**Why:** about 16 tasks could never close under no-CI: openregister publishes `-dev` only on a CI-running push to main (the #13584 security fix sat unreleased), decidiq's wcag-audit-report only runs on main, and "one release later" removals never got their release.

**How to apply:** do not add CI runs outside the window; do not treat a [skip ci] merge as released. First window: openregister#13832 and decidiq#2770 (7 Dec).

Related: [[local-verify-then-admin-merge]]
