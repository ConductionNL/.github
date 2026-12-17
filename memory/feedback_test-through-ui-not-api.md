---
name: test-through-ui-not-api
description: "When testing/reviewing the app, drive the real UI (clicks/typing), not programmatic store/API calls"
metadata:
  node_type: memory
  type: feedback
  originSessionId: f3a1fe63-be5a-4305-b0f1-e8e204a3bca0
  hub: working-style
  visibility: public
---

When testing or reviewing app behaviour in the browser, **drive the actual UI** — click the real buttons/menus, select from the real dropdowns, type into the real fields, click the real Add/Save. Do **NOT** shortcut via programmatic store/vm calls (e.g. `store.addWidgetToDashboard(...)`, setting `vm.isEditMode=true`, `vm.isCustomWidgetModalOpen=true`).

**Why:** the API path bypasses the very things under test — the modal flow, field validation, the registry's default content, event wiring, the Add/Save buttons. It also lets *my own* wrong sample content create false signals: during the widget review (2026-06-23) I added widgets with hand-written content via the store and got false "bugs" (video showed "No video URL configured", quicklinks empty) only because I used the wrong keys (`url` vs `videoUrl`, `sections` vs `links`) — a real UI add (form pre-fills registry defaults) would never have produced those.

**How to apply:** open the cog menu → click the real "Add custom widget…"/Edit items; in the modal use `selectOption`/real `click`/`type` + the real **Add/Save** button; verify the rendered result. Reserve store/vm reads for *assertions only* (reading state to check an outcome), never for performing the action being tested. Real mouse-event drag tests (Playwright `mouse.down/move/up`) are fine — that IS the UI. [[bind-mount-app-for-testing]] [[playwright-ui-only-newman-api]]
