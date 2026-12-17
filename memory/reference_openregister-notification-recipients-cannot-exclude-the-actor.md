---
name: openregister-notification-recipients-cannot-exclude-the-actor
description: "OpenRegister's x-openregister-notifications recipient kinds cannot leave out the person who made the change, the `field` kind reads object data not @self.owner, and notifications are sent from a background job, so they arrive only after the next cron (~3 min)"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Checked 2026-10-08 in `NotificationRecipientResolver` / `AnnotationNotificationDispatcher` (OpenRegister development):
- Recipient kinds: users, field, relation, object-acl, expression, groups, role, watchers. None drops the actor; an `excludeActor: true` option would need building (the actor already reaches the dispatch job). Ruben accepted that owners/assignees may get a notice about their own edit.
- `field` reads the object's data, not `@self.owner`, so "notify the owner" needs an owner field such as `accountOwner`.
- Rules addressed to a group that does not exist reach nobody silently; pipelinq now creates its `sales` group in a repair step under both `<install>` and `<post-migration>` (#2320).
- Delivery runs in a background job: on cloud an edit at 14:11:43 notified at 14:15:00. Wait for cron before calling a notification missing.
- The notification dialect has no `label` key; nc-vue's preferences pane takes app-supplied labels via `CnAppRoot :notificationLabels` (2.73.1), else humanises the rule key.

Related: [[object-crud-fires-only-object-events]] [[fleet-notification-rollout]] [[released-packages-shipped-without-src-manifest-json]]
