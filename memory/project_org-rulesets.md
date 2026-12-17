---
name: org-rulesets
description: "ConductionNL org rulesets — and the MEASURED state: development requires NO status check at all, which the intended config below does not say"
metadata:
  node_type: memory
  type: project
  originSessionId: a9bec95b-5691-4646-9d44-f61b6f99690a
  modified: 2026-08-28T07:57:44.228Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Organization-wide branch protection rulesets are configured at the ConductionNL GitHub org level (not per-repo).

**Excluded repos:** `.github`, `UptimeRobot_reconciler`, `cluster-infra`, `OpenAnonymiser_light`, `OpenAnonymiser`, `KeyCloak`, `toolchain`, `Nextcloud-base`

**Why:** Per-repo rulesets were inconsistent (0-2 reviews, different required checks). Org-wide ensures uniform enforcement.

## 🔴 MEASURED 2026-08-28 — the deployed state is NOT the intended one below

The "How to apply" block is the *intent*. What is actually deployed, read from
`GET /repos/{repo}/rules/branches/{branch}` — the endpoint that returns
**effective** rules including org-inherited ones:

| branch | deployed rules | required status checks |
|---|---|---|
| `development` | deletion, non_fast_forward, pull_request (all `source=Organization`) | 🔴 **ZERO** |
| `beta` | + required_status_checks (`source=Organization`) | `branch-protection / check-branch`, `quality / Quality Report` |
| `main` | + required_status_checks (`source=Repository`) | `Frontend Quality` |

**So on `development` the entire 20+ check pipeline is ADVISORY.** A PR with every
check red merges on one approval. Verified across 10 fleet repos — nextcloud-vue,
openregister, opencatalogi, integriq, shillinq, pipelinq, dossiq, launchpad,
hermiq, filinq — **all ten identical, all ten zero**. This is not a nextcloud-vue
quirk.

The intended config says development requires `lint-check`. It does not, and no
check by that name is produced anywhere.

⚠️ **`main`'s required `Frontend Quality` matches NO job** in `code-quality.yml`,
in the other six workflows, or in the shared `ConductionNL/.github` `quality.yml`
— and it appears on no completed run. Release PRs into `main` do merge anyway
(#821, #817, #805 on nextcloud-vue), so it is being bypassed rather than
satisfied. See [[the-release-loop-opens-prs-nobody-merges]].

## How to measure it (do not read intent, read the API)

```bash
# Effective rules, org-inherited included. Needs no admin:org scope.
gh api "/repos/ConductionNL/<repo>/rules/branches/development" |
  jq -r '.[] | "\(.type) source=\(.ruleset_source_type):\(.ruleset_source)"'

# The required check NAMES:
gh api "/repos/ConductionNL/<repo>/rules/branches/main" |
  jq -r '.[] | select(.type=="required_status_checks")
             | .parameters.required_status_checks[].context'
```

🔑 **`main` is the control that proves the instrument works.** It *does* return
`required_status_checks`, so a zero on `development` is a real zero and not a
scope or endpoint problem. Always read a branch you expect to be gated before
believing a branch you expect to be ungated.

⚠️ `GET /branches/{b}/protection` returns **404 "Branch protection has been
disabled"** here and tells you nothing — rulesets are invisible to it. Same trap
as [[a-ruleset-review-requirement-is-invisible-to-the-protection-api]].

⚠️ `gh api /orgs/ConductionNL/rulesets` needs `admin:org`, which the normal token
lacks. The per-repo `rules/branches/` endpoint needs no such scope and gives the
effective answer, so prefer it.

## 🔑 THE ORG/REPO DISTINCTION IS THE WHOLE BALLGAME

`GET /repos/{r}/rulesets` **lists org-level rulesets alongside repo-level ones.**
On nextcloud-vue it returns three, and two of them are the org's:

| id | name | `source_type` |
|---|---|---|
| 14128349 | Development Branch Protection | **Organization** |
| 14128357 | Beta Branch Protection | **Organization** |
| 13314603 | Protect main | Repository |

🔴 **Editing 14128349 to add a required check would have changed EVERY repo in
the org.** It looks like a per-repo object in the listing and is not one. Always
read `source_type` before a write.

**To gate one repo, CREATE a repository-level ruleset for the same branch** —
repo-level and org-level rules combine, most restrictive wins. Done 2026-08-28
on nextcloud-vue's `development` (ruleset 21721744): requires
`quality / Quality Report`, `Playwright (e2e)`, `Dist sideEffects (tree-shaking)`.
Verified afterwards that openregister still reports zero required checks — the
control that proves the blast radius held.

⚠️ **The aggregator does NOT gate a repo's own top-level jobs.**
`quality / Quality Report` lives inside the shared reusable workflow and its
`needs:` covers only that workflow's legs. A job declared in the repo's own
`code-quality.yml` beside the `quality` job — here `Playwright (e2e)` and
`Dist sideEffects` — is invisible to it. Requiring only the aggregator would
have left both new gates ungated.

⚠️ **snap-packaged `gh` cannot read `--input <file>` outside $HOME** — it reports
`no such file or directory` for a file that demonstrably exists (`ls` shows its
size). Pipe the JSON and use `--input -`. Also: files written to `/tmp` in one
Bash call may not be visible to the next.

**Ruben's call 2026-08-28:** originally "leave it"; **reversed later the same
day** — nextcloud-vue done as above, fleet rollout planned via
ConductionNL/.github#617 rather than applied blind. The blocker for the rollout
is **integriq**, whose aggregator is failing on its latest completed run: making
checks required there today makes it unmergeable.

## Why nextcloud-vue release PRs need `--admin` (and it is NOT the checks)

`Protect main` (13314603, repo-level) carries
`bypass_actors: [{actor_type: OrganizationAdmin, bypass_mode: always}]`. That is
the mechanism by which release PRs merged for months while `main` required a
context (`Frontend Quality`) that **no job produced** — the gate was never
satisfied, only stepped over.

Corrected 2026-08-28 to `branch-protection / check-branch` +
`quality / Quality Report`, both verified green on a real main-targeted PR
(#827) BEFORE the ruleset was changed, so the release was the first PR to
satisfy it honestly rather than the first to be blocked by a typo.

⚠️ **`--admin` is still needed on `main` here**, for a different and pre-existing
reason: `require_extra_approval_for_unattributed_changes: true` with
`required_approving_review_count: 0`. A commit whose author email is not linked
to a GitHub account counts as unattributed and demands an extra approval, so
`mergeable_state` reads `blocked` with **every check green and
`reviewDecision` empty**. Do not read that as a failing check — check
`.[] | select(.type=="pull_request") | .parameters` before concluding anything.

🔑 **A release that publishes NO new npm version can be correct.**
semantic-release bumps only on `feat:` / `fix:`. A release carrying only `ci:`,
`chore:`, `test:` and `docs:` commits completes with `conclusion=success` and
leaves the version untouched — confirmed on 2026-08-28 (main released, npm
stayed at 2.21.0). Verify by checking whether any `src/` file changed, not by
assuming the release broke.

- `beta` consequence, measured on pipelinq#1992 (2026-09-19): `quality / Quality Report` fails whenever any upstream leg fails ("fail when any upstream job failed"), so on a tree carrying inherited red it is red by construction and `gh pr merge --auto` on a development-to-beta promotion can never fire while looking armed. The legacy protection API listed three other check names that nothing reports. Promotion needs an `--admin` merge, which publishes to the App Store and needs Ruben's explicit go ("you must cut the release", 2026-09-19).
