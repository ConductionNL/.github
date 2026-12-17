---
name: npm-legacy-peer-deps-prunes-lockfile-peers
description: "3 ways a fleet bump silently corrupts the lockfile: --legacy-peer-deps prunes peers (444 pkgs), npm --save rewrites openregister's vue pin → EOVERRIDE, and local npm 11 re-prunes OPTIONAL entries that CI's npm 10 requires"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1e2b0136-e124-46d0-8df0-e7ba1188a8ef
  modified: 2026-08-05T17:46:48.339Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

Hit while bumping nc-vue across 20 apps on 2026-07-12. Both traps silently corrupt a fleet
dependency bump, and the local build often still passes — CI is what breaks.

## 1. `--legacy-peer-deps` prunes peers from the LOCKFILE

`npm install <pkg> --save --legacy-peer-deps` recomputes the tree **ignoring peerDependencies**,
so peers that were in the lockfile get **removed**. Measured damage across the fleet: doriath −444
packages, planix −377, hrmq −294, openregister −284, hermiq/portaliq/nextcloud-app-template −248…

The local build may still work (node_modules keeps stale copies), but `npm ci` in CI installs from
the pruned lock → `Cannot find module 'node-polyfill-webpack-plugin'` /
`Can't resolve 'sass-loader'`. `@nextcloud/webpack-vue-config` declares webpack, webpack-cli,
node-polyfill-webpack-plugin, sass, sass-loader as **peers**.

**Do**: bump with plain `npm install <pkg>@<ver> --save` (no legacy flag). Then ALWAYS diff the
lockfile package keys vs HEAD and assert nothing was removed:

```js
const old = JSON.parse(execSync('git show HEAD:package-lock.json'));
const removed = Object.keys(old.packages).filter(k => !newKeys.has(k));
```

Benign exception: nested duplicate copies disappearing because npm hoisted them (verify the version
is unchanged — decidesk's 4 were @vueuse/core/metadata, all still 11.3.0).

## 2. `npm --save` rewrites openregister's direct `vue` range → EOVERRIDE

openregister lists `vue` in BOTH `dependencies` (`^2.7.16`) and `peerDependencies`
(`^2.6 || ^3.0`), plus `overrides.vue = ^2.7.16`. **Every** `npm install --save` rewrites
`dependencies.vue` to the peer range, which then conflicts with the override:

```
npm error code EOVERRIDE
npm error Override for vue@^2.6 || ^3.0 conflicts with direct dependency
```

…and from then on NO install works at all (even `--legacy-peer-deps`), which is what makes it look
like an unrelated environment failure. **Always re-pin `dependencies.vue` to `^2.7.16` AFTER the
last `--save` install in openregister**, then verify `package-lock` resolves vue 2.7.16. This fleet
is deliberately on Vue 2.7 ([[vue27-pinia-vueuse-pin]]).

Note `.npmrc` in decidesk/hermiq sets `min-release-age=1` (supply-chain hardening: reject packages
<24h old). For a fresh `@conduction/*` release use the documented override
`npm install --min-release-age=0`, else you get `ETARGET ... with a date before <yesterday>`.

See [[openregister-build-deps-legacy-peer]] for OR's one-shot `--no-save` peer install.

## 3. Local npm 11 prunes OPTIONAL entries that CI's npm 10 demands — and re-does it silently

Hit 2026-08-05 bumping nc-vue to `2.2.0-vue3.3` across 8 apps. CI runs node 20 / **npm 10.8.2**;
the WSL host has **npm 11**. npm 11 writes a lockfile omitting optional entries that do not apply
to the current platform (per-arch `esbuild`/`rolldown`/`lightningcss` binaries, `@nextcloud/vue`'s
optional `pinia`/`vite` — 110–187 entries per app). npm 10's `npm ci` treats those as required:

```
npm ci can only install packages when your package.json and package-lock.json are in sync.
Missing: <pkg> from lock file
```

**`npm ci` locally does NOT reproduce it** — npm 11 happily accepts the lockfile npm 11 just wrote,
so the only honest local check is the CI version explicitly:

```bash
npx npm@10.8.2 install --package-lock-only   # regenerate
npx npm@10.8.2 ci --dry-run                  # verify — exit 0
```

Blast radius is total, not partial: `Install dependencies` fails, so every dependent job dies with
it (~10 red checks/app — Frontend Build, Vue Quality, License, Security…), which reads like a broad
code breakage rather than one lockfile.

### 🔑🔥 The real lesson: a VERIFICATION step that MUTATES the artifact it verifies

I regenerated all 8 lockfiles with npm 10.8.2, verified them, then ran a build loop that did
`npm install` (**npm 11**) before `npm run build` — silently re-pruning every lockfile I had just
fixed, and I committed the damage while the commit message described the fix. I shipped the exact
defect I had diagnosed an hour earlier.

**Ask of any verify step: does it WRITE to what it is checking?** `npm install`, `composer update`,
formatters and codegen all do. Order it *before* the fix, or make it read-only (`--dry-run`,
`--package-lock-only`, `npm ci` into a throwaway dir). Re-assert the invariant on the artifact you
are actually committing — `git show :package-lock.json` — not the one you validated earlier.

- 22 Sep 2026, nextcloud-vue styleguide (#1255): the build passed on an `npm install` tree and failed on `npm ci`. npm had satisfied a peer by writing it into the lockfile as `extraneous`, which `npm ci` skips. Verify a lockfile fix with `rm -rf node_modules && npm ci`, never with `npm install`.
