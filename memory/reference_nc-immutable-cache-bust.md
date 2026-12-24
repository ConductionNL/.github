---
name: nc-immutable-cache-bust
description: "NC's ?v= buster is md5(info.xml <version>) and is STRIPPED ENTIRELY when debug=true — while .htaccess still caches un-busted assets 6 months. ROOT-CAUSED + fixed fleet-wide in dev-up.sh 2026-07-12."
metadata:
  node_type: memory
  type: reference
  originSessionId: d9cf1ace-0c9d-4b1f-b991-bd5c112fa3e0
  hub: hub_platform
  visibility: public
---

## ROOT CAUSE (read this first — verified in NC 34 source, 2026-07-12)

Two mechanisms combine into the recurring "I deployed and the browser still runs the old bundle" bug.

**1. `?v=` is keyed on the APP VERSION, and vanishes in debug mode.** `TemplateLayout::getVersionHashSuffix()` opens with `if (debug) return '';` — *"allows chrome workspace mapping in debug mode"*. Otherwise `getVersionHashByPath()` gives `substr(md5($appManager->getAppVersion($appId)), 0, 8)` + `-{theming.cachebuster}`. So the key is **md5 of `<version>` in `appinfo/info.xml`** — not the content, and NOT the instanceid (the original note below said instanceid; that was wrong). Changed JS + unchanged version ⇒ identical URL. **Our dev instance runs `'debug' => true`, so EVERY app script loses `?v=` entirely.**

**2. NC's own `.htaccess` caches the un-busted URL for 6 months anyway** — arguably an upstream bug:
```apache
<If "%{QUERY_STRING} =~ /(^|&)v=/">
  Header set Cache-Control "max-age=15778463, immutable"   # has a key — correct
<Else>
  Header set Cache-Control "max-age=15778463"              # NO key — still 6 months (!)
```
It detects the no-key case and then caches half a year regardless. Webpack **async chunks escape** this (the NC preset bakes `?v=[contenthash]` into the chunk URL itself), so a page can run NEW chunks against a STALE entry bundle — maximally confusing.

**FIXED fleet-wide: Conduction/.github#67 (merged).** `dev-up.sh` idempotently rewrites the `<Else>` to `no-cache, must-revalidate` on every start (the file lives in the `/var/www/html` volume, so it must be re-applied). ETag still gives cheap 304s. The `, immutable` branch is left alone — with a real `?v=`, 6 months is correct.

**Production is NOT at risk — do NOT add a "js changed ⇒ bump info.xml" CI gate.** `release-beta.yml` / `release-stable.yml` already `sed` a freshly computed `<version>` into `package/<app>/appinfo/info.xml` before packaging, so every released tarball busts itself. A gate would fight that pipeline for no benefit. (I checked this before building one.) Risk exists only for instances served straight from a git checkout / file copy.

⚠️ Never conclude a deploy is broken from UI behaviour alone — [[verify-executing-code-not-the-deployed-bundle]]. On 2026-07-12 a stale bundle made a correct deploy look broken AND re-triggered an already-fixed data-corruption bug, on real data.

---

## Original notes (symptoms + workarounds; mechanism above supersedes the "instanceid" claim)

Nextcloud serves app JS under `/custom_apps/<app>/js/*.js?v=<instanceid>-<hash>` with `Cache-Control: max-age=15778463, immutable`. The browser will NEVER revalidate that URL — once a tab has loaded it, the cached bytes live for ~6 months regardless of what's on disk in the container.

This silently broke ADR-036 fleet verification: after rebuilding OR with `:registry` instead of `:custom-components`, the deprecation warning kept firing because the browser was still running the old bundle from its disk cache even though the file on disk had changed.

## How to bust it

Bump the app's `<version>` in `appinfo/info.xml` (last digit + 1) — that changes the NC server-wide cache buster suffix on the `?v=` query string, forcing the browser to fetch fresh.

`apache2ctl graceful` and `apcu_clear_cache` alone don't help. `php occ maintenance:repair && php occ upgrade` also help refresh the buster.

## How to detect from Playwright

```js
performance.getEntriesByType('resource').filter(e => e.name.includes('your-bundle.js'))
```

If `transferSize === 0`, the browser served from cache. Compare `decodedBodySize` against on-disk + match content via a sentinel grep on the served file with `curl`.

## How to confirm Vue runtime sees fresh code

Walk the Vue tree via `__vue__` on a child DOM node, climb `$parent` to the root component, and inspect its `$options.propsData` keys — they reflect the COMPILED template, not the source. If you edited `App.vue` to declare `registry` instead of `customComponents` but the runtime shows `customComponents` in propsData, the browser is still on the stale bundle.

## When the lesson applies

Any time you rebuild a NC app's JS and re-test via the browser, **bump the version in info.xml as part of the same commit**. Skipping the bump leaves the deprecation warning / fix invisible to anyone with a recently-loaded tab — including you.

## Cleanest iteration trick (2026-07-08): fresh browser context

For rapid rebuild→verify loops, the least-invasive cache bust is **`browser_close` then navigate** in the Playwright MCP — a closed page reopens in a FRESH context (empty HTTP cache + logged out), so it always fetches the on-disk bundle. No version bump, no occ, no touching NC. You'll re-login (admin/admin) + re-unlock each time, but the code is guaranteed fresh. Prefer this over version-bumping during dev.

## Version bump can trip the upgrade gate

Bumping `installed_version` via `occ config:app:set <app> installed_version` (or info.xml + a repair) can put the whole instance into NC's **"Update needed — use the command-line updater"** gate (browser upgrades are disabled in config.php). Clear it with `php occ upgrade` then `php occ maintenance:mode --off`. `occ maintenance:repair` also *enables* maintenance mode mid-run — turn it back off. This is why the fresh-context trick is preferable.

## Split chunks cache INDEPENDENTLY — chunk mismatch

Conduction manifest apps split into `<app>-main.js` (app code) **and** `<app>-shared-nc-vue.js` (the bundled @conduction/nextcloud-vue, ~8.5 MB). Each caches under its own `?v`/URL. A partial bust can load NEW `main.js` against OLD `shared-nc-vue.js` → the app runs new code against stale library code (e.g. a `#row-actions` slot whose CnIndexPage re-slot contract changed → `Cannot read properties of undefined`). Symptom: identical crash offset across rebuilds, or N errors == N rows. Fix = bust BOTH chunks (fresh context does this; a version bump busts both too). When grepping to confirm a lib change deployed, grep `<app>-shared-nc-vue.js`, NOT `<app>-main.js` — nc-vue components live in the shared chunk.
