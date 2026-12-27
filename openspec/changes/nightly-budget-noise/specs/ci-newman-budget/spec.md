## ADDED Requirements

### Requirement: The nightly run does not block on the request budget

The Integration Tests (Newman) job of `quality.yml` SHALL NOT fail a scheduled run whose only Newman failures are `[budget]` assertions, and SHALL still report those failures in the log and the step summary. Every other event SHALL keep the `newman-budget-blocking` input's setting. A functional Newman failure SHALL fail the job on every event.

#### Scenario: Budget-only failures on the nightly run do not turn main red

- **GIVEN** the scheduled `ci.yml` run on main of a fleet app
- **WHEN** its Newman collections fail only on `[budget]` assertions
- **THEN** the Integration Tests job is not red
- **AND** the budget failures still show in the log and the step summary

#### Scenario: Functional failures still fail

- **GIVEN** the same scheduled run
- **WHEN** any Newman assertion fails functionally
- **THEN** the Integration Tests job fails

#### Scenario: Pushes and pull requests keep the budget

- **GIVEN** a push or pull request run with `newman-budget-blocking` on
- **WHEN** its Newman collections fail only on `[budget]` assertions
- **THEN** the Integration Tests job fails

### Requirement: Nightly runs are staggered

The workflow sync SHALL give every app in `fleet-apps.json` its own nightly slot, evenly spaced over 17:00 to 23:59 UTC, so that no two apps' nightly runs start closer than the window divided by the number of apps.

#### Scenario: Apps the hash put together

- **GIVEN** filinq, planninq, thematiq and versioniq, whose hashed nightly slots started between 21:16 and 21:22 UTC
- **WHEN** the sync renders their `ci.yml`
- **THEN** each starts at least 21 minutes after the one before it
