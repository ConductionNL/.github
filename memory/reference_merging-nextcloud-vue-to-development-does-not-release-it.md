---
name: merging-nextcloud-vue-to-development-does-not-release-it
description: nextcloud-vue publishes to npm only from main/beta, so a change merged to development reaches no app until a release — and the version an app INSTALLS is set by package-lock.json, not by the package.json range, so a permissive caret proves nothing
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-26T22:51:11.540Z
  hub: hub_blast-radius
  visibility: public
---

**2026-08-27.** `nextcloud-vue/.github/workflows/release.yml` triggers on `push: branches: [main, beta]` — **not `development`**. So merging a component change to `development` publishes nothing.

Consuming apps resolve `@conduction/nextcloud-vue` from **npm**, not from the local checkout. Measured on learniq: latest published `2.18.0`, app resolved `2.15.0`, while `development` carried a change merged an hour earlier.

## Why this bites rather than merely delays

An app config that uses a not-yet-published prop **does not error**. Vue drops an unknown prop to an ordinary attribute, so:

- the page renders,
- the feature silently does nothing,
- and CI is green, because the app's own tests do not assert the library's behaviour.

That is the silent-no-op shape: the work looks finished and is not. Writing app-side code against an unreleased library prop ships exactly that.

🔑 **Before wiring an app to a new library prop, check what the app RESOLVES, not what the library repo contains:**

```bash
npm view @conduction/nextcloud-vue version                 # latest published
node -e "console.log(require('./node_modules/@conduction/nextcloud-vue/package.json').version)"
grep -c "<the exact new line>" node_modules/@conduction/nextcloud-vue/src/components/<C>/<C>.vue
```

⚠️ **Grep for the EXACT addition, not a nearby token.** Checking `content.variant` "found 2 matches" in an installed copy that did **not** have the feature — both were `content.variantWhen`, an unrelated older prop. Only grepping the specific line (`if (this.content.variant) return VARIANT_COLORS`) gave the right answer: 0.

## The useful consequence

Split the work: land the library change, then check per consuming app which parts are already published. On learniq's KPI migration, `type: 'stat'` dispatch and the tile's error state were BOTH present in 2.15.0 — so the substance (server-side counts, a real error state instead of a confident zero) worked immediately, and only the resting `variant` colour waited for a release. Stating that split on the PR is the difference between a known trade and "the colours went away".

Related: [[a-check-that-reads-the-source-cannot-see-the-artifact]], [[would-the-instrument-say-the-same-thing-if-it-were-broken]].


## 🔑 THE RANGE IS NOT THE INSTALLED VERSION — THE LOCKFILE IS

**2026-08-27, buildiq.** Wiring the new `CnStatsBlock` `error` prop across five apps, buildiq's `package.json` read `^2.6.2`. That caret PERMITS 2.19.0, so the range check said "fine".

`package-lock.json` pinned **2.11.1**, which predates the prop. `npm ci` installs the lock, not the range — so the change would have been an inert attribute in that app while looking identical to the four that worked.

The order that actually answers the question:

```bash
python3 -c "import json;d=json.load(open('package-lock.json'));\
print([v['version'] for k,v in d['packages'].items() if k.endswith('@conduction/nextcloud-vue')])"
grep -c "<the exact new line>" node_modules/@conduction/nextcloud-vue/src/components/<C>/<C>.vue
```

⚠️ `node_modules` may be ABSENT (buildiq's was), in which case the lockfile is the only evidence available — and it is the one CI will obey.

## ✅ Resolved for the other four apps

A release was cut mid-session: **2.19.0** carries both changes. Verified by `npm pack`-ing the published tarball and grepping it, rather than trusting the version number — decidiq, pipelinq, learniq and shillinq all resolve it and all had `hasError()` present in `node_modules` before the prop was wired.

**Check a tag before citing a PR (17-18 Oct 2026):** a PR merged to nextcloud-vue development can still be missing from the release tag the app bumps to. INT-DQ used the GitHub compare API to find that #1765 (`userSettingsNextcloudLinks`) was on development but NOT in v2.97.0, so that prop did nothing until the next release. Every other cited PR (#1708, 1731, 1734, 1736, 1749, 1750, 1753, 1755, 1757) was in 2.97.0. Also: when INT-NCV integrates batches, a squash-merged batch leaves stacked branches carrying pre-squash commits with a stale schema version/hash; keep development's tree and apply only the branch's own commit, and one schema bump (2.121 to 2.122 to 2.123 to 2.124) is recorded per batch, not per branch.

**Update 2026-11-29:** nextcloud-vue now works directly on `main` (PRs `--base main`, each merge releases); `development` was 157 commits behind. A fast-round agent briefed with "--base development" merged the walkthrough/buildiq fix (#2485) into the stale branch; it had to be cherry-picked to main (#2486). Every brief must say: nextcloud-vue branches from and targets `main`.

**30 Nov 2026 update: nextcloud-vue now DEVELOPS on main.** Measured 12:20 UTC: default branch main, recent PRs merge
to main, `development` is 255 commits BEHIND main. Lanes briefed "base development" opened PRs there (G45's #2581
merged into development, never released). Apps (dossiq, pipelinq, launchpad, thematiq, buildiq) still take PRs on
development and their default `main` is stale, so a plain clone of an app lands on the wrong branch: brief
`git clone -b development` for apps and `--base main` for nextcloud-vue and openregister. 🔑 check
`gh api repos/ConductionNL/<r>/compare/main...development` before writing a base branch into a brief.

**CORRECTION (3 Dec 2026):** the 29 and 30 Nov updates above ("nextcloud-vue works directly on `main`", "brief `--base main` for nextcloud-vue") are wrong now. Ruben, 30 Nov and 3 Dec: nc-vue PRs target `development`, never `main`; write `--base development` in lane briefs. The opening claim is also out of date: since 3 Dec 2026 a releasable merge to `development` publishes `2.x.y-dev.N` under the npm `dev` dist-tag, installable with `npm i @conduction/nextcloud-vue@dev`. It still does not reach `latest`, and the lockfile still decides what an app installs. See [[nextcloud-vue-stays-on-development]].
