---
name: hydra-gate-unclosable-gate
description: Detect version/state config keys that are READ but never WRITTEN. Such a key sits at its default forever, so the version comparison guarding expensive setup (config import, register bootstrap, schema seeding) never short-circuits and the setup runs on EVERY request. Because these guards live in Application::boot() or a service reached from it, that means every request to the whole Nextcloud instance. ADR-076 rule 3. Observed 2026-07-29 on docudesk, where importFromApp() ran per request and cost ~28% of every request.
metadata:
  category: Hydra pipeline gate
---

# Gate 59 — unclosable-gate

## What it catches

An app guards expensive setup with a config key:

```php
$currentVersion = $this->config->getValueString($this->appName, 'configuration_version', '0.0.0');
...
if (version_compare($settings['info']['version'], $currentVersion, '<=')) {
    return;                        // already imported — skip
}
$configurationService->importFromApp(...);
```

That is correct **only if something writes `configuration_version`**. If
nothing does, it stays `'0.0.0'`, the comparison is never true, and
`importFromApp()` runs every time the method is called.

## Why it matters this much

These guards sit in `Application::boot()` or a service reached from it, so the
guarded work runs on **every request to the instance**, not just to that app's
pages.

Measured on docudesk (2026-07-29, dev instance, OpenRegister object create):

| | median |
|---|---|
| `configuration_version` absent | 354 ms |
| `configuration_version` present | 255 ms |

~100 ms per request, ~28 %. Call-path attribution: the create's schema lookups
dropped 23 → 9, of which the ImportHandler contribution went 14 → 0.

The import itself was never wrong — it is idempotent. It was just never told it
had already run.

## How to fix

Persist the version **in the same code path that does the work**, adjacent to
it, so a later edit cannot separate them:

```php
$configurationService->importFromApp(appId: $this->appName, data: $settings, version: $v);

$this->config->setValueString($this->appName, 'configuration_version', (string) $v);
```

Better still, per ADR-076: move the work out of `boot()` entirely — to a
repair step for install/upgrade, or a `TimedJob` for drift correction.

## Suppressing

Only when the key is genuinely a read-only setting with a default, not a gate:

```php
// unclosable-gate exclude Read-only feature flag, set by the admin UI only.
```

## Run it

```bash
python3 scripts/lib/check_unclosable_gate.py <app-dir>
```

Exit 0 clean, 1 when a gate cannot close. Diff-scoped in the runner (ADR-020):
only evaluated when `lib/**/*.php` changed.
