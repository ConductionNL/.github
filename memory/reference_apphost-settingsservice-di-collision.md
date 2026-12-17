---
name: apphost-settingsservice-di-collision
description: "AppHost Bootstrap aliases the leaf app's \\Service\\SettingsService FQCN to AppHostSettingsService → TypeError 500 on /api/settings if the leaf re-registers only its controller, not its service"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3a1b35d6-0370-4eeb-a81d-b5d8b8740155
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

OpenRegister AppHost `Bootstrap::register()` (openregister `lib/AppHost/Bootstrap.php:274`) does `$context->registerService($serviceNs.'\\SettingsService', $settingsFactory)` — i.e. it aliases the leaf app's OWN FQCN (e.g. `OCA\OpenBuild\Service\SettingsService`) to the generic `AppHostSettingsService`. Bootstrap runs after the leaf's own registrations because `openregister` sorts after most leaf app ids.

**Symptom:** `GET /apps/<app>/api/settings` returns **500** with `TypeError: SettingsController::__construct(): Argument #2 ($settingsService) must be of type OCA\<App>\Service\SettingsService, OCA\OpenRegister\AppHost\Service\AppHostSettingsService given`. In OpenBuild this left the **app detail page blank / in its empty fallback** ("Untitled application", `draft`, register `openbuild--`, 0 schemas, stats stuck on "Loading…") even though the app had data — because the frontend settings bootstrap failed. NOT a data problem.

**Root cause:** the leaf app re-registers its concrete **controllers** after Bootstrap (last-wins) but forgets to re-register its concrete **SettingsService**, so the controller factory's `$c->get(SettingsService::class)` resolves to the AppHost generic → type mismatch.

**Fix:** after `Bootstrap::register`, also `registerService(SettingsService::class, fn($c) => new SettingsService(...))` with the concrete leaf class (all deps autowireable: IAppConfig, IAppManager(`OCP\App\IAppManager`), ContainerInterface(pass `$c`), IGroupManager, IUserSession, LoggerInterface). openbuild PR #117 (merged to development 2026-07-09).

**Fleet audit result:** only apps with BOTH a bespoke SettingsService AND a `Bootstrap::register` call are exposed. doriath already re-binds its service (safe); shillinq deliberately never calls `Bootstrap::register` (uses its own `registerAppHostGenerics`, no aliasing — safe); procest/scholiq/etc use the generic service (safe). openbuild was the only broken one.

Related: [[apphost-blank-settings-nc34-load-order]] (a different AppHost settings-blanking cause), [[openbuild-virtual-app-no-local-rebuild]].
