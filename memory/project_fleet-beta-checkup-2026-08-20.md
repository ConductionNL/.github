---
name: fleet-beta-checkup-2026-08-20
description: "2026-08-20 evening: all 18 core apps synced development→beta and beta-released to the app store for a fleet-wide checkup; four independent release blockers found, each of which the error message misattributed"
metadata:
  node_type: memory
  type: project
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T21:51:25.003Z
  hub: hub_programmes
  visibility: public
---

# Fleet → beta, 2026-08-20 (team decision: all 18 apps to beta overnight)

**Outcome: 18/18 merged to beta and 18/18 published a beta tag**, verified by
published tags rather than green ticks.

⚠️ **The dev→beta human gate was LIFTED for this by the team.** It is normally
Ruben's ([[admin-merge-to-development-is-authorised]]); do not assume it stays
lifted.

## The state beta was in

Every app's beta was **220–830 commits behind** development with an unmerged
`Sync to Beta` PR ([[sync-to-beta-opens-a-pr-it-does-not-merge]]). Ten merged
cleanly; eight conflicted.

**Resolution policy that worked:** for files development actively maintains,
development's version wins — that is what a release-channel sync means.
Beta-only files that do not conflict are preserved automatically.

- ⚠️ GitHub's `mergeable` field is LAZY: it said CONFLICTING on openregister
  where the local merge was clean (refs verified identical to remote).
- ⚠️ Beta's conflicts were mostly `.forgejo/` workflows DELETED on development
  by the Codeberg retirement and modified on beta by earlier dev-merge
  reverts. Accept the deletion.
- 🔑 **openregister's beta carried a whole FEATURE** (`#1439
  rbac-disable-public-inheritance`, 12 commits) not present as those commits
  on development — taking development's side looked like reverting shipped
  work. It was not: development had **grafted** it deliberately and evolved it
  further (72 refs / 6 files vs beta's 65), with the openspec change ARCHIVED
  there and still open on beta. **Check for a graft before assuming a revert.**

## Four release blockers — each misattributed by its own error message

| symptom | actual cause |
|---|---|
| `integrity:sign-app` → `base64_encode(false)` | per-repo `NEXTCLOUD_SIGNING_KEY`/`CERT` absent; phpseclib never loaded a key. **Correlation 16/16.** |
| `startup_failure`, zero jobs, no log | caller `permissions:` block is a **CEILING**; it granted `contents: write` but the callee declares `pull-requests: write` too. Apps with NO block are fine. |
| `npm ci`: "Missing: vite@8.2.2 from lock file" | npm 10 vs a repo requiring npm 11 → [[a-supply-chain-cooldown-makes-the-lockfile-lag-on-purpose]] |
| green release, nothing published | *not real* — `.[0]` on the releases list surfaced 2024 DRAFTS |

⚠️ **openconnector's LEGACY `Beta Release` workflow kept publishing**, so the
repo looked healthy while its converged workflow had never once started.

## Defect I introduced and fixed

[[a-file-level-merge-check-misses-content-loss]] — openregister #2640.

## Follow-ups left open

- **decidesk: 117 files of php-cs-fixer drift.** Ungated — `cs:check` appears
  in NO workflow — so it is cosmetic; deliberately not swept the night before
  a checkup.
- **`BoardEvaluation.read: authenticated`** left as-is deliberately: its
  aggregate is suppressed below a respondent threshold and its participant-id
  arrays carry no link to response content. The schema that actually needed
  closing was `EvaluationResponse`, which had no block at all (decidesk #781).
