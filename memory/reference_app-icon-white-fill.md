---
name: app-icon-white-fill
description: "Nextcloud nav-header app.svg must use fill=\"#fff\" — currentColor / dark hex renders as a black silhouette"
metadata:
  node_type: memory
  type: reference
  originSessionId: dfd05a58-2c07-419d-8fc2-d8d4731e8f7c
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

The top app-menu in Nextcloud serves `img/app.svg` **statically** (`/custom_apps/{app}/img/app.svg`, no recolor endpoint) onto a dark/themed header bar, so the SVG must be a white monochrome glyph: `fill="#fff"`, 24×24 viewBox. `fill="currentColor"` resolves to black inside an `<img>`, and a dark hex (`#222`) stays dark → the icon shows as a black silhouette. Stock NC apps (`apps/files/img/app.svg` etc.) use `fill="#fff"`.

Convention per app: `app.svg` = white (dark header), `app-dark.svg` = dark variant (light bg), `app-store.svg` = coloured (app store / app management list).

The scaffold (nextcloud-app-template) ships a `fill="currentColor"` placeholder glyph (3 stacked layers / octahedron), so newly created Conduction apps inherit both the black-render bug and a non-distinct icon — decidesk, deskdesk, planix, scholiq, openbuilt, shillinq all had it (all fixed 2026-05-12; decidesk→gavel, deskdesk→desk, planix→kanban columns, each got app.svg `#fff` + dark `app-dark.svg` + Conduction-hex `app-store.svg`).

Conduction app-icon convention (see openregister/procest/pipelinq/decidesk): `img/app.svg` = MDI-style glyph, `fill="#fff"`, 24×24; `img/app-dark.svg` = same glyph, **no fill** (renders dark, for light bg); `img/app-store.svg` = 512×512 with `<polygon points="256,26 455.19,141 455.19,371 256,486 56.81,371 56.81,141" fill="#4376FC"/>` (Conduction Cobalt, point-up hex) then `<g transform="translate(136,136) scale(10)" fill="#ffffff"><path .../></g>`. Related: [[brand-rules-strict]], [[conduction-brand-hex]].
