---
name: template-repo-guards-must-survive-the-scaffold-rename
description: "A CI guard in nextcloud-app-template that tests the repository NAME is rewritten by app-create into the new app's name and disables the feature everywhere; key it on github.event.repository.is_template instead."
metadata:
  node_type: memory
  type: reference
  originSessionId: 9b067a53-36af-45a2-80f3-585ec25c8c32
  modified: 2026-09-28T05:44:25.934Z
  hub: hub_ci-probe-design
  visibility: public
---

Found 2026-09-28 while fixing the template's docs workflow (nextcloud-app-template#190, market-intelligence#193).

**The trap.** app-create's placeholder guide rewrites every `ConductionNL/nextcloud-app-template` into `{GITHUB_ORG}/{APP_ID}`. A guard like `if: github.repository != 'ConductionNL/nextcloud-app-template'` therefore becomes `!= 'ConductionNL/<newapp>'` in the scaffold, which switches the guarded step OFF in exactly the app that needs it.

**Why a guard is needed at all.** The org secrets `CF_API_TOKEN`/`CF_ACCOUNT_ID` have visibility `all`, so the template repo receives them, and the shared documentation workflow registers every docs host as a Cloudflare `custom_domain`. An unguarded push to the template would put a live `app-template.conduction.nl` online.

**How to apply.** Key template-only behaviour on `github.event.repository.is_template` (the repo is flagged `isTemplate: true`), and pass secrets conditionally, e.g. `${{ !github.event.repository.is_template && secrets.CF_API_TOKEN || '' }}`, so the template still builds and validates its docs. The shared docs workflow publishes only on push, so a PR run cannot prove the guard; the first push to development is the test.

Related: [[hub_blast-radius]].

**Sequel, same day (#191).** Guarding the secrets alone is not enough: the shared workflow's "Verify the LIVE site" step fails every run whose publish was skipped, so the template went red on each docs push. The fix is a job-level `if: ${{ !github.event.repository.is_template || github.event_name == 'pull_request' }}`: the template builds on PRs and skips on push (confirmed: run 36391794025 `skipped`), scaffolded apps run as before.

**Getting the template green (#192, #193, 2026-09-28).** Two things that cost time: (1) Playwright is SKIPPED on every push and PR to `development` (e2e runs only on promotions to beta/main), so a green development says nothing about e2e; `gh workflow run code-quality.yml --ref development` is the way to reach it. (2) Bumping nextcloud-vue across its stylelint peer failed in npm's lock-only mode because stale transitive entries from `@nextcloud/stylelint-config` 2.x pinned stylelint 15; deleting just the 14 `*stylelint*` + nc-vue entries from package-lock.json and re-resolving with npm 11 fixed it. A visual baseline is refreshed from the CI run's `playwright-traces` artifact (`*-actual.png`), after checking both retries are byte-identical.
