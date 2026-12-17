---
name: parity-not-green-is-the-merge-gate
description: "When the base branch is itself red, the merge question is whether a PR makes it worse — not whether the PR is green"
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-16T21:13:45.089Z
  hub: hub_gates-scope-and-baselines
  visibility: public
---

Most fleet apps are RED on `development`. A "all checks must pass" merge gate
therefore refuses **every** consolidating merge, including pure improvements, and
the backlog never drains.

The correct question for merging into a red base is not *is this PR green* but
**does this PR make the base worse**. Compare the PR's failing REQUIRED jobs
against `development`'s own failing set:

- **PARITY** — same set → safe. **IMPROVES** — strictly fewer → safe.
- **REGRESS** — fails a job the base PASSES → refuse.

Measured value on 2026-08-16: of 24 open PRs, this gate merged 12 and **refused 10
that would have made things worse** — portaliq#151 and doriath#247 each failed four
jobs their *currently-green* app passed, so blind consolidation would have reddened
two green apps. openconnector#1275 failed all six PHPUnit cells the base passes
(its own author predicted it: a constructor gained 2 required params across 6
construction sites and PHPUnit was never run against it).

**Preconditions the gate must enforce, or it lies:**
- the baseline run must be **completed** (see [[gh-cli-reports-absence-as-success]]);
- **count the required jobs present** — all-optional-and-skipped must not pass;
- distinguish **required** from by-design skips (`SBOM`, `Journeydoc`,
  `Features Extract`, `app:check-code` skip legitimately; a blanket
  skip-is-refusal blocks good PRs);
- the base must be `development` explicitly — several repos default to `main`.

**Positive-control every verdict path before trusting it.** Both the refusal paths
AND the pass path: a guard that only ever refuses is as useless as one that only
ever passes. Script: `/home/rubenlinde/fleet-parity-check.sh <repo> <pr>`.

Merge only via `--admin` into `development` (authorised; the human gate is
development → beta), never with `--delete-branch`, and **verify by re-reading PR
state** rather than trusting the merge command's own output.

See [[admin-merge-to-development-is-authorised]],
[[my-own-merge-guard-read-empty-as-pass]],
[[the-repo-default-branch-is-not-the-integration-branch]].
