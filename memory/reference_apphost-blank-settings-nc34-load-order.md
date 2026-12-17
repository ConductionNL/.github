---
name: apphost-blank-settings-nc34-load-order
description: "AppHost-adopting apps blank ALL NC Settings on NC34 via 3 stacked causes (registration-order, registerRepairStep removal, needsDbUpgrade drift) — fixes + the OCP-shadow trap"
metadata:
  node_type: memory
  type: reference
  originSessionId: 56daf4d2-e729-448b-b8bc-7a43ddcb6a9d
  hub: ops-incidents
  visibility: public
---

Symptom: every `/settings/*` page returns HTTP 200 with a 0-byte body (blank), fleet-wide, on the shared dev instance (NC 34.0.0). Blocks the CnCredentials pane and all admin/user settings. Fixed 2026-07-09. Three INDEPENDENT causes stacked; all had to be fixed.

**1. AppHost registration-order → `Bootstrap::register` skipped → "Could not resolve sectionId".**
Apps that adopt the OpenRegister AppHost engine (doriath, openbuild, portaliq, pipelinq, hermiq…) declare `<admin-section>OCA\{App}\Sections\SettingsSection</admin-section>` in info.xml. That section is a logic-less subclass of `OCA\OpenRegister\AppHost\Settings\GenericSettingsSection`, whose ctor needs `string $sectionId` — bound ONLY by `Bootstrap::register()` (openregister/lib/AppHost/Bootstrap.php ~line 145). NC's Coordinator can register a consumer BEFORE openregister (OR registers its own PSR-4 autoloader inside its `register()`, so `OCA\OpenRegister\AppHost\Bootstrap` isn't autoloadable yet). Unguarded `Bootstrap::register()` then fatals ("Class not found"); if guarded-and-skipped, the section service is never bound and NC's SettingsManager throws `QueryNotFoundException: Could not resolve sectionId!` at render → blanks ALL settings. OpenBuild already guards with `class_exists(Bootstrap::class)`. Doriath did not (its comment falsely claimed the lazy closures "never fatal").
Fix in doriath `lib/AppInfo/Application.php::register()`: guard with `class_exists`, AND when false, register a MINIMAL prefix autoloader so Bootstrap actually loads and the section binds:
`spl_autoload_register` for prefix `OCA\OpenRegister\` → `getAppPath('openregister').'/lib/'`.

**TRAP — do NOT `include_once openregister/vendor/autoload.php`.** OR's composer autoload declares `"OCP\\": "vendor/nextcloud/ocp/OCP/"` (bundled OCP stubs for CI). Including it early registers that prefix and SHADOWS NC34 core's real OCP interfaces → core classes using PHP 8.3 `#[\Override]` (e.g. `OC\Settings\Manager::getAdminDelegatedSettings()`) fatal hard in BOTH php-fpm and occ. Register ONLY the `OCA\OpenRegister\` prefix (skip everything else). Clear the poisoned opcache with `docker restart nextcloud` after hitting this.

**2. NC34 removed `IRegistrationContext::registerRepairStep()`.** portaliq called `$context->registerRepairStep(InitializeSettings::class)` in register() → NC34 fatal `Call to undefined method IRegistrationContext@anonymous::registerRepairStep()`. This ALSO aborts registration AND blocks the app's own version-upgrade from recording (→ cause #3). Repair steps go in info.xml `<repair-steps>` on NC34 (portaliq already declared them there, so the call was redundant — just deleted line + unused import). Same class as the `\OC::$server->getXxx()`→`\OCP\Server::get` and `\OC_App::getAppPath()`→`\OCP\Server::get(IAppManager::class)->getAppPath()` NC34 removals. See [[nc34-fleet-compat-sweep-2026-06-16]].

**3. `needsDbUpgrade: true` loop → instance-wide 503 / "Update needed" page.** A broken-registration app (portaliq) can't record its version, so needsDbUpgrade never clears; plus bind-mounted apps had version drift (disk≠db). `occ upgrade` clears it, but any restart/web-request re-flags until EVERY enabled app's db `installed_version` == on-disk info.xml `<version>`. Diagnose: dump `occ config:list --output=json` once, compare vs each app's info.xml (container view — individually bind-mounted apps like launchpad/opentalk shadow custom_apps). Reconcile downgrades/drift with `occ config:app:set <app> installed_version --value=<disk>`. Here: portaliq/hermiq needed real upgrade; shillinq/launchpad/openregister were drift (openregister db .14 > disk .12). See [[or-register-import-version-gate-and-force-corruption]].

Deployed apps live at `openregister/custom_apps/<app>` (bind-mounted to container `/var/www/html/custom_apps`); editing there = editing the running app. These deployed copies can be STALE vs the canonical `apps-extra/<app>` git checkout (which may be on a `wip/preserve-*` branch). Related blank-settings class: [[settings-registry-global-blank-pages]]. Opcache #[Override]: [[opcache-graceful-override-fatal]].
