---
name: pin-a-competitor-read-to-a-release-the-tree-itself-confirms
description: "A brief's version label, GitHub's latest release or a census read on a dev branch can name the wrong tree; confirm the tag with git describe and the version file inside the tree before folding any downgrade"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Five traps on 26 Sep 2026:
- GZAC: brief said 13.4.1, tree's `gradle.properties` said `projectVersion=13.0.2`; the earlier Valtimo census had been read on next-minor, so ten downgrades rested on modules absent from the read tree.
- ZAC: "1.0.316" was the Helm chart version; `publiccode.yaml` says v5.7.0.
- DKAN: GitHub's latest release (2.23.2) is stale; it now releases on drupal.org (4.1.3).
- nl-portal: the two library repos were archived July 2026 in favour of `nl-portal/nl-portal`.
- LarpManager has no tags; Ruben ruled to pin a commit and record the full sha plus "no release tags" in `readVersion`.
- Odoo 20.0 shipped Sep 2026 while the read pinned 19.0; `unknownReason` records the unread line.

**How to apply:** before a reader starts, record tag, commit and in-tree version string; if they disagree, resolve it first.

Related: a private note, [[competitor-analysis-covers-every-competitor-capability]]
