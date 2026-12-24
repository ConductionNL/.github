---
name: rijkshuisstijl-is-colours-type-and-spacing-only
description: "The Rijkshuisstijl may be used as colours, type scale and spacing only: logo, beeldmerk, wordmark and RijksoverheidSans are reserved for the central government, so thematiq's set and the /screens example carry no logo and fall through to Fira Sans."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

Recorded 17 Oct 2026 (lane SCR-RIJK, thematiq#1342 and design-system#274).

- **Licence.** `@rijkshuisstijl-community/design-tokens` (npm, 18.0.1 on 17 Oct 2026) ships a LICENSE.md that says the open source licence does NOT apply: logo, beeldmerk, house style and the fonts RijksoverheidSans/RijksoverheidSerif are the Rijksoverheid's, usable only on a commission for it. Thematiq keeps the set `restricted: true` behind the licence gate. On /screens the style is labelled "Rijkshuisstijl (voorbeeld)", has no logo set of its own and every board keeps the Zuiddrecht logo.
- **Values.** The package publishes colours as `oklch()`; convert to sRGB (lintblauw 500 #154273, 600 #162f50, donkerblauw 500 #01689b, hemelblauw #007bc7, cool-grey 900 #0f172a / 600 #475569 / 500 #64748b). Font stack falls through to Fira Sans, the package's own fallback. Two upstream values fail AA and were not taken: cool-grey 400 #94a3b8 as a control border (2.56:1), oranje #e17000 as text (3.22:1); hemelblauw passes with no margin (4.51:1).
- **Where it lives.** thematiq: `css/tokens/rijkshuisstijl.css` (hand-mapped, header names the release), `token-sets.json` licence block, `docs/reference/token-set-licences.md` row, `tests/Unit/RijkshuisstijlTokenSetTest.php`. design-system: `preview/screens/design-systems.json` entry (plus `design-systems.html` card, `i18n.nl.json`, `screens.json` designSystems, `build.py` DESIGN_SYSTEMS, `index.html` count), `screens-src/rijkshuisstijl/cunningham/`.
- **Thematiq mechanics.** After editing a light set: `php scripts/generate-dark-variants.php --only <id>` (the dark file carries the light file's sha256; it snaps the hero tokens to #111111 for zuiddrecht too, a generator trait). Then `npm run audit:token-sets:check`, stylelint and prettier on the file. The whole-suite `phpunit -c phpunit-unit.xml` fatals on development (`Trait ...Support\RestrictedSetFixture not found`): run the token-set tests file by file.
- **Rendering /screens locally.** Ports 8765 and 8793 were other sessions' http.servers; pick a high port, check `ss -ltn` and that the PID you recorded is the listener, or the "served" JSON is another checkout's. The `?ds=` id must exist in `design-systems.json`; otherwise theme.js silently falls back to the default and the screenshot looks like Conduction.

Related: [[most-thematiq-token-sets-did-not-fully-style-an-instance]] · [[thematiq-follows-nl-design-tokens-verbatim]] · [[screens-on-identity-conduction-nl]]

- 17-18 Oct 2026, Ruben's later decisions for the /screens style (design-system #277, #281, #285, #287): it stays "Public, labelled as example"; instead of a real Rijks logo it uses our OWN SVG crown ("use an svg of crown instead of normal rijks logo"). Ruben rejected the first crown as "way too modern and simple"; it was redrawn as a classic heraldic crown (jewelled band, pearl rim, arches with pearls, orb and cross), with a bolder silhouette for the 36 px header bar and the engraved version for large sizes. The header follows his dossiq example: a narrow lintblauw vertical bar from the top edge past the header with the white crown near its foot, then the fictional organisation "Ministerie van Voorbeeldzaken" (his choice) above the app name; each design system has its own organisation-name and header-style setting, so the other styles keep "Gemeente Zuiddrecht".
- Trap: #281 put the bar only on the zuiddrecht copy of the header; werkplek and the school sets have their own header sources and kept the old header until #285. Check every header source when changing the header.
- Ruben 18 Oct: the style must be built on NL Design System through thematiq's Rijkshuisstijl tokens, translated the way thematiq does for real apps, not through the Cunningham mapping (removed in #287). Still Fira Sans; font sizes are drawn into the boards, so they don't change with the style.
