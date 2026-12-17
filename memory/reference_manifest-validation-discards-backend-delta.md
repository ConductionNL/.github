---
name: manifest-validation-discards-backend-delta
description: "One invalid manifest page silently kills the whole /api/manifest backend delta (nav/case-type menus don't appear)"
metadata:
  node_type: memory
  type: reference
  originSessionId: bf1a3445-e04f-4597-af20-cf46ba88f53d
  hub: ops-incidents
  visibility: public
---

`useAppManifest(app, bundled, {mergeStrategy:'delta'})` in @conduction/nextcloud-vue: after merging the backend `/api/manifest` delta it **re-validates the whole merged manifest**; on ANY schema failure it `console.warn`s `"Resolved manifest failed schema validation; keeping the unresolved bundled manifest."` and **discards the entire merge** — so a single bad page silently kills backend-driven nav (e.g. procest's per-case-type submenu, PR#163). The bundled manifest is the sync fallback and is NEVER validated, so the errors are invisible until a backend delta triggers re-validation. Diagnose by reading that exact console warning (lists `pages[N]/menu[N]` paths).

v2 page schema (`$defs/page`, `additionalProperties:false`) gotchas that caused this on procest 2026-07-07:
- `type:"custom"` pages REQUIRE `_note` UNLESS `component` matches lib `Cn[A-Z]\w+`. Host-app SFC components (non-Cn) MUST carry `_note`.
- Pages allow ONLY: `_note, actions, actionsComponent, component, config, headerComponent, id, permission, primaryAction, route, sidebar, sidebarComponent, slots, title, type, widgets`. **`icon` and `group` are NOT allowed on a page** (icon belongs on the menu item) → "must NOT have additional properties".

Menu features are **version-gated in nc-vue** — see [[ncvue-manifest-feature-version-gating]]. Related: [[ncvue-manifest-app-ui-gotchas]], [[manifest-v2-renderer-chrome-gap]].
