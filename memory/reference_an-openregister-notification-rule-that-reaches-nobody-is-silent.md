---
name: an-openregister-notification-rule-that-reaches-nobody-is-silent
description: "OpenRegister's AnnotationNotificationDispatcher skipped a rule with zero recipients without any log, and declared groups ship empty, so on a fresh install group-addressed notifications do nothing"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

19 Sep 2026: dispatcher line 531 was `if (count($recipients) === 0) { continue; }`.
- Fix openregister #3961 refuses `groups: []` / `users: []` at declaration and logs once per rule per run. A group that is merely empty today is NOT refused, or every fresh-install import would fail.
- Rules addressed to `parties` legitimately have zero account recipients (they reach people by e-mail); `dispatchToParties()` now returns a count.
- #3963: `RuleReachRecorder::report()` was unreachable because the dispatcher `new`s a private instance.
- Related trap the same day: one renderer left unknown placeholders visible, the other blanked them.

**How to apply:** an app relying on a group-addressed notification should warn at read time when the group has no members (filinq #1136 `IntakeNotificationReach`).

Related: [[nc-notification-icon-absolute-url]]
