---
name: a-compdiff-spec-route-that-pins-an-id-silently-measures-another-page
description: "A spec route holding a saved-view or case id goes stale after an example-set refresh and the page falls back to a different default view, so the board is compared against the wrong rows."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

27 Oct 2026. The DqFilterInMenu spec opened `savedView=551f656a...`; after REFRESH-7 that view no longer existed, OpenRegister answered "View not found", and the page quietly fell back to "Alle zaken" (75 cases incl. closed), giving a row height flag of 119 vs 177.5 that was not a UI fault. Cause: a refresh rewrote views and gave "Termijn deze week" a new uuid (7de0b475 -> abf2fdb4), and nc-vue then dropped the dangling entry from the user's saved-view menu.
- Fix: seeded views get a uuid derived from app and key (OR #4911); an updated held view is updated in place.
- Same family: DqVolgendeStap repointed to case 710d44a4 cannot run the board's own steps until the case type allows suspension.
**How to apply:** after every refresh re-read the id a spec route pins; treat a measured card count or row height that equals "all cases" as a fallback page, not a layout difference.

Related: [[compdiff-exempt-only-collapses-marked-panels]]
