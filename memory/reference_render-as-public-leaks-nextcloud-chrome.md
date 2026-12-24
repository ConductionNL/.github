---
name: render-as-public-leaks-nextcloud-chrome
description: "TemplateResponse::RENDER_AS_PUBLIC renders Nextcloud's own visible header (logo + instance title) above a white-label portal — invisible to every check that inspects the content area"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T20:42:05.834Z
  hub: hub_ui-layer-traps
  visibility: public
---

`TemplateResponse::RENDER_AS_PUBLIC` is **not** a bare layout. NC's
`core/templates/layout.public.php` emits:

```html
<header id="header">
  <div class="header-start"><div id="nextcloud" class="header-appname">
    …logo… <div class="header-info"><span class="header-title">Nextcloud</span>
```

Measured 2026-08-15 on portaliq's public portal, anonymous, cache cleared:
**visible, 108x33 at the top of the viewport**, plus an `entity-name` link.
A municipality's white-label portal was showing another product's brand above
its own to visitors who never logged in.

🔴🔥🔥 **It survived every earlier check because they all inspected the
CONTENT area**, where the portal rendered perfectly. Nothing looked at the bar
above it. Same hiding place as the `<title>` leak fixed the same week — the
whole class is "chrome outside the app's own DOM subtree".

✅ **`RENDER_AS_BASE`** (`layout.base.php`) emits **no header at all** — just
`<div id="content">` — while STILL emitting `emit_css_loading_tags`,
`emit_script_loading_tags` and `layout.initial-state.php`. That last part is
why `RENDER_AS_BLANK` is the wrong reach: it would also drop the header, by
shipping no assets and breaking the page.

⚠️ Losing core's skip link is fine **only if the app renders its own** —
portaliq emits a localised "Direct naar de inhoud", so core's English one was
a second, conflicting skip target.

🔑 **Assert the absence of the WORD, not just the element** — a future layout
can reintroduce branding under another selector:

```ts
await expect(page.locator('#header, header.header')).toHaveCount(0)
await expect(page.locator('body')).not.toContainText('Nextcloud')
await expect(page.getByTestId('site-page')).toBeVisible()   // still whole
```

⚠️ Check EVERY public HTML route, and the catch-all with it. portaliq had two
(`/site` and the retiring `/portal`), and `catchAll()` renders through
`index()` — a portal clean at `/portal` and branded at `/portal/invoices/456`
is still branded to the visitor.

⚠️ The unit pins live in `tests/Unit/Controller/PortalPageControllerTest.php`.
`site()` had **no** render-mode assertion at all, and the test helper
referenced a `testSiteRendersSiteTemplateAsPublic` that was never written — a
dangling reference that read as coverage which did not exist.

Related: [[api-green-is-not-ui-green]] ·
[[no-deploy-to-shared-dev-instance]] (this was found BY deploying to
the shared instance) · [[portaliq-phase-two]].
