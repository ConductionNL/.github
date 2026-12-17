---
name: leaflet-map-csp-and-tiles
description: "Leaflet maps in NC apps need both leaflet.css imported AND an img-src CSP allowlist per tile host; OSM only worked incidentally via the optional NC 'maps' app."
metadata:
  node_type: memory
  type: reference
  originSessionId: 23ae303f-b878-4b20-a90c-7260446c2e8f
  hub: hub_ui-layer-traps
  visibility: public
---

Two traps hit while fixing the Procest `/cases` map (2026-07-12):

**1. leaflet.css must be imported by the component.** `CnMapWidget` lazy-loaded
Leaflet's JS but never `import 'leaflet/dist/leaflet.css'`. Without that stylesheet
Leaflet's panes aren't positioned: no basemap, tiles at `position: static`, zoom /
attribution controls stranded hundreds of px below the map. It *appeared* to work
only when something else (procest's code-split `LocationPicker.vue`) had already
pulled the CSS in — so it broke on a clean load. Fixed in nc-vue beta.174.

**2. Tile hosts need an `img-src` CSP allowlist — per host.** Leaflet loads tiles as
plain `<img>`, and NC's default CSP is `img-src 'self' data: blob:`. A blocked tile
issues **no network request at all** (CSP blocks pre-flight), so the network log looks
empty and it reads like "the tile layer was never added" — misleading. Look for the
CSP violation in the **console**, not the network tab.

Critically, `https://*.tile.openstreetmap.org` was allowed only because the optional
Nextcloud **`maps` app** (1.7.1) pushes a global `addDefaultPolicy()` — nothing in the
Conduction fleet allowlisted it. So the map would break on any instance without that
app. Procest now owns it: `Application::boot()` → `relaxCspForMapTiles()` calls
`addAllowedImageDomain()` for openstreetmap.org / openstreetmap.fr / opentopomap.org.

**Rule:** a basemap set (`mapConfig.basemaps`) and the app's CSP allowlist must stay in
step, or a switcher option silently renders blank. For this reason `CnIndexPage`
defaults to **OSM standard only** — a richer default would ship dead options to any
consumer that never widened its CSP.

Also: Leaflet must `invalidateSize()` **before** `fitBounds()`, and a `ResizeObserver`
on the container is needed for fill-height / initially-hidden maps, or tiles and markers
land in the wrong place. See [[ncvue-fleet-aliases-shared-src]].
