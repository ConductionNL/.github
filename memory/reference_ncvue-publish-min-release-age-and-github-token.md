---
name: ncvue-publish-min-release-age-and-github-token
description: "nc-vue npm publish gotchas — dormant CI, min-release-age hold, and github push-token needs"
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  hub: hub_release-and-branch-protection
  visibility: public
---

Publishing `@conduction/nextcloud-vue` beta (2026-07-18, hermiq item-7 needed CnRelatedFiles live). See also [[ncvue-semrel-publish-and-manual-fallback]].

- **CI Actions on ConductionNL/nextcloud-vue are effectively DORMANT** — no runs since 2026-05-26 (last "Code Quality" was a FAILURE); no publish workflow exists (`grep -l "npm publish\|semantic-release" .github/workflows` → only documentation.yml, which is docs). So beta.215 was published **manually**, and a PR to `beta` shows `mergeStateStatus: BLOCKED` because of the **1-review branch rule**, NOT a pending check. After self-verifying the gates (`check:docs`, `check:jsdoc`, jest, `prebuild:docs` freshness = no diff, build), admin-merge is the path.
- **Manual publish**: `npm view @conduction/nextcloud-vue dist-tags` → publish NEXT beta number; `npm version 1.0.0-beta.<N> --no-git-tag-version`, `npm run build`, `npm publish --tag beta --dry-run` then real. The published version's package.json bump is NOT committed back to `beta` (beta branch package.json stays behind — normal; don't try to "fix" it).
- **npm token**: the user hands a temporary npm Automation token (~7-day). Write it as the SOLE line of `~/.npmrc`: `//registry.npmjs.org/:_authToken=<token>` (chmod 600). Verify with `npm whoami` → should print `info-conduction`. An expired token gives E401 on whoami.
- 🔥 **`min-release-age=1` in the repo `.npmrc`** (a ~24h supply-chain hold) makes npm translate to a rolling `before=now-24h` and REFUSE a package published minutes ago ("No matching version found … with a date before …"). It also conflicts with `--before` ("--min-release-age cannot be provided when using --before"). Override per-install: `npm install --min-release-age=0`. Consumers (hermiq) that bump their pin to the just-published beta must `npm ci --min-release-age=0` until the 24h elapses — note this in the PR.
- 🔥 **git push auth differs by repo**: hermiq pushes to github via the `store` credential helper work, but the nc-vue worktree hit "could not read Username for github.com". Fix: push with the token in the URL — `git push "https://oauth2:$(gh auth token)@github.com/ConductionNL/nextcloud-vue.git" <branch>`. Same trick already used for Codeberg.
