---
name: build-all-then-measure-and-review-once
description: "Ruben 19 Oct 2026: screens rounds build every board first, then ONE combined measurement on one integrated build, ONE code review of the whole change set and gates once; drop branches that worsen a board. Lanes stay ~10 grouped by shared files, not one agent per screen"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 19 Oct 2026, asked whether one sub-agent per screen, talking to each other, building everything first and reviewing once would be faster. He chose "build all first, then review", keeping about 10 lanes by area.

**Why:**
- Measuring was the bottleneck: one :8080 with one dossiq checkout, and every branch was built and measured on its own.
- Agents per screen would not help. They would all touch the same files (manifest.json, menu-layout, l10n), which multiplies conflicts, and they would add disk and memory pressure (the 16 Oct crash).

**How to apply:**
- Builders build and run only the diff-level checks; there is no per-branch LIVE measurement.
- When the round is built, the integrator merges all heads into one integration branch.
- LIVE builds it once and runs one absolute layout pass over all boards, naming the branch behind every board that got worse.
- The integrator drops those branches, then runs check:strict once and opens the PR.
- The coordinator does one code review over the whole diff, then admin-merges.
- Combined builds can silently drop a branch's changes, so check per-branch files after the merge ([[a-revert-on-one-branch-silently-drops-the-commit-from-another]]).

Related: [[styling-before-technical-verification]], [[build-first-live-check-per-app-later]], [[push-to-development-regularly]].
