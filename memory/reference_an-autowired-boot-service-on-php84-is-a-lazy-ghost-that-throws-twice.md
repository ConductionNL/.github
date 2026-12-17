---
name: an-autowired-boot-service-on-php84-is-a-lazy-ghost-that-throws-twice
description: "On Nextcloud 34 with PHP 8.4 an autowired service is built as a lazy ghost; if a constructor argument fails to resolve, ExceptionSerializer calls get_object_vars() on the half-built ghost, re-enters the initializer and throws a second time out of the catch, so register boot-time services as closure factories"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: f737b107-b14a-4455-8b30-9acb0adae439.md
  visibility: public
---

Found 2026-09-19 by the buildiq dashboard-widget backend lane (buildiq#897), on NC 34 / PHP 8.4.22.

- NC's DI on PHP 8.4 autowires services as **lazy ghost objects**.
- When a constructor dependency of such a service cannot be resolved, the failure is logged; `ExceptionSerializer::encodeArg()` calls `get_object_vars()` on the ghost while serialising the exception's arguments.
- That touches the ghost, re-runs its initializer, which fails again, and the second exception escapes from inside the `catch` that was handling the first. The original cause is buried.
- Production boot was not affected in that case, but any autowired service resolved in `boot()` has the same shape.

🔑 For services resolved during `boot()`, register an explicit closure factory (`$context->registerService(Foo::class, fn (ContainerInterface $c) => new Foo(...))`) instead of relying on autowiring.
🔑 If a boot-time error message looks like it came from inside error handling, suspect a ghost being serialised, and read the FIRST exception in the log.

Related: [[a-nextcloud-dashboard-widget-can-be-registered-under-a-synthetic-service-name]] [[apphost-bootstrap-load-order-kills-listeners]]
