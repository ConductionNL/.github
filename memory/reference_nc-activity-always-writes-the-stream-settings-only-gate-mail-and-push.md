---
name: nc-activity-always-writes-the-stream-settings-only-gate-mail-and-push
description: "Nextcloud Activity 7 writes every event to the stream; the per-type user settings only switch mail and push, so an opt-out cannot stop an oc_activity row"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

Activity 7.0.0 on Nextcloud 34 (checked 2026-11-20 on the livepass-launchpad stack):

- `Consumer::receive()` calls `Data::send($event)` unconditionally, so every published `IEvent` lands in the affected user's stream (`oc_activity`).
- The per-type settings on `/settings/user/notifications` (initial state `activity_groups`) carry only two methods: `email` and `notification`. `notification` is push/bell, not the stream.
- Push defaults to `isDefaultEnabledMail() && !canChangeMail()`, so an app whose settings let users change mail gets push OFF by default unless it overrides `isDefaultEnabledNotification()`.
- `canChangeStream()` / `isDefaultEnabledStream()` are not offered in the UI.

So a spec scenario "user disables type X and no row is written for them" cannot be met through Nextcloud's settings; what an opt-out stops is the bell and the mail. "In-app on by default" is satisfied by the stream.

**How to apply:** when a spec or e2e asserts opt-out by counting feed rows, it is testing something the platform does not do: read notifications (`/ocs/v2.php/apps/notifications/api/v2/notifications`, `object_type` `activity_notification`, `object_id` = the activity id) or the mail queue instead, or take it back to the spec owner. Do not turn push on by default without asking: LaunchPad already sends its own bell for shares (ShareNotifier), so that would double them.

Found on launchpad tests/e2e/activity-feed-integration.spec.ts (frank opt-out and new-user default tests).
