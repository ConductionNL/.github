---
name: github-actions-disabled-blocked-rulesets
description: Fleet GitHub Actions was OFF → org rulesets requiring branch-protection check blocked ALL PRs into beta/main
metadata:
  node_type: memory
  type: reference
  originSessionId: 63c33112-23c5-4da4-a895-f19b705fda55
  modified: 2026-07-23T09:01:06.561Z
  hub: hub_release-and-branch-protection
  visibility: public
---

When the fleet moved CI to Codeberg/Forgejo (~2026-05-26), **GitHub Actions was switched OFF on every ConductionNL repo** (`actions/permissions.enabled=false`). But the ConductionNL **org rulesets** ("Beta Branch Protection", "Main Branch Protection") still require the status check **`branch-protection / check-branch`**, produced by `.github/workflows/branch-protection.yml` (which calls reusable `ConductionNL/.github/.github/workflows/branch-protection.yml@main` on `pull_request` to [main, beta]). Actions off → workflow never runs → required check never reports → **every PR into beta/main is BLOCKED forever, no bypass**. (The "Development Branch Protection" ruleset requires NO checks, so dev PRs were never blocked.) This is NOT a Codeberg/Forgejo incompatibility — the `.forgejo/workflows/` files do nothing on GitHub; it's a stale GitHub requirement.

**Fix (2026-07-23):** re-enable GitHub Actions per repo — `gh api --method PUT repos/ConductionNL/<name>/actions/permissions -F enabled=true -f allowed_actions=all`. Done fleet-wide (43/43 apps-extra repos + org `.github`). Verified on nc-vue #517 (development→beta): `branch-protection / check-branch` = **pass 4s**, PR went BLOCKED→MERGEABLE.

🔑 Gotchas:
- The reusable workflow runs in the CALLER's Actions context, so only the caller repo needs Actions on — the `.github` repo's own Actions state is irrelevant (it just hosts the YAML).
- Editing the org ruleset instead needs `admin:org` token scope (my token had only gist/read:org/repo/workflow → org-rulesets API 404s; can't `gh auth refresh` non-interactively). Re-enabling Actions (repo-level, works with `repo` scope + org-admin role) was the actionable path. I AM a ConductionNL org admin (role=admin) despite an earlier "admin:false" belief.
- Only `branch-protection / check-branch` is REQUIRED; "Frontend Quality"/code-quality + "Deploy Documentation" run but are NOT required (a failure there → UNSTABLE, still mergeable).
- ⚠️ EXISTING open PRs need a re-trigger (close+reopen, or push) to fire a fresh pull_request event and get the check — enabling Actions does NOT retroactively run it. NEW PRs get it automatically.
- Side effect: Actions minutes now bill fleet-wide on PRs (intended for GitHub-primary CI). No publish/npm-release workflow exists on GitHub (only branch-protection/code-quality/documentation), so re-enabling won't trigger a publish.
See [[github-primary-migration-2026-07-23]].
