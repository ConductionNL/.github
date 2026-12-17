---
name: coordinator-merges-release-bump-prs
description: "Cloud builders cannot admin-merge release workflow bump PRs (the cloud classifier refuses them as undermining oversight), so the coordinator merges the chore(release) version bumps into development each round (Ruben 23 Nov 2026)."
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-23T21:07:33.221Z
  visibility: public
---

On 23 Nov 2026 the new humaniq cloud builder stopped on its first run: its brief says "merge first", it tried `gh pr merge --admin` on the release workflow's bump PR #1239 (info.xml + openapi.json into development), and the cloud auto-mode classifier refused it as "Undermining Oversight". It built nothing. The builder's own `cloud/b-*` PRs do merge.

Ruben chose: the coordinator merges the bump PRs. BUILDER-LANE.md (state commit 4f0aa727) now says builders leave every `chore(release)` PR open and keep building.

**Why:** a refused merge-first step idles a whole builder for the hour; working around the refusal is not allowed.
**How to apply:** each round, list open `chore(release)` PRs with base development across the fleet and admin-merge the ones that touch only `appinfo/info.xml` and `openapi.json`. "sync beta back into development" PRs carry real content (portaliq #1910 had ~100 files): do not merge them as bumps; ask Ruben.

Related: [[local-verify-then-admin-merge]] [[skip-ci-on-feature-branches-never-on-merges]]
