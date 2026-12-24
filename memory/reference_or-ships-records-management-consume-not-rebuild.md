---
name: or-ships-records-management-consume-not-rebuild
description: "OpenRegister ships a FULL Archiefwet stack (selectielijsten, destruction+certificate, holds, MDTO-XML, SIP/BagIt, e-depot) — consume it; and `_retention` is a transient TTL view, NOT the Archiefwet field"
metadata:
  node_type: memory
  type: reference
  originSessionId: 49378b68-cd0b-446a-b744-4388929d2015
  hub: or-gotchas
  visibility: public
---

🔥 **Before speccing records management / archiving in ANY leaf app, inventory OpenRegister first.** Verified first-hand 2026-07-17 at openregister `ebedbdd5a`; decidesk's flagship `records-management-archiving` spec had **5 of 9 requirements rebuilding shipped OR code** and shipped that way in PR #344 before being corrected in #346.

**OR already ships** (all real, routed code — not specs):
- `lib/Db/SelectionList.php` + mapper — selectielijsten as first-class entities (category, retentionYears, action, schemaOverrides, organisation)
- `lib/Service/RetentionService.php:137` `applyArchivalMetadata()` (called from `SaveObject.php:3300`) + `lib/Service/Archival/ArchiefactiedatumCalculator.php` (afleidingswijzen `afgehandeld`/`eigenschap`/`termijn`) — resolves archiefnominatie/bewaartermijn/archiefactiedatum. **Leaf apps must NOT compute disposition dates.**
- `lib/Service/Archival/DestructionService.php` + `lib/Db/DestructionList.php` + DestructionCheckJob/DestructionExecutionJob + approval routes; emits a `verklaring_van_vernietiging` certificate (`:618-676`, `GET /api/archival/certificates`, routes.php:1177) with approvers/counts/legal basis/immutable.
- `lib/Service/Archival/LegalHoldService.php` — holds (place/release/bulk/history)
- `lib/Service/Edepot/`: `MdtoXmlGenerator.php` (MDTO-XML + required-field validation), `SipPackageBuilder.php` (zip/BagIt, METS, PREMIS, size splitting), `TransferListService.php`, `EdepotTransferService.php`, `Transport/{OpenConnectorTransport,RestApiTransport,SftpTransport}.php`
- `ZaaktypeAuthorizationService::VERTROUWELIJKHEIDAANDUIDING_LEVELS` (~:61-70) — canonical 8-level ZGW confidentiality ordinal; don't invent a divergent subset without documenting the mapping.

**OR genuinely lacks:** any DOSSIER/aggregate unit (`openspec/specs/document-zaakdossier/spec.md` = `status: redirect` stub owned by Procest); an implemented NEN-2082 compliance dashboard (spec-only); `beperkingGebruik` in MDTO output. Those are legitimate leaf-app/upstream work.

🔥🔥 **NAMING TRAP — two different things called retention:**
- `_retention` in the `@self` envelope = `ObjectEntity::$archivalRetention` (`:531`, surfaced `:1001`) — **TRANSIENT, NOT PERSISTED, READ-ONLY**, shape `{effectiveRetention, matchedRule, expiresAt}`, produced by the `x-openregister-archival` **TTL/log-rotation** mechanism (design case: openconnector `call_log`, `"P30D"`). **You cannot write to it.**
- `retention` = the PERSISTED Archiefwet block (`addType('retention','json')` `:713`; archiefnominatie, archiefstatus, classificatie, bewaartermijn, archiefactiedatum, selectielijstBron, legalHold). **This is the one you want.**
- Also: the field is `tmlo`, **`_tmlo` does not exist**.

⚠️ **`x-openregister-archival` is NOT the Archiefwet path.** Its validator hard-rejects keys outside `{default,rules}`/`{condition,retention,reason}` (`ArchivalAnnotationValidator.php:58/65`), so it cannot express waardering B/V, selectielijst category, archiefactiedatum, afleidingswijze, or a bewaren→overbrengen route; it auto-deletes on expiry with **no approval and no certificate**, and computes expiry from row age not a trigger event.

Related: [[decidesk-market-gap-deepdive-2026-07-16]] · [[or-destruction-execution-green-but-dead]] · [[orphaned-capability-defect-class]] · [[verify-subagent-claims-before-filing]]
