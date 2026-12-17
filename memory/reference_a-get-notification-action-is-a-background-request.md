---
name: a-get-notification-action-is-a-background-request
description: Nextcloud's notifications app opens a page only for action type WEB; GET is sent as XHR and the notification is removed, so a "open the form" button silently does nothing
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---
Nextcloud's notifications app (`src/Components/ActionButton.vue`) renders an action as a link only when `type === 'WEB'`. Every other type, GET included, is sent as a background request, after which the notification is dismissed. So an action meant to open a page (a task form, an object) declared as `GET` looks like it worked: the notification disappears, nothing opens, nothing is answered.

Found 12 Dec 2026: openregister#14530 made an advisory step's Goedkeuren open the task form with GET; in the ministry film Daan's "Juridisch advies" vanished from the bell and Hans's "Vaststelling" never came. Fixed in openregister#15008 (`AnnotationNotifier::actionMethod`: anything not POST/PUT/DELETE becomes `IAction::TYPE_WEB`).

**How to apply:** a notification action that navigates must be `IAction::TYPE_WEB`; only state changes use POST/PUT/DELETE. When a film or e2e "approves from the bell" and the next step never arrives, check the action type before the flow engine.
