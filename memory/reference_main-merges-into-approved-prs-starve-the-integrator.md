---
name: main-merges-into-approved-prs-starve-the-integrator
description: "OpenRegister fix lanes merging main into PRs gave every PR a new head, voiding its APPROVE; on 24 Nov 2026 114 of 162 open PRs sat at REVERIFY and the integrator found 1 candidate in 3 hours."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

The OpenRegister integrator only lands a PR with an APPROVE verdict at its current head. The cloud fix lanes merged origin/main into PRs routinely, which changed each head and turned its verdict into REVERIFY. By 24 Nov 2026 07:30Z there were 162 open non-draft PRs: 39 APPROVE, 8 BLOCK and 114 REVERIFY. The integrator selected 1 candidate in 3 hours and merged nothing, while every lane looked busy.

**Fix (state brief e29c2696):**
- Fix lanes may merge main into a PR only when it conflicts or is red against main, never into an approved PR that merges cleanly.
- Reviewers fast-path a REVERIFY whose PR-side diff is unchanged since the earlier APPROVE: approve it again at the new head without a full review.

**How to apply:** when merges stall but lanes look busy, count verdicts at the current heads (APPROVE / BLOCK / REVERIFY) before adding lanes. Busy lanes can be churning each other's work.

Related: [[hub_agent-orchestration]] [[the-instrument-answers-about-something-adjacent]]

**Update 24 Nov 2026 ~09:20 CET, the bigger cause:** the cloud integrator's `integrate.sh select` only listed PRs whose branch started with `cloud/`. ~150 of 169 open openregister PRs (build/, perf/, fix/, dependabot/, all approved at head and MERGEABLE) were invisible to it, so it found "1 candidate" for 4+ hours while every lane looked busy. Fixed on the state branch (dbe60c37c6e): select by author (rubenvdlinde or dependabot[bot]) on any branch, minus drafts, the never-land list and mail-mime-parser bumps. A running integrator keeps its startup copy of `bin/`, so a select fix only takes effect in a NEW run: release `leases/integrator.lease` and fire the routine.
**How to apply:** when a merge lane reports few candidates, compare its candidate count with the number of PRs approved at their head; a filter that excludes most of them is the first suspect, before churn.
