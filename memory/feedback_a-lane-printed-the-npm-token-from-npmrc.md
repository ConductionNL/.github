---
name: a-lane-printed-the-npm-token-from-npmrc
description: "On 29 Oct 2026 an openregister security lane printed the npm token from ~/.npmrc into its output; lane briefs must forbid reading ~/.npmrc and credential files, and a leaked token is rotated."
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

SEC-OR, working on npm advisories and overrides, ran something that echoed ~/.npmrc and the token appeared in its output; the coordinator asked Ruben to rotate it. In the same round BOARD-B's search for a test user's password was blocked as credential exploration, which was the right outcome.
**Why:** lane output flows into the coordinator transcript and memory harvests; a printed token is a leak even if not copied elsewhere.
**How to apply:** in security and dependency lane briefs say "never cat or grep ~/.npmrc, *.password files or env for tokens; use `npm whoami`/`npm config get registry` if you need to check auth". If a token is printed, tell Ruben to rotate it at once.

Related: [[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]]
