---
name: a-docusaurus-nl-page-override-replaces-the-english-page-whole
description: "On conduction.nl a page under i18n/nl/docusaurus-plugin-content-pages replaces the English page entirely, so a component added to src/pages never reaches the Dutch site; the NL contact and support pages had no forms at all"
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  harvested_from: 741fa9c3-48b2-467d-ab04-59de3374f440.md
  visibility: public
---

2026-09-19, conduction-website#204 (enquiry forms). The EN build had 1 form on `/contact` and 2 on `/support`; the NL build had **zero** on both. Not a regression: `i18n/nl/docusaurus-plugin-content-pages/*.mdx` are full replacements of the English pages, and the Dutch ones had been written without the forms. Shipping as planned would have put an English-only contact form on a Dutch company's site.

Fix was to build the NL section from the EN markup, replacing only visible strings, so layout, design tokens and field names cannot drift. Two traps met doing it:
- A translation map written from what I expected the page to say missed two real strings ("I want to be a partner", "Submit application"). Sweep the OUTPUT for leftover English instead of trusting the map.
- `name="country"` must stay English: it is the posted field name and the form component's label map keys on it. Translating it drops the field silently.

**How to apply:** every change to a page in `src/pages/` needs the same change in its `i18n/nl/...` override, if one exists. Verify in the BUILT HTML of both locales (count forms and honeypots), not in source.

Related: [[conduction-website-publish-flow]]
