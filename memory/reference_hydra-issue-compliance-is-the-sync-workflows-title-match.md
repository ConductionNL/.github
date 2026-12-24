---
name: hydra-issue-compliance-is-the-sync-workflows-title-match
description: "A Hydra-compliant spec issue is defined by ConductionNL/.github openspec-sync.yml, not by the opsx-plan-to-issues skill text; hand-made issues with other titles get duplicated on merge"
metadata:
  node_type: memory
  type: reference
  originSessionId: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc
  modified: 2026-10-06T11:19:49.401Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Found 2026-10-06 (woo spec programme, 96 hand-made issues). The opsx-plan-to-issues skill documents
`[OpenSpec] [<app>] <change>` with per-spec labels, but the LIVE fleet issues come from the shared workflow
`ConductionNL/.github/.github/workflows/openspec-sync.yml` (each app calls it on push to `development`,
paths `openspec/**`).

What it does: per change folder, finds an issue labelled `openspec` titled EXACTLY `[OpenSpec] <change-name>`
(first 10 pages), adopts it and OVERWRITES the body; otherwise creates one. Labels `openspec` +
`openspec:<phase>` (phase from files: plan.json = In Progress, tasks.md = Tasks). Body = artifact links
(`.openspec.yaml`, proposal, specs, design, tasks, plan.json, review), the `## Summary` section of
proposal.md ONLY, the spec list, every checkbox line of tasks.md. >20 unchecked checkboxes adds
`spec:too-large`.

**How to apply:** title issues `[OpenSpec] <change-name>` before the spec lands, or the merge creates a
duplicate. Put everything a builder needs that is not a task (purpose, rows, deps with issue links,
decision) in `## Summary`, because every other line of a hand-written body is overwritten. Never point a
spec at a local path (`/home/rubenlinde/...`): cloud builders cannot read it; ship a repo-relative rules file.
**Not every repo runs it** (06 Oct): openregister, nextcloud-vue and anonymiq have NO openspec-sync.yml, so their
issues never update. Render them with `~/memcap-work/woo-build/render-openspec-issue.py` (a port verified against a live
synced issue). The sync's summary regex ends in JS `\Z`, a literal Z, so synced Summaries are CUT at the first capital Z
("ZGW", "Zaak"). The sync adopts the NEWEST issue with the title (default list order), so close older duplicates.
`gh` cannot read files in the session scratchpad: write body files elsewhere.
Related: [[classifier-blocks-unreviewed-admin-merge]].
