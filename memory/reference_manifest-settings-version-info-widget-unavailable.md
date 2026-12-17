---
name: manifest-settings-version-info-widget-unavailable
description: "CnSettingsPage 'version-info' widget renders \"Widget unavailable\" unless the DEPLOYED nc-vue beta actually ships it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  hub: hub_platform
  visibility: public
---

A manifest-v2 Settings page (`type:"settings"`) that references the built-in
`version-info` widget — either as a tab section widget (`"type":"version-info"`)
or as a page-level `widgets[]` entry (`"widgetKey":"version-info"`) — renders a
grey **"Widget unavailable: version-info"** note whenever the *published*
`@conduction/nextcloud-vue` beta the app is built against doesn't yet resolve it.

The widget IS defined in nc-vue **source** (`CnSettingsPage.vue` built-in map →
`CnVersionInfoCard`), so grepping the sibling `nextcloud-vue/src` is misleading:
what matters is the beta pinned in the app's package.json / node_modules at build
time. Don't assume a manifest widget type is safe just because the source has it.

**Fix applied (hermiq, PR #89, 0.1.66):** removed the invented General/version
tab + the page-level version-info widget from `src/manifest.json` entirely; the
app version already lives in NC admin settings. Guardrail policy became the
default first tab.

Gotchas confirmed here:
- The manifest is **bundled into the JS at build time**, NOT fetched live — so a
  manifest edit needs `USE_LOCAL_LIB=false npm run build` + a version bump to
  cache-bust; editing `src/manifest.json` alone changes nothing in the browser.
- `js/` is **gitignored** (built at deploy); PRs only carry `src/manifest.json`
  + `appinfo/info.xml`.
- Version bump → `docker exec -u www-data nextcloud php occ upgrade` to clear the
  "needs upgrade" 503 (`config:app:set installed_version` doesn't stick).

See [[ncvue-manifest-app-ui-gotchas]], [[manifest-v2-renderer-chrome-gap]].
