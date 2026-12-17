---
name: a-new-static-helper-reddens-development-through-phpmd
description: Adding a stateless static helper and calling it from services trips phpmd StaticAccess on every caller; a file already baselined for other rules is NOT baselined for this one.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-07T07:29:37.323Z
  hub: hub_release-and-branch-protection
  visibility: public
---

`phpmd.baseline.xml` entries are keyed by **rule AND file**. A file already
listed for `LongClass`, `TooManyMethods` or `CyclomaticComplexity` is **not**
covered for `CleanCode\StaticAccess`, so a new static call in that same file
comes through unbaselined and reddens `PHP Quality (phpmd)` plus the
`Quality Report` that aggregates it.

Measured on humaniq 2026-09-06/07 (#356 introduced `Support\FleetAppId`):

```
HrDocumentService.php:1008        StaticAccess … FleetAppId in docudeskAvailable
OfferEsignService.php:110         CouplingBetweenObjects … value of 13
OfferEsignService.php:575         StaticAccess … FleetAppId in docudeskAvailable
OfferLetterService.php:362        StaticAccess … FleetAppId in documentService
ReceiptExtractionService.php:480  StaticAccess … FleetAppId in docudeskAvailable
```

Nine `StaticAccess` plus one `CouplingBetweenObjects` the new dependency pushed
to 13. All four files were already in the baseline for other rules.

🔑 **Baseline, do not refactor.** This repo has settled on it for stateless
helpers: `phpmd.baseline.xml` carried **26** `StaticAccess` entries before this.
Add `<violation rule="PHPMD\Rule\CleanCode\StaticAccess" file="..."/>` per
caller, then verify BOTH invocations, because `composer phpmd` runs two rulesets:

```bash
./vendor/bin/phpmd lib text phpmd.xml --baseline-file phpmd.baseline.xml; echo $?
./vendor/bin/phpmd lib text vendor/conduction/hydra-gates/quality-config/phpmd-unusedparams.xml --baseline-file phpmd.baseline.xml; echo $?
```

⚠️🔥 **THE BRANCH STAYS RED AND MERGES KEEP LANDING.** development was red for
~9 hours here and took **three further merges** while red, because a PR's own
checks pass against a merge preview and nobody watches the push run. Twice in
two days on this repo. 🔑After merging anything, check the DEVELOPMENT PUSH run,
not just your PR: `gh run list --branch development --workflow "Code Quality" --limit 3`.

Related: [[local-verify-then-admin-merge]], [[a-pr-check-tests-the-merge-not-your-commit]], [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]].

Update (harvest 2026-10-26, session a2e60d1a, dossiq #3946, 2026-10-14): the hydra-gates phpmd ruleset now enables `cleancode.xml/StaticAccess` with an exemption for `\OCA\<App>\Support\FleetAppId` only. So a static factory (`LetterDays::forLocale()`) is not a way to clear another phpmd rule in this fleet: it trades a BooleanArgumentFlag for StaticAccess findings, and phpmd reported only 2 of the 4 new static call sites. Plain construction (`new LetterDays(language: 'nl')`) is the pattern `lib/` already uses.
