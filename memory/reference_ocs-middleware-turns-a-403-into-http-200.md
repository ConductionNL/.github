---
name: ocs-middleware-turns-a-403-into-http-200
description: "Nextcloud's OCSMiddleware rewrites a 401/403 returned by an OCSController into HTTP 200 with an OCS envelope, so the browser reads a refusal as success; 428 survives."
metadata:
  node_type: memory
  type: reference
  originSessionId: 04fa8868-461a-4079-b45e-0ed8f9674db5
  modified: 2026-10-04T10:31:52.500Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

On Nextcloud 35, `OCSMiddleware::afterController` rewrites ONLY 401 and 403 of a non-OCS response (a `JSONResponse`) from an `OCSController` into **HTTP 200** with an OCS v1 envelope (`meta.statuscode` 403). The `error` key in the body is lost. 400, 409, 422 and 428 pass through untouched; a `DataResponse` collapses every status to 200. The `OCS-APIRequest` header makes no difference. Measured live by keepiq lane O on 4 Oct 2026 (table in `~/memcap-work/keepiq-issues/O.STATE.md`).

What it cost in keepiq: a refused key proof, a refused share to a new recipient, a refused policy write and a refused personal login all looked successful in the browser. 23 controllers were affected, and every unit test passed, because a unit test calls the controller and never runs the middleware. Live checks on a throwaway instance found it (lanes L1 and L2).

Ruben's fix, decided 4 Oct 2026 (keepiq #1104): refuse with **428** plus an `error` code, keep `OCSController` (it carries the CSRF exemption the CLI, extension and SDK rely on), and add an `OcsRefusalMiddleware` that turns any remaining 403 on an OCS route into 428. Clients read 403 and 428 the same way, and treat a 200 OCS failure envelope as an error.

**How to apply:** in any Conduction app, a refusal from an `OCSController` must not be a 403 if the browser has to see it. Assert the delivered status through the real middleware (keepiq's `OcsRefusalPipelineTest`), not the controller's return value. Related: [[a-tool-result-is-model-input]] (a check that answers about something adjacent).
