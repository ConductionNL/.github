---
name: integriq-adhoc-calls-must-not-persist-their-log
description: "integriq call_log.source must be a uuid, so ad-hoc calls (JWKS fetch, LTI) need persistLog false or the call fails; and sessionless EventService lookups hid subscriptions behind multitenancy"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found during the LTI live test, 2026-09-30.
- `call_log.source` is `format: uuid`. Ad-hoc calls without a source (JWKS fetch, `lti-ags-adhoc`) must pass `persistLog: false` to `CallService::call()`; otherwise the log save is refused and the call itself fails (integriq #2386).
- In sessionless requests `EventService::processEvent()` looked subscriptions up under the default multitenancy filter, so they were invisible and `messagesCreated: 0` (fixed in integriq #2391).

**How to apply:** for any background/sessionless integriq path, check that lookups run without the session's multitenancy scope.

Related: [[lti-1p3-live-round-trip-rig]]
