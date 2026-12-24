---
name: spectral-display-only-failures-hides-adr-warnings
description: Spectral `-D` (display only failures) prints only errors by default, so an ADR lint reads clean while the checker's adrvalidator counts warnings and reports warn, not pass
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  visibility: public
---
**Rule.** When linting an OpenAPI document locally against the NL API Design Rules ruleset (`https://static.developer.overheid.nl/adr/ruleset.yaml`), run `spectral lint <doc> --ruleset <ruleset> --format json` WITHOUT `-D`.

**Why.** `-D/--display-only-failures` hides everything below `--fail-severity`, which defaults to `error`. The checker's `adrvalidator` (hydra-gates checker, `src/lib/checkers/adrValidator.ts`) returns `pass` only with 0 errors AND 0 warnings; any warning gives `warn`. Measured 2026-11-12 (lane FLEETAPI): local lint said `findings {}` for integriq and versioniq while the checker reported 25 and 86 warnings (`use-problem-schema` on SCIM/OAuth/OCS error bodies, `paths-kebab-case` on SCIM `Users`).

**Also learned in the same lane.** `include-major-version-in-uri` (regex `\/v[\d+]`) is satisfied by `/ocs/v2.php`, so an OCS app's unversioned API reads as versioned. Endpoints that implement an external standard (SCIM, OAuth token, DCAT, sitemaps) cannot meet the ADR warnings; the fleet keeps them out of `openapi.json` in `openapi.standards.json`. Related: [[the-instrument-answers-about-something-adjacent]].
