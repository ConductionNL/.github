---
name: procest-or-saveobject-drift
description: procest had app-wide register-first saveObject drift (now fixed); ZGW Newman baseline failure counts to avoid false-regression alarms
metadata:
  node_type: memory
  type: reference
  originSessionId: a7702115-59c2-438a-adf3-566fa2de9141
  hub: or-gotchas
  visibility: public
---

procest was calling the real OR `ObjectService::saveObject` with the OUTDATED positional signature `saveObject($register, $schema, $data[, $id])` (register-first). Current OR is object-first: `saveObject(object, extend=[], register=null, schema=null, uuid=null, ...)` — see [[or-objectservice-api]]. The old form throws a TypeError at runtime (broke leges import → 400). procest's own per-test `*ObjectServiceStub` interfaces were register-first too (so unit tests passed without catching it), and OR is baseline-suppressed so phpstan/psalm missed it.

**FIXED 2026-06-08** (development b076e767b): ~137 broken positional call sites converted to NAMED args `saveObject(object: $data, register: $register, schema: $schema[, uuid: (string)$id])` across the whole app. KEY GOTCHA: the drift was NOT uniform — the ZGW controllers (Drc/Zrc/Brc/Ztc/ZgwService) were ALREADY migrated to named args; only the service layer (parafeer/workflow/subsidie/kcc/case/inspection/leges/zaakportaal/bezwaar) lagged. A blind sweep would corrupt the already-correct named-arg calls — always distinguish positional-register-first (broken) from named-arg (correct) per site. Verified: 0 broken positional calls remain on origin/development.

**ZGW Newman baseline (pre-existing, NOT regressions):** `data/ZGW business rules.postman_collection.json` = 646 requests / **229 fail**; `data/ZGW OAS tests.postman_collection.json` = 191 requests / **119 fail** (autorisatie + ZAAK-creation conformance gaps). These counts are IDENTICAL before/after the saveObject fix — they are baseline ZGW-conformance debt, unrelated to saveObject. Don't mistake them for a regression. leges (16/16) + zaakportaal (17/17) Newman are green. Unit suite = 611 tests; the only on-host errors are 9 `easter_date()`-undefined (container lacks PHP `calendar` ext; pass in CI). Deployed procest in the dev container is on an isolated Docker-Desktop bind-mount, NOT apps-extra/procest.
