---
name: a-reusable-workflows-check-context-is-prefixed-by-the-caller
description: "A required status check naming a reusable workflow's job must use the caller's \"<job-id> / <job name>\" form; the bare job name matches nothing and wedges every PR on \"Expected — waiting for status\""
metadata:
  node_type: memory
  type: reference
  originSessionId: 80d88ba7-0991-4ca5-968d-f77a146e7621
  modified: 2026-09-01T20:11:06.239Z
  hub: hub_ci-run-state
  visibility: public
---

**2026-09-01.** `~/reenable-actions-2026-09-01.sh` (written 08-24, to be run today) appends a `required_status_checks` rule to hydra's `Development Branch Protection` ruleset (id 14128349) naming the context:

```json
"required_status_checks": [{"context": "Quality Report"}]
```

**That string matches nothing.** The job lives in the reusable `ConductionNL/.github/.github/workflows/quality.yml` as `report:` with `name: "Quality Report"`, and the fleet's callers invoke that workflow under the job id `quality:`. GitHub composes a called workflow's check context as **`<caller job id> / <called job name>`**, so what is actually emitted is:

```
quality / Quality Report
```

A required context that nothing emits does not fail — it never arrives, so every PR sits on *"Expected — waiting for status"* forever. The script's own footer warned to verify the name against a real run; the value it shipped was the one the warning was about.

🔑 **Confirm a required context against an emitted check-run name, never against the job's `name:` in the workflow file.**

```bash
gh api /repos/{o}/{r}/commits/{branch}/check-runs --jq '.check_runs[].name'
gh run view <id> --json jobs --jq '.jobs[].name'   # a run that used the workflow
```

Two corroborations, both independent of my reading:
- `quality.yml`'s own comment on the `report:` job records that the `Main`/`Beta Branch Protection` rulesets **across all 25 fleet repos** require exactly `branch-protection / check-branch` and **`quality / Quality Report`**.
- hydra's last Code Quality run before the disable (32701626967) lists its jobs as `quality / Quality Report`, `quality / PHPUnit …`, etc. — every one carries the `quality / ` prefix.

⚠️ **Requiring this job is safe from deadlock, and that is a property worth checking before requiring any aggregator**: `report:` is declared `if: always()` with `needs:` on all 21 verdict-producing jobs, so it always produces a verdict even when upstream legs fail or skip. An aggregator WITHOUT `if: always()` would never report when a needed job is skipped, and requiring it would wedge exactly the PRs that skipped a leg.

Status at time of writing: hydra's four workflows and market-intelligence's weekly sync were already back to `active` (steps 1 and 2 of the script were done by someone else). The ruleset still carries only `deletion`, `non_fast_forward`, `pull_request` — **step 3 was never applied**, so hydra `development` can still be merged unverified. The script on disk has been corrected to the prefixed context; applying it is a branch-protection write and was left to Ruben.

Related: [[hub_ci-lies]], [[org-rulesets]], [[a-ruleset-review-requirement-is-invisible-to-the-protection-api]], [[public-repo-actions-minutes-are-free]]
