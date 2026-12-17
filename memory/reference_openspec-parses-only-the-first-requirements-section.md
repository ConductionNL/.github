---
name: openspec-parses-only-the-first-requirements-section
description: "openspec reads requirements only from the first ## Requirements section up to the next ## heading, so a requirement after ## Current Implementation Status or under a second ## Requirements is invisible to validate, list and archive"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- 19 Sep 2026, openregister `specs/auth-system/spec.md`: a requirement at line 888 sat after `## Current Implementation Status`. validate/list/archive could not see it and `openspec archive` refused every delta against that spec (three changes). The tell is the requirement count (31 became 32 after fix #3918). Appending a requirement at the end of a spec has the same effect.
- 30 Oct 2026, dossiq `specs/case-management/spec.md`: a second `## Requirements` at line 3520 hid REQ-CUS-01/02; strict validation failed and blocked archiving 15 changes. Moving the blocks unedited into the first section (#4796) freed all 15.
- #3930: MODIFIED deltas match by header text, so a delta that renames a requirement finds nothing and the whole delta is refused.
- Judgement recorded with it: do not archive a change whose requirements are unbuilt.

**How to apply:** insert requirements before any trailing section; when a spec validates but archive or anchors behave as if requirements are missing, run `grep -n '^## ' spec.md` first.

Related: [[openspec-requirement-header-form]], [[openspec-archive-writes-a-tbd-purpose-and-keeps-only-what-a-modified-block-carries]]
