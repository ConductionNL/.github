---
name: a-release-bump-push-times-out-when-main-is-far-behind
description: "A release fails at 'Commit the version bump' with 'workflows scope may be required' (a timeout) when the app's main is thousands of commits behind development; no token fixes it, bringing main up does."
metadata:
  node_type: memory
  type: reference
  hub: hub_release-and-branch-protection
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-12-03T13:41:49.051Z
  visibility: public
---

**Symptom.** The shared release workflow fails at `Commit the version bump`: `! [remote rejected] HEAD -> release/v<version> (Unable to determine if workflow can be created or updated due to timeout; `workflows` scope may be required.)`. dossiq had this on every release from 29 Nov to 3 Dec 2026: main 11,800 commits behind development, 5,470 branches. Smaller apps passed.

**Cause.** GitHub compares a push that creates a NEW branch with the default branch, to look for workflow-file changes. With main that far behind, the comparison times out and the push is refused.

**What did not work (3 Dec 2026):**
- .github#1015: retry the push with `FLEET_DISPATCH_TOKEN`. Same timeout.
- .github#1016 and #1017: create the branch through the REST API first. 403 `Resource not accessible by integration` with GITHUB_TOKEN, and `... by personal access token` with FLEET_DISPATCH_TOKEN. Neither token has Workflows write.
- Ruben's own gh token (classic, `workflow` scope) created the ref through the API in 1.6 s. So a token with Workflows write would work if one is ever provisioned.

**What worked.** Bring main up to development through a PR (dossiq#7974, Ruben's choice), merged with `merge_method=merge` and a `[skip ci]` merge-commit title, so the push to main started no stable release.
- A direct `PATCH git/refs/heads/main` is refused by the main ruleset (PR plus 3 checks).
- Expect automatic main -> beta -> development sync PRs right after. They land on development.

**Second trap, same day.** The release's freshness guard stood every run down because lanes merged during the ~10 minute build: four runs were lost in a row. A FINISH-ORDER freeze note did not hold, because cloud lanes read it only at task start.
- .github#1018 changed the guard. When the branch advanced, it publishes the commit it built and drops later PRs from the release notes. A rewritten branch still fails.
- The first release after both fixes was dossiq v0.4.78-unstable.20261203133616.

**How to apply.** On this error, check `gh api repos/ConductionNL/<app>/compare/main...development` before touching tokens. If main is thousands behind with `behind_by=0`, bringing main up is the fix, and that needs Ruben's yes (it is a move into an app's main).

Related: [[an-expired-org-pat-took-every-fleet-release-offline]] · [[hub_ci-stale-world]] · [[converging-development-beta-and-main]] · [[fleet-main-and-stable-rulesets]]
