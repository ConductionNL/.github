---
name: integriq-callservice-drops-the-success-body-and-a-replay-cache-without-isavailable-is-a-no-op
description: "integriq CallService::call() dropped the response body on success, so broker publishes that were not routed read as delivered; a JWT replay check on a distributed cache without isAvailable() does nothing without memcache"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Found 22 Sep 2026 by the integriq lane building parity row 12.14 (message broker, integriq#2130); lane report, not re-verified by the coordinator.

- RabbitMQ answers 200 OK with `{"routed": false}`; the Kafka REST proxy answers 200 with a per-record `error_code`. Both were silent successes, now read and retried.
- `AuthorizationService::validatePayload()`: without memcache, `createDistributed()` hands back a per-request ArrayCache, so the replay check passes everything. New code refuses in that case; the existing call site was left as a sweep item.

**How to apply:** check `isAvailable()` before relying on a distributed cache for a security check; read the body of a 200 from a broker.
