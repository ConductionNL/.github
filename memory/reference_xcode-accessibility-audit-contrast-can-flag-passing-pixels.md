---
name: xcode-accessibility-audit-contrast-can-flag-passing-pixels
description: iOS performAccessibilityAudit flagged an enabled Edit button whose pixels are 7.1:1; measure the screenshot before trusting or excluding a contrast finding
metadata:
  node_type: memory
  type: reference
  originSessionId: 2c62981c-3408-4da8-8128-fafbfe6f8bdd
  modified: 2026-10-07T14:57:29.091Z
  hub: hub_ui-layer-traps
  visibility: public
---

On keepiq #1181 (2026-10-06), Xcode's `performAccessibilityAudit` kept flagging "Contrast failed" on the item detail's Edit button. Setting an explicit tint changed nothing. A pixel sample of the CI screenshot showed Edit as #0055B3 on #FFFFFF (7.1:1), identical to the Move button right below it, which passed. Three CI rounds (~40 min each) went into guessing before the pixels were measured.

Other audit findings that were real or structural, not colour:
- Contrast on a **disabled** button (the field still empty): WCAG 1.4.3 exempts inactive controls.
- Contrast under iOS 26's **scroll edge effect** near the navigation or tab bar; the "no element" variant was a row half under the tab bar.
- **textClipped** on a long value with no spaces (a URL). Zero-width spaces after `/ . @` fixed it. Holding the TOTP countdown still did NOT (a wrong theory, reverted).
- A disabled SecureField's placeholder flagged as clipped static text. Hiding the field when the option is unavailable fixed it.

**How to apply:** on a contrast finding, sample the element's frame in the audit's own screenshot first (most frequent colour = background, next clearly different colour = text, WCAG ratio). The keepiq test now does this in `A11yExclusions.measuredContrast` and excludes only at ≥4.5:1, so a colour that really fails still counts. Related: [[the-instrument-answers-about-something-adjacent]].
