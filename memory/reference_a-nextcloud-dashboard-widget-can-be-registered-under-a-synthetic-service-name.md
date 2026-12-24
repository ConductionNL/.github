---
name: a-nextcloud-dashboard-widget-can-be-registered-under-a-synthetic-service-name
description: "Nextcloud registers dashboard widgets by class-name string, but that string is resolved through the app's DI container first, so one IWidget class registered N times under synthetic service names yields N native dashboard widgets generated from data"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: f737b107-b14a-4455-8b30-9acb0adae439.md
  visibility: public
---

Verified in server source on 2026-09-19 (buildiq "publish widgets to the NC dashboard", buildiq#897):

- `IRegistrationContext::registerDashboardWidget()` / `IManager::lazyRegisterWidget(string $widgetClass, string $appId)` take a string and `RegistrationContext` never checks that the class exists.
- `OC\Dashboard\Manager` resolves that string via the server container; `ServerContainer::query()` routes any `OCA\<App>\...` string to that app's `DIContainer::queryNoFallback()`, which honours `offsetExists` (a registered service) BEFORE trying to instantiate a class.
- So `registerService('OCA\Buildiq\Dashboard\Virtual\<key>', fn () => new VirtualAppWidget($descriptor))` plus `lazyRegisterWidget('OCA\Buildiq\Dashboard\Virtual\<key>', 'buildiq')` gives one real widget per data row. `Manager` keys widgets by `getId()`, so ids must be unique and stable.
- `lazyRegisterWidget` is public OCP, so this can run in `boot()` after a DB query (buildiq does it beside `AppNavigationService`).
- Implement `IWidget` + `IIconWidget` + `IConditionalWidget` (per-user visibility) + `IAPIWidgetV2` (mobile/desktop clients).
- A buildiq pin test (`SyntheticServiceResolutionPinTest`) proves the resolution inside a live NC34/PHP 8.4 container; it skips outside a container.

🔑 Key the synthetic name on a stable manifest `id`, never the array position: reordering `widgets[]` would silently move a user's panel to another widget (nextcloud-vue#1238 made `ncDashboard` require a non-empty `id`).

Related: [[an-autowired-boot-service-on-php84-is-a-lazy-ghost-that-throws-twice]]
