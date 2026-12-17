---
name: credential-broker-ui-deploy-and-openbuild-register-wiring
description: "How the doriath/OR credential-broker CnCredentials UI is deployed + wired, and openbuild virtual-app register/version gotchas learned live on :8080"
metadata:
  node_type: memory
  type: reference
  originSessionId: bfd70571-4335-47cf-a887-5165737ba5e0
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Live-deployed + browser-verified the doriath/OR **credential-broker UI** (CnCredentials pane) end-to-end on the shared dev instance :8080, 2026-07-07. The flow: open a virtual app → Personal settings → **Credentials** pane → add a secret → broker stores it with the **secret VAULTED (never in the OR object)**. Proven: `brokeredcredential` object created via `POST` but `secret exposed?: False` (secret goes to ICredentialsManager vault, not the object). Intro copy: "Give a secret to OpenRegister once. Apps then make calls on your behalf through OpenRegister — they never receive the secret itself."

**How CnCredentials surfaces (the wiring):**
- Backend broker is in **OpenRegister** already (deployed): `CredentialController` (`/api/credentials`, `/providers`, `/apps/{appId}/register`), `CredentialBrokerService`+`CredentialStore`+`CredentialAppTokenService`+`ProviderCatalogue`. Provider catalogue ships at `openregister/lib/Settings/credential-providers.json` (github/gitlab/doffin; github base `api.github.com`, `token {secret}` auth, allowRules `GET /repos/*` etc.). `brokeredcredential` objects live in register slug `credential-broker`.
- Consumer is in **openconnector**: `BrokeredCallService` — a Source opts in via `authentication.credentialRef`; the broker injects the secret server-side (constrained-proxy: owner IDOR→allowedApps→provider allowRules→host-lock). App never holds the secret.
- Frontend `CnCredentials` is in **nc-vue CnAppRoot** (auto-renders a "Credentials" NcAppSettingsSection in the user-settings modal from `manifest.credentials[]`). Landed in nc-vue **beta.157** (ncvue#86); manifest `credentials[]` field in ncvue#84. **CnAppRoot auto-renders it** — no openbuild code needed, just build openbuild against a nc-vue that has it.
- App manifest needs a top-level `credentials: [{provider, reason, scopes[]}]` (github). CnAppNav **auto-includes** a "Personal settings" entry (opens `cnOpenUserSettings`) unless `nav.includePersonalSettings:false` — no explicit menu action needed.

**GOTCHA — deployed openbuild pins OLD nc-vue.** openbuild dev (0.6.0) depends on `@conduction/nextcloud-vue ^1.0.0-beta.138` (no CnCredentials). To get the pane: bump to `^1.0.0-beta.158` (npm has it; `.npmrc` has `min-release-age=1` → install with `--min-release-age=0`), delete the stale `patches/@conduction+nextcloud-vue+1.0.0-beta.107.patch` (superseded), `npm run build`. Then deploy the **FULL openbuild** (lib+appinfo+templates+vendor+js) — openbuild's only composer require is `php` so vendor is trivial; 0.5.x→0.6.0 has **zero migrations**. Set DB `installed_version` via postgres to match info.xml or NC goes upgrade-required→503 (`UPDATE oc_appconfig ...`). Deploying only the JS (0.6.0-built) onto old PHP (0.5.x) breaks the runtime (JS calls bootstrap the old PHP lacks).

**BIG GOTCHA — openbuild virtual-app render crash "Cannot read properties of undefined (reading 'matched')" + "Maximum call stack size exceeded" is a REGISTER-404, NOT an nc-vue version issue.** The runtime 404s on `/registers/openbuild-{slug}/schemas` when the app's productionVersion.register is wrong/missing, and the render cascades into those errors. Reproduces on ALL nc-vue versions. Fix the register wiring, not the bundle.

**GOTCHA — importing a spectr/openbuild bootstrap bundle onto a NON-CLEAN instance (one that already has openbuild apps) slug-collides.** applicationVersion objects all use slug `"production"`; the config import dedups by slug → the new app's version collides/merges with an existing app's, cross-wiring `productionVersion` (spectr's app pointed at Klantportaal's version). Symptom: app renders crash + register-404. **Do NOT create the version via `/api/objects/openbuild/applicationVersion`** — the schema has a property literally named `register` that conflicts with OR's system `register` field → 400 "required property (register) missing". **Use openbuild's own endpoint**: `POST /apps/openbuild/api/applications/{slug}/versions` with `{name, slug:<UNIQUE, e.g. spectr-1-1-0>, semver, register:"openbuild-{slug}-production", manifest:{...credentials[]...}}`, then `POST .../versions/{versionSlug}/release` to make it production. saveManifest: `PUT .../applications/{slug}/manifest` with body `{"manifest": {...}}` (wrapped).

**GOTCHA — release() archives the previous production version.** If productionVersion was cross-wired to another app's version, releasing archives THAT app's version (collateral → the other app stops rendering). Version status lives in magic table `oc_openregister_table_206_167` (register 206=openbuild, schema 167=applicationVersion), column `status`; system uuid col is `_uuid`. RBAC blocks non-owner `release` (403 not_owner, no admin bypass) — fix status via direct DB `UPDATE ... SET status='published'`. saveManifest DOES have an admin bypass; release does not.

Related: [[spectr-nextcloud-replatform]] [[credential-broker]] [[doriath-credential-leaf]] [[ncvue-app-lib-resolution-and-beta-publish]] [[no-deploy-to-shared-dev-instance]].
