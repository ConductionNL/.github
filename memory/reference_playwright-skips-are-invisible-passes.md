---
name: playwright-skips-are-invisible-passes
description: "A Playwright test that skips is indistinguishable from one that passes — page.request.post() has no requesttoken, so NC rejects it and skip guards turn that green"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-16T00:26:50.130Z
  hub: evergreen-refs
  visibility: public
---

🔴🔥🔥 **A NEW SPEC SKIPPED ITSELF GREEN FOR FOUR CI RUNS.** Both its tests
reported nothing wrong and tested nothing at all (openbuild, 2026-08-15).

## Why it was invisible
- **Playwright names only FAILING tests** in the CI log. "My spec is not in the
  log" reads as "it passed"; it also means "it skipped".
- The summary line shows skips (`70 skipped`) and lists them with a leading
  **`-`**, which is easy to scan past.
- 🔑 **THE COUNT IS THE TELL**: the suite reported **182 passed on the PR and
  182 on development** while the PR added two tests. An unchanged pass count
  across an added test is the disconfirming number.

## The cause, which recurs
`page.request.post()` carries the session cookie but **no `requesttoken`**, and
Nextcloud **rejects a session-authenticated POST without one**. GETs work fine,
so the failure looks selective and environmental.

✅ POST from **inside the page** with the token off the document — the pattern
`tests/e2e/support/appFixture.ts` already uses:
```js
const tok = document.querySelector('head')?.getAttribute('data-requesttoken')
fetch(url, { method:'POST', headers:{ requesttoken: tok, 'OCS-APIRequest':'true', 'Content-Type':'application/json' }, body: JSON.stringify(payload) })
```

## The guard that hid it
`test.skip(!created.ok(), 'API unavailable')` was written to tolerate an
environment without the app installed, and instead tolerated **the test being
broken**. 🔑 **Prefer an assertion that FAILS with the status code** over a skip
guard, in any suite whose subject can fail silently.

⚠️ Also: a **fixed fixture UUID** collides with itself the second run against
one instance — passes once, then reports its own fixture as a defect. Generate
per run and assert the response echoes what was sent.

⚠️ `baseUrl.ts` deliberately refuses to default, because the suite WRITES and
the historic default was the shared dev container. `--list` still runs
globalSetup, so parse-checking a spec that way hangs; **prettier --check is a
parse guarantee** (it cannot format invalid TS).

## 🔑 DOWNLOAD THE PLAYWRIGHT REPORT ARTIFACT
CI uploads `playwright-report` and `playwright-traces`. The report's
`data/*.md` files contain an **error-context snapshot: every element on the page
at the moment of failure**, as an accessibility tree.

That is what finally solved a failure three guesses had missed: the snapshot
showed Nextcloud's own header `button "Settings" [expanded]` — my unscoped
`getByRole('button', {name:/^Settings$/i})` had clicked the GLOBAL settings
menu, not the app's overflow item, so the modal never opened and the failure
surfaced 20 s later on an innocent picker.

⚠️ `gh run download` fails under the snap with `mkdir /var/lib/snapd/void:
permission denied` — download into `~/`, not a `/tmp/claude-*` path.

⚠️ **A per-test timeout shorter than the waits inside it reports as "element(s)
not found"** — a timeout wearing the costume of a missing element. openbuild's
config default is 30 s; a spec that polls a job for 90 s needs
`test.setTimeout()` (iconUpload.spec.ts sets the precedent).

## 🔑🔥 THE SUITE IS NON-DETERMINISTIC — USE THE SKIP COUNT TO SEPARATE FLAKE FROM REGRESSION
openbuild#214 triggered **two workflow runs on the IDENTICAL commit**
(2026-08-16). One: `183 passed / 68 skipped / 0 failed`. The other:
`181 passed / 68 skipped / 2 failed` (`builder-host.spec.ts:46`,
`version-rollback.spec.ts:314`).

🔑 **Same SHA, opposite verdicts ⇒ flaky, not a regression** — and the PR in
question rewrote NcButton `type`→`variant` across 120 files, exactly the change
you would otherwise blame. A prop migration that broke a button would fail in
BOTH runs.

🔑 **Check the SKIP COUNT before believing the green run.** Identical skips (68)
and `183 = 181 + 2` proves the green run actually EXECUTED the two tests rather
than skipping past them — otherwise "it passed elsewhere" is the same
invisible-pass trap this file is about, one level up.

⚠️ In openbuild, `quality / Hydra Gates` AND `quality / E2E Tests (Playwright)`
are red on **every** recently merged PR (#205 #210 #211 all merged that way), so
neither blocks in practice — which is precisely the condition under which a real
new finding disappears. **State every gate count as a DELTA against a recent
merged PR's run, never as an absolute.**
