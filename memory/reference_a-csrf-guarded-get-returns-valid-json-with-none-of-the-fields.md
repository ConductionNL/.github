---
name: a-csrf-guarded-get-returns-valid-json-with-none-of-the-fields
description: "A Playwright read against a CSRF-guarded filinq GET answers 412 as valid JSON, so every asserted field is undefined and the failure blames the assertion"
metadata:
  node_type: memory
  type: reference
  originSessionId: d9930cc3-dce7-4ad2-8651-b1c5a0731b79
  modified: 2026-09-07T09:36:07.564Z
  hub: dev-environment
  visibility: public
---

Filinq's **GET** routes are CSRF-guarded, not just its writes. A Playwright read
without a `requesttoken` header answers:

```
HTTP 412  {"message":"CSRF check failed"}
```

That is **valid JSON**, so `response.json()` succeeds and every asserted field is
`undefined`. The failure reads `Expected: "Handhaving 2025" / Received:
undefined` and points at the assertion — or at the endpoint — never at the
missing header. Cost 2026-09-07: four wrong hypotheses (token binding, storage
state, `page.request`, endpoint shape) before probing the body.

🔑 **Probe the response, do not infer it.** A throwaway spec that prints
`status()`, `headers()['content-type']` and `text()` answered it in one run.

Three separate auth facts, all needed:

1. Playwright's bare `request` fixture did **not** carry the restored admin
   session here — reads came back `{"error":"Not authenticated"}`, again valid
   JSON. Use `page.request`, which shares the page's cookie jar by construction.
2. The CSRF token must come from the **same context** as the requests. Harvesting
   from a `browser.newContext()` page and writing through a different fixture
   pairs one session's token with another's cookies.
3. **WebDAV writes need the token too** (`requesttoken` + Content-Type), or the
   PUT answers 412 and `expect([201,204]).toContain(...)` reports the accepted
   array rather than what came back.

The repo already ships the right helpers: `harvestToken` + `jsonHeaders` in
`tests/e2e/workflows/_fixtures.ts`, and `API = '/index.php/apps/filinq/api'`
(the `index.php` prefix matters — see that file's own note).

⚠️ Separately: the **setup wizard masks every click** until the demo-data
decision is recorded. `POST /index.php/apps/filinq/api/setup/action/skip-demo-data`
settles it; `ci-seed.sh` does this and explains why. Symptom is a click that
resolves its locator, reports "element is visible, enabled and stable", and never
lands, naming `data-testid-modal="cn-wizard-dialog"` as the interceptor.

See [[the-shared-dev-instance-is-cycled-by-other-sessions]].
