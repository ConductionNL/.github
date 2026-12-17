---
name: ia-placement-system
description: "app_specs has placement_type/parent/rationale/source columns capturing Information Architecture (TOP_MENU/SUB_PAGE/DETAIL_TAB/WIDGET/ACTION/SETTING/INFRA/CROSS_APP/META). Briefs auto-inject a 'Placement & Information Architecture' section that builders MUST respect."
metadata:
  node_type: memory
  type: project
  originSessionId: 561d6b4c-4267-4654-afd8-18c13c02015d
  hub: hub_programmes
  visibility: public
---

The intelligence DB's `app_specs` table carries IA placement metadata for every tagged spec:

- `placement_type` — one of `TOP_MENU`, `SUB_PAGE`, `DETAIL_TAB`, `WIDGET`, `ACTION`, `SETTING`, `INFRA`, `CROSS_APP`, `META` (or `+`-joined compounds like `SETTING+DETAIL_TAB`).
- `placement_parent` — human-readable location string (e.g. "Verkoop / Afspraken → Aanbetalingen tab").
- `placement_rationale` — short reason from the IA author.
- `placement_source` — file path of the IA doc that produced this tag.

690 specs across 15 apps were tagged in the 2026-05-22 IA pass (6 IA markdown docs at /tmp/ia-*.md). Distribution: SUB_PAGE 334, DETAIL_TAB 133, SETTING 92, WIDGET 39, ACTION 26, TOP_MENU 15, INFRA 12, plus compounds.

**Why:** Without IA every spec lands as a TOP_MENU item, fragmenting the sidebar into 100+ entries. The IA pass forces a single coherent topology per app and gives Hydra builders explicit guidance on where each feature belongs.

**How to apply:**
- `/tmp/inject_placement.py` injects a "## Placement & Information Architecture" section into each not-implemented spec's `markdown_text` (idempotent — re-runnable to refresh). Section sits between H1 and the first ##.
- `/tmp/sync_placement_to_repos.py` pushes the updated brief to each `spec/<slug>` branch in app repos (only for specs with `github_issue` set).
- The injected section ends with an explicit "Implementation note for builders" telling them NOT to promote DETAIL_TAB/WIDGET/ACTION/SETTING/INFRA specs to top-level menu items.
- For implemented specs that drift from IA, create one consolidated `refactor-{app}-ia-alignment` OpenSpec change per app rather than 1-per-spec.

Reference: [[opus-for-research-agents]] — IA audit agents use opus model.
