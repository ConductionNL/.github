---
name: authorizedadminsetting-299-and-local-stub
description: The
metadata:
  node_type: memory
  type: reference
  originSessionId: a7702115-59c2-438a-adf3-566fa2de9141
  hub: hub_platform
  visibility: public
---

**AuthorizedAdminSetting #299 debt** = apps writing `#[AuthorizedAdminSetting(Application::APP_ID)]` (a plain string) where NC's attribute constructor wants `class-string<OCP\Settings\IDelegatedSettings>`. Correct fleet fix (applied 2026-06-08 to decidesk/scholiq/procest/openconnector/launchpad):
1. Make the app's already-registered admin settings class (the one in `appinfo/info.xml` `<settings><admin>`) `implements OCP\Settings\IDelegatedSettings` (it extends `ISettings`); add the only two extra methods `getName(): ?string { return null; }` and `getAuthorizedAppConfig(): array { return []; }`. procest's `lib/Settings/AdminSettings.php` is the reference impl.
2. Replace every `#[AuthorizedAdminSetting(Application::APP_ID)]` with `#[AuthorizedAdminSetting(<ThatClass>::class)]` + `use` import; drop the now-unused `Application` import where it was only for the attribute.
3. Remove the suppression — it lives in EITHER `phpstan-baseline.neon` OR a global `ignoreErrors` regex in `phpstan.neon` (procest had BOTH; check both). Class names vary: launchpad=`MyDashAdmin` (the MyDash→LaunchPad rename is NOT on canonical development yet), openconnector=`OpenConnectorAdmin`, others=`AdminSettings`.

**GOTCHA — local phpstan can't see #299:** the dev `nextcloud` container's `nextcloud/ocp` stub is OLDER than CI's; its `AuthorizedAdminSetting` constructor lacks the `class-string<IDelegatedSettings>` typehint, so the error never surfaces locally (0 before AND after) and local phpstan also emits hundreds of unrelated phantom errors (openconnector saw 501 on pristine HEAD). So: validate #299 fixes by type-correctness reasoning, NOT local phpstan; the baselines are CI-generated/CI-validated. Same reason a local "fleet check:strict green-check" is unreliable — use `php -l` (reliable) locally; defer deep phpstan to CI.

**procest ZGW auth bug (fixed dcc66e1ac):** `ZgwAuthMiddleware`/`ZgwService` called OR `AuthorizationService::authorizeJwt()` which is `protected` → PHP `\Error` (not `\Exception`, so the `catch (\Exception)` missed it) → every authenticated ZGW request 500'd. Fix = new self-contained `lib/Service/ZgwJwtValidator.php` (HMAC-verify against the Consumer's stored publicKey + OR's PUBLIC `validatePayload()`) + widen middleware catch to `\Throwable`. Residual ZGW Newman failures are a deployment-config gap (NOT source): procest's schema-settings import aborts so ZGW mapping `sourceSchema` keys are empty → creates 400. Two interlocking blockers: (1) `statusType.caseType` is schema-typed `format:uuid` but app uses the slug `"omgevingsvergunning"` everywhere (DsoController/DsoCaseService/DsoDeadlineJob + seed) — slug-vs-uuid relation-resolution; (2) the import run as `occ` hits OR RBAC ("Anonymous cannot create"). Needs the repair-step import pattern [[or-register-import-via-repair-step]], not a blind schema edit.
