---
name: ncvue-config-token-currency-crash
description: nc-vue widgets must resolve @config.* format tokens before Intl.NumberFormat or currency crashes
metadata:
  node_type: memory
  type: reference
  originSessionId: 39446077-811b-46ad-9b7f-2e046215a083
  hub: hub_platform
  visibility: public
---

nc-vue stat-family widgets take `content.format.currency` which manifests often
set to the declarative token `"@config.currency"` (resolves to the app's
configured reporting currency via the `cnAppConfig` inject). If a widget passes
`fmt.currency || 'EUR'` **straight to `Intl.NumberFormat`**, the literal
`"@config.currency"` is truthy → fallback never fires → `RangeError: Invalid
currency code : @config.currency`, which aborts the render and blanks the
widget.

Canonical pattern (see `CnStatWidget`): inject `cnAppConfig`, add `configCtx` +
`resolvedFormat` computeds that run `resolveFilterValue` over
`currency`/`prefix`/`suffix` and set an unresolved required token to `undefined`
so the default (EUR/empty) applies. `formatNumber`/`formattedValue` read
`resolvedFormat`, never `content.format` directly.

Was missing in `CnDeltaWidget` + `CnGaugeWidget` → crashed pipelinq's Commercial
overview. Fixed on nc-vue `beta` (Codeberg PR #70). Any new format-aware widget
must follow the resolvedFormat pattern. See [[vue-logic-in-ncvue]].

pipelinq deps that must be enabled for the app to load past the "Required apps
are missing" screen: `openconnector`, `deck`, `timemanager`.
