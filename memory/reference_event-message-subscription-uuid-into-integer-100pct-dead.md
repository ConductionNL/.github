---
name: event-message-subscription-uuid-into-integer-100pct-dead
description: "openconnector event delivery was 100% dead — createEventMessage wrote a UUID into the INTEGER subscriptionId (same bug as eventId, half-fixed); empty event_message table was the tell"
metadata:
  node_type: memory
  type: reference
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  modified: 2026-07-30T08:25:19.092Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**openconnector event delivery was 100% dead and nobody noticed** (07-30, fixed PR #1102 → `a814852f`). The event_message FK migration from legacy integer columns (`eventId`/`subscriptionId`) to uuid FK properties (`event`/`subscription`) was **only half done**: the `event`/`eventId` side was fixed (write `event`=UUID, omit `eventId`), but `createEventMessage()` still wrote `$subscription->getUuid()` into `subscriptionId`, which OpenRegister types `integer or null`.

🔑🔥 **A UUID string into an integer OR property rejects the ENTIRE object (HTTP 400 "should be type 'integer or null' but is 'string'")** — so every event_message write 400'd, the table stayed **empty**, and push/pull delivery silently produced nothing. Same failure class as [[failsoft-catch-hid-100pct-failure-and-unmerged-fix]] (the eventId half) — the fix for one field was never applied to its sibling.

🔑 **The empty `oc_openregister_objects` slice for `event_message` (0 rows) WAS the diagnostic.** 0 rows on a feature that should accumulate = writes failing, not "no traffic." Confirmed empirically with a 2-line OR API probe (don't reason about validation from the schema — POST and read the status):
- `POST …/objects/openconnector/event_message {"subscriptionId":"<uuid>",…}` → **400**
- same with `{"subscription":"<uuid>",…}` → **201** (then DELETE to clean up)

🔑 **"Fix BOTH sides of a field rename" is not just writer+reader — it's EVERY site.** The rename touched ~11 sites across the delivery engine: `createEventMessage` write, 4 `$messageData['subscriptionId']` reads (deliverMessage, attemptDeliveryDispatch, previewWebhookDelivery, maxRetriesForMessage), `deadLetterShow` (read via a *different* var name `$data` — grep by `['subscriptionId']` not just `$messageData`), `withDeadLetterProvenance`, pullEvents/subscriptionMessages/deadLetterIndex filters, `messages()` (was filtering the unpopulated `eventId` → returned nothing), and the frontend `EventDeliveriesPage` `row.subscription`. A single missed reader = green-but-dead. The dev had even added `(string)` casts + comments ("subscriptionId is typed INTEGER") rationalizing the wrong field — the casts masked the real problem.

🔑 The event readers (EventService ~1416/1619) use a defensive fallback `$messageData['event'] ?? $messageData['eventId']`; subscription readers don't need one (the field never persisted, so no legacy rows exist). Azure adapter `$filters['subscriptionId']` is a cloud subscription id — NOT the event_message field; leave it.

Verified: 58/58 unit tests (added a regression test asserting the write uses `event`/`subscription` uuid FKs and omits both integer keys), lib PHPCS clean, 0 new PHPStan. Superseded stale PR #991 (743 behind; its reader-only instinct was right but predated the write regression + `messages()` fix).
