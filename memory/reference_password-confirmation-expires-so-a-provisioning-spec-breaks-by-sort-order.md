---
name: password-confirmation-expires-so-a-provisioning-spec-breaks-by-sort-order
description: "Nextcloud expires password confirmation 30 minutes after login, so a Playwright spec that provisions accounts through the shared admin session fails purely because of where it sorts in the run"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-11T11:04:19.206Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**`HTTP 403, OCS 403 Password confirmation is required`** in a Playwright `beforeAll` that creates accounts over OCS.

Nextcloud expires **password confirmation** 30 minutes after login. `global-setup.ts` captures the admin storage state ONCE at the start of the run. A spec whose provisioning hook runs more than 30 minutes later gets 403, even though the session is still perfectly authenticated. Measured on dossiq 2026-09-11: session captured 10:16, the spec reached its hook 36 minutes in.

🔑 **The failure is a function of WHERE A SPEC SORTS IN THE RUN.** A provisioning spec can pass for months and then break because an unrelated spec was added ahead of it and pushed it past the half hour. Nothing about the failing spec changed. This is why it reads as flake and is not.

**The fix: provision over basic auth, not the captured session.** Password confirmation is a property of a *session*; a request carrying no session cookie has none to expire.

⚠️ Set the `Authorization` header **explicitly**. Playwright's `httpCredentials` withholds the credential until it sees a 401 challenge, and OCS answers without one, so the call silently runs as the anonymous principal. (Same trap as `send: 'always'` on `request.newContext`.)

🔑 Assert **whoami** before provisioning anything. Otherwise a rejected credential masquerades as a broken API, and you debug the wrong layer.

⚠️ Any other spec that provisions through the shared session carries the same latent failure (on dossiq: `dashboard-tiles.spec.ts`, `integrations-page.spec.ts`). They pass today only because they sort early.

Related: [[six-playwright-workers-on-one-php-server-make-a-page-load-cost-20s]] (the other time-shaped E2E trap: a marginal test tips over on a slower runner) · [[hub_tests-that-cannot-fail]]
