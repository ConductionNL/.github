---
name: duo-rod-po-wants-a-bsn-and-its-xsd-is-not-public
description: "DUO ROD-PO needs the pupil's BSN or onderwijsnummer (not the ECK iD), its message XSD/WSDL is only sent to registered suppliers via helpdeskpo@duo.nl, and learniq's adapter still deviates from the PvE"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found while building learniq's ROD adapter, 2026-09-28.

- **BSN, not ECK iD.** learniq first sent the ECK iD, which DUO does not accept. learniq #1191 added `LearnerProfile.personalNumber` + `personalNumberType`, encrypted (`x-openregister-encrypted`), readable only by administration-managers and compliance-officers, every read audited; only `RodPersonalNumberResolver` reads it.
- **Field source:** DUO "Programma van Eisen ROD-PO" v1.14.2 (15-4-2026), section 7.9.1 AanleverenAdviesVO, https://duo.nl/zakelijk/images/pve-po.pdf. The voorlopig schooladvies must also be sent (within 14 days), not only the definitief one (learniq #1221).
- **XSD/WSDL are not public:** request from helpdeskpo@duo.nl as a DUO-registered supplier. Ask for `DUO_PO_AdviesVO_V1`, the BO inschrijving contract, `DUO_PO_GeneriekBasisgegevens_V1.xsd`, `BasisSchema.xsd`, `KerntypeSchema.xsd`. The PvE names the BO contract two ways (`inschrijvenBO` / `InschrijvingBO`). How-to: integriq `docs/administrators/rod-xsd-check.md` (PR #2259).
- **Known gaps vs the PvE (waiting on the XSD):** our `inschrijving`/`uitschrijving`/`verblijfsgegevens` are not DUO messages (DUO has `AanleverenInschrijvingBO_Request`, exit = `datumUitschrijving` on it, and `AanleverenVerwijderingInschrijvingBO_Request`); `inschrijvingvolgnummer` is required; leerjaar/groep/vestigingscode sit in repeating `inschrijvingPeriodeBO`; no bedrijfsdocument is emitted (PvE 6.3); `RodBericht/stuurgegevens/body` is our own wrapper.
- **Test trap:** validate the serialised XML, not the in-memory DOM; namespace handling differs.

Related: [[dutch-schools-must-register-pupils-with-duo-rod-to-be-funded]]
