---
name: object-crud-fires-only-object-events
description: "Ruben's rule (2026-10-07): CRUD on an object is an object event plus notification, never a schema or register event; register/schema-changed notices go to admins only when the stored entity really changed"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Ruben, 2026-10-07: "CRUD on object is an object event (+notificatie), geen schema of register event". Register-changed and schema-changed notifications to admins always fire, but only on a real change.

Background: pipelinq users saw a generic "Register ... was updated" popup after editing an object. The cause was not the object save: pipelinq called OpenRegister `importFromApp()` (wizard provision, example-data load, settings load), which saved an unchanged register and fired `RegisterUpdatedEvent` (all 7 notifications had `_oldData == _newData`). Fixed in OpenRegister #4417/#4433 (Oct 2026): `RegisterMapper::update()` and `SchemaMapper::update()` fire only when the stored entity changed (the `updated` timestamp alone does not count), via `EntityChangeDetector`. An identical re-import now fires nothing; installers that relied on the event every import (`SchemaFlowImportListener`, `NotificationsAnnotationInstaller`) are called directly by the import when no event fired.

**Why:** generic register/schema notices drown the object notice users care about.
**How to apply:** when adding listeners, never rely on a schema/register update event firing on every import; when debugging a spurious "register updated", look for an `importFromApp()` call, not the object path. Update notifications go to the record's owner and assignee (Ruben accepted that the actor may also be notified, since OpenRegister has no exclude-actor option).

Related: [[openregister-notification-recipients-cannot-exclude-the-actor]] [[or-system-operation-context]] [[fleet-notification-rollout]]
