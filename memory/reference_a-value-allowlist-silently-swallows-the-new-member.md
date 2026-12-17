---
name: a-value-allowlist-silently-swallows-the-new-member
description: Adding an enum member to a schema is not enough when a listener stamps that property through its own hardcoded allowlist
metadata:
  node_type: memory
  type: reference
  originSessionId: 6dd7d729-c1e7-4fb0-9e2e-ca278a033932
  modified: 2026-09-11T07:20:56.307Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**Widening an enum in the schema does nothing if a listener stamps that property
through a SECOND, hardcoded allowlist.** humaniq 2026-09-10: `timer` was added to
`TimeEntry.origin`'s enum, the write was accepted, and the stored value came back
`manual`.

`TimeEntryStampListener` stamps `origin` on create with:

```php
$modified['origin'] = in_array($origin, ['manual','migration','import'], true) ? $origin : 'manual';
```

`timer` matched nothing and fell through to the default. `RunningTimerService`
then looks a running timer up BY that marker, so the row it had just written was
invisible to it: the timer ran, no second start was ever refused, and no stop
could find it.

🔑 **Every layer reported success.** The start returned 200 with a real entry, the
listener stamped `hours: 0` and no end correctly, and the response body was
right. Only the STORED row was wrong.

🔑 **Caught by the one e2e assertion that read the row back through
OpenRegister instead of trusting the response.** Nothing else could see it: not
phpcs, psalm, phpstan, phpmd, 93 hydra gates, 1485 unit tests, or eslint.

**The rule:** when you add a member to an enum, `git grep` the property name for
a second gate. A schema enum and a server-side allowlist are two allowlists, and
the code one wins. Then assert on what was STORED, never on what was returned.

Two other spellings of the same trap in one change: a readOnly property was
suspected first and disproved by probe (`origin: 'import'` stored fine), and the
invalid-enum path turned out to 400 loudly rather than default silently, so both
plausible theories were wrong and only reading the code found it.

Instance of [[a-green-instrument-is-not-a-present-feature-adr-115]]. See also
[[a-guard-test-must-be-mutation-checked]].
