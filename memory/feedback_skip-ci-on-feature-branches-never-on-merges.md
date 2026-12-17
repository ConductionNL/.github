---
name: skip-ci-on-feature-branches-never-on-merges
description: "Our lanes push feature branches with [skip ci] to keep the CI queue empty, but merges into development/main must NOT carry it and release runs must never be cancelled (Ruben, 23 Nov 2026)"
metadata:
  node_type: memory
  type: feedback
  hub: hub_ci-run-state
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-23T14:57:39.809Z
  visibility: public
---

Rule (Ruben, 23 Nov 2026): every commit our lanes push to a feature or PR branch carries `[skip ci]`; merges into
development, main or beta do NOT, because the Release workflow (semantic-release, npm, App Store, gh-pages) runs on
those pushes. Never cancel workflow runs in bulk.

**Why:** 20 cloud openregister fix lanes flooded GitHub Actions (275 queued + 239 running on openregister alone,
~20 workflows per PR push). Ruben approved cancelling the queued runs; the bulk cancel also hit queued Release runs
(openregister stable2.1 release 45174880573, nextcloud-vue/dossiq/launchpad/thematiq releases, gh-pages deploys) and
Ruben said "we should not cancel release run". Re-ran the newest cancelled release per repo (semantic-release on the
newest commit covers the older ones). A first version of the rule also put `[skip ci]` on merge commits, which would
have skipped every release.

**How to apply:** a bulk cancel must filter out workflows named Release / publish / deploy / pages and
workflow_dispatch runs, or better, never bulk-cancel. Put `[skip ci]` in lane briefs for branch pushes only.
Briefs: state branch *.md (CI line at the top), ~/sig-lanes/pixel/BRIEF.md.

Related: [[local-verify-then-admin-merge]]

**What it looks like on a PR (30 Nov 2026, openregister):** with `[skip ci]` in the head commit GitHub starts no `pull_request` workflow at all, so the required checks never report and the PR shows BLOCKED. Only CodeQL runs, because GitHub's built-in code scanning starts it. This is not a missing branch permission. Land it with an `--admin` PR merge on local green, or push a head commit without `[skip ci]`. openregister `main` (ruleset 26834230) also asks for 1 approval and approval of the last push.
