---
name: provincie-zeeland-brand-facts
description: "Province of Zeeland (researched 16 Dec 2026): no NL Design System theme or tokens anywhere; public May 2025 huisstijlwijzer with six RAL colours, DIN type and a line-drawn lion; Ruben confirmed 16 Dec that we have the province's permission: real logo, lijnenspel and name may ship; DIN fonts stay a foundry licence"
metadata:
  node_type: memory
  type: reference
  hub: hub_business
  visibility: public
---

Researched 16 Dec 2026 at Ruben's request, before any build. The full report is at `~/memcap-work/brand-research/zeeland/REPORT.md`, with its sources in `sources/`.

- **No NL DS setup.** nl-design-system/themes has 43 packages, and Zuid-Holland is the only province among them. There is no npm package, no shared theme from the provinces' joint body (IPO), and no thematiq set. GitHub org ProvincieZeeland exists but holds no design system. zeeland.nl runs Drupal 10 with its own CSS.
- **Brand (public "Beknopte huisstijlwijzer", May 2025):**
  - Colours (zee = sea, meekrap = madder red, land = land): zee donker #3d4853, zee licht #4f5f7a (the website uses #5c748d), meekrap licht #c2004b, meekrap donker #9d0318, land licht #82755a, land donker #6d6152.
  - Type: PF DIN Stencil for headings and DIN Next LT Pro for body text, both commercial. The free substitute is Barlow (OFL). Admins upload the real fonts through thematiq's Custom fonts, as with Roobert.
  - Logo: a lion drawn from the tide lines (the "lijnenspel").
- **Contrast:** all six colours pass AA on white. Meekrap on zee donker fails at 1.51:1. The website's link blue #0094f0 fails everywhere, so keep it out.
- **Licence:**
  - Free to ship now: colours, spacing, type scale, our own wave lines.
  - Needs the province's written yes: the logo, the word mark, the lijnenspel files, the DIN fonts, and any public demo under the real name.
  - Who decides: the head of Communicatie (communicatie@zeeland.nl).
- **Permission: we have it** (Ruben, 16 Dec 2026, after the research: "We already have Zeeland permission"). So the real logo, the lijnenspel and the real name ship, recorded as a restricted licence in the set like Zuid-Holland. The DIN fonts are not the province's to give: ship Barlow and let admins upload DIN. The research's "needs written yes" list is answered; ask Ruben for the scope only if a use goes beyond the thematiq set and demos.
- **Recommended concept:** "Getij" (tide lines breathing slowly) for light mode, "Kering" (the storm-surge barrier piers with a light sweep) for dark.

Related: [[thematiq-sets-inherit-and-stay-token-first]], [[thematiq-follows-nl-design-tokens-verbatim]], [[thematiq-token-sync-and-new-set-checklist]], [[rijkshuisstijl-is-colours-type-and-spacing-only]].
