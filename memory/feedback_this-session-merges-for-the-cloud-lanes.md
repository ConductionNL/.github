---
name: this-session-merges-for-the-cloud-lanes
description: "Cloud lanes (RemoteTrigger routines) cannot merge: the auto-mode check refuses it and GraphQL is unavailable there; Ruben 30 Nov: a local session merges their requested PRs for now"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 30 Nov 2026 ~14:30Z: "cloud lanes should have permission to merge", then "you merge for now".

**Why:** cloud routine runs refuse `gh pr merge` ("merge refused by this session's permission check"), and GitHub GraphQL is not available in the cloud environment, so `gh pr list/create/merge/view` fail there (use `gh api` REST). Routine configs have undocumented `auto_mode_allow`/`auto_mode_environment` fields. The documented fix is an `autoMode` block (allow/environment prose rules) in settings, but cloud runs likely don't read the user's ~/.claude/settings.json; org-managed settings are unconfirmed for cloud tasks. Ruben decides that.
**How to apply:** read merge requests from COORDINATOR-QUEUE.md on ConductionNL/openregister branch `sig-pipeline/state`. The file is >1 MB, so fetch it with `gh api -H "Accept: application/vnd.github.raw" .../contents/COORDINATOR-QUEUE.md?ref=sig-pipeline/state`, never through the sig session's checkout. Merge only explicitly requested, MERGEABLE PRs, on development with `gh pr merge --squash --admin --match-head-commit <FULL 40-char sha>` (8 chars fails) after checking the head matches the sha the lane reported. Cloud PRs show BLOCKED with no checks because lanes push `[skip ci]`. Never --admin on main (nextcloud-vue): wait for green checks. Leave openregister "for the OR integrator" PRs unless Ruben says otherwise. No launchpad merges at :45-:59 UTC (release window). Report merged/skipped to the sig session. First sweep 30 Nov 14:35Z: 10 merged.
