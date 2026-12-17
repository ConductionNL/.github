---
name: worktree-apply-gate-recipe
description: How to apply+quality-gate OpenSpec changes in isolation without deploying to the shared nextcloud instance — worktree + php:8.3-cli container recipe
metadata:
  node_type: memory
  type: reference
  originSessionId: 6868d2a4-2c24-4b3d-8cc4-ca4d409bca54
  hub: dev-environment
  visibility: public
---

# Worktree apply + gate recipe (keeps shared instance safe)

Applying session OpenSpec changes: do it in a git WORKTREE (not the bind-mounted main checkout — mass-editing that destabilizes the shared `nextcloud` instance others use). Worktree also satisfies the parallel-agent rule.

## Gate the worktree (host PHP=8.2 is TOO OLD; apps need 8.3+)
```
docker run --rm -v <worktree>:/w -w /w php:8.3-cli php vendor/bin/phpcs --standard=phpcs.xml <changed files>
docker run --rm -v <worktree>:/w -w /w php:8.3-cli php -d memory_limit=1G vendor/bin/phpunit --filter <Name>
docker run --rm -v <worktree>:/w -w /w php:8.3-cli php -d memory_limit=2G vendor/bin/phpstan analyse -c phpstan.neon --no-progress
```
- Local images available: `php:8.3-cli`, `php:8.4-cli`, plus purpose-built `planix-php83-gates`, `or-phpunit-83`, `openbuild-phpunit-83`.
- phpstan OOMs at container default 128M → set `-d memory_limit=2G`, and pass `-c phpstan.neon` (else it runs default level w/o baseline and false-positives).
- git worktrees do NOT copy gitignored `vendor/`/`node_modules/` — BUT these apps commit composer dirs so vendor is usually present. VNG client `softwarecatalog` had an INCOMPLETE worktree vendor (phpcs/phpunit pkg dirs missing).
- PHPUnit exit 1 with only "No code coverage driver available" = tests PASSED (coverage-driver warning, not a failure).

## Diff-scoped reality (ADR-020)
Apps carry pre-existing phpstan debt (decidesk: 63 errors app-wide incl untouched files). Full-lib phpstan will be red regardless of your change. Judge the change by whether the DIFF adds NEW errors, not app-wide count. `treatPhpDocTypesAsCertain` "=== between true and false always false" hits on defensive `is_array($request->getParams())` guards are safe/correct code — do NOT strip the guard to satisfy phpstan.

## Applied code lands in the worktree, not the user's checkout
Deliberate: keeps shared instance clean. Landing = per-app review/PR. True UI e2e needs an ISOLATED instance (shared `nextcloud` off-limits for demo/e2e). See [[fleet-review-2026-07-07]] / [[fleet-sweep-4dim-2026-07-07]] for the 112 changes.
