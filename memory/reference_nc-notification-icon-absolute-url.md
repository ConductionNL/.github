---
name: nc-notification-icon-absolute-url
description: "NC Notification::setIcon() only accepts absolute http(s) URLs; the Manager's deprecation warning hides the real exception — instrument prepare() to see it"
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  hub: hub_platform
  visibility: public
---

NC 34 `Notification::setIcon()` rejects anything not starting `http://`/`https://` with `InvalidValueException` (subclass of `InvalidArgumentException`). Passing `IURLGenerator::imagePath()` (relative) throws on EVERY render, the notification silently never reaches any client, and the log only shows the generic Manager warning "`X::prepare() threw \InvalidArgumentException which is deprecated`" — **no message, no stack trace, no hint it's the icon**.

Debugging gotchas (openregister AnnotationNotifier, fixed in or PR #361):
- The warning fires per-notification per-poll → tens of thousands of log lines from a few dozen stale rows.
- CLI repro via `define('OC_CONSOLE',1); require lib/base.php` + Manager->prepare() can PASS while the web path fails — don't trust a clean CLI run; instrument the notifier's `prepare()` with a temporary try/catch dumping `get_class($e)` + trace to a file, then poll the OCS endpoint.
- `OCP\Notification\UnknownNotificationException`, `IncompleteParsedNotificationException`, and Symfony's `RouteNotFoundException` ALL extend `InvalidArgumentException` — the deprecation warning can mask any of them.

Fix pattern: `$urlGenerator->getAbsoluteURL($urlGenerator->imagePath(...))`; `linkToRouteAbsolute()` is already fine.

Related: [[verify-executing-code-not-the-deployed-bundle]]

- A second silent drop with a different mechanism: when an app's Notifier does not recognise a subject, it throws and the platform discards the notification. Wiring a dispatcher (for example a workflow `notify` action, or dossiq's destruction-path hold notices) without registering the subject and writing its renderer in the same change creates a new silent no-op. In Sep 2026 dossiq had 14 subjects dispatching into a renderer that threw them away. A test now scans `lib/` for subject keys and asks the real notifier to render each one.
