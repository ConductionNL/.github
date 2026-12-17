---
name: land-an-integration-pr-with-a-merge-commit-so-its-parts-close-as-merged
description: "To land many PRs through one integration PR, merge their branches into an integration branch and merge THAT with a merge commit, not squash: GitHub then marks every constituent PR as merged; for design-system, regenerate the built files instead of hand-resolving them"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Used 2026-10-10 for the screen review: 34 design-system board PRs (#145 to #179) were merged into one integration branch and landed as design-system#166 with a merge commit. Because each constituent PR's head commit is then reachable from main, GitHub closed every one of them as MERGED. A squash merge would have left them open with their commits absent from main.

design-system specifics:
- Merging board branches conflicts mostly in generated files (screens.json, thumbnails, capability and component indexes). Take either side, then rebuild: full `build.py` (about 20 minutes, 1240 boards), then `capabilities.py --no-fetch --apps-dir <apps-extra>` and `components.py --apps-dir <apps-extra>`. Thumbnails can fail with "no screenshot" when other lanes use Chrome at the same time; rerun those with `--jobs 1`.
- Real source conflicts are rare but happen on boards written on one long line (DqZaaktype); take the integration side and re-apply the PR's row.
- A later board PR can be folded in by merging its branch into the integration branch; GitHub marks it merged too.

**How to apply:** for a batch of PRs in one repo that must land together, prefer an integration branch plus merge commit. Still deploy afterwards (identity.conduction.nl needs `wrangler deploy`).

Related: [[design-system-board-sources-five-traps]] [[identity-conduction-cloudflare-worker-deploy]]
