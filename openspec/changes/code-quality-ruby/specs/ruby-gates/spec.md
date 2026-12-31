## ADDED Requirements

### Requirement: The gate runner knows the OpenProject plugin stack

`run-hydra-gates.sh` SHALL detect the stack before any gate runs: `nextcloud-app` when `appinfo/info.xml` exists; `openproject-plugin` when a root `*.gemspec` exists, a file under `lib/` includes `OpenProject::Plugins::ActsAsOpEngine`, and `appinfo/info.xml` does not exist; `other` otherwise. Each gate SHALL declare the stacks it judges and SHALL report NOT APPLICABLE, with the stack as the reason, on any other stack.

#### Scenario: A plugin gets no silent passes

- **GIVEN** a checkout of `openproject-thematiq`
- **WHEN** `run-hydra-gates.sh` runs
- **THEN** the first line names `stack: openproject-plugin`
- **AND** gate 5 `route-auth` reports `NOT APPLICABLE: OpenProject plugin (gate reads appinfo/routes.php)`
- **AND** the COVERAGE line counts the Ruby gates as applicable

#### Scenario: A Nextcloud app is unchanged

- **GIVEN** a checkout of `openregister`
- **WHEN** `run-hydra-gates.sh` runs
- **THEN** every Ruby gate reports `NOT APPLICABLE: Nextcloud app`
- **AND** every other gate's verdict equals its verdict before this change

### Requirement: SPDX headers on Ruby, ERB and YAML files

Gate 1 `spdx-headers` SHALL, on a plugin, require `SPDX-License-Identifier: EUPL-1.2` in the first five lines of every tracked `*.rb`, `*.rake`, `*.erb`, `*.yml`, `*.js`, `*.ts` and `*.css` file under `app/ lib/ config/ db/ bin/ script/ test/ frontend/`, and `SPDX-FileCopyrightText` in every Ruby and Rake file. A path that `REUSE.toml` annotates with another licence SHALL be exempt.

#### Scenario: A Ruby file without a header

- **GIVEN** `lib/open_project/thematiq/store.rb` starts with `# frozen_string_literal: true` and no SPDX line
- **WHEN** gate 1 runs
- **THEN** it fails and names `lib/open_project/thematiq/store.rb`

#### Scenario: A vendored font is exempt

- **GIVEN** `REUSE.toml` annotates `public/thematiq/fonts/**` as `OFL-1.1`
- **WHEN** gate 1 runs
- **THEN** no file under that path is reported

### Requirement: Debug output does not ship in Ruby

Gate 2 `forbidden-patterns` SHALL, on a plugin, fail on a call of `puts`, `print`, `p` or `pp`, on `binding.pry`, `binding.irb`, `debugger` or `byebug` in Ruby code under `app/` and `lib/`, and on `console.log` in plugin JavaScript, reading code with comments and strings masked. `lib/tasks/`, `script/` and `bin/` SHALL be exempt.

#### Scenario: binding.irb in a controller

- **GIVEN** `binding.irb` on line 40 of `app/controllers/thematiq/admin_controller.rb`
- **WHEN** gate 2 runs
- **THEN** it fails and names that file and line

#### Scenario: A Rake task prints

- **GIVEN** `puts` in `lib/tasks/thematiq.rake`
- **WHEN** gate 2 runs
- **THEN** it passes and reports the exemption count

#### Scenario: A comment names the pattern

- **GIVEN** the comment `# never call binding.pry here` in `lib/`
- **WHEN** gate 2 runs
- **THEN** it passes

### Requirement: English and Dutch locales at parity

A new gate `locale-parity-yaml` SHALL compare the key paths of `config/locales/en.yml` and `config/locales/nl.yml`. It SHALL fail when a key added in the change has no non-empty `nl` value, report existing gaps without failing, and fail on a key segment that is a Dutch word from the shared Dutch-key stopword list.

#### Scenario: A new English key without Dutch

- **GIVEN** a pull request that adds `thematiq.admin.new_button` to `en.yml` only
- **WHEN** the gate runs
- **THEN** it fails and names `thematiq.admin.new_button`

#### Scenario: No Dutch file at all

- **GIVEN** a plugin with `en.yml` and no `nl.yml`
- **WHEN** the gate runs
- **THEN** it fails with `config/locales/nl.yml is missing (ADR-146 Decision 5)`

### Requirement: Every Rails route declares who may call it

A new gate `rails-route-auth` SHALL resolve every route in the plugin's `config/routes.rb` to its controller and action, and SHALL fail when the controller declares no posture (`before_action` with `require_admin`, `authorize_global`, `authorize` after `find_project*`, or `require_login`), when a bare `ActionController::Metal` controller lacks a `# public-endpoint: <reason>` comment, when a POST, PATCH, PUT or DELETE route is guarded by `require_login` only, or when a GET action writes state without a `# state-changing-get: <reason>` comment.

#### Scenario: An admin write behind login only

- **GIVEN** `post "admin/x"` routed to an action of a controller whose only filter is `before_action :require_login`
- **WHEN** the gate runs
- **THEN** it fails with `admin/x: a write behind require_login only; use require_admin or a global permission (ADR-146 Decision 6)`

#### Scenario: A GET that changes a preference

- **GIVEN** `get "thematiq/appearance"` whose action calls `preference.save`
- **WHEN** the gate runs without a `# state-changing-get:` comment on the action
- **THEN** it fails and names the route

#### Scenario: A public bare controller with its reason

- **GIVEN** `Thematiq::FilesController < ActionController::Metal` with `# public-endpoint: logos and fonts for the sign-in page`
- **WHEN** the gate runs
- **THEN** it passes for that route and lists it under public endpoints

### Requirement: Every Rails route resolves and every action is routed

A new gate `rails-route-reachability` SHALL fail when a route names an action the controller does not define, and when a public controller method above `private` is not named by any route.

#### Scenario: A public helper method

- **GIVEN** `redirect_after_files` defined above `private` in `Thematiq::AdminController` and named by no route
- **WHEN** the gate runs
- **THEN** it fails and suggests moving the method below `private`

### Requirement: Core overrides are guarded prepends

A new gate `core-override-guard` SHALL fail on `alias_method`, `class_eval`, `module_eval` or `define_method` applied to a constant the plugin does not define, and on a `.prepend(` onto such a constant that is not reached only through an `install!` guarded by a checksum check. It SHALL fail when no test file references the checksum guard.

#### Scenario: An unguarded prepend

- **GIVEN** `::WorkPackagesController.prepend(MyPatch)` in an initializer with no checksum check
- **WHEN** the gate runs
- **THEN** it fails and names the line

#### Scenario: thematiq's guarded prepends pass

- **GIVEN** `Shell.install!` that installs each override only when `CoreGuard.changed_files(part:)` is empty
- **WHEN** the gate runs on `openproject-thematiq`
- **THEN** it passes and prints the number of guarded prepends and guarded core files

### Requirement: No plugin touches OpenProject's licence

A new gate `openproject-licence-guard` SHALL fail on any write to `EnterpriseToken` (`create`, `new`, `update`, `save`, `destroy`, `encoded_token =`), on any prepend, `class_eval` or `define_method` that targets `EnterpriseToken`, `allows_to?` or an `enterprise_feature*` method, on any committed licence key (the OpenProject Enterprise token armour, or a base64 block of 200 characters or more assigned to a name containing both `enterprise` and `token`), and on a gemspec without `metadata["openproject_edition"]` set to `community` or `enterprise`.

#### Scenario: A committed key

- **GIVEN** a file `config/ee.token` with an OpenProject Enterprise token block
- **WHEN** the gate runs
- **THEN** it fails, names the file, and prints no part of the key

#### Scenario: Reading availability is allowed

- **GIVEN** `item.enterprise_feature_missing?` used to hide a menu item
- **WHEN** the gate runs
- **THEN** it passes

#### Scenario: The edition is not declared

- **GIVEN** a gemspec without `openproject_edition`
- **WHEN** the gate runs
- **THEN** it fails with `declare metadata["openproject_edition"] (ADR-146 Decision 3)`

### Requirement: Token endpoints are compared in constant time and throttled

A new gate `public-endpoint-hardening` SHALL, for each bare controller that reads an `Authorization` header or a key header, require a constant-time comparison and a `Rack::Attack.throttle` rule registered by the plugin that matches the route's path. It SHALL start as a warning and become a failure once both plugins pass.

#### Scenario: A share-key endpoint without a throttle

- **GIVEN** `SetupEndpointController` compares the key with `OpenSSL.fixed_length_secure_compare` and no throttle names `/thematiq/api/v1/setup`
- **WHEN** the gate runs
- **THEN** it warns `thematiq/api/v1/setup: token endpoint without a throttle (ADR-146 Decision 7)`

### Requirement: Supply-chain configuration on a plugin

Gate 93 SHALL, on a plugin, require a `bundler` entry in `.github/dependabot.yml` with `cooldown.default-days` of at least 2. Gate 28 `license-triangle` SHALL, on a plugin, require the gemspec `license`, `LICENSE` and `REUSE.toml` to name EUPL-1.2.

#### Scenario: No bundler ecosystem

- **GIVEN** a plugin whose `dependabot.yml` lists only `npm` and `github-actions`
- **WHEN** gate 93 runs
- **THEN** it fails and names the missing `bundler` ecosystem
