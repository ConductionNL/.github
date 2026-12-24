---
name: nextcloud-di-passes-null-to-optional-constructor-params
description: "Nextcloud's DI container passes the default null to an optional nullable constructor parameter (?ICacheFactory $x = null) instead of resolving it, so a cache that looks wired never stores anything"
metadata:
  node_type: memory
  type: reference
  hub: hub_platform
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-23T03:41:04.543Z
  visibility: public
---

Nextcloud's server container autowires a constructor parameter only when it has no default. A parameter declared `?ICacheFactory $cacheFactory = null` receives the default `null`, so code that does `if ($this->cacheFactory !== null) { cache }` silently never caches on a live instance, while unit tests (which pass a mock) are green.

Found 2026-11-23 by the demo-perf lane: openregister #11005 added a 60 s XWiki search cache behind an optional `?ICacheFactory`; on the stack it stored nothing. Fix (openregister #11007): make the parameter required, or resolve the factory from the container (`\OCP\Server::get(ICacheFactory::class)`) when it is null.

**How to apply:** for platform services (ICacheFactory, IAppConfig, LoggerInterface...) declare required parameters; if a parameter must stay optional for tests, resolve it from the container at runtime. When a cache "never hits" on a stack but tests pass, check this first.

Related: [[the-instrument-answers-about-something-adjacent]]
