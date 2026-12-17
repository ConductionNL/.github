---
name: appstore-catalog-30mb-and-appconfig-blob-trap
description: NC App Store apps.json is ~30MB and ignores ?filter — caching it whole into oc_appconfig poisons EVERY request the app makes
metadata:
  node_type: memory
  type: reference
  originSessionId: 2ea3af86-c541-4be0-b92f-4cd9176f521b
  modified: 2026-07-24T16:15:35.418Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔥🔥 **`https://garm3.nextcloud.com/api/v1/apps.json` returns the ENTIRE store
(~12–30 MB, 716 apps) and silently IGNORES `?filter=<appId>`.** Measured
2026-07-24: one "filtered" page = 29,968,819 bytes / 63 s. Any code that calls it
per app-lookup re-downloads the whole catalogue every time.

## The trap that cost the most: a 30 MB row in `oc_appconfig`
Nextcloud loads **every config value of an app in one go**, so a single oversized
`appconfig` row degrades *every* request that app serves. app-versions cached the
raw catalogue under `cache.appstore_catalog` → **30,722,360 bytes** → an unrelated
version listing went **1.7 s → 3m20s**. Fix = cache only the fields actually read
(7 of them → **74,576 bytes**, 412×), plus a `MAX_CACHE_BYTES` cap that *discards*
an oversized entry on read so existing instances self-heal.
🔑 Never put an unbounded payload in appconfig. Project it, cap it, or use IAppData.

## Second trap: a 30 s timeout on a 12 MB body
`AppStoreDiscovery` fetched with `'timeout' => 30` → aborted mid-body
(`cURL error 28: ... 5308098 out of 12431589 bytes received`) → the provider
returned **zero results on every search**, silently, on any ordinary connection.
Classic green-but-dead: unit tests mocked the client so nothing failed. Raised to
180 s (result is cached an hour anyway).

## Third: no caching at all on the lookup path
`AppStoreSource::fetchAppPayload()` had no cache → every version listing,
advisory correlation and install pre-check refetched the catalogue. Per-app
payload cache (1 h TTL, keyed `appstore.payload.{appId}`) → **~33 s → ~1.7 s**.
⚠️ Set the TTL to 3600, not 900 — a 15-min TTL expires mid-test-run and the cold
refetch looks exactly like a hung spinner.

## Testing notes
- Shipped apps (`dashboard`, `files`) are BAD subjects for version tests: they
  follow the server release, so the picker says "ships with Nextcloud itself"
  instead of listing versions — and whether they appear in the catalogue is
  inconsistent. Install a real store app (`occ app:install notes`) instead.
- Safe mode is ON by default and hides every older release, so an app whose store
  releases are all older renders "No versions match your filter."

See [[isolated-nc-container-live-verify-recipe]],
[[nc-l10n-placeholder-params-and-fake-drift]],
[[app-versions-market-deepdive-2026-07-23]].
