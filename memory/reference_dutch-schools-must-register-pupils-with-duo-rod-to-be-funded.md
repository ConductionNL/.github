---
name: dutch-schools-must-register-pupils-with-duo-rod-to-be-funded
description: "Dutch schools get funding only if pupil data is in DUO's ROD (ex-BRON): fixed inschrijving fields, 7 and 14 day deadlines, schooladvies dates, 16-hour leerplicht report; researched 2026-09-25 for learniq"
metadata:
  type: reference
  node_type: memory
  hub: hub_business
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Agent web research of 2026-09-25 for learniq (PO, VO where it differs). Sources were duo.nl, poraad.nl, edustandaard.nl; several DUO pages failed to fetch, so re-verify dates before quoting them to a customer.

- **ROD (Register Onderwijsdeelnemers, formerly BRON)** is the funding condition (WPO bekostiging plus Wet persoonsgebonden nummer). Wrong ROD data on the final deadline costs funding.
- **Required at inschrijving (regular basisonderwijs):** BSN or onderwijsnummer, volgnummer inschrijving, instellings-, vestigings-, onderwijsaanbieder- and onderwijslocatiecode, inschrijfdatum and begindatum periode, leerjaar, groep. Conditional: uitschrijfdatum, NNCA (nieuwkomer), pedagogisch concept (Montessori, Dalton), VVE, OPP begin and end.
- **Deadlines:** inschrijving into the LAS within 7 days; OPP start date within 14 days.
- **Schooladvies:** voorlopig given 10 to 31 January and sent within 14 days; definitief sent by 7 April; coded scale 0 to 80; DUO signal 168 for a groep 8 pupil without advies. Since 1 August 2026 "met LWOO" can no longer be added.
- **Retention:** DUO keeps PO pupil data up to 5 years after the last inschrijving.
- **UWLR 2.3** (Edustandaard) moves pupil data and results between LAS/LVS and publishers, keyed on the ECK iD (falls back to the LAS key); no longer developed as an overarching agreement.
- **Leerplicht:** 16 lesuren unexcused absence within 4 weeks must be reported to the verzuimloket.

**Why:** these are learniq's statutory capability rows; without this note the research must be redone.
**How to apply:** use for specs and pitches; source list in the learniq corpus `market-intelligence/learniq/_round1/recon/`. Message-level ROD details: [[duo-rod-po-wants-a-bsn-and-its-xsd-is-not-public]].

Related: a private note, [[a-handler-that-listens-for-an-event-name-nothing-emits]]
