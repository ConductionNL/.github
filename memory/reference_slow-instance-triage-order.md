---
name: slow-instance-triage-order
description: "How to find why a Nextcloud dev instance (:8080) is slow; three causes measured 06 Oct 2026, and the order that finds them fast"
metadata:
  node_type: memory
  type: reference
  originSessionId: f4bd2363-db5e-4b8b-96ba-95321945ff59
  modified: 2026-10-06T17:27:51.636Z
  hub: dev-environment
  visibility: public
---

When :8080 "is slow", measure in this order (06 Oct 2026, ~2 h to find all three):

1. **`status.php` TTFB.** Should be ~50 ms. If 400+ ms, it's per-request bootstrap. Check the eager app-config preload: `select appid, sum(length(configvalue)) from oc_appconfig where lazy=0 group by 1 order by 2 desc`. versioniq stored the App Store catalogue (36 MB) eagerly and that cost ~300 ms on EVERY request; fixed by versioniq#511 (lazy + repair step).
2. **Per-capability cost.** Core renders all capabilities into every page. Time each provider via reflection on `OC\CapabilitiesManager::$capabilities` (use `\OCP\Server::get`, NC34 has no `getUserManager()`). thematiq's ran 61 sets x 3 audits = 1.25 s per page; fixed on development by Remko (4cd8273c + 6b979bb3, 06 Oct); my thematiq#1114 was closed as superseded. All other PRs from that session merged 07 Oct: versioniq#511, openregister#4416, decidiq#1620.
3. **Browser, not server.** Split resource timing into queued / TTFB / download. On launchpad, NO API call had TTFB > 1 s; DOMContentLoaded 33 s came from **315 MB of JS on every page** (dev builds, every app injects bundles globally). Even fully cached it stays slow. Fixing that means production builds per app, not server tuning.

Traps hit on the way:
- `curl -u` runs a full login per request, so it inflates every timing; measure in the browser session.
- A `?v=` URL follows the APP VERSION, so after a rebuild the browser keeps the old bundle (see [[a-live-control-can-pass-on-a-cached-bundle]]).
- launchpad's prod build with Terser was OOM-killed at a 4G cap; without the minifier, production mode is still 34 MB (3,330 modules, full `@mdi/js`, two copies of Vue runtime-core).
- `debug=true` drops `?v=` hashes, so every script is re-downloaded (65 MB per load). Ruben had it turned off on :8080 on 06 Oct.

Added 06 Oct (dossiq, 21 s):
- **openregister cross-table UUID lookups.** `findMultipleAcrossAllMagicTables` UNIONs every magic table (1,664 on :8080), at 1.2 to 6 s per call. It also repeats the uuid placeholders per table, so above ~39 uuids it passes Postgres's 65,535-parameter limit and silently returns []. flow-tasks fix: openregister#4416 (locate on write + backfill).
- **Global init scripts carrying whole libraries.** decidiq's `integration-init.js` was 27.6 MB on every page; lazy `import()` in mount() took it to 0.2 MB: decidiq#1620.
- **Test trap.** Running an app's phpunit inside the container boots Nextcloud, which registers the INSTALLED app's autoloader, so `lib/` classes load from `custom_apps/<app>`, not your copy. Green tests then test the old code. Prepend your own autoloader after the bootstrap and print `ReflectionClass::getFileName()` before trusting a result.
- **Hand-built DI factories.** A service built by a factory in `Application.php` does not get new constructor params autowired; the factory must pass them (the inbox got `null` until the factory was changed).
