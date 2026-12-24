---
name: an-unseeded-e2e-run-blames-the-api
description: "openregister's sharing e2e specs need tests/e2e/ci/seed.sh first; without it they fail with `object create failed: {\"message\":\"\"}`, which reads as an API bug and is not one"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-29T13:22:48.878Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

2026-08-29. Ran openregister's Playwright suite against the local dev instance.
Thirteen failures, six of them in `tests/e2e/ci/object-shares-tab.spec.ts`, all
from the same setup helper:

    Error: object create failed: {"message":""}
    expect(res.ok()).toBeTruthy()  ->  false

The spec creates its OWN register and schema in `beforeAll`, and the schema
create had already succeeded — so "missing seed data" was ruled out, and the
obvious reading was that `POST /api/objects/{register}/{schema}` was broken.

**It was not.** The same POST via curl as admin returned a normal object. The
difference: the spec posts as `owner`, a Basic-auth context for the **non-admin
user `e2e-owner`** — and `occ user:list` showed that user does not exist here.
The empty `{"message":""}` is what a failed-auth request returns, not a
validation error, so the message that looked like a broken API was really "no
such user".

**The fix is a script the repo already ships:** `tests/e2e/ci/seed.sh` creates
`e2e-owner` and `e2e-other` (password `E2e-Share-Pass-123`), creates the group
`e2e-grantees` with `e2e-other` in it, and POSTs
`/api/setup/action/skip-demo-data`. Run it against the instance BEFORE the
suite. Nothing in `globalSetup` does this, and neither the app's own workflows
nor the shared `quality.yml` mention those accounts — so a local run without the
seed is the default, not the exception.

**Two traps worth keeping separate.**

1. *An empty error body is not evidence about the endpoint.* Reproduce the call
   as admin with curl before concluding the API is broken — that one check
   separated "the endpoint is broken" from "this user does not exist".
2. *Seeding mid-run does not retroactively fix the run.* Creating the users
   while the suite was at 75/173 fixed nothing already executed. The specs that
   had run still count as failed; only a re-run of those specs says anything.

Also note the suite refuses to default its base URL: it demands
`PLAYWRIGHT_BASE_URL` (local) or `BASE_URL` (CI), deliberately, so a stray run
cannot target the shared instance on :8080 and write fixtures into someone
else's tree.

Related: [[a-listening-port-that-resets-every-connection]] for getting the
instance reachable in the first place, and
[[a-verification-environment-richer-than-production]] for the mirror-image
mistake — an environment with MORE than production, proving the wrong thing.
