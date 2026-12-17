---
name: a-registry-normaliser-drops-any-key-not-in-its-list
description: "nc-vue's integration registry.register() copies a FIXED key list; a new descriptor key vanishes at registration while source, build and bundle all still show it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 37aa3d96-2cb3-4d95-a929-9ec0a132d892
  modified: 2026-09-03T14:04:49.825Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`createIntegrationRegistry().register()` in `nextcloud-vue/src/integrations/registry.js`
builds a **normalised** object by copying a fixed set of keys and dropping
everything else. A descriptor key that is not named in that constructor never
reaches a consumer, and nothing warns.

**What it cost.** I added `bareWidget: true` to the `notes` descriptor so a
tabbed panel would render the widget surface instead of the sidebar one. It was
in the source. It survived the build. It was present in the published 2.35.0
`dist`. And `window.OCA.OpenRegister.integrations.get('notes').bareWidget` was
`undefined`. The tabbed panel silently kept the sidebar component, and every
static check I ran agreed with me.

🔑 **The tell**: the live descriptor carried `mount`, `renderMode`, `surfaces`,
`available`, `offlineConfig`, `__libOwned` — keys my object never declared. A
descriptor with keys you did not write is a normaliser's output, not yours.

🔑 **Adding a descriptor key means editing the normaliser too**, and the test
must assert what `reg.get(id)` RETURNS, not what the descriptor declares.

⚠️ Compounding trap: **openregister's bundle owns the registry.** Its bootstrap
calls `registerBuiltinIntegrations()`, so a leaf fix reaches the fleet only when
**openregister** is bumped and rebuilt. dossiq bumping its own copy changed
nothing, which is how the same fix looked broken twice for two different
reasons. See [[a-newer-version-number-is-not-evidence-the-fix-is-in-it]].

This feature was wrong three times in a row, each time looking right:
1. concluded `CnNotesCard` was chromeless by grepping its CSS **class**, when the
   chrome came from the `CnDetailCard` it **wraps** → card-in-card shipped;
2. the opt-in reached the component but nested a card in the tab panel;
3. the flag never survived registration.

🔑 The general rule: **ask what the RUNNING system reports, not what the source
says.** Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]].
