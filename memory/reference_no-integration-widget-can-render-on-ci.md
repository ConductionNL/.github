---
name: no-integration-widget-can-render-on-ci
description: "OpenRegister gitignores /js/ and force-tracks three files that do not include openregister-integration-global; CI installs it with composer only, so the shared client integration registry never exists and NO integration widget can render there, for any app."
metadata:
  node_type: memory
  type: reference
  originSessionId: 8bc7dafc-e39d-442f-a2e7-ef148542c47c
  modified: 2026-09-07T20:45:00.000Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

🔴🔥 **NO `type: "integration"` WIDGET CAN RENDER ON CI, FOR ANY FLEET APP.**

A leaf widget resolves its renderer through OpenRegister's shared client
registry at `window.OCA.OpenRegister.integrations`, installed by the
`openregister-integration-global` bundle via
`IntegrationGlobalScriptListener` → `Util::addInitScript()`.

Measured 2026-09-07:

| | |
|---|---|
| openregister `.gitignore` line 23 | `/js/` |
| `git ls-files js/` | **3** files: `openregister-flow-operator.js`, `openregister-push-client.js`, `openregister-push-sw.js` |
| integriq CI job log | `Installing composer dependencies for openregister...` — **no `npm ci`, no build** |

`openregister-integration-global.js` is not one of the three. On CI the file
does not exist, `addInitScript` points at nothing, the registry is never
installed, and every integration widget renders **nothing**.

⚠️ **It fails silently in the worst way**: the schema declaration is fine
(`configuration.linkedTypes` is stored, and a spec asserting it PASSES on CI),
the page mounts, and only the widget is missing. The obvious reading is "the
leaf is broken".

🔑 **Probe the registry before asserting a widget renders**, and skip with that
reason when it is absent:

```js
const hasProvider = await page.evaluate(() =>
  typeof window.OCA?.OpenRegister?.integrations?.has === 'function'
  && window.OCA.OpenRegister.integrations.has('files'))
```

Verify BOTH directions: point the probe at a provider id that does not exist
and confirm the test SKIPS rather than passes. Otherwise the guard is the
[[a-test-that-feeds-two-different-literals-tests-not-equals]] shape.

Do NOT drop the assertion: split the spec so the half that does not need a
renderer (no credential reaches the page; the object is unchanged) still runs
everywhere.

Related: [[a-cross-app-leafs-js-half-was-never-loaded]] · [[occ-upgrade-refetches-the-app-and-deletes-src]]
