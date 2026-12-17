---
name: theme-js-swaps-every-bare-gemeente-zuiddrecht-and-data-sc-org-in-org-set-boards
description: On /screens, theme.js rewrites any text node that reads exactly "Gemeente Zuiddrecht" and every [data-sc-org] element to the chosen design system's orgName, also on kvk, rijkshuisstijl and frankendesk boards; keep a literal name with a non-breaking space or without the attribute
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  date: 2026-12-02
  visibility: public
---
# theme.js swaps the bare board organisation name on every set

**Seen 2 Dec 2026**, drawing the PortalIQ portals (design-system #1320). A list item "Gemeente Zuiddrecht" on a rijkshuisstijl board rendered as "Ministerie van Voorbeeldzaken", and the La Frankendesk portal header's ministry name rendered as "La Frankendesk".

Why: `preview/screens/theme.js` collects every text node whose trimmed value equals `data.boardOrg` ("Gemeente Zuiddrecht") and writes the active system's `orgName` into it, and does the same for every `[data-sc-org]` element. It runs on every themable set, not only Zuiddrecht.

Rules:
- A literal organisation name that must stay: write it as `Gemeente&#160;Zuiddrecht` (one text node, no longer equal) or inside a sentence.
- Put `data-sc-org` only on the line that should follow the design system; a fictitious ministry name in a portal header gets no attribute.
- Check with a full-size Chrome render of the flattened board (`?ds=<set>`), not the thumbnail; the swap happens in the browser.

Related: [[screens-org-name-follows-the-template-only-where-tagged]], [[design-system-board-sources-five-traps]].
