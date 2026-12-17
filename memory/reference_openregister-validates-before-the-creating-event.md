---
name: openregister-validates-before-the-creating-event
description: "OpenRegister validates a new object before ObjectCreatingEvent fires, so a server listener cannot fill a required property; an nc-vue CnObjectListWidget create is a plain POST with no hook, so app-specific create paths need their own widget"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

pipelinq, 2026-10-10: "Add contact person" on a client page returned 400 "The required property (contactsUid) is missing". Contacts must be created through pipelinq's contact-first route (`POST /apps/pipelinq/api/contacts-sync/create`, which makes the Nextcloud vCard and fills `contactsUid`), but the client Contacts tab used nc-vue's `CnObjectListWidget`, whose create always sends a plain `POST /apps/openregister/api/objects/{register}/{schema}` with no override hook. A listener on the creating event could not help: validation runs first.

Fix (pipelinq #2376): `ContactAwareObjectListWidget` extends CnObjectListWidget, overrides only `onCreateConfirm` to route client/contact creates through the app endpoint, and announces the new object (`cn-walkthrough:object-created`) so other widgets refresh.

Also from that round: the dialog showed the 400 next to "Saved just now", which meant only "draft kept in the browser"; nc-vue 2.78/2.80 now writes a draft only after a real change, keyed per user, and says "Draft kept on this device" on failure.

Related: [[carddav-update-needs-the-card-uri]] [[cnformdialog-field-order-and-help-text-rules]]
