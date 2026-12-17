# ADR-145: Heavy checks run towards releases

## Status

Proposed. Extends ADR-142 (small matrix on main, full matrix towards release) and ADR-144 (draft pull requests run no CI).

## Date

2026-12-16

## Context

Ruben, 16 Dec 2026: the slowest and most queue-hungry legs, Playwright E2E, Newman and CodeQL, ran on every pull request into main and on every push to main. Main is the development line since 12 Dec 2026, so those legs ran once per change instead of once per release, and the runner queue cancelled whole runs. They answer a release question: is what we ship to beta and stable* working and safe.

## Decision

1. The `changes` job's release-path verdict (`outputs.e2e`, step "Does E2E run on this trigger?") decides Playwright (all shards), the Hydra axe gate that reads its report, journeydoc capture and Newman. It says yes for pull requests into and pushes on `beta` and `stable*`, pushes of tags, `workflow_dispatch` and `schedule`; no for pull requests into and pushes on `main` (and any other branch). An app that sets `e2e-promotion-only: false` keeps running them everywhere.
2. CodeQL (`ci.yml`, job `codeql`) runs for pull requests into and pushes on `beta` and `stable*`, tag pushes, and the caller's weekly `schedule` (the caller template's `@@CRON@@`), which runs on main, so security findings on main still surface once a week.
3. A leg skipped by this rule is a declared skip: the Quality Report's census and table name the reason, so the run is green rather than "NO VERDICT".
4. Pull requests into main run their jobs by changed paths, from the `changes` job's `stacks` step: PHP Quality and app:check-code only when PHP, composer, appinfo, lib, templates or PHP tool config changed; Vue Quality, Lockfile Sync, Frontend Build, Frontend Checks and Frontend Tests only when Vue/JS/TS/CSS, src, js, css, l10n, package files or bundler/linter config changed. A diff touching `.github/`, a Makefile or Docker files runs both. PHPUnit keeps its existing changed-path filter. Pushes on main, release lines, dispatch and schedule always run both. The Security job (composer and npm audits in one job, and a scheduling edge for the test jobs) is not split. Self-test: `scripts/test-stacks-filter.py`, with a positive control, in `quality-resolve-probe.yml`.

| event and base | PHPUnit (ADR-142) | PHP / frontend quality | Playwright, axe, journeydoc, Newman | CodeQL |
|---|---|---|---|---|
| draft pull request | no (ADR-144) | no | no | no |
| pull request into main | small matrix, by paths | by paths (item 4) | no | no |
| push on main | small matrix | all | no | no |
| weekly schedule (main) | full | all | yes | yes |
| pull request into / push on beta, stable* | full | all | yes | yes |
| tag push, workflow_dispatch | full | all | yes | dispatch: no, tag: yes |

## Consequences

- Main's pull requests and pushes finish in minutes and stop holding runners for a browser suite.
- A regression that only Playwright, Newman or CodeQL sees surfaces on the way to beta or stable*, or in the weekly run, not on the pull request that introduced it. Lanes run the suites locally for changes that touch what they cover.
