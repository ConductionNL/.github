---
name: dashboard-custom-widget-slots-placement
description: "nc-vue manifest dashboard custom-widget slots map must be page-top-level (page.slots), not config.slots, or every widget shows \"Widget not available\""
metadata:
  node_type: memory
  type: reference
  originSessionId: db8cfbac-b6b4-4123-94a9-09305f93d599
  hub: hub_platform
  visibility: public
---

For a manifest-driven `type:"dashboard"` page whose custom widgets are `type:"custom"` slot components, the `slots` map (`"widget-<id>": "<ComponentName>"`) MUST sit at the **page top level — a sibling of `config`**, NOT inside `config`.

**Why:** `CnPageRenderer.resolvedSlotEntries` reads `page.slots` (not `page.config.slots`) and turns each entry into a `#widget-<id>` scoped slot that `CnDashboardPage` consumes via `<slot :name="'widget-'+item.widgetId">`. If `slots` is under `config`, the scoped slots are never wired and every custom widget falls through to the `unavailableLabel` → renders literally **"Widget not available"**. Built-in `stats-block`/`chart` widgets still resolve (different path), so the dashboard looks half-broken.

**How to apply:** match `pipelinq/src/manifest.json` Dashboard page — `slots` is a sibling of `config`. Registry entries can be `kind:"widget"` (with defaultSize/minSize/maxSize/allowedSlots/propsSchema) OR `kind:"page"`; slot resolution does NOT filter by kind (`resolveCustomComponent` called with `requireKind=null`), so either kind works as long as `.component` is set.

**GOTCHAS that hid this during the build:**
- hydra **gate-22 manifest-validation does NOT check slot placement** — `config.slots` passes schema validation, so the container reported verify-clean.
- The apply-loop container has **no browser**, so only the host browser-verify against localhost:8080 caught it (9× "Widget not available", only the stats-block resolving). This is the concrete payoff of the apply→verify→**host-test** loop's live step.
- decidesk served bundle (`/custom_apps/decidesk/js/decidesk-main.js`) has **no `?v=` cache-buster** → after a rebuild the browser serves the stale JS; `browser_close` + reopen (fresh isolated MCP context) is the reliable cache-bust, not a `?nocache=` page query (the script is a separate resource). See [[manifest-v2-renderer-chrome-gap]].

Found + fixed 2026-06-13 on decidesk-dashboard-v2-layout. The OpenSpec design.md embedded the target manifest JSON with `slots` under `config` (and the prose said "page config level" — ambiguous); the container applied it verbatim. Always write the slots map as a `config` sibling in design target-manifest JSON.
