---
name: nc-instance-caches-the-app-store-catalogue-for-an-hour
description: "A Nextcloud instance caches the App Store catalogue in appdata for 3600 s (900 s when unstable releases are allowed), so a freshly published version shows on apps.nextcloud.com but not on the instance; pre-releases need the beta channel"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: prompts-2026-01.md
  visibility: public
---

Ruben, 2026-01-21: a version pushed to the App Store is visible in the store UI at once, but our own
instances only offer it up to an hour later. Checked in server code on 2026-10-16
(`lib/private/App/AppStore/Fetcher/Fetcher.php`, `AppFetcher.php`):

- The instance keeps the catalogue in app data folder `appstore`, file `apps.json`, and refetches it only
  when it is older than `INVALIDATE_AFTER_SECONDS = 3600` (`INVALIDATE_AFTER_SECONDS_UNSTABLE = 900` when unstable is allowed)
  or when the stored `ncversion` differs from the server version.
- Pre-release versions (with a `-`, e.g. `-beta.26`) are offered only when the release channel is
  `beta`, `daily` or `git`: system config `updater.release.channel`. On 2026-01-26 a fresh test container
  could not install the betas until the channel was set to beta.
- Deleting `apps.json` by hand on 2026-01-21 left a permissions error on the store page, so do not delete it.
  Ruben then asked for the button to trigger Nextcloud's own refresh, ignoring the TTL, instead of deleting the file. An `occ app:storeclear` command was asked about on 2026-01-22; do not assume it exists.

**How to apply:** after publishing, wait out the TTL or force a refetch before concluding a release "is not there"; check the channel when only betas are missing.

Related: [[verifying-a-release-reached-the-app-store]], [[softwarecatalogus-hosted-envs-2026-01]]
