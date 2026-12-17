---
name: a-cross-app-leafs-js-half-was-never-loaded
description: "ADR-066 leaves registered server-side, passed gate-24 on BOTH halves, and rendered NOTHING on a consuming app's page: no code path ever enqueued the providing app's bundle. humaniq-hours was dark on dossiq for its whole life."
metadata:
  node_type: memory
  type: reference
  originSessionId: cf0490cd-c7d0-4f66-8315-904cf1e22538
  modified: 2026-09-04T05:54:23.858Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **A cross-app leaf's CLIENT half is never loaded on another app's page.**
The descriptor reaches OCS capability discovery and every server-side consumer,
`LeafRegistry::getDescriptors()` returns it, and **gate-24 goes green on both
halves** — while the surface renders nothing at all.

Measured 2026-09-04 across three codebases, exhaustively:

| where | what I found |
|---|---|
| `openregister/lib` | EVERY `Util::addScript()` / `addEntryScripts()` names `'openregister'` itself |
| `@conduction/nextcloud-vue` dist | `createElement("script")`: **0** occurrences. No dynamic injection |
| humaniq, planninq `lib/` | no `BeforeTemplateRenderedEvent` listener at all |

A leaf's Vue components live in the PROVIDING app's bundle, and Nextcloud serves
only the current app's scripts. So `humaniq-hours` has been dark on every dossiq
case page for as long as it has shipped.

## The decoy

`IntegrationGlobalScriptListener` looks like it covers this. Its docblock even
says it lets "any leaf app's Path-2 component" render in a consuming app. It
does NOT: it loads **openregister's own** `openregister-integration-global`
bundle, which installs the registry and populates it with OpenRegister's
built-ins. That bundle cannot contain a sibling app's components.

🔑 **Read what a script tag actually loads, not what the listener's comment
claims it enables.**

## What works TODAY instead

A declarative widget on the other app's register, declaring **`requiredApp`**.
nc-vue's schema documents the behaviour: "When the app is absent the widget
renders its normal chrome and a set-up state and issues NO request." That is the
same safety property the leaf was chosen for, and gate-55 (merged 2026-09-02)
polices it precisely because reading a foreign register is legitimate and
common. See [[gate-55-cross-app-widget]].

## The fix

`openregister` `LeafScriptListener` (this session) enqueues each providing app's
dedicated `<app>-leaves` entry on pages of apps that ship their own register
descriptor. ⚠️ **Never the main bundle**: `planninq-main.js` is 13.57 MiB,
`planninq-leaves.js` is **0.19 MiB** — 71x, and the main bundle would land on
every page of every consuming app.

Related: [[present-is-not-wired]] · [[a-registry-normaliser-drops-any-key-not-in-its-list]] · [[referencetype-must-be-the-integration-id]]
