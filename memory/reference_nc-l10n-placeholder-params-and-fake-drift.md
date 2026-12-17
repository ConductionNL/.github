---
name: nc-l10n-placeholder-params-and-fake-drift
description: IL10N::t() with %1$s placeholders but no parameter array throws ValueError at cast time — and naive IL10N test fakes hide it completely
metadata:
  node_type: memory
  type: reference
  originSessionId: 2ea3af86-c541-4be0-b92f-4cd9176f521b
  modified: 2026-07-24T02:28:05.733Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

🔥 **`IL10N::t('...%1$s...')` without the parameters array is a CRASH, not a
template.** `OC\L10N\L10NString::__toString()` does `vsprintf($translated,
$this->parameters)`, so a placeholder-bearing string with `[]` parameters throws

```
ValueError: The arguments array must contain 2 items, 0 given  (L10NString.php:54)
```

the moment the string is cast/echoed. Correct form is always:
`$l->t('%1$s is installed; %2$s is older', [$installed, $target])` — never
`sprintf($l->t('...%1$s...'), $a, $b)`.

## Why the whole unit suite stayed green anyway
Five test files faked l10n as:
```php
$l->method('t')->willReturnCallback(static fn (string $text): string => $text);
```
That fake **ignores the parameter array and never vsprintf's** → missing
parameters are invisible AND assertions like `assertStringContainsString('2.5.0',
$hint)` silently pass on strings that still contain raw `%1$s` in production.
Faithful fake:
```php
$l->method('t')->willReturnCallback(
    static fn (string $text, array $parameters = []): string => vsprintf($text, $parameters),
);
```
Swapping to the faithful fake instantly exposed a second wrong assertion that had
been passing for the same reason. Same family as
[[or-objectservice-findall-signature-and-fake-drift]].

## What it cost (app-versions, 2026-07-23/24)
`FailureClassifier::downgradeGuardHint()` shipped this bug, so **every downgrade
refusal crashed** — the entire point of the migration-safety guard. CLI aborted
with an unhandled exception; the HTTP path would 500 instead of the spec'd 409.
Ten changes' unit suites (485 tests) were green. Only a live `occ` run caught it
(app-versions PR #108). Grep for the defect class:
`grep -rn "t('[^']*%[0-9]" lib/ | grep -v ", \["`.

See [[isolated-nc-container-live-verify-recipe]],
[[orphaned-capability-defect-class]].
