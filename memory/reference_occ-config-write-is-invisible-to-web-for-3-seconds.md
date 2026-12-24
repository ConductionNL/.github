---
name: occ-config-write-is-invisible-to-web-for-3-seconds
description: Nextcloud 34 AppConfig keeps a 3 s local cache per web worker, so a page loaded right after an occ config write still sees the old value
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---
Nextcloud 34's `lib/private/AppConfig.php` caches app config in the web server's local cache for `LOCAL_CACHE_TTL = 3` seconds. A write through `occ` runs from the command line and cannot clear that copy. For up to 3 seconds afterwards, web pages render with the OLD value.

On 07 Oct this made a thematiq #1129 probe show Zuiddrecht-only sheets under rijkshuisstijl. The script switched token_set with occ and loaded the page 4 seconds after an admin save had cached `zuiddrecht`. It looked like a leak that would break Ruben's "old style stays" rule. A clean probe that waited showed none. The lane reproduced it twice.

**How to apply:** in any live script that changes app config with `occ` and then loads a page, wait more than 3 s, or change it through the web API instead. A result taken inside that window is about the previous value. Related: [[the-instrument-answers-about-something-adjacent]].

**Same cache, worse symptom (versioniq e2e, 2026-09-16, harvested from aa9173a9).** `occ <app>:install` / an app install from the CLI updates `installed_version` in the database but clears only the CLI's own APCu. For up to 3 s the web workers still hold the old value, so `Util::needUpgrade()` is true and `ocs/v1.php` answers **503 with `X-Nextcloud-Maintenance-Mode: 1` and an empty body**, although maintenance mode is off. Measured windows 1.6 to 2.3 s, each starting right after an occ install. In Playwright it surfaced as `TypeError ... reading 'find'`, a symptom of the empty 503 body. Fix (versioniq#421): an `awaitWebInstanceSettled(page)` helper that polls `status.php` until neither `maintenance` nor `needsDbUpgrade` is set, failing with a named error after 10 s, called after every fixture install/reset.
