---
name: nc-mail-blank-openregister-global-injection
description: NC Mail app renders a blank page on the dev instance — not a Mail version bug; openregister injects a forked Vue lib onto every page
metadata:
  node_type: memory
  type: reference
  originSessionId: cac89e9f-23e1-435c-9c7e-4008f9279b30
  hub: ops-incidents
  visibility: public
---

On the dev instance (NC 34.0.0, verified 2026-06-30) the **Nextcloud Mail app renders a completely blank main pane** (only header + the OpenRegister "Connect to Lead" sidebar show). Diagnosis:

- **NOT a Mail version problem.** Mail 5.9.2 AND 5.9.3 both blank; both declare `min-version=32 max-version=35` (NC34-supported) and the appstore lists them as current NC34 releases.
- **Mail's JS actually works** — console logs `mail: Init after app creation` then `mailbox 1 synchronized, 0 new, 8 changed`. The app boots and syncs; only the **rendered view is detached/invisible**.
- The **Mail page uniquely lacks the `#content-vue` mount wrapper** that every other app (Files/Dashboard/pipelinq) gets client-side. (`#content-vue` is created client-side; server HTML has it for none of them.)
- **Prime suspect:** openregister's `IntegrationGlobalScriptListener` (lib/AppInfo/Application.php ~line 2120) binds `BeforeTemplateRenderedEvent` and runs `Util::addInitScript('openregister','openregister-integration-global')` on EVERY full-page render. On the Mail page this pulls in `openregister-integration-global.js`, `openregister-openregister-vendor.js`, the **entire `openregister-nextcloud-vue_src_index_js.js`** (a fork of @nextcloud/vue), `CnApp…`/`CnAdminSettingsShell…` chunks, plus `openregister-mail-sidebar.js` + `openregister-push-client.js`. Loading a second, forked Vue component library on Mail's own page is the likely cause of the broken mount. pipelinq also leaks its initial-state onto the Mail page (via its AppHost global registration).

Not yet definitively confirmed which injected script breaks the mount — clean confirmation needs neutralizing the openregister client injection (cache-busting the `?v=` token) or testing in an isolated instance. Disabling openregister to test is NOT viable — see [[openregister-disable-cascade-500]]. Related: [[dev-container-topology]], the `or-mail-sidebar-root--connections-disabled` class is the Mail sidebar's own state, unrelated.
