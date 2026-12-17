---
name: conduction-company-details
description: Real legal/contact details for Conduction BV. Use these on stationery, invoices, contracts, signatures, never placeholder addresses or KvK numbers.
originSessionId: 02c2ce6f-5d8d-4e07-b73d-b7565df38682
metadata:
  type: project
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
Verified from conduction.nl on 2026-04-30:

- **Company name:** Conduction BV
- **Address:** Lauriergracht 14h, 1016 RL Amsterdam, Netherlands
- **Phone:** +31 (0)85 303 6840
- **Email:** info@conduction.nl
- **KvK (Chamber of Commerce):** 76741850
- **BTW (VAT):** NL860784241B01
- **Hours:** Mon-Fri 9:00-17:00
- **Parking:** Q-park Marnixstraat 250
- **IBAN:** not published on the public site (ask the user before putting one on print artefacts)

**Why:** earlier print artefacts shipped with placeholder values (Maria Montessorilaan Zoetermeer, KvK 50615773, BTW NL852825897B01, phone +31 70 756 1240). The user caught it and asked for real data on all stationery. Wrong details on a public PDF embarrass the brand and create legal/billing risk.

**How to apply:** any new business card, letterhead, invoice, quote, envelope, signature, or contract template gets these exact values. The phone +31 70 756 1240 that appears in design-system/preview/pages/about.html is stale legacy data; do not propagate it. If you need IBAN before the user provides it, use a `{{ IBAN, te bevestigen }}` placeholder, do not invent one.
