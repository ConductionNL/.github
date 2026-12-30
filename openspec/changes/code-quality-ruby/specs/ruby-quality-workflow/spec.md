## ADDED Requirements

### Requirement: A reusable quality workflow for OpenProject plugins

ConductionNL/.github SHALL provide `.github/workflows/quality-ruby.yml` (`workflow_call`) that runs, for an OpenProject plugin, RuboCop with the shared configuration, a syntax check, the plugin's unit tests with a coverage report, `bundler-audit`, REUSE, the hydra gates and the Playwright suite. Its job names SHALL be stable, because they are the required check names.

#### Scenario: A plugin pull request runs every leg

- **GIVEN** `openproject-thematiq` calls `quality-ruby.yml` from its `ci.yml` job `quality`
- **WHEN** a ready pull request into `main` is opened
- **THEN** the checks `quality / Ruby Quality (rubocop)`, `quality / Ruby Quality (syntax)`, `quality / Ruby Tests (unit, community)`, `quality / Security (bundler)`, `quality / REUSE compliance`, `quality / Hydra Gates` and `quality / E2E Tests (Playwright, community)` report
- **AND** `quality / Quality Report` prints how many legs were applicable, ran and passed

#### Scenario: A draft pull request runs nothing

- **GIVEN** a draft pull request on a plugin
- **WHEN** it is opened or updated
- **THEN** no leg of `quality-ruby.yml` runs (ADR-144)

#### Scenario: A new offence fails RuboCop

- **GIVEN** a plugin whose `.rubocop.yml` inherits the shared configuration and its own `.rubocop_todo.yml`
- **WHEN** a pull request adds `puts "x"` to a file in `app/`
- **THEN** `Ruby Quality (rubocop)` fails and names the file and line

#### Scenario: A known CVE fails the dependency audit

- **GIVEN** a plugin `Gemfile` that resolves a gem version listed in the ruby-advisory-db
- **WHEN** `Security (bundler)` runs
- **THEN** it fails and names the gem, the version and the advisory

### Requirement: Unit tests and end-to-end tests run on the pinned OpenProject image

The workflow SHALL read the OpenProject image `tag@digest` from the plugin's `.github/openproject-image` and SHALL use that one image for the syntax check, the unit tests and the end-to-end suite.

#### Scenario: One image for every leg

- **GIVEN** `.github/openproject-image` holds `openproject/openproject:17.9.12@sha256:06694bce...`
- **WHEN** the syntax, unit and e2e legs run
- **THEN** each step summary names that same `tag@digest`

#### Scenario: The file is missing

- **GIVEN** a plugin without `.github/openproject-image`
- **WHEN** the workflow runs
- **THEN** the syntax, unit and e2e legs fail with "no pinned OpenProject image (ADR-146 Decision 2)"
- **AND** they do not fall back to a default image

### Requirement: Coverage is measured and ratchets

The unit leg SHALL run with SimpleCov and SHALL print the line coverage percentage on every run. It SHALL fail when the percentage is below the `coverage-floor` input.

#### Scenario: Coverage only reports while the floor is 0

- **GIVEN** `coverage-floor` is `0`
- **WHEN** the unit tests pass with 61.4 % line coverage
- **THEN** the leg passes and the summary reads `line coverage 61.4 % (floor 0 %)`

#### Scenario: Coverage under the floor fails

- **GIVEN** `coverage-floor` is `60`
- **WHEN** the unit tests pass with 58.0 % line coverage
- **THEN** the leg fails with `line coverage 58.0 % is under the floor of 60 %`

### Requirement: An Enterprise plugin is tested with and without the licence key

For a plugin whose gemspec declares `metadata["openproject_edition"] = "enterprise"`, the unit and e2e legs SHALL run twice: once without any licence key and once with the key from the `OPENPROJECT_ENTERPRISE_TOKEN` secret. The key SHALL only reach the container as an environment variable in that step, masked, and SHALL never be written to the workspace, a log, an artefact or an image.

#### Scenario: Both editions run on a push to main

- **GIVEN** `openproject-portfoliq` declares `enterprise` and the secret is set
- **WHEN** a commit is pushed to `main`
- **THEN** `Ruby Tests (unit, community)`, `Ruby Tests (unit, enterprise)`, `E2E Tests (Playwright, community)` and `E2E Tests (Playwright, enterprise)` all run

#### Scenario: A fork pull request has no secret

- **GIVEN** a pull request from a fork of an `enterprise` plugin
- **WHEN** the workflow runs
- **THEN** the community legs run
- **AND** the enterprise legs report `SKIPPED (wiring): OPENPROJECT_ENTERPRISE_TOKEN is not available to this run`
- **AND** the Quality Report does not count them as passed

#### Scenario: A community plugin never sees the secret

- **GIVEN** `openproject-thematiq` declares `community`
- **WHEN** the workflow runs
- **THEN** no enterprise leg is scheduled and the secret is not passed to any step

### Requirement: Plugins use thin callers and are listed in the fleet

`templates/plugin-workflows/` SHALL hold the plugin callers `ci.yml`, `release.yml` and `mirror.yml`, rendered by the workflow sync for every entry of a new `openproject-plugins` list in `fleet-apps.json` (ADR-141).

#### Scenario: A plugin is synced

- **GIVEN** `fleet-apps.json` lists `openproject-thematiq` under `openproject-plugins`
- **WHEN** the workflow sync runs
- **THEN** it opens a pull request on that plugin that writes the three callers and deletes every other workflow file not on the plugin's `keep:` list

#### Scenario: A release publishes the gem and the image

- **GIVEN** a plugin on `main` with `version.rb` at `0.3.0`
- **WHEN** the tag `v0.3.0` is pushed
- **THEN** the gem is attached to the GitHub release and `ghcr.io/conductionnl/openproject-thematiq:0.3.0` is pushed
- **AND** the image build fails when the build context contains a file that matches the licence-key pattern
