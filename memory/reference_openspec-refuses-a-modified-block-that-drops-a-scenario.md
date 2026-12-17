---
name: openspec-refuses-a-modified-block-that-drops-a-scenario
description: "openspec 1.12 refuses a MODIFIED requirement block (and an archive) that drops any current scenario, even after a RENAMED block, so removing behaviour must be written as REMOVED plus ADDED"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- 31 Oct 2026, openregister #5196 (rewriting remove-solr-and-publishing): RENAMED plus MODIFIED could never validate. What worked: the requirement that loses a scenario goes REMOVED under its old title, the replacement is named under Migration, then ADDED under the new title; wording-only changes stay MODIFIED.
- The same rule stops `openspec archive`: openregister #5193 refused to archive merge-follow-and-favourites because its delta dropped "a recent chip composes with a filter"; fixed by carrying that scenario unchanged.
- Retiring a whole spec: archive refuses a spec that still has frontmatter or notes; the lane added one requirement to `search-index` stating no external search index exists. dossiq bag-client-retired (#4801) archived only with `.openspec.yaml` `retire_capabilities: true`.
- Strict accepts only SHALL/MUST, so converting a SHOULD to pass strict makes it binding (pipelinq #2793): flag that to Ruben.

**How to apply:** run `openspec archive -y` in a throwaway copy and compare scenario names before and after; every disappearing scenario must be intended.

Related: [[openspec-archive-writes-a-tbd-purpose-and-keeps-only-what-a-modified-block-carries]], [[openspec-requirement-header-form]]
