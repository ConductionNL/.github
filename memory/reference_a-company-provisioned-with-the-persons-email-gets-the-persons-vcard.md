---
name: a-company-provisioned-with-the-persons-email-gets-the-persons-vcard
description: "pipelinq contactsUid is never minted locally, so creating a client or contact from a flow needs ContactVcardService; and its matcher searches email first, so passing the person's email when provisioning the company returns the person's vCard"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: 741fa9c3-48b2-467d-ab04-59de3374f440.md
  visibility: public
---

2026-09-19, pipelinq enquiry-to-lead flow (pipelinq#1994).

- `client` and `contact` both REQUIRE `contactsUid`, whose own description says "Resolved/created via ContactVcardService; never minted locally". A flow made only of OpenRegister `object-write` nodes therefore cannot create them legitimately. The fix was an app flow node, `pipelinq.provision-contact-identity` (`lib/Flow/`, registered in the node listener), calling `ContactVcardService::provisionContactFromForm`, which matches an existing addressbook contact before creating a vCard.
- **The conflation trap:** the matcher searches by EMAIL first, regardless of the record type. Provisioning the company identity with the enquirer's email returned the PERSON's vCard, so the client and the contact got the same `contactsUid` and everything still "worked". Caught only by reading the run's item. Fix: do not pass `emailFrom` to the client node; a regression test (`testDoesNotSendAnEmailItWasNotGiven`) pins it.
- `client.type` is `person|organization`; an invented value like `prospect` is refused.

**How to apply:** any fleet code that creates CRM identities goes through ContactVcardService, and the company and the person are provisioned from different keys. Compare the two uids in the test.

Related: [[contact-is-nextcloud-entity]] [[shipping-an-openregister-flow-from-a-leaf-app]]
