---
name: a-body-widget-short-circuits-the-typed-page-component
description: "nc-vue's schema documents page-level widgets[] as PREFERRED, but only config.widgets reaches the typed page component — the app that followed the documented advice got the broken layout"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T10:45:08.716Z
  hub: hub_platform
  visibility: public
---

`CnPageRenderer` renders a body-slot `CnWidgetGrid` **instead of** the typed
page component:

```vue
<CnWidgetGrid v-if="widgetsBySlot.has('body')" … />
<component :is="resolvedComponent" v-else-if="resolvedComponent" … />
```

So a `type:"detail"` / `type:"dashboard"` page declaring ADR-036's page-level
`widgets[]` **never mounts `CnDetailPage` / `CnDashboardPage`** and loses its
header, `max-width`, padding, sidebar and grid discipline. hrmq's 47 detail
pages rendered at a different width from every other app's for exactly this
reason (hrmq#112, fixed in hrmq#115 by moving to `config.widgets`).

🔴🔥 **The trap is that the SCHEMA RECOMMENDS THE BROKEN SPELLING.**
`app-manifest-v2.schema.json` describes `config.widgets` as *"Legacy … In v2,
prefer top-level `pages[].widgets[]`"* — while only `config.widgets` reaches the
typed component. **The app that followed the documented advice got the worse
result, and the one ignoring the docs looked right.** 🔑 When one app renders
differently from the rest of the fleet, diff WHICH SPELLING OF THE SAME CONFIG
each one uses before suspecting CSS.

⚠️ Hosting the grid in the typed component's default slot was tried and
REVERTED: **6405 unit tests stayed green while the live page got strictly
worse** — empty body (`CnDetailPage` gates its default slot against its own
auto-body) plus a sidebar firing ~20 integration endpoints that 404.

Converting the app instead is mechanical but has two non-obvious rules:

- **`ownsTitle` types read `content.title`, not the def's `title`.** `data` and
  `related` set it, so writing only the chrome title silently untitles them —
  102 widgets in hrmq's case. `widgetDisplayTitle()` is the code that decides.
- **`type:"integration"` on a page component is NOT `widgetKey:"integration"`.**
  The page-component sense needs an `integrationId` and renders one registry
  provider; the `CnWidgetGrid` sense is `CnIntegrationWidget` with `only:`. An
  `only:"files"` widget converts to the **`files`** catalog type.

🔑 **A validator keyed to one spelling stops covering the other.**
hrmq's `check:widget-keys` only read `widgetKey`; the migration would have
narrowed it from 236 widgets to 3 while still printing PASS. Grep the checker
for the key you just moved away from. See [[patterns]] — *a check that did not
run looks exactly like one that passed*.

Related: [[two-widget-registries-with-disjoint-vocabularies]].
