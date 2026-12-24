---
name: an-app-that-leads-openregister-on-dexie-goes-dark
description: "Dexie throws at module init when two versions load on one page, and openregister's integration-global bundle is on EVERY page: portaliq and pipelinq both rendered as bare chrome on 4.4.6 against openregister's 4.4.5."
metadata:
  node_type: memory
  type: reference
  hub: hub_build-deps-e2e
  visibility: public
---

**What happened.** 2026-09-22 on cloud.conduction.nl: the Portaliq SPA rendered as bare chrome. One console line, nothing else:

```
Error: Two different versions of Dexie loaded in the same app: 4.4.6 and 4.4.5
```

Dexie refuses to initialise twice at different versions and throws at module init, **before the app mounts**. `openregister-integration-global.js` loads on EVERY page of the instance and shipped 4.4.5; portaliq shipped 4.4.6. Pipelinq had been dark the same way **since 19 September** and nobody had reported it.

🔑 **openregister moves LAST, never first.** Its bundle is on every page, so it is the fleet's common denominator. Bumping it ahead would blank every app still on the old version — the opposite of the instinct, which is to update the foundation first. Measured split on 2026-09-22: 4.4.5 = openregister, opencatalogi, hermiq, launchpad, zaakafhandelapp; 4.4.6 = portaliq, pipelinq, shillinq.

🔑 **A caret is how the drift returns invisibly.** `^4.4.5` resolves to 4.4.6 on the next clean install with nothing in the diff. Pin EXACTLY, and add a Dependabot `ignore` for `dexie` naming openregister, or a bot bump silently re-breaks it. The RANGE is permission, the LOCKFILE is the decision — read `packages["node_modules/dexie"].version`.

🔑 **`scripts/check-single-dexie.js` is correct and cannot catch this.** It reported *"one Dexie version (4.4.5) across 1 chunk(s), matching the lockfile"* — true of the repo, never true of the page. It scans its OWN `js/` and says so in its header. **The version that broke the page was never in a portaliq chunk.** Do not "fix" the guard; the shape is cross-app and no per-repo gate can see it. pipelinq has no such guard at all.

🔑 **A blank app looks like a slow one**, which is why 3 days passed unreported. Detect it, don't eyeball it: read `#app-content` innerText length. Dark ≈ 43 chars (the instance title); healthy openregister ≈ 3753. Always run the CONTROL — a second app on the same instance — or you are measuring the wrong container.

🔑 **Read the version out of the served bundle, not the repo:** `curl <instance>/custom_apps/<app>/js/<app>-main.js | grep -o 'semVer:"[0-9.]*"'`. That is the authority for what a running instance actually has.

Fixes: portaliq#653, pipelinq#2007, shillinq#1664 (all pin 4.4.5 + Dependabot ignore).

Related: [[the-instrument-answers-about-something-adjacent]], [[a-major-version-strands-a-fleet-that-pins-the-old-one]].

## 2026-09-26: the whole fleet moved to 4.4.6 at once
By 09-25 the split had inverted: openregister + 14 apps on 4.4.5, five apps (portaliq, thematiq, launchpad, stackiq, humaniq) on 4.4.6 and dark, because Dependabot bumps were merged per app (portaliq#673 despite its ignore). Moving openregister alone would have blanked 14. Ruben chose "all 20 at once": openregister#3788 plus 14 app PRs, each an exact pin `4.4.6`, lock diff = the dexie entry only (8 lines, npm 11), bundle `semVer` checked, admin-merged SHA-pinned within one minute. Re-measured from the development LOCKFILES: 20/20 on 4.4.6. 7 superseded Dependabot PRs closed.
🔑 **buildiq and hermiq hard-code `FLEET_DEXIE` in `scripts/check-single-dexie.js`** (postbuild): bump it in the same PR or the build goes red. 🔑 **keepiq and larpinq have no npm block in dependabot.yml**, so no ignore protects them. 🔑 Next move: all 20 again, same way; never merge a lone Dependabot dexie PR.
🔑 **openregister is NOT the only every-page bundle** (measured 09-26 on :8080, portaliq page): `hermiq/js/hermiq-agent-leaf.js` and `decidiq/js/decidiq-integration-init.js` also load on every page and carry dexie. Whichever loads first sets the version for the page. So a local instance needs EVERY mounted app rebuilt after a fleet move, not just openregister; a stale local build of one leaf blanks the rest. Find them with a page-side fetch of every `script[src]` and a `semVer:"` grep.

## 2026-09-27: the ROOT fix shipped, nc-vue 2.57.1 loads Dexie on first use
The only static `import Dexie from 'dexie'` in nc-vue was `src/integrations/offline/offlineDb.js`, reachable from the package root through `offlineCollection`, so every app evaluated Dexie on every page. nextcloud-vue#1266 (development) + hotfix #1267 (main, MERGE not squash) → **2.57.1**: `openDb()` does `import('dexie')` on first use; `getDb()` stays sync and throws until loaded (no public signature change). Verified by unpacking the npm tarball: dist/esm 0 static, 1 dynamic. Dexie stays a REQUIRED peer (consumer webpack resolves `import('dexie')` at build).
🔑 Once an app is on >=2.57.1 its main/every-page chunks carry NO Dexie; only a lazy chunk does. From then on a Dexie mismatch can only break a page that opens the offline DB (dossiq field inspection). The exact pins + all-20-at-once rule can relax AFTER the fleet is on 2.57.1. Apps still on 2.39/2.40 (filinq, integriq, larpinq, humaniq, measured 09-27) are 17 minors behind: a real upgrade, not part of the patch sweep.
**Sweep DONE 2026-09-27:** 15 apps merged onto nc-vue 2.57.1 (openregister#4081, hermiq#965, decidiq#1410, dossiq#3148, buildiq#944, planninq#673, stackiq#1092, launchpad#688, opencatalogi#1626, pipelinq#2060, shillinq#1707, portaliq#759, thematiq#671, learniq#1015, keepiq#763), confirmed from the development lockfiles. In every build the main entry and the every-page scripts carry NO Dexie; it sits in `<app>-node_modules_dexie_import-wrapper-prod_mjs.js` (openregister: `openregister-vendor.js`, registered but not executed until `import()`). NOT on 2.57.1: filinq, integriq, larpinq (2.39), humaniq (2.40): a real upgrade; zaakafhandelapp out of scope.
**Fleet COMPLETE 2026-09-27 evening:** filinq#1199, integriq#2201, larpinq#743, humaniq#505 upgraded 2.39/2.40 → 2.57.1 with a before/after check comparison (same checks on development and on the branch; only 0→non-zero counts). All 19 in-scope apps read 2.57.1 in their development lockfiles. humaniq needed a harness fix: `check:widget-keys` runs a probe bundle under jsdom, and nc-vue 2.57's WebDAV client does `window.fetch.bind(window)` at module init; jsdom has no fetch, so the probe crashed and 3 keys read UNRESOLVED. Shim now copies Node's fetch/Headers/Request/Response onto the jsdom window. 🔑 The exact dexie pins + all-at-once rule MAY now relax (every app's main bundle is Dexie-free); not done yet, it's a policy call.

## 2026-09-27: the dexie RULE IS RELAXED (Ruben: "relax the dexie rule")
15 PRs merged (openregister#4086, opencatalogi#1628, filinq#1201, learniq#1122, portaliq#762, integriq#2204, larpinq#745, dossiq#3150, pipelinq#2063, shillinq#1710, decidiq#1412, keepiq#765, planninq#678, buildiq#946, hermiq#967): exact `"dexie": "4.4.6"` → `^4.4.6` (resolved stays 4.4.6), Dependabot dexie `ignore` entries removed, and buildiq's + hermiq's `check-single-dexie.js` lost `FLEET_DEXIE` (they keep: one version across THIS app's chunks, matching its lockfile). Verified on development: 19/19 caret or undeclared, 0 ignores. thematiq, launchpad, stackiq, humaniq needed nothing.
🔑 **Dependabot may now bump dexie per app. Do NOT re-pin or re-add the ignore** unless Ruben reverses this. The residual risk is a page where TWO apps both open the offline DB (rare); that alone does not justify the old all-at-once rule.

**Two caveats from the recovery (2026-09-22, harvested from 27101462).** (1) The `#app-content` ≈ 43 chars test misread pipelinq as still dark after the fix: it mounts its first-run setup wizard in a modal OUTSIDE `#app-content`. Check the console for the Dexie error and the body text too, not one container. (2) The instance offered pipelinq `0.5.9-beta.20260919152854`, cut BEFORE the pin, which would have stayed dark; wait for the fixed build (0.5.10-beta) and verify the released tarball (download by asset id, match the byte count, grep `semVer:"4.4.5"` in the shipped chunks) rather than the branch. Hammering apps.nextcloud.com for the feed returns HTTP 429 that reads like a missing release; ask the instance instead.
