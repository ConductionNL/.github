---
name: dependabot-reads-its-config-from-the-default-branch-only
description: "Dependabot reads .github/dependabot.yml from the repository's DEFAULT branch only, so a target-branch set on development is never read — 41 fleet PRs were opened against main, where branch-protection refused every one"
metadata:
  node_type: memory
  type: reference
  hub: hub_release-and-branch-protection
  visibility: public
---

2026-08-30. Ten fleet apps had a dependabot backlog that could not drain.
`development/.github/dependabot.yml` declared `target-branch: "development"`,
and every bump was still opened against `main`.

**Dependabot reads its config from the repository's DEFAULT branch, and only
from there.** A `target-branch` on any other branch is inert. For these apps
the default is `main`, whose copy of the file carries no `target-branch`, so
Dependabot fell back to the default branch as the target.

    default=main,        main lacks target-branch  ->  PRs open against main
    default=development, config read from there    ->  PRs open correctly

`branch-protection` then refused each one — PRs into `main` must come from
`beta`, `hotfix/*` or `release/v*` — so the PRs sat forever and Dependabot
reopened them. 41 across zaakafhandelapp (12), filinq (11), openregister (5),
opencatalogi (3), integriq (3), dossiq (2), planninq (2), and one each on
thematiq, launchpad and stackiq.

🔑 **The tell is the base branch, not the checks.** Read
`gh pr list --json baseRefName`. The 11 apps whose default is already
`development` had no backlog at all — the split falls exactly on the default
branch, which is what identifies the cause.

⚠️ **Do not "fix" these by retargeting the PR to development.** The branch was
cut from `main`, and `development` was 400–2,300 commits ahead across the
fleet. Retargeting without a rebase makes the merge revert hundreds of
commits — see [[squashing-a-promotion-pr-reverts-the-targets-commits]]. Ask
Dependabot to rebase (`@dependabot rebase`) after any base change.

**Second-order:** admitting the bump into `main` is only half a fix. A
dependency landing on `main` alone leaves `beta` and `development` behind, and
the next promotion conflicts on the very lockfile that changed. That is what
`fleet-back-merge.yml` carries down. Measured the same day: EVERY fleet app had
`main` ahead of `beta` and `beta` ahead of `development` — 42 outstanding
back-merges, 1 to 75 commits each.

Related: [[a-bot-pr-aimed-at-a-protected-branch-can-never-merge]] and
[[the-release-loop-opens-prs-nobody-merges]] — same shape, different cause.
