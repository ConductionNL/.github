---
name: openspec-archive-writes-a-tbd-purpose-and-keeps-only-what-a-modified-block-carries
description: "The 7 Oct 2026 archive pass (about 400 changes, 20 repos) hit the same openspec archive failures everywhere: TBD Purpose on new specs, MODIFIED blocks dropping scenarios, MODIFIED on absent requirements, and more"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- A new main spec created by archiving gets Purpose "TBD - created by archiving change ...", which strict validate rejects; write a real Purpose in the same PR.
- A MODIFIED block replaces the whole requirement; scenarios it leaves out are lost (buildiq #1048, shillinq #1929, portaliq #1276, dossiq #3346). Copy every surviving scenario into the block. (By 31 Oct openspec 1.12 refuses this instead, see [[openspec-refuses-a-modified-block-that-drops-a-scenario]].)
- MODIFIED on a requirement no main spec has is refused: relabel ADDED.
- A change written as a main spec (`## Requirements`) has no delta: use `## ADDED Requirements`.
- A MODIFIED block in its own new capability folder is refused: move it to the target capability's delta.
- A `## Notes` section above requirements hides them: move it to the end. SHALL/MUST must be in the body, not only the header.
- A no-delta change whose content is already in a main spec archives with `--skip-specs`.
- Bare change names in capabilities.json and gate-46 `@spec` anchors resolve into `changes/archive/`; path-form links (larpinq) need repointing.

**How to apply:** before every archive, diff scenario names of each MODIFIED block against the main spec; afterwards grep for "TBD - created".

Related: [[openspec-parses-only-the-first-requirements-section]], [[archiving-a-change-without-syncing-buries-its-requirements]]
