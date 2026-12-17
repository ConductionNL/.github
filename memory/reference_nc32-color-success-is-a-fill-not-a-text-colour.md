---
name: nc32-color-success-is-a-fill-not-a-text-colour
description: "Since Nextcloud 32, --color-success and --color-error are light background fills; using them as text colour gives near-invisible badges, so pair each fill with its -text variable"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Found 2026-10-10 in dossiq's admin settings on cloud (NC 34): status marks ("present", "missing", "Enabled", "Active") were nearly invisible. Since Nextcloud 32 `--color-success` and `--color-error` are light fills, not text colours. dossiq #3589 changed 57 rules under `src/views/settings/**` so each fill is paired with `--color-success-text` / `--color-error-text`, and text-only marks use the `-text` variable. Measured after: 5.8 to 6.8:1 on cloud (minimum 4.5:1); before it was far below.

Related, same page: a boolean `true` cell rendered as a check mark in the success colour was almost invisible and has no text for screen readers; pipelinq replaced it with "Yes"/"No".

**How to apply:** grep new CSS for `var(--color-success)` / `var(--color-error)` used as `color:`; measure contrast in light and dark theme.

Related: [[nextcloud-user-search-omits-the-searcher]]
