# Canonical app workflow callers (ADR-141)

Every fleet app in `fleet-apps.json` `main-branch` carries exactly these three
workflow files, rendered by `.github/workflows/workflow-sync.yml`:

| File | Triggers | Calls |
| --- | --- | --- |
| `ci.yml` | PRs to and pushes on `main`/`stable*`, dispatch, a weekly schedule, plus the event-only legs (issue comments, closed/labelled PRs, issues) | `quality.yml` (job `quality`), `branch-protection.yml` (job `branch-protection`), the orchestrator `ci.yml` (job `fleet`) |
| `release.yml` | push to `main`, published release | `release.yml` |
| `mirror.yml` | push to `main`/`stable*`, tags | `mirror-to-codeberg.yml` |

The job ids `quality` and `branch-protection` produce the check names the
rulesets require (`quality / …`, `branch-protection / check-branch`). Do not
rename them.

## Per-app settings

An app's settings live in its `.github/workflow-sync.yml`:

```yaml
quality: |          # the with: block of the quality call, verbatim (comments kept)
  app-name: demo
  enable-psalm: true
fleet: |            # orchestrator inputs (see .github/workflows/ci.yml)
  enable-l10n-parity: true
  extra-checks: '["check:object-write-budget"]'
  docs-cname: demo.conduction.nl
release: |          # extra inputs for both release calls
  verify-vendor-deps: true
keep:               # workflow files the sync leaves alone
  - container-image.yml
```

The first sync of an app writes this file from its existing workflow files.
An app whose absorbed files hold jobs the sync cannot carry over (for example
an extra job in `code-quality.yml`) is skipped and reported: fold the job into
an orchestrator leg (`extra-checks`) or a `keep:` file first.

Run `python3 scripts/test-workflow-sync.py` after changing a template or the
renderer.
