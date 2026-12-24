---
name: an-expired-org-pat-took-every-fleet-release-offline
description: "FLEET_DISPATCH_TOKEN expired 30 days after it was set and every release run in the fleet failed at 'Open the version-bump pull request'; the secrets-fallback only covered an ABSENT secret, and the step sat above packaging."
metadata:
  node_type: memory
  type: reference
  hub: hub_release-and-branch-protection
  visibility: public
---

**What happened.** The org secret `FLEET_DISPATCH_TOKEN` was set 2026-08-21 and expired thirty days later, on **2026-09-20**. From that moment every `Release` run in the fleet failed on the step **"Open the version-bump pull request"** with `HTTP 401: Bad credentials (https://api.github.com/graphql)`. Confirmed on portaliq, dossiq, decidiq, openregister and thematiq. Nothing shipped anywhere for two days, and cloud.conduction.nl stayed on `0.2.5-beta.20260913171322`.

🔑 **`secrets.X || github.token` tests for the EMPTY STRING, not for a working credential.** A secret that still exists and no longer authenticates passes that test, so `GH_TOKEN` carried a dead PAT while `HAVE_PAT: true` and the "secret is missing" warning never fired. The fallback that exists specifically to survive a bad token did not fire for the commonest way a token goes bad. Probe the token (`gh api repos/<repo>`) before trusting it; expiry is not absence.

🔑 **The comment said the step could not fail the release, and the step order said otherwise.** "Never fails the release. The tag and the package are already published by the time this runs" appeared TWICE in that step — and packaging, tagging and the GitHub release all come BELOW it. Because everyone believed the comment, `gh pr create` had no `||` handler, so a tidy-up 401 aborted the publish. When a comment asserts an ordering, check the ordering; a false one stops anyone handling the failure.

🔑 **The job list gave nothing away.** It read `X Open the version-bump pull request` with every publish step `-`. The 401 was only inside the step log. `gh run view <id> --log-failed` returned EMPTY here; `gh api repos/<repo>/actions/jobs/<job-id>/logs` is what actually yields the text.

🔑 **Check secret age when a fleet-wide workflow dies on a date.** `gh api orgs/ConductionNL/actions/secrets --jq '.secrets[] | "\(.name)\t\(.updated_at)"'`. `updated_at` 2026-08-21 + a 30-day PAT lands exactly on the first failure. Five other workflows take the same secret and break the same way: `fleet-shared-dep-bump`, `fleet-friday-merge`, `fleet-cve-release`, `fleet-back-merge`, `fleet-drift-sweep`.

Fix: ConductionNL/.github#790 (probe + fall back to `GITHUB_TOKEN`, and handle `gh pr create`). The token itself still has to be rotated by a human; the fix only makes a dead one survivable.

Related: [[a-major-version-strands-a-fleet-that-pins-the-old-one]], [[verifying-a-release-reached-the-app-store]].
