---
name: iframe-render-gate-race-blocked-load-beats-async-check
description: "Rendering an iframe before an async server framable-check resolves lets the browser's blocked-frame load event mask the fallback; sync mocks hide it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 63a0b2d5-df21-4c2f-8a5f-683d65c6c36b
  modified: 2026-07-26T09:17:02.761Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

LaunchPad iframe-embed widget (REQ-IFRAME-003, PR#17, launchpad 1.0.5-unstable.14 on development).

**The race.** The widget asks the server "is this URL framable?" (`checkIframeFramable` → `IframeService::checkFramable`, needed because the browser CANNOT distinguish an `X-Frame-Options: DENY` / `frame-ancestors 'none'` refusal from a live cross-origin embed — both leave `contentDocument` null). The check is **async**. The bug: the iframe was rendered immediately in the `loading` state, so for an XFO-DENY target the browser fired a `load` event for its own "refused to connect" page (null `contentDocument`) → `onLoad` read that as a successful cross-origin embed → flipped state to `ready` **before** the check resolved → the check's `state !== 'loading'` guard then no-oped. Result: **permanently blank frame, fallback never shown.**

**Fix.** Gate the iframe render on the check: `v-if="hasUrl && state !== 'failed' && framableConfirmed"`, set `framableConfirmed = true` only after the server returns `framable !== false`. The premature blocked-frame load can no longer fire.

**🔥 Why unit tests missed it.** The vitest mock resolved `checkIframeFramable` **synchronously** (`Promise.resolve(...)`), so the check always "won" — 26/13 tests green while the live widget was broken. Only live Playwright (watching the DOM settle over 9s) exposed it. Regression test added: assert **no `<iframe>` exists while the check Promise is still pending** (resolve it manually with a deferred, not `Promise.resolve`). Frame-attribute tests had to add `await flushPromises()` after mount since the frame no longer renders synchronously.

Lesson: a sync-resolving mock erases async ordering — when a component's behaviour depends on a race between an event and a Promise, the test must keep the Promise pending. See [[ncvue-published-dist-vue-runtime-bug]] (RUN the bundle don't grep it) — same family: green-but-dead only caught live.
