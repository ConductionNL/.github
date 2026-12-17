---
name: contact-is-nextcloud-entity
description: "A contact is a Nextcloud entity — reuse the NC addressbook + existing contact schema, never invent a customer/contact schema"
metadata:
  node_type: memory
  type: reference
  originSessionId: a7702115-59c2-438a-adf3-566fa2de9141
  hub: working-style
  visibility: public
---

**A contact is a Nextcloud entity.** When building any spec that links to / resolves a "contact" or "customer" (pos-customer-link, cti-screenpop caller-resolution, klantbeeld-360, crm, lead, entity-notes…), DO NOT invent a new `customer`/`contact` OpenRegister schema.

pipelinq's canonical pattern (on `development`): a `contact` OR-schema (appconfig `contact_schema`, slug `contact`, has a `contactsUid` field) that is **synced to/from Nextcloud addressbooks** via `lib/Service/ContactSyncService.php` + `ContactVcardService` + `ContactVcardWriterService`, using `OCP\Contacts\IManager` (`$contactsManager->getUserAddressBooks()` / search). The `contactsUid` links the OR record to the NC addressbook entry — the contact lives in Nextcloud; the OR record mirrors it.

Build rule: link POS/leads/etc. to the **existing** `contact` schema, resolve callers/customers via the NC addressbook (`IManager` search by TEL/name), and reuse `ContactSyncService` — never duplicate. Same reuse spirit as ADR-022 ([[or-objectservice-api]]). Add this line to every pipelinq build brief. See [[fleet-opsx-apply-archive-marathon]].
