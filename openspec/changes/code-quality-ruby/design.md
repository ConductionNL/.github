## Context

Hydra ADR-146 (hydra#998) sets the rules for OpenProject plugins. This design says how the fleet's existing machinery runs them: one gate runner, one shared workflow per stack, thin callers per ADR-141.

The two plugins today:

| Plugin | Edition | CI today | Tests |
|---|---|---|---|
| `openproject-thematiq` | community | own `test.yml` (unit, syntax, Playwright), `frontend-route.yml`, `catalogue-sync.yml` | 50 minitest files without Rails, 44 Playwright specs, node tests for the frontend module |
| `openproject-portfoliq` | enterprise | none | none yet |

Both run inside the `openproject/openproject:17.9.x` image: the plugin's unit tests use that image's Ruby, and the end-to-end suite starts that image with the plugin installed through `docker/compose.yml`.

## Goals and non-goals

Goals:

- One runner (`run-hydra-gates.sh`) and one vocabulary (PASS, FAIL, NOT APPLICABLE, SKIPPED) for apps and plugins.
- A plugin gets the same classes of checks an app gets: lint, tests, dependency audit, licence, the security gates and the spec gates.
- Plugins are listed in `fleet-apps.json`, so a sweep that skips them says so.

Non-goals:

- No Ruby rewrite of gates whose subject does not exist in a plugin (OpenRegister, manifest, Vue, AppHost, Nextcloud settings). They answer NOT APPLICABLE.
- No change to any Nextcloud app's verdicts.
- Running OpenProject's own full spec suite. Plugins test their own code.

## Decisions

### 1. Stack detection in the runner

`run-hydra-gates.sh` sets `HYDRA_STACK` once, before any gate:

| Signal | Stack |
|---|---|
| `appinfo/info.xml` exists | `nextcloud-app` |
| a `*.gemspec` at the root, and a file under `lib/` that includes `OpenProject::Plugins::ActsAsOpEngine`, and no `appinfo/info.xml` | `openproject-plugin` |
| anything else | `other` (today's behaviour) |

`HYDRA_STACK` can be forced with an environment variable for fixtures. Every gate header gains one line, `# stacks: nextcloud-app | openproject-plugin | any`. A gate whose stack does not match calls `_skip <n> <name> na "<stack> (gate reads <subject>)"`. The `COVERAGE` line prints the stack.

Why one runner and not a second script: the applicable, ran and passed counts (ADR-115 Decision 6) only mean something when one instrument judges both stacks.

### 2. The gate map

**Run unchanged on a plugin** (any stack): 21 conflict-markers, 29 gitignore-then-commit, 58 e2e-networkidle, 84 npm-supply-chain-config (for `test/e2e/package.json`), 94 retired-git-host-metadata, 95 adr-number-collision, 113 exclusion-evidence, 115 stale-fleet-app-id.

**Run with a path setting**: 19 e2e-coverage and 46 spec-anchor-existence. Plugins keep Playwright under `test/e2e/` and Ruby tests under `test/` or `spec/`; the gates read the e2e directory from `HYDRA_E2E_DIR`, defaulting to `tests/e2e` for apps and `test/e2e` for plugins. 122 sig-maintainability and 123 sig-floor run when lizard reports Ruby units; until a fixture shows it does, they report NOT APPLICABLE (structural) on a plugin.

**Gain a Ruby form** (same gate number, a second reader):

| Gate | Ruby reader |
|---|---|
| 1 spdx-headers | `app/ lib/ config/ db/ bin/ script/ test/ frontend/` files `*.rb *.rake *.erb *.yml *.js *.ts *.css`: `SPDX-License-Identifier: EUPL-1.2` in the first five lines (ERB: in a `<%# %>` comment), and `SPDX-FileCopyrightText` for Ruby. Paths annotated in `REUSE.toml` under another licence are exempt. |
| 2 forbidden-patterns | Ruby code with comments and strings masked: `puts`, `print`, `p`, `pp` as calls, `binding.pry`, `binding.irb`, `debugger`, `byebug`; `console.log` in plugin JavaScript. Exempt: `lib/tasks/**`, `script/**`, `bin/**`. |
| 16 spec-coverage | Changed public methods in `app/` and `lib/` carry `# @spec openspec/...` or `# @spec exclude <reason>` (delta gate). |
| 28 license-triangle | gemspec `license`, `LICENSE`, and `REUSE.toml` all say EUPL-1.2. |
| 93 composer-cooldown-config | On a plugin it reads the `bundler` ecosystem in `.github/dependabot.yml`: `cooldown.default-days >= 2`, Conduction gems excluded. |

**New gates** (numbers claimed when built, ADR-100 Decision 6):

| Gate | What it checks | Starts as |
|---|---|---|
| `locale-parity-yaml` | `config/locales/en.yml` and `nl.yml` have the same key paths, no empty value; no key segment or value-as-key that is Dutch (the stopword list of the Dutch-key gate). | FAIL on a new key without its `nl` value; existing gaps reported |
| `rails-route-auth` | Every route in `config/routes.rb` resolves to a controller that declares a posture: `before_action` with `require_admin`, `authorize_global`, `authorize` (after `find_project*`), or `require_login`; or a bare `ActionController::Metal` with a `# public-endpoint: <reason>` comment. A write (POST, PATCH, PUT, DELETE) behind `require_login` only fails. A GET route whose action writes (`save`, `update`, `create`, `destroy`, `delete` on a model, or a `Store#save_*`) needs `# state-changing-get: <reason>`. | FAIL |
| `rails-object-lookup` | `Model.find(params[...])` or `find_by(id: params[...])` in a controller, on a model that is not the plugin's own instance-wide table, with no check against `User.current` or a `.visible` scope in the same action. | WARN, then FAIL |
| `rails-route-reachability` | Every route names an action that exists; every public method above `private` in a controller is routed. | FAIL |
| `public-endpoint-hardening` | A bare controller that reads a token or key header uses a constant-time compare and has a throttle rule (`Rack::Attack.throttle` naming its path, registered by the plugin). | WARN, then FAIL |
| `core-override-guard` | Every `.prepend(` whose receiver is not a constant of the plugin sits in an `install!` that is reached only when a checksum guard reports no changed file; no `alias_method`, `class_eval`, `module_eval` or `define_method` on a core constant; a test file names the guard. | FAIL |
| `openproject-licence-guard` | No `EnterpriseToken.create`, `.new`, `.update`, `.save`, `.destroy`, `encoded_token =`; no prepend, `class_eval` or `define_method` on `EnterpriseToken` or on a method named `allows_to?` or `enterprise_feature*`; no committed licence key (the `-----BEGIN OPENPROJECT-EE TOKEN-----` armour, or a long base64 block assigned to a name containing `token` and `enterprise`); the gemspec declares `metadata["openproject_edition"]`. | FAIL |

**Not applicable on a plugin**: every other gate, with the reason `OpenProject plugin`. The runner prints them once as a list, not one line each.

### 3. The workflow `quality-ruby.yml`

A reusable workflow (`workflow_call`), sibling of `quality.yml`. Named after the workflow it mirrors, not after the old per-app `code-quality.yml` callers that ADR-141 retired.

Inputs (facts, never a job list):

| Input | Meaning | Default |
|---|---|---|
| `plugin-name` | gem name, e.g. `openproject-thematiq` | required |
| `openproject-image-file` | file holding the image `tag@digest` (ADR-146 Decision 2) | `.github/openproject-image` |
| `unit-test-command` | command run inside the image | `bin/test` |
| `e2e` | run the Playwright leg | `true` |
| `e2e-compose-file` | compose file that starts OpenProject with the plugin | `docker/compose.yml` |
| `e2e-dir` | Playwright suite | `test/e2e` |
| `coverage-floor` | minimum line coverage, `0` while it only reports | `0` |

Secrets: `OPENPROJECT_ENTERPRISE_TOKEN`, optional, only for a plugin whose gemspec declares `enterprise`.

Jobs (job names are the required check names):

| Job | Name | What |
|---|---|---|
| `route` | `Run lane` | draft pull requests run nothing (ADR-144); reads the edition from the gemspec |
| `ruby-quality` | `Ruby Quality (rubocop)` | RuboCop with `inherit_from` the shared configuration at the tip, `--format github` |
| `ruby-quality` | `Ruby Quality (syntax)` | `ruby -c` on every Ruby file, YAML load of every locale, ERB compiled the way Rails compiles it, in the pinned OpenProject image |
| `ruby-tests` | `Ruby Tests (unit, community)` | the plugin's `unit-test-command` in the pinned image with `COVERAGE=1`; SimpleCov writes `coverage/.resultset.json`; the job prints the line percentage and fails under `coverage-floor` |
| `ruby-tests` | `Ruby Tests (unit, enterprise)` | only for an `enterprise` plugin: the same with the key from the secret. Without the secret: SKIPPED (wiring) in the step summary, and the job fails on `main` pushes, where the secret must exist |
| `security` | `Security (bundler)` | `bundle lock` against the plugin's `Gemfile`, then `bundler-audit check --update`; `npm audit --omit=dev` for the e2e suite |
| `license` | `REUSE compliance` | `reuse lint` |
| `hydra-gates` | `Hydra Gates` | `run-hydra-gates.sh` from the package at the tip; the stack is detected |
| `e2e` | `E2E Tests (Playwright, community)` | build and start `e2e-compose-file`, wait for `/login`, run the suite with a throwaway admin password, keep the report |
| `e2e` | `E2E Tests (Playwright, enterprise)` | only for an `enterprise` plugin: the same with the key passed to the container from the secret |
| `report` | `Quality Report` | one summary: applicable, ran and passed, per job |

The licence key reaches a container only through an environment variable set from the secret in that step. It is never written to a file in the workspace, never echoed, and the job masks it with `::add-mask::` before use. How OpenProject reads the key (environment variable or file) is documented in the plugin, not here, because it may change with the OpenProject line.

Actions are pinned by commit SHA, as in `quality.yml`.

### 4. Callers

`templates/plugin-workflows/` holds `ci.yml`, `release.yml` and `mirror.yml`, rendered for each entry in `fleet-apps.json` `openproject-plugins` by the existing sync (ADR-141 Decision 4). `ci.yml` has the job ids `quality` (calls `quality-ruby.yml`) and `branch-protection`, so the required check names read `quality / Hydra Gates` and so on.

`release.yml` for plugins, on a `vX.Y.Z` tag: build the gem and attach it to the GitHub release, build the image from `docker/Dockerfile` and push `ghcr.io/conductionnl/<plugin>:<version>`. The image job refuses to run when the build context contains a file matching the licence-key pattern of the licence guard.

### 5. Shared RuboCop configuration

`quality-config/ruby/rubocop.yml`, based on `rubocop` plus `rubocop-rails`, `rubocop-performance` and `rubocop-minitest` or `rubocop-rspec`. Settings start from OpenProject's own `.rubocop.yml` for 17.9, so a plugin reads like core, with these fleet settings on top: `Style/FrozenStringLiteralComment: always`, `Rails/Output` enabled (doubles the forbidden-patterns gate for `puts`), `Lint/Debugger` enabled. A plugin's `.rubocop.yml` is two lines: `inherit_from` the raw URL of that file on `main`, and `inherit_from` its own `.rubocop_todo.yml`.

## Risks

- **RuboCop on first run** will report hundreds of offences in `openproject-thematiq`. The `.rubocop_todo.yml` baseline (generated once, with a tracking issue) keeps the job green on inherited code and red on new offences.
- **Static Rails auth checks can be fooled** by a `before_action` defined in a parent class or a concern. The gate resolves `ApplicationController` as OpenProject's (posture comes from the plugin's own declarations only) and follows `include`d concerns inside the plugin. A fixture pair proves each case (ADR-115 Decision 5).
- **The enterprise secret on forks**: a pull request from a fork has no secret. The licensed legs report SKIPPED (wiring) and the community legs still run, so the no-key behaviour is always tested.
- **Image pulls**: the OpenProject image is about 2 GB. The unit and syntax legs share one pull through a job-level cache keyed by digest.

## Migration

1. Land the gates and the workflow (stories under the epic).
2. `openproject-thematiq`: add `.github/openproject-image`, `Gemfile`, `.rubocop.yml`, `.rubocop_todo.yml`, `.github/dependabot.yml`; switch to the synced callers; delete `test.yml` (its legs move to `quality-ruby.yml`); keep `frontend-route.yml` and `catalogue-sync.yml` on the `keep:` list.
3. `openproject-portfoliq`: starts on the synced callers from its first code commit.
4. Branch protection on both plugins' `main` requires the checks named in the proposal.

Rollback: an app or plugin drops back by removing itself from `fleet-apps.json` `openproject-plugins`; the runner's stack detection is inert on a repository without a gemspec.
