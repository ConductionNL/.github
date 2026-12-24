---
name: carddav-update-needs-the-card-uri
description: "Nextcloud's address book createOrUpdate only updates a card when given its URI; with just the UID it tries to create a new card and CardDavBackend refuses (\"VCard object with uid already exists\"), so every write-back to an existing contact failed"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

pipelinq contact write-back (2026-10-09): editing a client's name/phone saved in OpenRegister, then `POST /api/contacts-sync/write-back` returned 500 and the Nextcloud contact kept old values; the user saw no error. nextcloud.log: "VCard object with uid already exists in this addressbook collection."

Cause: `ContactVcardWriterService` passed the contact's `UID` but no `URI` to `IAddressBook::createOrUpdate()`. Nextcloud updates by URI only; without one it creates, and `CardDavBackend::createCard` refuses a second card with the same UID.

Fix (pipelinq #2334): find the card by UID in each of the user's address books and update it by its URI where it lives; create only when no address book holds the UID, never in the system or a read-only book; show an error toast when write-back fails.

Side effect to know: when the editing user's books do not hold the UID, the card is created in their first writable personal address book (per the contacts-sync spec, each user gets their own vCard).

Related: [[nextcloud-user-search-omits-the-searcher]]
