# ADR-143: Pull requests into main run light

## Status

Proposed. Numbered after ADR-142 (16 Dec 2026). Narrows ADR-142 for pull requests into main only. ADR-142 stands (Ruben, 16 Dec 12:00 CET): a push on main runs the small PHPUnit matrix, and the full matrix runs towards beta and stable*.

## Date

2026-12-16

## Context

On the morning of 16 Dec 2026, 291 pull-request runs had to be cancelled before the thematiq release got a runner. Every push to a pull request started the full test tier on GitHub-hosted runners that the whole organisation shares: about 30 PHPUnit x Nextcloud x database jobs, eight E2E shards, Newman and journeydoc capture. A recent thematiq pull-request run had 37 jobs, an openregister one 30, a dependabot one 42. Most of them never finished: they queued for hours and were cancelled by the next push.

Merges happen on local verification. The full matrix on a pull request was answering a question nobody waited for, while it delayed the runs that did matter: the push on main and the release.

## Decision

### 1. Lanes

The `route` job of `quality.yml` decides the lane once, for every caller. It now has three outputs: `run`, `heavy` and `full`.

| Event | Lane | run | heavy | full |
| --- | --- | --- | --- | --- |
| Push on a work branch | none | false | false | false |
| Draft pull request | quick | true | false | false |
| Pull request ready for review (`pull_request`, `pull_request_target`) into main or development | light | true | true | false |
| Pull request ready for review into beta or stable* | full | true | true | true |
| Pull request labelled `ci:full` | full | true | true | true |
| Push on main, master, beta, development, stable*, a tag | full | true | true | true |
| `release`, `schedule`, `workflow_dispatch`, any other event | full | true | true | true |

On the full lane PHPUnit keeps ADR-142's sizing: newest PHP x newest Nextcloud on a push to main, the full product towards beta and stable*, on dispatch and on schedule. Newman, Playwright and journeydoc run on every full-lane event as before.

### 2. What the light lane runs

- Linters and formatting (eslint, stylelint, prettier), PHP quality (lint, phpcs, phpmd, psalm, phpstan), frontend build, checks and unit tests, l10n and manifest checks, REUSE, info.xml, security and licence audits, the Hydra gates and `app:check-code`.
- PHPUnit on ONE cell: the newest `php-test-versions` entry x the newest declared Nextcloud (`single-server`) x the single `database` input. No `database-test-matrix` breadth, no `database-install-matrix` legs. An app that shards PHPUnit (`phpunit-shards`) keeps its shards: they split the one cell, so they make the run faster, not wider. The coverage leg is that cell.
- NOT run: Newman, Playwright (all shards), journeydoc capture, Hydra Gates (axe). The Quality Report declares these skips with the reason, so a light run is green when everything it ran is green. PHPUnit is still required: a skipped PHPUnit on the light lane is a missing verdict, as before.

The decision is made in the `route` job and in the `nextcloud-matrix` job's `Size the PHPUnit matrix` step, which now also outputs `databases` and `extra-legs`. The PHPUnit matrix, the test-count groups and the shard coverage merge read those outputs.

### 3. The full matrix by hand

Two ways, both deliberate:

- Add the label `ci:full` to the pull request and push or re-run. The route job reads the labels live from the API.
- Dispatch the app's Code Quality workflow on the pull request's branch (`workflow_dispatch`); a dispatch always runs full.

### 4. Concurrency

A newer push to the same pull request cancels the older pull-request run. Nothing else is cancelled: a push on main or stable*, a release, a schedule or a dispatch gets a concurrency group of its own (suffixed with the run id), and `cancel-in-progress` is true for pull requests only. The `supersede-watch` job, which made a superseded push run cancel itself, now runs on `development` only (nextcloud-vue's mainline).

A caller's own `concurrency:` block is evaluated first. The fleet's callers use `cancel-in-progress: ${{ github.event_name != 'push' }}`, so they never cancel a running main push; GitHub can still replace a PENDING main run in the caller's group with a newer one. Giving the caller's push runs a per-run group removes that too; it is a one-line change per caller and is not needed for this decision to work.

### 5. Release priority

Nothing in this change touches `release.yml`, `release-beta.yml` or `release-stable.yml`. Releases gain runners because pull requests stop occupying them.

## Consequences

- A pull request into main drops from 30 to 40 jobs to the fast checks plus one PHPUnit cell (per shard). It finishes in minutes when runners are free, and a newer push cancels it.
- Integration and browser regressions surface on the push to main, not on the pull request. A pull request can merge green and turn main red; the run on main is the verdict on what landed, and it is never cancelled. ADR-142's release line and weekly full run catch version drift.
- Release-line pull requests (into beta or stable*) are not light: they run the full matrix before the release line moves, as ADR-142 decided.
- No caller has to change: the lanes are decided in the shared workflow. `reduce-pr-matrix` stays deprecated and without effect.
