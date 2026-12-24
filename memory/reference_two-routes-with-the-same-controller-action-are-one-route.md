---
name: two-routes-with-the-same-controller-action-are-one-route
description: "Two routes with the same controller#action are one route, and the last one wins"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---
# Two routes with the same controller#action are one route, and the last one wins

**2026-09-19, opencatalogi. 27 of 175 declared routes were never registered. No warning, no log line, nothing.**

## The mechanism

`OC\AppFramework\Routing\RouteParser::processRoute()` builds the registration name as:

```php
$routeName = strtolower($routeNamePrefix . $appName . '.' . $controller . '.' . $action . $postfix);
```

Then `RouteCollection::add($routeName, $route)` **overwrites** any entry already under that name.

**Neither the URL nor the verb is part of the name.** So two entries in `appinfo/routes.php`
that name the same `controller#action` and carry no `'postfix'` are ONE route. The last one
declared survives. `routes.php` still reads as though both are there.

## How it presented

`preflightedCors()` is one method per controller, and opencatalogi routed it up to eight times
per controller. Every group collapsed to its last URL:

```
OPTIONS /api/knowledge-articles/{id}/verdict   200   <- last of its group
OPTIONS /api/markup/render                     200   <- last of its group
OPTIONS /api/service-catalogue                 405
OPTIONS /api/status                            405
OPTIONS /api/catalogi                          405
OPTIONS /api/listings                          405
```

The `GET` beside each 405 advertises `Access-Control-Allow-Methods: PUT, POST, GET, DELETE, PATCH`,
and every one of those from a browser on another origin needs the preflight that was refused.
A simple cross-origin GET still works, which is why it sat unnoticed.

🔑 **405, not 404, is the tell.** Symfony matched the path against a route that exists for
another verb and threw `MethodNotAllowedException`; `lib/base.php` turns that into
`http_response_code(405)`. A bogus path under the same wildcard also answered 405, which is
what first ruled out "the route file is not loaded".

## Why the unit tests were blind

Fifteen tests called `preflightedCors()` on a controller directly. All fifteen passed while two
thirds of the routes to that method did not exist. Same class as
[guard-no-call-site](reference_a-guard-with-a-full-test-suite-and-no-call-site.md): a method with
a full test suite and no reachable route answers exactly like one that works.

## The fix

`'postfix' => '-<something-unique>'` on every entry of a colliding group. Nothing links to these
route names, so a postfix breaks no caller. Guard it with a test that asserts on
`strtolower($entry['name'] . ($entry['postfix'] ?? ''))` being unique per section
(`tests/Unit/AppInfo/RouteNameUniquenessTest.php`, opencatalogi#1558).

## How to measure it without guessing

Do not reason about the parser: run it. Inside any NC container, with no instance state touched:

```php
require_once '/var/www/html/lib/base.php';
$parser = new \OC\AppFramework\Routing\RouteParser();
$routes = include '<path>/appinfo/routes.php';
printf("declared=%d registered=%d\n", count($routes['routes']), count($parser->parseDefaultRoutes($routes, '<appid>')));
```

opencatalogi: `declared=175 registered=148` before, `175/175` after.

## 🔴 This is fleet-wide

A name-collision count over `apps-extra/*/appinfo/routes.php` on 2026-09-19 (indicative, the
workspace checkouts lag their repos): openregister 12, zaakafhandelapp 7, docudesk/filinq 6,
larpingapp 6, openconnector/integriq 4, hermiq 2, softwarecatalog/stackiq 2, decidesk/decidiq 1.
Every one is a route that `routes.php` declares and Nextcloud does not serve.
