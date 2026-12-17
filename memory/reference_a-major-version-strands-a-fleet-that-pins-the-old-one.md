---
name: a-major-version-strands-a-fleet-that-pins-the-old-one
description: "@conduction/nextcloud-vue cut 3.0.0 from one honest breaking commit and five releases then shipped where no app could see them; deleting the release tags was the fix, not reverting the code."
metadata:
  node_type: memory
  type: reference
  originSessionId: 27101462-b364-425a-a41f-9e1dcf8f185e
  modified: 2026-09-19T15:12:32.138Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**What happened.** One commit on `nextcloud-vue` main, `feat(widgets)!: remove the news widget` (11 Sep 2026), carried a proper `BREAKING CHANGE:` footer. semantic-release did exactly what it should and cut **3.0.0** on 14 Sep. Every app in the fleet pins `^2.x`, so nothing installed it. By 19 Sep there were five releases (3.0.0 → 3.4.0) that **no app could reach**, while npm `latest` pointed at 3.4.0, so a bare `npm install` handed people the line the fleet does not use.

🔑 **The work was never stranded, only the version numbers were.** All of it lived on `main`. Once the baseline returned to 2.x, the next release (2.54.0, 99 commits after 2.53.1) carried everything 3.4.0 had. Do not offer to "port the work back" before checking whether `main` is a descendant of the abandoned tag: `git merge-base --is-ancestor <old-tag-sha> origin/main`.

🔑 **The fix is the tags, not the code.** semantic-release derives the last release from git tags, not `package.json` (which sat at 2.0.5 the whole time, because `@semantic-release/npm` runs with `npmPublish: false`). Deleting the ten v3 tags put the baseline back at `v2.53.1` and the next release computed 2.54.0.

🔑 **Deleting tags alone can make it worse.** With the default commit-analyzer, the same `BREAKING CHANGE:` footer is still inside the new range and re-cuts the major, which then fails to publish because that version exists. It only worked here because someone had already added, in `.releaserc.json`:

- `releaseRules: [{breaking: true, release: "minor"}]`, so a break is a minor; and
- a `verifyReleaseCmd` ceiling that refuses any version not matching `2.*`.

Read `.releaserc.json` on the branch before planning; the policy may already be there. Without those two, place a baseline tag after the breaking commit instead.

🔑 **Syncing a prerelease branch from main can NEVER move its dist-tag.** Tried twice: once with a `chore:`-only range (reads as bad luck) and once with three fix/feat commits, both green, both "no relevant changes". The log gives it: `Found git tag v2.55.0 … on branch beta / Found 0 commits since last release`. main had already released those commits and the tag travels with them, so a prerelease channel only fires on work that reaches it BEFORE main. A green release run is not evidence of a publish — read the log for that line.

🔑 **`latest` fixes itself.** The publish command is `npm publish --tag <%= nextRelease.channel || 'latest' %>`, so the first 2.x release moves `latest` off the abandoned line with no credentials. What still needs a real npm token: `npm deprecate` on the orphaned versions, and the `beta` dist-tag. Measured 2026-09-19: the repo's `NPM_TOKEN` secret (Feb 2026) is **dead** — E401 on the dist-tag write, E404 on the deprecate PUT. A 404 on a PUT is npm saying *no rights*, not *no package*, so those two errors are one problem. `retag.yml` and `deprecate.yml` in that repo carry the whole finding.

Restoring a component deleted months earlier is not a plain revert: lint rules and gates moved on. The restore needed 30 eslint fixes, an unused binding dropped, and an entry on the URL-prefix gate's exemption list.

Related: [[merging-a-release-bump-pr-terminates]], [[design-system-release-and-branch-flow]].

**Finished 2026-09-22 (harvested from 27101462).** With a temporary token Ruben supplied (and revoked after), all eight 3.x versions (3.0.0-beta.3/4/5, 3.0.0 to 3.4.0) were deprecated with the message already in `npm-deprecate.yml`, and the `beta` AND `vue3` dist-tags were re-pointed to 2.55.1 (re-point, never `dist-tag rm`, per `retag.yml`). `vue3` had sat at 2.3.0 and held twelve apps on 2.3.0 as if it were a compatibility floor. 🔑 Right after a successful `npm dist-tag add`, `npm view` still showed the old value from its local cache; `https://registry.npmjs.org/-/package/<pkg>/dist-tags` is the authority. Probe a token first with `npm whoami` (the workflow's `mode=check`).

- Ruben, 21 Sep 2026: "Didnt we refert npm on nc vue back to 2.x?" I had presented an already-made decision as open. Finished 23 Sep: all 20 apps with a `development` branch are on `^2.x`.
- A tarball diff showed 2.55.1 is a strict superset of 3.4.0. Dependabot keeps proposing 3.x bumps to any app still on `^3`; moving the app to `^2.56.0` stops it.
- A symbol check that parses the barrel's own exports reports false missing for `Nc*` names re-exported via `export * from '@nextcloud/vue'`. The build settles it.
