---
name: dossiq-register-fragment-merger-lets-the-last-sorted-file-set-the-version
description: "dossiq's RegisterFragmentMerger merges lib/Settings/register.d files in filename order and a later file's scalar replaces an earlier one, so a schema version bump in an earlier-sorted fragment is silently undone and instances never re-import."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found by reviewers on 2026-10-22 in dossiq (b32a review, then R22-RECORD).
- `RegisterFragmentMerger::deepMerge` merges `register.d/*.json` alphabetically; for a scalar like `version` the last file wins.
- caseType ended up merged at 1.28.0 (from `99-case-type-which-macros.json`) although `68-case-type-variants.json` (1.29.0) and the queued quick-actions (1.30.0) and next-step (1.31.0) fragments had bumped it. OpenRegister skips a schema import whose version is not higher, so an install already at 1.28.0 never re-imported caseType and stripped `variants` / `quickActions` on save.
- A fragment named `990-...` sorts after every `99-...` and therefore wins, which is why one branch looked fine.
- Fix that was adopted: the merger keeps the highest `x.y.z` for a `version` key, plus a test that the shipped register merges every schema to the highest version any fragment declares (DQ-SPACING e5327365e; R22-RECORD's duplicate `r23/register-version-max` was dropped). It had to merge before every branch that bumps caseType.
- The numbers lanes use come from a version register at the bottom of R20/INT-DQ-b27.md (caseType 1.31.0 .. 1.34.0 were handed out).
- Parallel lanes still collide on numbers: 27-28 Oct two pipelinq branches both raised client to 1.4.0, and a new contract fragment would have pulled contract back from 1.2.0 to 1.1.0. Integrators renumber every bump in merge order; lanes do not pre-pick version numbers.
- Reinstalling a case-type package at an unchanged version changes nothing (dossiq b35a made a regular upgrade also update installed packages, keeping local edits).
**Why:** a green PR with a bumped version looks done, yet the bump may not survive the merge.
**How to apply:** after changing a `register.d` fragment version, compute the MERGED version (read the merger output, not your file) and check it equals the highest declared; do not rely on file naming order.

Related: [[parallel-branches-must-not-share-a-register-version]] [[frag-hash-version-gate-is-a-coin-flip]] [[or-register-import-version-gate-and-force-corruption]] [[reserved-schema-numbers-go-stale-with-parallel-lanes]]

- Lists are replaced, not merged (pipelinq, 7 Oct 2026). The register.d loader merges objects but replaces lists, so a fragment that only adds `{"watchers": true}` to a notification rule's recipients silently drops the assignee and the `sales` group. Repeat the full list in the fragment.
