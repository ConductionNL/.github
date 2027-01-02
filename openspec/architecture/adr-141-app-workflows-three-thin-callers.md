# ADR-141: App workflows are three thin callers plus one central orchestrator, synced from one canonical set

## Status

Proposed. Numbered after hydra's highest ADR (ADR-140, 14 Dec 2026), so the citation key stays unique across the fleet (gate 95). Builds on [ADR-122](https://github.com/ConductionNL/hydra) (the `main` branch model and `fleet-apps.json`), which decides *which* branches an app integrates on; this ADR decides *how* an app's CI is wired to them.

## Date

2026-12-14

## Context

Every fleet app carries its own copies of the workflow files that call this repository's reusable workflows, each with its own `on:` block. Measured 14 Dec 2026:

- openregister ships 19 workflow files, integriq 16, hermiq 15, the other apps about 7 each (`backport`, `branch-protection`, `code-quality`, `documentation`, `issue-triage`, `mirror-to-codeberg`, `release` plus app-specific ones such as `codeql`, `scorecard`, `merge-hygiene`, `spec-validation`, `l10n`).
- The copies drift. openregister's callers pin three different commits of this repository (`99340c3` for branch-protection, backport, documentation, mirror and issue-triage, `2c9a9e5` for quality, `0fd3dd5` for release). Its `branch-protection.yml` still triggers on `development` and `beta`, which ADR-122 retired; `merge-hygiene.yml` and `mirror-to-codeberg.yml` trigger on every branch (`**`). planninq lacked merge-hygiene altogether.
- One fleet-wide change (14 Dec: merge-hygiene, mirror and backport limited to `main`/`stable*`) took 20 pull requests, one per app, each reviewed and merged by hand.
- `quality.yml` already routes: its `route` and `changes` jobs decide which legs run for a given event and diff. The other concerns (hygiene, CodeQL, l10n, docs, packages, branch protection) each have their own trigger in each app.

The cost is not the file count. It is that a fleet rule lives in 20 places, each place can be stale in its own way, and nothing reports which ones are.

## Decision

### 1. Each app keeps three callers, and only three

| Caller | Triggers | Calls |
| --- | --- | --- |
| `ci.yml` | `pull_request` to `main`/`stable*`, `push` to `main`/`stable*`, `workflow_dispatch`, one weekly `schedule`; `issues` (opened, labeled) for triage only | the orchestrator (Decision 2); `issue-triage.yml` here for issues |
| `release.yml` | `push` to `main`, `release` | `release.yml` here |
| `mirror.yml` | `push` to `main`/`stable*`, tags | `mirror-to-codeberg.yml` here |
| `resolve-review-threads.yml` | `pull_request_review_comment` (created), `pull_request_review` (submitted) | `resolve-review-threads.yml` here |

- `resolve-review-threads.yml` was added on 26 Dec 2026 as a fourth caller. Its review events cannot live in `ci.yml`: that file's concurrency group cancels the pull request's CI run on every new event, so each review comment would cancel CI. It resolves review threads for the reviewer who opened them (a `/resolve` reply or an approval), because cloud agent sessions cannot call GraphQL.
- No other branch triggers CI. A `feature/*` branch is tested through its pull request, never by its own push.
- `issue-triage` and `backport` move to this repository as organisation-level automation, or into `ci.yml` behind their own event types; they are not a reason for a fourth file.
- Issue triage is in `ci.yml` since 26 Dec 2026 (.github#1233). The template listens for `issues` (`opened`, `labeled`) and has a `triage` job that calls `issue-triage.yml` at the same pin as the orchestrator, with `app-name` and `PROJECT_TOKEN`. It runs on an `issues` event, and on a manual run whose `backlog-existing` input is true; every other job is guarded with `github.event_name != 'issues'`, so an issue starts nothing else, and an `issues` run has a concurrency group of its own, so one triage never cancels another. `app-name` is the app's `quality.app-name` unless the app's `workflow-sync.yml` sets `triage: {app-name: ...}` (versioniq keeps its frozen `app-versions`). The template passes no `triage-assignee`, so triage assigns nobody. The sync deletes an app's old `issue-triage.yml` unless the app keeps it under `keep:`; it deletes only retired files it once owned (`RETIRED` in `render.py`, today that file), never an app's own workflows such as `shacl-conformance.yml`. An app that still lists `issue-triage.yml` under `keep:` gets no triage job, no `issues` trigger and no `backlog-existing` input in its `ci.yml`, so it never triages twice; dropping the file from `keep:` is what moves its triage into `ci.yml`.
- An app-specific check (openregister's `object-write-budget`, `richdocuments-contract`, integriq's `connector-extension-kit`) becomes an orchestrator leg switched on by an input, not an extra caller. An app that cannot express its check that way records why in its own repository, and the sync (Decision 4) leaves that file alone only if it is listed in the app's `.github/workflow-sync.yml` `keep:` list.

### 2. One reusable orchestrator decides what runs

- `ci.yml` here (`workflow_call`) owns the decision for every concern: quality, merge hygiene, CodeQL, l10n, documentation, packages (container image, npm), branch protection, scorecard. It extends the routing `quality.yml` already does (`route`, `changes`) to all of them.
- The app passes facts (app id, PHP versions, which optional legs it has), never a job list. Which legs run for which event and diff is decided here, once.
- A fleet rule (a new gate, a trigger change, a branch restriction) is one pull request in this repository and takes effect in every app at its next run.

### 3. Required check names stay byte-identical

Rulesets on `main` require `branch-protection / check-branch` and the `quality / …` checks (`quality / Hydra Gates`, `quality / PHP Quality (lint|phpcs|phpstan)`, `quality / Vue Quality (eslint|stylelint)`). A check name is `<caller job id> / <called job name>`, so:

- The app's `ci.yml` keeps the top-level job ids `quality` and `branch-protection`, each a direct call into this repository, so both names come out unchanged. The orchestrator's other concerns sit under further job ids.
- Any name that cannot be kept is migrated in the same step: the ruleset change and the caller change land together, and the sync PR (Decision 4) says which required check it renames. A required check that no longer reports blocks every merge, silently.

### 4. One canonical caller set, synced into the apps

- The canonical callers live in this repository under `templates/app-workflows/` (`ci.yml`, `release.yml`, `mirror.yml`), parametrised only by values read from `fleet-apps.json` and the app's `.github/workflow-sync.yml`.
- A sync workflow here runs whenever `templates/app-workflows/` or `fleet-apps.json` changes on `main`, and on `workflow_dispatch`. For each app in `fleet-apps.json` `main-branch` it renders the set, and if the app differs it opens or updates one pull request from `feature/workflow-sync` to `main`: the callers written, and only a retired file the sync once owned (`issue-triage.yml`) deleted unless it is on the app's `keep:` list. An app's own workflows are never deleted. The sync never rolls a pin back: an app whose `ci.yml` already calls a newer `.github` commit than the run's pin (or one the run's checkout has never seen) is skipped, and the run summary names the app and both pins.
- Callers pin this repository's reusable workflows to one commit, the same commit in all three files, written by the sync. A hand edit of a synced file is overwritten by the next sync; the change belongs in the template.
- The sync PR passes through the app's normal CI and is merged like any other change. The sync never pushes to `main` and never merges itself.

## Consequences

- A fleet-wide workflow change is one pull request here plus 20 generated, identical sync PRs, instead of 20 hand-written ones that drift.
- The daily `fleet-drift-sweep.yml` keeps its job (re-running the gates on an untouched app); its schedule and the weekly `schedule` in `ci.yml` overlap and one of them is dropped when the orchestrator lands.
- App-specific workflows shrink to an explicit `keep:` list that can be reviewed, instead of whatever accumulated.
- Delivery order: this ADR; then the orchestrator, the template set and the sync workflow here; then the sync's app PRs. Done when all 20 `main-branch` apps run on synced callers.
