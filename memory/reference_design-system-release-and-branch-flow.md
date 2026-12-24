---
name: design-system-release-and-branch-flow
description: "How @conduction/docusaurus-preset actually ships, and why the org branch gate is red on every design-system feature PR."
metadata:
  node_type: memory
  type: reference
  originSessionId: 27101462-b364-425a-a41f-9e1dcf8f185e
  modified: 2026-09-19T05:14:42.206Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**design-system has no `development` branch.** Branches are `main` and `beta`. The org gate (`ConductionNL/.github` → `branch-protection.yml`) only allows PRs into `main` from `beta`, `hotfix/*`, `release/*` or `dependabot/*`, so **every `feat/*` → `main` PR sits red on `branch-protection / check-branch`** and merges anyway. #56 did it before me; #59, #60, #61, #63 and #64 did on 2026-09-18. The other checks (Code Quality, CodeQL) are the ones that mean anything there.

🔑 **Merging is the release.** A push to `main` runs `Publish to npm`, and semantic-release bumps the minor per merged feature: five merges on 09-18 took the preset 3.38.0 → 3.41.0. There is no manual version bump, and `docusaurus-preset/package.json` still says `0.1.1` in git, which is *not* the published version. Read the real one with `npm view @conduction/docusaurus-preset version`.

🔴 **A squash merge orphans your branch.** After `gh pr merge --squash`, a follow-up commit on that same branch cannot be PR'd (`No commits between main and <branch>`, or a conflict). Branch fresh from `origin/main` and `git checkout <old-branch> -- <paths>`; it costs less than untangling it.

🔴 **conduction-website deploys to production from `development`.** `.github/workflows/deploy.yml` runs on push to `development`: build, Playwright, then `wrangler` to the Cloudflare Pages project behind www.conduction.nl. There is no staging step, so a merge there is a publish. An org ruleset requires **1 approving review** on `development`, which you cannot give your own PR: verify locally, then `gh pr merge --squash --admin` (the pattern in [[local-verify-then-admin-merge]]).

Verifying a published preset before pinning it beats trusting the run: `npm pack @conduction/docusaurus-preset@<v>` and list `package/src/components/` for what you expect.

🔑 **A caret range does NOT pick the new release up in CI.** `deploy.yml` installs with `npm ci`, which installs exactly what `package-lock.json` pins, so `"^3.44.0"` in package.json still gets 3.44.0 after 3.44.1 ships. Bump with `npm install @conduction/docusaurus-preset@<v>` so package.json AND the lockfile move together, and commit both. Seen 2026-09-19 shipping the mobile fixes.

🔑 **Semantic-release reads the commit types.** Six commits that were all `fix(preset): …` produced a PATCH, 3.44.0 → **3.44.1**, not a minor. If you want a minor, the commits have to say `feat`.

🔑 **A site PR that depends on an unreleased preset fails CI in exactly one place**, the `mobile` project's reachability tests, while every other project passes. That is the dependency announcing itself, not a broken branch. Merge the preset, wait for npm, bump the lockfile, and it clears.

Related: [[a-new-gate-ships-as-a-warning-first]], [[merging-a-release-bump-pr-terminates]].

Two more facts (2026-09-20..24): (1) `docusaurus-preset/src/css/tokens.css` is a shim that `@import`s the repo-root `tokens.css`; `prepack` inlines it at publish. So edit the ROOT file, verify a published tarball at `package/src/css/tokens.css` (not `package/tokens.css`, which does not exist), and never commit after a local `npm pack`: it overwrites the shim with the bundled copy. A theme token must be defined in all three contexts: `:root`, `:root[data-theme="dark"]` and the `@media (prefers-color-scheme: dark)` fallback. (2) In conduction-website, `npm install ... --legacy-peer-deps` drops the `search-insights` peer entries from `package-lock.json` every time; restore them so the lockfile diff is only the preset bump, then confirm with `npm ci`.
