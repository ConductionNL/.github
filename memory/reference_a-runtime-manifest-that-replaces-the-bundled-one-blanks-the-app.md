---
name: a-runtime-manifest-that-replaces-the-bundled-one-blanks-the-app
description: launchpad's /api/manifest serves only the user's dashboards, so preferring it over the bundled manifest rendered an app with no pages at all
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

launchpad's `GET /api/manifest` is NOT the app's manifest. `ManifestController`
says so in its own docblock: it assembles a document from the user's
OpenRegister dashboard objects, one `type: "dashboard"` page and one menu entry
per dashboard, and **"when the user has no dashboards the manifest returns empty
pages/menu"**.

My tier-3 adoption wrote `runtimeManifest?.value ?? this.manifest`. An empty
object is TRUTHY, so a user with no dashboards got a manifest with no pages and
no menu — and because tier 3 builds the router AND the nav from the manifest, the
app rendered nothing at all.

**Measured on a clean install:** `#workspace-vue` held **7 bytes** (an empty
comment) against **43,564** for the same instance on the commit before tier 3.
A user WITH dashboards was no better off, only less obviously: the runtime
document still replaced the nine declared pages, the ADR-114 footer and the
walkthrough.

**How to apply:** compose, do not replace. The bundled manifest owns the app's
declared surfaces; a runtime one contributes only what the server alone knows.
Before wiring a runtime manifest, read the controller that serves it and ask
what it actually contains — the name says "manifest" and the content was a
dashboard list.

🔑 The tell was `?v=` cache-busting hiding it: after swapping the app files the
browser re-ran the OLD bundle, and a control build "failed identically". Bump
`<version>` in `appinfo/info.xml` and `occ upgrade` to change the cache buster,
or the comparison is between two copies of the same JS.

Related: [[launchpad-is-the-fleets-only-single-surface-app]],
[[a-fixed-element-inside-app-content-loses-to-the-app-navigation]].
