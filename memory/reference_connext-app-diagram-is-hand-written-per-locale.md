---
name: connext-app-diagram-is-hand-written-per-locale
description: "The Connext page (www.conduction.nl/connext) hardcodes its Workspace Apps diagram in connext.mdx per locale, so a new or renamed fleet app is missing there until someone adds it to both the EN and NL page by hand."
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  harvested_from: e37d5442-3637-472a-94b1-691c69e2eb20.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

"Connext" in Ruben's questions means the page www.conduction.nl/connext in the
conduction-website repo (branch off `development`). Its app diagram is hand-written in
`connext.mdx`; it is NOT generated from `src/data/apps-catalog.js`. So an app can have a
product page (/apps/<id>), a catalog entry, a glyph and a docs site and still be absent
from Connext.

Measured 2026-10-08: Planninq and Humaniq were missing from the Workspace Apps panel on both
locales, the Dutch page also lacked Learniq, and the Dutch Technical Core list lacked
Versioniq. Fixed (except Versioniq) in ConductionNL/conduction-website#241.
- The EN and NL pages drift independently: the NL page used inline icons, no links, and
  needed its own `AppGlyph` import before it would parse.
- A Connext e2e (the rename test) now asserts the page names Learniq, Planninq and Humaniq;
  extend that assertion when adding an app.
- Verify with a full Docusaurus build; both locale outputs must contain the new names.

**How to apply:** when an app is added to the fleet or renamed, check Connext on both
locales, and compare the EN and NL lists against each other, not only against the catalog.

Related: [[deskdesk-planix-are-tutorials]] [[fleet-iq-renaming]]
