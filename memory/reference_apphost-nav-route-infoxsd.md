---
name: apphost-nav-route-infoxsd
description: "AppHost (ADR-040) engine-namespaced controller routes have backslashed route names that fail the App Store info.xsd — register nav in PHP, not info.xml"
metadata:
  node_type: memory
  type: reference
  originSessionId: a572df6f-ea14-43fa-be45-747ced3c16c9
  hub: hub_platform
  visibility: public
---

**An ADR-040 AppHost app whose menu points at an engine-namespaced controller route CANNOT declare that route in `info.xml` `<navigations><route>` — it fails the Nextcloud App Store `info.xsd` validation (HTTP 400 on publish).**

Root cause (found 2026-07-01 on opencatalogi): the dashboard SPA is served by `OCA\{App}\AppHost\Controller\GenericDashboard#page` (the FQCN must be used in `appinfo/routes.php` because `RouteParser::buildControllerName()` + leaf DI resolution only reach controllers under `OCA\{App}\`). NC derives the route name as `strtolower("{app}.{controller}.{action}")` = `opencatalogi.oca\opencatalogi\apphost\controller\genericdashboard.page` — **with backslashes**. The App Store validates `<navigations><route>` against `info.xsd` pattern `[0-9a-zA-Z_]+(\.[0-9a-zA-Z_]+){2}`, which rejects backslashes → `info.xml did not validate: Element 'route' ... line 80`. Every opencatalogi beta after `1.1.0-beta.3` was rejected this way (commit `81b3254e` introduced the verbose route to fix the app-menu href, breaking publish).

**FIX (opencatalogi #77 dev / #78 beta): register the nav in PHP, not info.xml.** In `Application::boot()`:
```php
$server = $context->getServerContainer();
$server->get(\OCP\INavigationManager::class)->add(static function () use ($server) {
    $u = $server->get(\OCP\IURLGenerator::class);
    $l = $server->get(\OCP\L10N\IFactory::class)->get(Application::APP_ID);
    return ['id'=>Application::APP_ID,'order'=>10,
            'href'=>$u->linkToRoute('opencatalogi.oca\opencatalogi\apphost\controller\genericdashboard.page'),
            'icon'=>$u->imagePath(Application::APP_ID,'app.svg'),'name'=>$l->t('Catalogi'),'type'=>'link'];
});
```
and DELETE the `<navigations>` block from `appinfo/info.xml`. `IURLGenerator::linkToRoute()` has no XSD constraint, so the same verbose route name gives an identical app-menu href AND the release passes App Store validation. `appinfo/routes.php` unchanged.

**Gotchas that cost time:** (1) local `DOMDocument::schemaValidate` against the fetched info.xsd stops at the FIRST error — opencatalogi's info.xml also trips a pre-existing `background-jobs` ORDERING complaint (line 66) that the App Store TOLERATES (it validated past it to report the real route error at line 80), so don't chase the ordering one. (2) phpcs after the edit: align `=` in consecutive assignments, no blank line after an inline comment, drop the now-obsolete `@SuppressWarnings(PHPMD.UnusedFormalParameter)` once `$context` is used, and add `@spec exclude <reason>` to the modified `boot()` (diff-scoped Gate-16). (3) Verify CI-way: `php -l`, `composer phpcs <file>`, `phpstan analyse <file>`, `phpunit --configuration phpunit-unit.xml` — all clean before admin-merge. See [[ci-phpunit-env-vs-deployed-container]] for the release-pipeline `.git`-strip + composer-retry story.
