---
name: edusources-search-is-anonymous-bulk-needs-a-surf-token
description: "Tested 5 Nov 2026: Edurep SRU is a free, open, keyless search over ~495k Dutch learning materials for every sector (Wikiwijs, Schooltv, SURFsharekit, hbo/wo) with level/licence/format/collection filters, facets and id lookup; Edusources has NO reachable public API (old harvester host is dead, edusources.nl uses Next server actions)"
metadata:
  node_type: memory
  type: reference
  hub: hub_business
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-05T11:51:19.892Z
  visibility: public
---

Tested live on 5 Nov 2026 for learniq's open learning material search (decision 376).

**Edurep (Kennisnet), the one to build on:**
- Endpoint: `https://wszoeken.edurep.kennisnet.nl/edurep/sruns?operation=searchRetrieve&version=1.2&query=<CQL>&recordSchema=lom&maximumRecords=<n>&startRecord=<k>`. No key, about 0.3 s per call. Kennisnet's site calls it "gratis dienstverlening … voor alle sectoren" with 3M+ searches a month. Signing up (support@kennisnet.nl) is only for parties that SUPPLY metadata.
- Records arrive as escaped IMS LOM 1.2 XML (`czp:` namespace) inside `srw:recordData`. They carry title (nl and en), description, `location` (url), licence URL or code in rights, makers as vCard `FN:`, educational context and format.
- CQL indexes that work: `lom.educational.context=PO|VO|HBO|WO|HO|BVE|SO|...`, `lom.rights.copyrightandotherrestrictions=cc-by|cc-by-40|...`, `lom.general.language=nl`, `lom.technical.format=...`, `meta.repository.id=<collection>`, `schema:educationalLevel=PO`. Facets: `x-term-drilldown=<index>:<n>`.
- Lookup of one record: query the quoted record identifier (`"<recordIdentifier>"` or its last part).
- Limits: `maximumRecords=1000` returns nothing (keep pages small). `startRecord=1000` works.
- Collections (Dutch, counts): artik 212k, KlasCement 86k (Belgian, Flemish), wur_staff 65k, WikiwijsDelen 38k, wikiwijsmaken 34k, metaplus 25k, Schooltv 19.5k, WikiwijsToetsen 3.9k, surfsharekit 1.6k (3.1k all languages), plus aeres, vhl and MedischOnderwijs. hbo and wo material is in it too.
- Tested 6 Nov: `maximumRecords=0` with `x-term-drilldown` returns counts only. A CQL `NOT` on `lom.rights.copyrightandotherrestrictions` returns ZERO results (no diagnostic), in every form tried; `NOT` works on format, context and `meta.repository.id`. To leave out a licence, OR all the other values, including `yes`, `no` and unversioned `cc-by-nd`. Multi-select facets: one counts-only call per filter group with a filter set (integriq#3039).
- Licence values include `yes` (rights apply, URL in the description) and `no`, so map them carefully.

**Edusources (SURF):** no public API reachable. `harvester.prod.surfedushare.nl` CNAMEs to an AWS ELB that no longer resolves. The new edusources.nl (Next.js) searches through server actions; only `/api/autocomplete` is a plain endpoint. Its material pages are HTML, so scraping would be the only way, which we don't do. Its main source, SURFsharekit, is already partly in Edurep.

**Why:** an earlier pass took SURF's harvester code as proof of a usable API and drafted emails asking questions we could answer by testing. Ruben: test the API before asking anyone.

**How to apply:** build on Edurep only, with `meta.repository.id` as the source filter (Wikiwijs, Schooltv and so on) and context mapped from the school profile. Ask SURF only about a supported Edusources API; Kennisnet needs no request to search. Related: [[slo-curriculum-api-needs-a-registered-key]], [[lesson-sharing-platforms-failed-twice-at-moodle]].

- Schooltv is link only. The schooltv.nl FAQ allows embedding the player "alléén voor eigen, niet-commercieel gebruik door particuliere eindgebruikers", and the gebruiksvoorwaarden pages on schooltv.nl, ntr.nl and npo.nl are 404 (5 Nov 2026).
- Built as integriq #3024 and learniq #2111/#2124. Every record is added as a link because integriq has no download operation.
- SURF was emailed on 5 Nov (decision 378).
