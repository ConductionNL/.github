---
name: a-ruleset-review-requirement-is-invisible-to-the-protection-api
description: "A repo RULESET requiring an approving review does not appear in /branches/{b}/protection, which reports reviews as none — so a green auto-merge PR blocks forever with no visible cause."
metadata:
  node_type: memory
  type: reference
  originSessionId: 95367076-de5f-4bc9-bc7a-2bd5c2b85bb7
  modified: 2026-08-29T21:38:54.245Z
  hub: hub_release-and-branch-protection
  visibility: public
---

🔴🔥 **A REVIEW REQUIREMENT SET BY A *RULESET* IS INVISIBLE TO THE BRANCH-PROTECTION API.**

Measured 2026-08-27 across all 10 fleet repos in play (nextcloud-vue, launchpad,
opencatalogi, dossiq, pipelinq, decidiq, stackiq, portaliq, openregister, humaniq):

- `gh api repos/<r>/branches/development/protection` → `required_pull_request_reviews: null`
  (i.e. "no review required"), or a 404 "Branch not protected".
- `gh api repos/<r>/rulesets` → **"Development Branch Protection", enforcement active,
  `required_approving_review_count: 1`** on `refs/heads/development`.
  Only bypass actor: `OrganizationAdmin`.

**This produced the entire 48-PR release backlog** (59% of 81 open PRs; 8 on opencatalogi,
5 on pipelinq). The release workflow opens a version-bump PR, arms `gh pr merge --auto`,
41 checks go SUCCESS — and it blocks forever on `reviewDecision: REVIEW_REQUIRED`, because
nothing reviews a bot's PR. Each release adds one more. Once the first sticks, later bump
branches rewrite the same `appinfo/info.xml` line and go CONFLICTING/DIRTY against each
other — and a conflicted PR runs no CI, so its auto-merge can never fire either. Cascade.

🔑 **`mergeable: MERGEABLE` + `mergeStateStatus: BLOCKED` + every check SUCCESS = read
`reviewDecision`, not the checks.** The checks are a red herring; I chased a
"required check that never ran" first and it was wrong.

🔑 **Never conclude "no review required" from the protection endpoint.** Query
`repos/{r}/rulesets` and each ruleset's `.rules[]|select(.type=="pull_request")`.
The two APIs describe the same branch and disagree.

## 🔑 THERE IS NO SINGLE ENDPOINT. You must read TWO and union them.

⚠️ I first wrote here that `GET /repos/{o}/{r}/rules/branches/{b}` "misses nothing". **That
is false**, and I caught it only by testing a branch whose classic protection I already knew:
`dossiq` `main` requires `PHP Quality`, `Frontend Quality`, `Branch Policy Check` via classic
protection, and `/rules/branches/main` answers **`NO RULES`**. The rules endpoint reports
RULESET rules only. Same on openregister `development`: classic requires `Conflict markers and
PHP syntax`, the rules endpoint lists only deletion/non_fast_forward/pull_request.

| endpoint | sees | misses |
|---|---|---|
| `/branches/{b}/protection` | classic protection | every ruleset — a ruleset-governed branch 404s and reads as UNPROTECTED |
| `/rules/branches/{b}` | ruleset rules, **org-level included, without `admin:org`** | classic protection entirely — answers `NO RULES` over 3 required checks |
| `/rulesets` | repo rulesets | classic protection, and org rulesets without `admin:org` |

**A branch is unprotected only when BOTH of the first two come back empty.** Either one alone
produces a confident wrong answer, in opposite directions.

Measured 2026-08-29 on the 21 core apps, this flipped a conclusion: `/branches/beta/protection`
404s on 17 of 21 repos, which reads as "beta is unprotected fleet-wide". It is not. An active
`Beta Branch Protection` ruleset on every repo enforces `deletion`, `non_fast_forward`,
`pull_request` and `required_status_checks` (`branch-protection / check-branch`,
`quality / Quality Report`). Reporting beta as unprotected from the protection API alone would
have been a false alarm on 17 repos.

The same read showed the real gap, which the other instruments hid: **`main` returns NO RULES
APPLY** — no classic protection and no ruleset, org-level included.

Related: [[the-release-loop-opens-prs-nobody-merges]] — the release-loop shape,
whose *fix* (auto-merge, landed 2026-08-24) was correctly applied and still could not work
because of this. [[gh-pr-checks-says-settled-before-a-workflow-registers]].
[[a-conflicted-pr-silently-gets-no-ci]] is the cascade mechanism.
