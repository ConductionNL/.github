---
name: claim-work-when-handing-it-out-because-existence-checks-miss-in-flight-work
description: "Open-PR and branch checks only see work already pushed, so all four duplicate builds of 18 Sep 2026 were work in flight; the coordinator writes a claim line in a register before the lane starts"
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- `gh pr list --search <slug>` reads titles, and our PR titles are prose; a wip branch with no PR is invisible. `--head feat/<slug>` and `ls-remote` see only pushed work.
- Fix: a claims register (`~/memcap-work/claims.md`) that only the coordinator writes, from evidence, BEFORE the lane starts. Lanes repeat `git log origin/<integration> --oneline -10` right before opening the PR.
- Six times the coordinator said "claimed" in a message without writing the line; lanes correctly refused: the file is the control, a message about it is not.
- 19 Sep: claims must use the same units. One claim named a change, the other four files, and dossiq#2994 duplicated #2990. Claim the change AND the surfaces it touches.
- Re-measure a ledger against the repo before claiming: integriq and portaliq ledgers overstated unbuilt work by about half.

**Why:** each duplicate cost a lane about an hour.
**How to apply:** write the claim line before sending the brief; a lane reports a stale claim rather than editing it.

Related: [[a-second-lane-on-the-same-repo-must-read-the-first-lanes-state-before-building]], [[check-for-a-parallel-fix-before-building-one]]
