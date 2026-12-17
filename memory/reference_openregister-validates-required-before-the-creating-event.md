---
name: openregister-validates-required-before-the-creating-event
description: "OpenRegister checks a schema's required fields inside ObjectService::saveObject BEFORE ObjectCreatingEvent fires, so a listener cannot fill a required field; every create path must send it, or the field stays optional and the listener stamps it"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

Established 2026-10-03 (learniq, making the child required on absence and booking forms) and seen earlier in humaniq (Expense.amount made optional for the same reason).

- `required` is enforced in `ObjectService::saveObject`, before the object reaches `MagicMapper`, where `ObjectCreatingEvent` fires. A stamp listener that would fill `learnerRef` or `conferenceRoundId` runs too late: the save is already refused.
- So making a field required means auditing **every** create path (portal actions, staff screens, example sets, demo register, repair steps). learniq's staff booking view sent only `learnerId` and would have broken.
- Stored rows lacking the field also break on their next update, because updates validate the whole object; a repair step must backfill them first.
- Consequence for portaliq forms: a field filled server-side after validation (`ConferenceSlotBookingStamp` fills the round) cannot be schema-required, so it reads "(niet verplicht)" unless the action declares `requiredFields` (portaliq#1139).

**How to apply:** before adding a field to a schema's `required`, list every caller that creates that object and check it sends the field; if a listener is meant to supply it, keep it optional.

Related: [[occ-runs-as-anonymous-so-every-objectservice-call-needs-flags]] [[portal-design-programme]]
