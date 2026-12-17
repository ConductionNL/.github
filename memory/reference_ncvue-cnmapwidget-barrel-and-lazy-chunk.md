---
name: ncvue-cnmapwidget-barrel-and-lazy-chunk
description: nc-vue CnMapWidget pitfalls — missing from the main barrel; needs center+layers+publicPath to render in a consuming app
metadata:
  node_type: memory
  type: reference
  originSessionId: fe12e849-7c7d-4c4b-95b3-58a555ebb39c
  hub: hub_platform
  visibility: public
---

Getting `CnMapWidget` (Leaflet map) to render inside a consuming Nextcloud app has three separate traps (all hit on procest 2026-07-10):

1. **Missing from the main barrel.** `CnMapWidget` was exported from `src/components/index.js` but NOT re-exported in the named list of `src/index.js`, so `import { CnMapWidget } from '@conduction/nextcloud-vue'` resolved to **undefined** and Vue 2 rendered a raw `<cnmapwidget center="..." markers="[object Object]">` element (stringified props, no Leaflet). Symptom: `document.querySelector('cnmapwidget')` exists, `.leaflet-container` does not. Fix: add it to the `src/index.js` export block.

2. **Leaflet is a lazy chunk** → needs webpack `__webpack_public_path__` set (see [[dev-instance-unversioned-js-stale-bundle]] / the publicPath.js pattern) or the `import('leaflet')` chunk 404s with MIME text/html and the map silently never mounts.

3. **No default basemap / center.** CnMapWidget iterates `layers` (default empty) — with no `layers` you get shapes on a blank pane. Pass a default OSM tile layer `{type:'tile', url:'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'}` and a `center`. NC's CSP allowed openstreetmap.org tiles on the dev instance. `CnIndexPage`'s map view (`config.viewModes` incl `'map'` + `mapConfig`) now supplies a default OSM layer itself.

See [[procest-german-federal-demo-2026-07-10]].
