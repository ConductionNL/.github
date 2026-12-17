---
name: a-push-runs-path-filter-can-leave-development-code-untested
description: "With enable-path-filtering a development push run diffs only its own push, so code from a superseded, cancelled push run is never tested and a docs-only push skips PHPUnit even when the suite reads those files"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

12 Oct 2026, thematiq: development's latest push run read green but had skipped the whole PHPUnit matrix through path filtering. The last run that executed PHPUnit failed all 8 cells on `TokenReferenceDocsTest`; the push runs that would have tested #1210 and #1223 were cancelled as superseded.
- thematiq set no `path-filter-code-globs`, so the shared default applied (`lib/** src/** tests/** appinfo/** composer.* package*.json .github/workflows/**` plus code extensions), while the suite also reads docs/, img/, fonts/, l10n/, README.md, token-sets.json.
- Fix approved by Ruben: thematiq #1249 widens the globs; `workflow_dispatch` runs everything. The shared-workflow supersession fix came later (.github#881).

**How to apply:** before calling development green, check the PHPUnit cells actually ran (not `skipped`) on a run covering the latest code.

Related: [[a-cancelled-check-is-not-a-failed-check]], [[sig-maintainability-thresholds-and-baseline-2026-10]]
