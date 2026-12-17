---
name: local-testing-and-admin-merge
description: "Ruben 2026-09-04 - GitHub Actions is bottlenecked, so verify locally by exit code and land work with gh pr merge --admin rather than waiting for CI"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T04:48:26.178Z
  hub: hub_git-safety
  visibility: public
---

**"the github env is botlenecked, so lets use local testing + admin merge going
foreward (even thoug that less effective then the ci/cd)"** (Ruben, 2026-09-04).

**Why:** the Actions queue is saturated fleet-wide. A dossiq PR's Code Quality run
sat queued for tens of minutes; `development` merges land faster than their own
push runs finish. Waiting on CI blocks work for no added signal.

**How to apply:**

1. **Verify locally, by EXIT CODE, never by reading output.** See
   [[read-the-exit-code-not-the-summary-line]]. The nine that matter:
   ```
   for s in format lint stylelint test:unit; do npm run $s >/dev/null 2>&1; echo "$s: $?"; done
   ./vendor/bin/phpunit --no-coverage; composer phpcs; composer phpstan; composer psalm
   bash vendor/conduction/hydra-gates/hydra-gates/scripts/run-hydra-gates.sh --base origin/development
   ```
2. **Merge with `gh pr merge <n> --merge --admin`.** `--admin` bypasses the review
   requirement (`BLOCKED` + `MERGEABLE` is only awaiting review).
3. **Check `delete_branch_on_merge` first.** `--admin` bypasses the whole ruleset
   INCLUDING `deletion` → [[an-admin-merge-deletes-the-protected-branch-it-promoted]].
   Harmless when the head is a feature branch; dossiq has it `false`.

**What local testing CANNOT cover, so check by hand:**

- **E2E (Playwright)**, which only runs on the `development` PUSH run. Retiring a
  menu entry passes every gate and reds the E2E →
  [[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]]. Grep
  `tests/e2e/` for the route AND the label before removing either.
- SBOM, Features Extract, Coverage Baseline: push-only jobs.
- The strict-coverage RISKY class, which needs a coverage driver →
  [[phpunit-goes-red-on-risky-only-when-coverage-runs]].

⚠️ Admin-merge makes [[a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks]]
MORE dangerous: a PR whose base moved shows four green checks having run none of
the real ones, and `--admin` merges it regardless. Count the checks, or trust only
the local run.

**Scope:** stated for the weekend of 2026-09-04, alongside "we will clearup all
the code this wekend". Re-confirm before assuming it still holds once the queue
recovers.
