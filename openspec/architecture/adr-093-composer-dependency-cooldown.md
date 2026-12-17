# ADR-093: Composer Dependencies Get A Cooldown Too, Via Dependabot

## Status
Proposed

## Date
2026-08-17

## Context

The npm side of the fleet already has a two-layer cooldown: native
`min-release-age=2` in each app's `.npmrc` (blocks `npm install` on anything
published in the last 2 days) plus Dependabot's `cooldown: {default-days: 1,
exclude: ["@conduction/*"]}` (delays automated dependency PRs by 1 day). Both
exempt `@conduction/*` — our own packages don't need to age.

Composer has no equivalent native mechanism. `composer/composer#12847` (and
the related #12552, #12877) ask for a `minimum-release-age` config; a PR is
milestoned for Composer 2.11 but is not released as of this writing.

Two third-party install-time plugins were evaluated as a stopgap:

- **`encoredigitalgroup/heimdall`** (v0.1.3) — supports `minimum_age` (days)
  plus a `trusted.vendors` allowlist, matching the npm shape closely. But it
  declares `"php": "^8.4"`. Every one of the fleet's 18 core apps runs its
  PHPUnit matrix on `php-test-versions: ["8.3", "8.4"]`; requiring this
  package would fail `composer install` outright on the PHP 8.3 leg,
  fleet-wide. Disqualified — not a style preference, a hard incompatibility.
- **`zingstudios/composer-delay`** (v1.0.1) — `"php": "^8.1"`, compatible with
  both matrix legs. Supports `extra.composer-delay.exclude` as an fnmatch
  glob list (`["conduction/*"]` would work). Not disqualified, but both
  candidates are ~3-month-old single-maintainer packages (first published
  2026-05-27/28). Installing a young, code-executing Composer plugin
  fleet-wide, specifically to defend against young/malicious dependencies,
  is a tension worth naming rather than waving past.

Given that tension, and that Composer's own native fix is already in
motion, the decision below adds no new runtime dependency. It uses GitHub
Dependabot's native `cooldown:` key instead — nothing new executes during
`composer install`, in CI or on a developer's machine.

A fleet survey (2026-08-17) found the composer ecosystem is largely
unconfigured on the Dependabot side: 16 of 18 core apps have no `composer`
`package-ecosystem` entry in `.github/dependabot.yml` at all (only `npm` and
`github-actions`); `softwarecatalog` has one, but its `cooldown` has no
`conduction/*` exclude and uses `default-days: 1`; `larpingapp` and `doriath`
have no `dependabot.yml` at all, so Dependabot is not configured for any
ecosystem in either repo.

## Decision

1. Every core app's `.github/dependabot.yml` MUST declare a `composer`
   `package-ecosystem` entry whose `cooldown` block reads:
   ```yaml
   cooldown:
     default-days: 2
     include:
       - "*"
     exclude:
       - "conduction/*"
   ```
2. This is understood to be a **weaker control than the npm setup**: it
   delays Dependabot's own automated PRs, but does not block a developer
   running `composer update`, nor a CI job installing a package a human just
   added to `composer.json`. That gap is explicitly accepted, not hidden,
   and stays open until either Composer ships native `minimum-release-age`
   support, or the fleet revisits the plugin trust question above.
3. A tracking issue in `ConductionNL/.github` follows `composer/composer#12847`
   and is closed once the fleet migrates from this Dependabot-only control to
   Composer's native mechanism.
4. `larpingapp` and `doriath` get a `dependabot.yml` created from scratch as
   part of this rollout (mirroring the fleet's existing `npm` +
   `github-actions` pattern) — their total absence of Dependabot config is a
   pre-existing gap this decision happens to touch, not a new one it creates.

## Consequences

- No new runtime dependency, no PHP-version conflict, nothing new executes
  during `composer install` anywhere in the fleet.
- The install-time gap (point 2) means this ADR does not give Composer the
  same guarantee npm's `.npmrc` gives it. Anyone re-evaluating that tradeoff
  later should re-check `composer/composer#12847`'s status first — it may
  have shipped.
- `softwarecatalog`'s existing composer `cooldown` block changes from
  `default-days: 1` / no exclude to `default-days: 2` / `exclude:
  ["conduction/*"]`, for consistency with the rest of the fleet. Its existing
  `npm` block's `default-days: 1` is untouched — this ADR governs composer
  only.
