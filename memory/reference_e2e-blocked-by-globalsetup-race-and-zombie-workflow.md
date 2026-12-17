---
name: e2e-blocked-by-globalsetup-race-and-zombie-workflow
description: "e2e was unrunnable fleet-wide for two unrelated reasons: a global-setup navigation race that timed out on a header it reported VISIBLE, and a workflow disabled in Feb as broken that got re-enabled and startup_failed every PR"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-30T19:57:44.837Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

Two independent blockers meant there was **no working route to run e2e** —
CI could not start, local died in setup. Both fixed 2026-07-30.

## 1. global-setup timed out on an element it reported as VISIBLE

`openregister/tests/e2e/global-setup.ts` gates every spec. It died at:

```
TimeoutError: page.waitForSelector: Timeout 20000ms exceeded.
  - waiting for locator('#header, header.header') to be visible
    - locator resolved to visible <header id="header">…</header>
```

🔑🔥 **The call log contradicts itself** — resolved-to-visible AND timed out.
That signature means a **navigation race**: the post-login redirect invalidates
the handle mid-check, so `waitForSelector` keeps retrying a stale one until the
budget expires. It widens under load, so it bites locally and passes on quiet CI.

Fix (or#2209): check the URL **first** (cheaper, needs nothing rendered, and
gives "still on /login" instead of an element timeout when login truly failed);
use `expect().toBeVisible()` which **re-resolves the locator every poll** so a
redirect costs one poll not the whole timeout; settle with
`waitForLoadState('domcontentloaded')` — never `networkidle`, which never fires
on Nextcloud (ADR-074 rule 4).

Verified: `core-crud` 7 passed on the same loaded host that could not get past
setup before.

## 2. A workflow disabled in February as broken had been re-enabled

openconnector's `Tests` returned `startup_failure` on **every** run, forever.
Worse than broken: `tests-gate` is a REQUIRED check (every PR red) and
`playwright` queues behind `newman` (**e2e could never start**). A workflow that
cannot START gave **zero coverage while blocking everything**.

🔑 `git log` on the file showed the last substantive commit (2026-02-09) titled
**"Disabled workflows that do not work"**, which disabled it by pointing
triggers at a non-existent branch (`branches: [never]`). A later rewrite
re-enabled them without fixing anything.

🔑 **Check whether a failing workflow EVER succeeded before bisecting.** This
was not a regression; there was nothing to bisect.

The file itself was fine — valid YAML, all 13 inputs valid against the callee's
30, `needs:` graph intact, no job with both `uses:` and `runs-on:`. Remaining
candidates for a real fix: `secrets: inherit` on the reusable-workflow call, or
drift in the `@main` pin on `ConductionNL/.github`. Re-disabled the same way
(oc#1111, diagnosis in oc#1109) → 18 checks pass, `Tests` gone from the run list.

## Triage still open

`crud/` runs but: 2 passed, 3 failed, 7 did not run. The failure is
`Expected: visible / Received: hidden` — the element is **in the DOM but not
visible** — while sibling tests fail `toBeHidden()` with "unexpected value
visible". Coherent reading: **the create modal is not closing**, hiding the list
behind it. ⚠️ Confounder: 9 minutes for 4 tests at load 28-34 against a 20s
locator timeout. Re-run on a quiet host before calling it a product bug.

Related: [[or-crud-update-is-15x-a-create]].
