---
name: named-arg-on-a-variadic-breaks-qb-select
description: "$qb->select(selects: '*') — a named argument on a VARIADIC param becomes a string-keyed array, so core's $selects[0] unwrap never fires; 174 sites in launchpad, one of them functionally broken"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T21:42:50.500Z
  hub: hub_platform
  visibility: public
---

`OC\DB\QueryBuilder\QueryBuilder::select(...$selects)` is **variadic**. Calling it
with a named argument — `$qb->select(selects: '*')` — makes PHP collect the
argument as `['selects' => '*']`, a STRING-keyed array. Core then does:

```php
if (count($selects) === 1 && is_array($selects[0])) {   // <-- key 0 does not exist
    $selects = $selects[0];
}
```

`count()` is 1, so the `&&` evaluates `$selects[0]` → **"Undefined array key 0"**
warning on every call.

🔑 **The string case works by luck.** `quoteColumnNames()` maps over VALUES, so
`['selects' => '*']` still quotes `*` correctly. The query is right; only the log
is noisy. That is why 174 call sites survived unnoticed.

🔑🔥 **The array case is a REAL bug, not noise.** With
`select(selects: ['id', 'share_type', 'share_with'])` the unwrap is exactly what
was supposed to flatten it — and it never fires, so an ARRAY is passed where a
column name belongs. Found at
`launchpad/lib/Migration/Version001006Date20260430130000.php:192`.
**So: grep the named-arg sites for ones passing an array — those are broken, the
rest are only loud.**

Scope as of 2026-08-02: 174 sites, **all in launchpad** (`lib/Db/*Mapper.php`),
none in openregister. Fix is mechanical — drop the `selects:` label.

🔑🔥 **Our own house PHPCS rule manufactured this.** The fleet standard enforces
*"All arguments in calls to internal code must use named parameters"*, and
applying it blindly to a **variadic** parameter is what breaks the unwrap. So the
rule needs a variadic exemption — otherwise every new mapper reintroduces it, and
phpcs will actively flag the correct `select('*')` as a violation.

⚠️ This is what openregister task 3.9's "pre-existing `QueryBuilder::select()`
warning" actually was. I recorded it twice as an openregister issue; it is not in
openregister code at all. It surfaces in openregister's test runs only because a
`tearDown()` deleting a user fires launchpad's `UserDeletedListener` →
`DashboardMapper::findByUserId()`. 🔑 **a warning attributed to the app under test
can belong to a listener in a DIFFERENT app** — get the backtrace before
attributing it (`auto_prepend_file` with a `set_error_handler` that dumps
`debug_backtrace()` works when the warning has no stack in the test output).

Related: [[or-per-object-authorization-leaks-on-list]].
