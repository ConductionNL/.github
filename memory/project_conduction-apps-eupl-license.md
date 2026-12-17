---
name: conduction-apps-eupl-license
description: "All Conduction apps are EUPL-1.2 canonically; AGPL in nextcloud/info.xml or README is the Nextcloud-store-listing workaround, not a real license."
metadata:
  node_type: memory
  type: project
  originSessionId: 9f3ddd22-0fd9-4706-a71a-d1c2d2e11d2e
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

All Conduction apps are licensed EUPL-1.2.

**Why:** EUPL-1.2 is Conduction's chosen license for the whole fleet; it's the public-tech license that aligns with the company's open-source, government-facing positioning. The Nextcloud app store, however, does not include EUPL in its license picker, so app entries that need a store listing declare AGPL there (and sometimes mirror that in `appinfo/info.xml` and the README) because AGPL is the closest copyleft option the store supports.

**How to apply:**
- For taglines, marketing copy, /apps/<slug> ledes, schema.org `license` fields, legal questions: treat **EUPL-1.2** as canonical. The license URL is `https://eupl.eu/1.2/en/`.
- Do NOT flag a discrepancy when a Conduction app's `appinfo/info.xml` says AGPL while the marketing site says EUPL. That's the documented store-listing workaround, not a contradiction. Memory of which apps surface this discrepancy: mydash, but the pattern likely applies to any app that ships to the Nextcloud app store.
- This is what [[conduction-brand-hex]] etc. are to brand: a canonical fact future research / drafting agents should not re-litigate. Related: [[conduction-company-details]].
