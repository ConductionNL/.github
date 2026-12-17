---
name: a-css-display-rule-overrides-the-hidden-attribute
description: "A stylesheet rule like label { display: block } beats the browser's own [hidden] rule, so code that sets hidden leaves the element on screen; keepiq's extension popup showed a stale Hours field and an empty account bar"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: 2c62981c-3408-4da8-8128-fafbfe6f8bdd.md
  visibility: public
---

keepiq browser-extension popup, 2026-10-04 (#1152). The Send form set `hidden` on the Hours label when expiry was not Custom, yet "Hours 24" stayed visible next to a 1-hour expiry. Cause: `label { display: block }` in `popup.css`; the user-agent `[hidden] { display: none }` has lower priority than any author rule that sets `display`. The same cause showed an empty account bar on the pairing view.

Fix: `[hidden] { display: none !important; }` in the stylesheet. Tests in `tests/extension/popupDetails.spec.js` load `popup.css` into jsdom and assert what is on screen, not the attribute; they fail with the old CSS. Found while capturing screenshots for the docs.

Related: [[playwright-reads-hidden-text-and-misses-a-new-tab]] [[keepiq-browser-extension-and-mobile-apps]]
