---
kind: code
---

## Why

Ruben decided on 30 December 2026 that every Conduction OpenProject plugin follows the fleet's coding standards, hydra gates and ADRs. Hydra ADR-146 states those rules in Ruby and Rails terms (hydra#998). Nothing runs them yet.

`quality.yml` and `run-hydra-gates.sh` are built for Nextcloud apps. Pointed at a plugin, the PHP and Vue jobs find no input and the gates that look for `lib/**/*.php`, `appinfo/routes.php` or `l10n/` report NOT APPLICABLE. The plugin reads as clean while nothing was judged (ADR-115).

`openproject-thematiq` today runs its own `test.yml`: unit tests, a syntax check and Playwright. It has no RuboCop, no dependency audit, no header check, no locale parity and no auth check. `openproject-portfoliq` has no CI yet.

## What changes

- **A stack the runner recognises.** `run-hydra-gates.sh` detects an OpenProject plugin: a `*.gemspec`, an engine that includes `OpenProject::Plugins::ActsAsOpEngine`, and no `appinfo/info.xml`. On a plugin, every Nextcloud-only gate reports NOT APPLICABLE with the reason `OpenProject plugin`. On a Nextcloud app, every Ruby gate reports NOT APPLICABLE with the reason `Nextcloud app`.
- **Existing gates that read any language** run on a plugin unchanged, or with a path setting: conflict markers, gitignore-then-commit, e2e-coverage, e2e-networkidle, npm supply chain config (for the Playwright suite), retired git host, ADR number collision, exclusion evidence, stale fleet app id, spec-anchor-existence.
- **Gates that gain a Ruby form**: spdx-headers, forbidden-patterns, license-triangle, spec-coverage, and the Dependabot cooldown check (for `bundler`).
- **New Ruby gates**: locale parity of `config/locales/*.yml` with a Dutch-key check, Rails route auth and posture, per-object lookup, Rails route reachability, public endpoint hardening, core override guard, and the licence guard (no `EnterpriseToken` writes, no licence-check patches, no committed licence key).
- **A reusable workflow** `quality-ruby.yml`, the Ruby sibling of `quality.yml`: RuboCop with a shared configuration, a syntax check, the plugin's unit tests with a coverage report, `bundler-audit`, REUSE, the hydra gates and Playwright. For a plugin that declares `openproject_edition: enterprise`, the tests run twice, with and without the licence key.
- **A shared RuboCop configuration** in `quality-config/ruby/`.
- **A thin caller set** for plugins in `templates/plugin-workflows/`, following ADR-141, and an `openproject-plugins` list in `fleet-apps.json` so fleet sweeps see the plugins.

This change is the spec. The workflow, the gates and the configuration are built through the stories of the epic "OpenProject plugins follow the fleet rules".

## Impact

- Nextcloud apps: no change in verdicts. The new Ruby gates report NOT APPLICABLE by name, so the runner's applicable, ran and passed counts stay honest.
- Plugins: `openproject-thematiq` moves from its own `test.yml` to the synced caller and starts with known debt (headers, Dutch locale, RuboCop baseline). Its own `test.yml` e2e job becomes the `quality / E2E Tests (Playwright)` leg.
- Required checks on a plugin's `main`: `quality / Hydra Gates`, `quality / Ruby Quality (rubocop)`, `quality / Ruby Quality (syntax)`, `quality / Ruby Tests (unit)`, `quality / Security (bundler)`, `branch-protection / check-branch`.
