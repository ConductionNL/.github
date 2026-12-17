---
name: a-system-provisioned-or-object-needs-unowned-or-its-first-user-owns-it
description: "Saving with `_rbac: false` still makes the logged-in user the object's owner (SaveObject::applyOwnerAttribution), so a shared agent provisioned on a user's first request belonged to that user until `_unowned: true` was added."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

hermiq #1086/#1088, 2026-10-04: non-admins could not start a chat session because the Session/SessionTurn/Conversation/Message schemas grant no `create` (hermiq#319, #976 and `PrivateSchemaReadRulesTest::testWriteActionsStayOmitted` require that). Opening `create: ["authenticated"]` would let any user POST a session with someone else's `userId` through the OR objects API.

The pattern the repo already used (`GoalService::set()`), applied in hermiq #1087, #1090, #1092:
- the app's own code checks the caller (agent access via `AgentAccessService`), then saves with `_rbac: false`;
- OR still sets the owner from the logged-in user even with `_rbac: false`, so owner-only read rules keep working;
- for an object the SYSTEM owns (the per-app Case Assistant and PII-detector agents, provisioned on first use), add `_unowned: true`, or the first user to trigger provisioning owns it and can later rewrite its prompt or tools through OR's owner admit;
- provision only for an app id that passes `IAppManager::isEnabledForUser`, with name, prompt and tools fixed on the server.

**How to apply:** when app code must write a schema users cannot create, guard in the app, save with `_rbac: false`, and decide explicitly who should own the row. Grep the diff for `_rbac` before merging.

Related: [[grep-a-public-path-pr-for-rbac-false-writes-before-merging]]
