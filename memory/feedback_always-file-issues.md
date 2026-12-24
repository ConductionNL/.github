---
name: always-file-issues
description: Whenever a plan punts work to a "future PR" or a separate scope, open a tracking GitHub issue at the time of planning, not later.
originSessionId: d10d1204-8b53-44fb-8ff9-a14d0ff5aeb1
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
When a plan defers part of the work ("future PR", "separate scope", "phase 2"), file a GitHub issue in the relevant repo as part of the same turn.

**Why:** The user explicitly asked for this on 2026-05-10 ("always make an issue for future work") after I described phase-2 GraphQL aggregations as "out of scope for this round" without filing anything. Without an issue, deferred work is invisible the next time another agent (or the user) plans.

**How to apply:**
- Anytime I write "future PR", "separate scope", "phase 2", "next round", "out of scope for now" — open a `gh issue create` against the right repo before considering the plan finished.
- Issue body: brief context, what's deferred, why it was deferred (dep / scope), and the trigger condition for picking it up.
- Title format: `<scope>: <imperative summary>` matching the repo's convention.
- Mention the issue number in the originating PR description.

**6 Nov 2026 repeat:** I parked the missing dossiq retention report as backlog item 41 only. Ruben: "We should make an issue for the retention report doh". A line in a local backlog file (R20/SCREENS-BACKLOG.md) does not count as tracking; open the GitHub issue (here dossiq#5279) and link it from the backlog line.
