---
name: thematiq-hand-authored-dark-block-in-a-token-set
description: "A hand-designed dark mode for a thematiq token set cannot live as a `@media (prefers-color-scheme: dark)` block in css/tokens/<id>.css even though DarkPaletteService documents that path: the whole-file readers take its values as the LIGHT ones and the browser applies it over an explicit light theme. conduction-new (30 Nov 2026) ships a hand-edited css/tokens/dark/<id>.css whose header hash matches the light file, so the nightly generator skips it; `--force` would erase the design."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  originSessionId: 2596028d-e569-4410-9053-b80d05c0d374
  visibility: public
---

- Measured 30 Nov 2026: with the block in the light file, `ShippedTokenSetAuditService` (resolveDeclarations, line ~251/368), `ComplianceReportService` and `DarkPaletteService::resolveLightDeclarations` (line ~790) all call `parseDeclarations` over the WHOLE file, so the last declaration wins and the contrast report read the dark primary `#8095BD` as the light one (verdict 5.91:1 instead of 9.08:1), the shell catalogue listed dark values under light, and the var-chain control in `TokenSetContrastAuditTest` failed. Only `parseRootBlock` (token reference) reads the first `:root` block.
- The served light file would also apply the media block on `:root` to a user who chose the light Nextcloud theme on a dark OS; the generated dark file guards with `body:not([data-theme-light])`, a raw block cannot.
- What works: generate once (`php scripts/generate-dark-variants.php --force --only <id>`, vendor needed), overlay the designed values into BOTH scopes of `css/tokens/dark/<id>.css`, keep the `GENERATOR v9 ... (sha256:<hash of light file>)` header current (`isFresh` only checks version and hash in the first 512 bytes; extra comment lines after it are fine). `scripts/token-set-gate.sh` runs the generator without `--force`, so a fresh hash is what protects the design. Any edit to the light file changes the hash: regenerate, then reapply the design.
- `tests/Unit/ActionColourTokenTest::testTheDarkVariantsAreUnchanged` (line ~436) asserts the committed dark file of zuiddrecht, utrecht, rijkshuisstijl, conduction-new and wilgenboom EQUALS a forced regeneration, so a hand-designed dark file for one of those five fails it by construction; the set has to leave that list (any four prove the action-colour point) or the generator needs a sidecar for designed overrides.
- A set that is Conduction's own may vendor its wordmark (img/logos/<id>.svg from design-system brand/assets); its entry in `tests/Unit/fixtures/token-set-coverage-allowlist.json` then goes.
- Brand decisions for conduction-new (one design, applied to thematiq AND the screens' `conduction` entry in design-system preview/screens/design-systems.json): cobalt-tinted neutrals (900 ink, 700 text, 400 muted and control edges, 100 rules, 50 ground), coral-600 `#C64E0B` for every orange that carries text or a focus ring in light, KNVB `#F36C21` back in dark, 6px/10px radii. Boards hard-code the pink active-nav tint and draw rounded left-edge cards; those are board markup, not tokens.

Related: [[thematiq-token-sync-and-new-set-checklist]] [[conduction-brand-hex]] [[brand-orange-is-darkened-to-wcag-aa-c64e0b-as-one-token]]
