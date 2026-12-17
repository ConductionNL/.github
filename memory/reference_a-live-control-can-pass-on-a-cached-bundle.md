---
name: a-live-control-can-pass-on-a-cached-bundle
description: "A live browser control run (old code rebuilt) passed because Chrome served the cached fixed bundle; Nextcloud's ?v= hash follows the app version, not the build"
metadata:
  node_type: memory
  type: reference
  originSessionId: 2c62981c-3408-4da8-8128-fafbfe6f8bdd
  modified: 2026-10-02T08:59:55.832Z
  hub: hub_ci-stale-world
  visibility: public
---

2 Oct 2026, keepiq passkey #744 live check. I rebuilt keepiq with the pre-fix `passkey.js` as a CONTROL, expecting the second passkey to fail. It passed. The browser had served the previous (fixed) `keepiq-main.js` from cache: Nextcloud appends `?v=<hash>` derived from the app version, which a rebuild does not change, so `transferSize` was 0 and the cached file still contained `evalByCredential`.

With CDP `Network.setCacheDisabled({cacheDisabled:true})` the control failed exactly as #744 describes, and the fixed build passed.

**How to apply:** in any live before/after or control run against a mounted app, disable the browser cache (CDP) AND assert in-page that the loaded bundle contains a marker of the variant you built. A control that passes is the signal to check what code actually ran. Same class as [[the-instrument-answers-about-something-adjacent]].

Useful for passkeys: CDP `WebAuthn.addVirtualAuthenticator` with `hasPrf: true` gives a headless PRF authenticator; `setAutomaticPresenceSimulation(id, false)` makes one authenticator stay silent, so you can pick which passkey answers. Authenticators persist on the page across `browser_run_code_unsafe` calls; `globalThis` does not.
