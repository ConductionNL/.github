---
name: e2e-background-jobs-and-ncselect
description: "Driving a Nextcloud background job from Playwright, and the three ways an NcSelect defeats a test — from six CI iterations on openbuild#206"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-16T05:47:49.327Z
  hub: evergreen-refs
  visibility: public
---

Six CI cycles (~35 min each) on one openbuild e2e. Each one moved the failure
forward, which is the useful kind of stuck. What they taught:

## Background jobs: `cron.php` is the WRONG lever

An `IJobList` job (openbuild's `RunExportJob`) has no synchronous path, and:

- 🔑 **`cron.php` over the web runs exactly ONE job per call** —
  `CronService::runWeb()`. Not the queue, one job.
- 🔴🔥🔥 **A POISONED QUEUE STARVES YOURS.** OpenRegister's
  `ObjectTextExtractionJob` throws `"organization is not a valid attribute"` on
  every object and is **re-queued**, so ~90 `cron.php` calls across a 90 s poll
  never reached the export job — status stayed `queued` the whole time.
  **Ticking harder cannot drain a queue that refills.**
- ✅ **`occ background-job:worker --once '<Class>'`** takes the job CLASSES to
  look for, so it runs yours and ignores the backlog. Playwright's cwd is the
  app dir (`server/apps/<app>`), so occ is at `../../occ`.
- ⚠️ Nextcloud's own ajax ticker IS calling `/cron.php` during your test (you
  will see it in nextcloud.log with a Chrome userAgent) — on ITS interval, so
  it proves jobs *can* run without meaning yours *will*.

## NcSelect defeats a test in three distinct ways

1. 🔑 **`data-test` must live on a WRAPPER div** — NcSelect (like
   NcCheckboxRadioSwitch) does not forward stray attributes. **Clicking that
   wrapper lands on padding and never opens the dropdown.** Drive it by
   `getByRole('combobox', {name: /<inputLabel>/i})`, which is what
   `agents.spec.ts` and `automations.spec.ts` already do. Then `fill()` the
   name — typing opens AND filters, and is least sensitive to click position.
2. 🔑 **A loading flag usually does TWO things.** `loadingFlows` both hid the
   "No flows exist yet" hint and set `:disabled` on the select. So *"the hint is
   absent"* was satisfied by the **LOADING** state, and the click that followed
   hit a disabled input — focusing it without opening anything. The screenshot
   of that is indistinguishable from a control that refused to open.
   ✅ Assert on the **request** instead: `page.waitForResponse(...)` **armed
   before the click that triggers it**. The original product bug issued no GET
   at all, so that assertion fails on it — which the hint check structurally
   could not.
3. 🔑 **`Escape` after picking an option closes the DROPDOWN, not the modal.**
   Focus is still inside the select. The next button then reports "visible,
   enabled and stable" while `.modal-mask` swallows every click — Playwright
   retried **441 times** and died on the 240 s budget with a call log that never
   once says "modal". ✅ `dismissOverlays(page)` then
   `expect(page.locator('.modal-mask')).toHaveCount(0)`.

## 🔴🔥🔥🔥 The meta-lesson: MY FIX REINTRODUCED THE INVISIBLE PASS

I wrote the worker helper to swallow every error "so a bad pass cannot fail the
test on its own". The run then produced **no evidence about whether occ ran at
all** — missing binary, wrong path, and declined job were indistinguishable.
That is the same *"a check that did not run looks exactly like one that
passed"* shape the spec existed to close, reintroduced by the thing meant to
fix it. 🔑 **A helper that cannot fail must still SAY WHAT IT DID** — return the
account (resolved path + cwd when absent, exit code + stderr when failing) and
fold it into the assertion's message.

Related: [[playwright-skips-are-invisible-passes]] ·
[[lazy-loader-bypassed-renders-honest-empty-state]] ·
[[api-green-is-not-ui-green]]
