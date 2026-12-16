# ADR-142: The PHPUnit matrix is small on main and full towards release

## Status

Proposed. Numbered after ADR-141 (14 Dec 2026), so the citation key stays unique across the fleet (gate 95). Builds on ADR-141, whose `ci.yml` caller triggers on `main`/`stable*` and carries the weekly `schedule`.

Narrowed by [ADR-143](adr-143-ci-light-pull-requests-into-main.md) (16 Dec 2026): a pull request into main, ready for review, runs one PHPUnit cell and skips Newman, Playwright and journeydoc. Everything else in this ADR stands.

## Date

2026-12-16

## Context

On 16 Dec 2026 at 06:20Z, 801 workflow runs were queued against about 160 running across the fleet. PHPUnit is the widest job: it runs every `php-test-versions` entry against every Nextcloud branch the app declares, per database. openregister alone runs 8 to 12 PHP x Nextcloud x database combinations on every pull request.

Most of those combinations answer a question that does not change between two commits an hour apart. Version drift appears when a dependency or a Nextcloud minor moves, not when an app changes a controller. The legs repeat the same container init, checkouts and Nextcloud install, so a reduced matrix costs a fraction of the runner slots.

`quality.yml` already had the mechanism, opt-in: `reduce-pr-matrix` with `reduce-pr-base-branches` (default `["development"]`). Since ADR-122 the fleet integrates on `main`, so no app benefited from it, and it reduced to the primary `php-version`, not the newest.

## Decision

### 1. Small on main, full towards release

| Event | Base or ref | PHPUnit matrix |
| --- | --- | --- |
| `pull_request` | into `main` | newest PHP x newest Nextcloud |
| `push` | on `main` | newest PHP x newest Nextcloud |
| `pull_request` / `push` | `development` (nextcloud-vue's mainline) | newest PHP x newest Nextcloud |
| `pull_request` / `push` | `beta`, `stable*` | full: every `php-test-versions` entry x every declared Nextcloud |
| `workflow_dispatch` | any | full |
| `schedule` | any | full |

- **Newest PHP** is the highest entry of `php-test-versions`, derived at run time, never hard-coded.
- **Newest Nextcloud** is `single-server` from the `nextcloud-matrix` job: the numerically highest stable branch in the declared range, the same server Newman and Playwright use.
- The decision is made once, in the `nextcloud-matrix` job's `Size the PHPUnit matrix` step, which outputs `php-versions`, `nextcloud-refs`, `coverage-php` and `reduced`. The matrix, the test-count groups and the shard coverage merge all read those outputs.
- `database-test-matrix` legs keep running per database (portability), each on the reduced pair on main. `database-install-matrix` legs are unchanged: one install-only leg each, on the primary PHP and the newest Nextcloud.

### 2. The coverage leg moves with the reduction

The coverage guard runs on one leg. On a reduced run that leg is the newest PHP x newest Nextcloud; on a full run it stays the primary `php-version` x newest Nextcloud. The coverage cache key carries the same PHP, so the baseline cached on a push to main and a pull request into main measure on the same PHP.

### 3. Opting out

`full-phpunit-matrix: true` forces the full product on every event for one app. `reduce-pr-base-branches` (default `["main", "development"]`) names the mainline branches; `main` is always reduced. `reduce-pr-matrix` is deprecated and has no effect; it stays declared so existing callers keep validating.

## Consequences

- A pull request into main runs one PHPUnit leg per database instead of every PHP x Nextcloud combination.
- Breadth moves to the release line. A PHP or Nextcloud incompatibility shows on the PR into beta or stable*, and on the weekly full run that ADR-141's `ci.yml` caller schedules, not on the PR that introduced it. A bug that only shows on an older PHP or Nextcloud can therefore reach main and surface up to a week later, or at the release PR.
- The reduced pair is the newest PHP, not the primary one. Code that only breaks on the oldest supported PHP is caught on the release line, not on main.
- No caller has to change: the reduction is the default.
