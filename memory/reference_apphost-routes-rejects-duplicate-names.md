---
name: apphost-routes-rejects-duplicate-names
description: "openregister AppHost Routes::standard() rejects duplicate route names by `name` alone and ignores `postfix` — a legacy URL alias needs its own controller method, and getting it wrong takes the whole app's routing down"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-14T21:24:50.836Z
  hub: or-gotchas
  visibility: public
---

Measured 2026-08-14 renaming procest's `inkomend` webhook to `inbound` while
keeping the old URL alive.

**Nextcloud supports `postfix` in `appinfo/routes.php`.**
`RouteParser::processRoute()` builds the route name as
`strtolower(prefix . app . '.' . controller . '.' . action . $postfix)`, so two
entries sharing a `name` but differing in `postfix` are legal *to Nextcloud*.

🔴 **openregister's `AppHost\Routes::standard()` does NOT.** Its
`assertNoDuplicateNames()` keys on `name` alone and never reads `postfix`:

```php
$name = (string)$route['name'];
if (isset($seen[$name]) === true) {
    throw new InvalidArgumentException('Duplicate route name "%s" in AppHost Routes::standard($extra)');
}
```

Any app whose `routes.php` goes through that helper cannot use the
two-entries-one-name form.

🔑 **It does not fail one endpoint — it takes the whole app's routing down at
boot.** The symptom was procest's **E2E SEED failing**, not a routing test:
`Seed command failed with exit 1: tests/e2e/ci-seed.sh`. Nothing in the E2E
suite referenced the route I renamed. The tell was in the app log —
`"Duplicate route name \"stuf#inbound\""` — not in the test output.

**The working shape** for a deprecated URL alias: give it its own controller
method that delegates.

```php
['name' => 'stuf#inbound',           'url' => '/api/stuf/inbound',  'verb' => 'POST'],
['name' => 'stuf#inboundLegacyPath', 'url' => '/api/stuf/inkomend', 'verb' => 'POST'],
```

The method name is unique and English; the Dutch spelling survives only in the
URL string, which is the wire contract held in the *upstream* system's
configuration → [[rename-crossing-boundaries]].

## Two adjacent traps from the same session

⚠️ **The shared bind-mounted checkout may be on someone else's branch.**
Running procest's suite through `/var/www/html/custom_apps/procest` gave **8
errors** in `SamenwerkverzoekService` — a constructor that gained an argument
its test double never got. The checkout was on
`refactor/adr-083-inject-openregister`, **8 commits behind development**. None
of it was mine. 🔑 **Copy YOUR worktree into the container and copy `vendor/`
in beside it** — never measure through the shared app directory.

⚠️ **`postfix` looked supported because I grepped the wrong file.** A grep of
`RouteConfig.php` returned nothing and I nearly concluded NC lacked the
feature; it lives in `RouteParser.php`. The feature existed — the *consumer*
was the constraint.
