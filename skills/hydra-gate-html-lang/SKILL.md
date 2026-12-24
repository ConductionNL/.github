---
name: hydra-gate-html-lang
description: Detect `html` tags in app-owned PHP templates (`appinfo/templates/`, `templates/`) that don't carry a `lang=` attribute. Nextcloud's main shell sets `html lang=` from the user locale, but admin settings + PublicPage templates sometimes ship their own `html` element without inheriting it — assistive tech can't announce the page language. WCAG 2.2 AA SC 3.1.1 (Language of Page).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Any `<html>` opening tag in `appinfo/templates/**/*.php` or `templates/**/*.php` MUST carry a `lang=` attribute. Partial templates that never render `<html>` are out of scope.

## Fix action

```php
<html lang="<?php p($_['language'] ?? 'en'); ?>">
```

Where `$_['language']` typically comes from the controller's `$this->l10n->getLanguageCode()` call. Default to `'en'` if unavailable.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `html-lang` runs the same check at gate index 41.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
