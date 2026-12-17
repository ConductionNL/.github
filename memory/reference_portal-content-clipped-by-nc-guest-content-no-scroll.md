---
name: portal-content-clipped-by-nc-guest-content-no-scroll
description: "A public NC SPA mounted in guest #content is clipped (overflow:clip, fixed height) — below-fold content is UNREACHABLE unless the app owns its own scroll; masqueraded as a Playwright \"element outside viewport\" flake"
metadata:
  node_type: memory
  type: reference
  originSessionId: 639d92bb-d19d-4ee2-b787-6797e2f3cc4c
  modified: 2026-07-30T20:14:01.568Z
  hub: hub_ui-layer-traps
  visibility: public
---

Portaliq's public portal (React SPA mounted as `<div id="portaliq-portal">` in NC's **guest** `#content`) had its file-download button — and anything below ~670px — **clipped and unreachable**: you could not scroll to it.

🔑🔥 **NC's guest `#content` is `position: fixed; height:<viewport>; overflow-y: clip`.** The app is expected to own its INTERNAL scroll. The portal shell had `min-height:100vh` + `overflow: visible`, so content taller than the viewport (a detail card + its attachments list) overflowed the clipped `#content` with **no scroll container at all** (`scrollIntoView` was a no-op; `document.scrollingElement.scrollHeight === clientHeight`). Fix = give the mount node its own scroll:
```css
#portaliq-portal { height: 100%; overflow-y: auto; }
```
(commit d235e4d, `src/portal/theme.css`). This is a real UX bug on any short viewport, not just a test artifact.

🔑🔥 **It masqueraded as a Playwright flake.** The `portal-document-download` e2e hung at `page.waitForEvent('download')` for 90s. `expect(button).toBeVisible()` PASSED (it's in the a11y tree) but `button.click()` retried forever — *"element is visible… scrolling into view… element is outside of the viewport"* — because nothing could scroll it into the 720px viewport, so the click never landed and no download ever fired. The backend + download JS were 100% correct the whole time (curl + a direct in-browser `fetch→blob→anchor.click()` both produced a real download with `Content-Disposition: attachment`). ⚠️ Under load it ALSO 503'd → same red herring twice; don't stop at "flaky box."

🔑 Diagnosis path that worked: reproduce the exact click via `el.click()` in [[browser-pool-shares-one-chrome]] MCP → download fired ✓ → then walk the ancestor chain computing `overflowY`/`scrollHeight` vs `clientHeight` to find NO scrollable ancestor and the `overflow:clip` fixed `#content`. Related: [[api-green-is-not-ui-green]], [[nc-immutable-cache-bust]] (Playwright fresh context dodges the stale-`?v=` bundle trap).
