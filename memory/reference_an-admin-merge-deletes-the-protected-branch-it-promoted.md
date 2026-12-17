---
name: an-admin-merge-deletes-the-protected-branch-it-promoted
description: "delete_branch_on_merge plus an --admin merge removed opencatalogi's protected `beta` branch — the promotion model uses long-lived branches as PR heads, so auto-delete eats a release branch"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-30T12:04:09.921Z
  hub: hub_release-and-branch-protection
  visibility: public
---

2026-08-30. Merging `beta → main` on opencatalogi (a stable release) **deleted
the `beta` branch**. Nothing in the merge command asked for that: no
`--delete-branch` was passed.

    gh pr merge 1238 --repo ConductionNL/opencatalogi --merge --admin
    -> merged, and refs/heads/beta was gone

**Two settings combine to do it.**

1. `delete_branch_on_merge: true` on the repository — GitHub removes the HEAD
   branch of any merged pull request. That is sane for `feature/*`. It is
   wrong for this fleet, whose promotions use LONG-LIVED branches as heads:
   `development → beta` and `beta → main`.
2. The `Beta Branch Protection` ruleset carries a `deletion` rule that should
   have refused it — but its only bypass actor is **OrganizationAdmin**, and
   `--admin` merges as exactly that. Bypassing the review requirement bypassed
   the deletion protection in the same breath.

🔑 **`--admin` is not a narrow override of the review rule.** It bypasses the
whole ruleset, `deletion` and `non_fast_forward` included.

## Detecting and repairing

The tell is a `compare` API call returning **404 "Not Found"** where it had
returned a number — a missing branch, not a zero difference. Never read a
failed comparison as "in sync".

Restore from the merged pull request's head, which is the exact tip that was
promoted:

    SHA=$(gh pr view <pr> --json headRefOid --jq .headRefOid)
    gh api -X POST repos/{r}/git/refs -f ref=refs/heads/beta -f sha="$SHA"

## The fix

    gh api -X PATCH repos/{r} -F delete_branch_on_merge=false

Measured across the fleet: **9 of 21 repos had it true** (openregister,
opencatalogi, filinq, thematiq, stackiq, larpinq, zaakafhandelapp, dossiq,
pipelinq), so every one of them would have lost `beta` on its stable release —
and `development` on its next promotion into beta, by the same mechanism.
Turned off on all nine before continuing.

⚠️ Not every such merge triggers it: thematiq and portaliq had the same
setting and their `beta` survived the same operation, so a single successful
promotion is NOT evidence the hazard is absent. Check the branch after every
promotion, or remove the setting.

Related: [[a-ruleset-review-requirement-is-invisible-to-the-protection-api]],
[[converging-development-beta-and-main]].
