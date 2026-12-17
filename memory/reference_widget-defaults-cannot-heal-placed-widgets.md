---
name: widget-defaults-cannot-heal-placed-widgets
description: "A registry defaultContent change only reaches NEWLY added widgets — already-placed ones deserialise without the key, so the fix must live at render time."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_platform
  visibility: public
---

Changing `defaultContent` in `registerDashboardWidget(type, {...})` fixes only widgets a
user adds **from now on**. A widget already saved on a dashboard deserialises from its
stored content, which has **no key at all** for the thing you just defaulted — so the
default never reaches it and the bug looks unfixed.

Live case (2026-07-13, `cowboy` app):
- **Map = grey box.** `CnMapWidget.basemaps` is opt-in, defaults to `[]`, and
  `renderBasemaps()` early-returns on empty → Leaflet mounts, zoom controls draw, **zero
  tile layers**. Adding an OSM default to the registry entry (beta.208, ncvue#212) fixed
  new maps and did nothing for the one on the user's dashboard. Real fix was the fallback
  **inside `renderBasemaps()`** (beta.209, ncvue#213).
- **Object table = column of em-dashes.** Registry defaults `columns: [{key:'title'}]`,
  but a Barn has `name`. `resolvedColumns()` mapped keys verbatim → every cell
  `undefined`. Fixed by deriving columns from the loaded rows when **not one** configured
  key exists on the data (fire only when *none* match — a partly-empty column set is a
  deliberate user choice).

**Rule: if a user can already have the broken thing on screen, the fix belongs at render
time, not in the default.** Ask "does this heal what's already placed?" before shipping.

Two traps found while doing it:
- **A docblock promised the fallback that the code never did** ("falls back to a single
  OpenStreetMap base map … so a map is never left with a blank background") and a test
  named `does not fall back to a basemap when none is configured` locked in the
  *accidental* behaviour. Same commit authored both. A test asserting current behaviour
  is not evidence that behaviour was intended — read the docblock.
- A grey Leaflet box means **no tile layer**, not a CSP block. A CSP-blocked tile host
  makes **no network request at all**, so an empty Network tab proves nothing. Check
  `document.querySelectorAll('.leaflet-tile').length` first. [[leaflet-map-csp-and-tiles]]

Markers still need `@self.geo` on each object; an empty map with tiles is correct when no
object has coordinates.
