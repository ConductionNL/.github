---
name: playwright-test-path-inert-without-its-own-config
description: "The shared quality workflow's playwright-test-path input does nothing unless a playwright.config.ts exists AT that path — it silently falls back to the repo-root config and runs the whole tree."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-08-04T06:08:24.026Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

**`playwright-test-path` is INERT unless `<that path>/playwright.config.ts`
exists.** The shared `quality.yml` does:

```bash
CONFIG="${{ inputs.playwright-test-path }}/playwright.config.ts"
if [ ! -f "$CONFIG" ] && [ -f "playwright.config.ts" ]; then
  CONFIG="playwright.config.ts"       # <-- the root config WINS
fi
```

So the root config's `testDir` takes over and CI runs the ENTIRE tree. hermiq
2026-08-04: 64 specs, `workers: 1`, 120s each → the job sat in "Run Playwright
tests" **40+ minutes** and had to be cancelled. Setting the input LOOKS like
scoping and does nothing. Same fix as OpenRegister's `tests/e2e/ci/`: add a
second config at the CI path. ✅ hq#136.

🔑🔥 **Playwright does not use ONE base for relative paths.** `testDir` resolves
against the CONFIG FILE's directory; `storageState`, `globalSetup` and
`outputDir` resolve against the **CWD** (the app root in CI). A `../.auth/admin.json`
that reads correctly in the file resolved to `server/apps/.auth/…` and all 32
tests died in ~6ms on ENOENT *before any assertion*. Use
`path.resolve(__dirname, …)` and the distinction disappears.

🔑 Scope with an **allowlist** (`testMatch`), never an ignore-list — an
ignore-list silently re-includes every spec added later.

## Two ways a cross-user e2e passes for the WRONG reason

Both hit in consecutive rounds; both caught only by a helper that asserts the
second user can authenticate **before** asserting anything refuses them.
Without it, "refused" and "cannot authenticate" are the same observation.

1. **Playwright withholds Basic credentials until a 401 challenge.** NC's OCS
   answers **200** with the error in the BODY, so no challenge ever comes and
   every request runs **anonymously**. Fix: `httpCredentials: {…, send: 'always'}`.
2. **`request.newContext()` INHERITS the config's `use` block**, including
   `use.storageState`. Omitting `storageState` does not mean "no session", it
   means **the admin session** — the test then runs as the very user it excludes.
   Fix: pass an explicitly empty `storageState: {cookies: [], origins: []}`.

⚠️ **An OCS 200 is not a success.** OCS v1 returns HTTP 200 for failures and puts
the real result in `ocs.meta.statuscode` (100 ok / 102 exists). Asserting on the
HTTP status creates users that do not exist.

## ⚠️ My "hermiq manifest pages don't render on a fresh install" was WRONG

Corrected 08-04. **They render — 15/15 non-parameterised pages mount green** in
CI on a fresh stable33 instance (index, custom, dashboard, roadmap).

The real cause of the 27 failures: hermiq's router base is
`generateUrl('/apps/hermiq')` = **`/index.php/apps/hermiq`** wherever
mod_rewrite is not believed to work — which is exactly CI's `php -S`. Every
hard-coded *pretty* deep link was therefore outside the router base, matched no
route, and the SPA catch-all bounced it to the app root (hq#139, `appRoot()` in
`_fixtures.ts`).

🔑🔥 **I had the evidence and misread it.** The failure said
`Received: "/index.php/apps/hermiq/"` — I read "redirected away" and inferred a
blocked app shell; the `/index.php` PREFIX was the actual answer sitting in the
string. When a URL assertion fails, read what the received URL *is*, not merely
that it differs.

⚠️ Still open (hq#140): the triage FLOW seed writes nothing on a clean install.
Not fixed — but no longer silent: it now records outcome + exception CLASS to
app config (`occ config:app:get hermiq hydra_triage_flow_seed_detail`, hq#141),
because it had logged the failure all along and a 50-line CI log tail discarded
it every time.

Related: [[dead-gates]], [[or-nested-object-rejects-empty-and-null]].
