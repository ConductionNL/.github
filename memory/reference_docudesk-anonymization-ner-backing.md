---
name: docudesk-anonymization-ner-backing
description: "How DocuDesk's anonymization/PII feature is backed and which view to use to demo it populated"
metadata:
  node_type: memory
  type: reference
  originSessionId: 796c3122-73db-423f-8bcf-e62bf6367936
  hub: evergreen-refs
  visibility: public
---

DocuDesk's headline **Anonymization** is NOT backed by docudesk OR objects — it runs a live PII-detection (NER) pipeline stored in OpenRegister's NER tables: `oc_openregister_entities` (detected PII values) + `oc_openregister_entity_relations` (each linked to a Nextcloud `file_id`, with confidence/position/anonymized-replacement), plus `oc_openregister_file_texts` and risk metadata in `oc_files_metadata`. These are empty until NER actually runs on real files.

To demo it populated: put documents in a Nextcloud folder (e.g. `DocuDesk/`), register them (`occ files:scan`), seed entities+relations against their file_ids, then open the app and use the **Folder Analysis** view (`/apps/docudesk/folder-anonymization`): type the folder path → "Analyze Folder" → renders a "Review Entities" table ("N of N entities across M files") with type filter (SSN/BSN, EMAIL, IBAN, PHONE, PERSON, ORGANIZATION, ADDRESS), confidence %, and an "Anonymize" action. This is the convincing screenshot.

Gotcha: the **Anonymization** nav view itself (`/apps/docudesk/anonymization`, and the dashboard "Quick Anonymization" card) is a pure upload wizard — its idle "No files queued" drop-zone is by design and makes no list XHR. Use **Folder Analysis** for the populated PII report (same data/pipeline).

Also fixed during seeding: `SigningService::listRequests()`/`getRequest()` called non-existent OR methods (`getObjects`, `getObject($reg,$schema,$id)`) → Signing view always returned `notConfigured:true`; corrected to `searchObjects` (numeric IDs) + `find(id:,register:,schema:)`. See [[or-app-register-config-and-magic-tables]] for the register/schema numeric-ID config requirement.
