---
name: screens-diff-url-flag-takes-a-path-or-it-measures-the-landing-page
description: "tools/screens-diff.mjs prefixes --base to --url, so a full URL never leaves the landing page and the pixel number describes Nextcloud's own dashboard, not the board."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- A dossiq lane reported DqWerkbord "7.91% before and after" in three reports and a PR body. It had passed `--url` a full URL; the tool prepends `--base`, never navigated, and measured Nextcloud's dashboard.
- Correct run: pass a path and `--wait-for '[data-testid="cn-board-column"]'`; DqWerkbord then measured 8.65%.
- Also from the same lane (msg#2612): the diff covers only 1440 wide and the top 2707px, so admin sections below that never move the number (PqBeheer stayed at 9.09% across PRs that changed lower sections).
**Why:** identical before and after numbers looked like "no regression" while measuring nothing.
**How to apply:** when a pixel number is identical before and after, open the -live.png once and confirm it shows the board's page; give --url a path, not a URL.

Related: [[a-measuring-stub-can-be-the-bug-you-chase]] [[an-empty-page-beats-the-board-structure-on-pixel-diff]]
