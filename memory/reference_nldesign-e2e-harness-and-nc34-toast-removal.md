---
name: nldesign-e2e-harness-and-nc34-toast-removal
description: nldesign Playwright suite was DEAD (global-setup raced Vue login); reviving it exposed that OC.Notification is GONE in NC34 and silently broke 56 admin flows
metadata:
  node_type: memory
  type: reference
  originSessionId: 8567f7d8-76cd-42e0-8782-0a40ca167d08
  modified: 2026-07-24T13:40:52.021Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

🔥🔥 **Two defects that hid each other for months in nldesign (found 2026-07-24).**

## 1. The whole Playwright suite was dead — and nobody knew
`tests/e2e/global-setup.ts` did `page.goto('/index.php/login')` then immediately
`locator('input[name="user"]').fill(...)`. **Nextcloud's login page is
client-rendered (Vue)** — the raw HTML contains only `initial-state-*` hidden
inputs, so the field did not exist yet and **every run died in globalSetup**.
Fix = one `await userField.waitFor({state:'visible'})`. After that,
admin-settings went 0 → **17/17**.
🔑 Because the suite never ran, e2e coverage rot was invisible: 16 shipped
features had ZERO browser specs, "satisfied" only by `@e2e exclude covered by
<PHPUnit>` annotations (mechanically legal under ADR-020, NOT browser testing).

## 2. 🔥 `OC.Notification` DOES NOT EXIST on Nextcloud 34
Probe result on NC 34.0.0.12: `typeof OC === 'object'` but
`typeof OC.Notification === 'undefined'`. Toasts moved to **`OCP.Toast.message`**
(`@nextcloud/dialogs`); `OC.dialogs.*` still exists.
So all **56** `OC.Notification.showTemporary(...)` calls in `js/admin.js` threw a
TypeError. They sit inside `.then()` handlers, so **the throw aborted the rest of
the handler**: a custom token set uploaded fine server-side (HTTP 200, ~330 ms)
but `loadCustomTokenSets()` never ran → list silently never refreshed.
Symptom looked like "upload is broken"; the upload was fine.
**Fix pattern (applied):** a `notify()` guard — try `OCP.Toast.message`, fall
back to legacy `OC.Notification`, else `console.info`, all inside try/catch.
🔑 **A cosmetic toast must never be able to break the functional flow it
annotates.** Worth grepping the whole fleet for `OC.Notification`.

## e2e operating rules for this app (shared 8080 instance)
- `playwright.config.ts` already sets `workers:1` / `fullyParallel:false`.
  **NEVER override with `--workers=N`** — parallel runs against one instance
  gave 64 failures vs 12 serial (state interference).
- Sustained headless-browser load **saturates Apache → 503 on everything**,
  including static assets, while `status.php` still returns 200. Recovery ~2 min
  after stopping. Load-sensitive failures look like `element(s) not found` on
  elements that are demonstrably served. Issue: nldesign#181.
- `custom-token-set-upload` + `app-theming` specs MUTATE instance state; a run
  that dies mid-test leaves `custom-e2e-*` sets behind that poison later runs.
  Clean via `CustomTokenSetService::delete()`; `list()` returns a NUMERIC array
  of objects each carrying `id` (not id-keyed).
- Settings endpoints are CSRF-protected: Playwright's `request` fixture (cookies
  only) gets **412 CSRF check failed**. Fetch in-page with
  `headers:{requesttoken: OC.requestToken}` instead. `curl -u admin:admin` works
  because Basic auth bypasses CSRF.

See a private note,
[[nldesign-ocp-symlink-and-analyzer-theatre]] (the sibling
"green-but-never-actually-ran" defect in the same app).
