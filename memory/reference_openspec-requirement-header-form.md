---
name: openspec-requirement-header-form
description: "OpenSpec delta parser only recognizes \"### Requirement: <name>\" headers; \"### REQ-NNN:\" silently yields zero deltas"
metadata:
  node_type: memory
  type: reference
  originSessionId: 49378b68-cd0b-446a-b744-4388929d2015
  modified: 2026-07-24T12:43:31.687Z
  hub: hub_platform
  visibility: public
---

The openspec (1.2.0) delta parser keys on the literal header prefix `### Requirement: ` inside `## ADDED/MODIFIED Requirements` sections. The form `### REQ-001: Title` **passes `openspec validate` as "valid" but parses to ZERO deltas** — meaning `openspec archive` would sync nothing into canonical specs (orphaned-capability failure mode, silent).

**Why:** Several existing decidesk sibling changes (motie-amendement-administratie etc.) use the zero-delta form, so "the sibling does it" is not evidence of correctness. Caught 2026-07-17 when parallel agents produced both forms and one demonstrated the fix.

**How to apply:** write `### Requirement: REQ-XXX-NNN Title` (no colon after the id — matches records-management-archiving). Task spec_ref anchors then use `#requirement-req-...` slugs. On any new change, verify with a delta-listing command or grep `-c '^### Requirement:'` > 0 per spec file before commit. Consider fixing the legacy siblings before their archive.

## 🔥🔥 WORSE THAN ZERO DELTAS: `openspec archive` DELETES legacy-form requirements (2026-07-24)
Observed live in openconnector. Archiving a change against a canonical spec that still contains
`### REQ-NNN:` headers **silently destroys them**: because those lines are not seen as requirement
boundaries, their content is swallowed into the preceding recognised block and overwritten.
One archive run **deleted REQ-003, REQ-004 and REQ-005** from
`openspec/specs/synchronization-engine/spec.md`. **Exit code 0, no warning.**

So a mixed-form canonical spec is one routine `openspec archive` away from silent spec loss —
and archive runs at the end of *every* change.

**Mandatory habit:** after `openspec archive`, **diff the canonical spec and count requirements**
before committing:
```bash
grep -c '^### ' openspec/specs/<cap>/spec.md   # before vs after — must not DECREASE
git diff -- openspec/specs/                    # eyeball what archive rewrote
```
Recovery when it happens: revert, normalize every legacy header to `### Requirement: <name>`
(header line ONLY — verify zero content change via diff), then re-run archive.

Filed hydra#376 (asks: recognise the legacy form or hard-fail; assert requirement count never
decreases without an explicit `## REMOVED Requirements` delta).

⚠️ Also: the strict validator reads only the requirement's **first physical line** for MUST/SHALL
(a wrapped header breaks it), and angle brackets in a requirement body cause bogus
"must contain MUST" errors.

Related: [[decidesk-market-gap-deepdive-2026-07-16]] ·
a private note

- 12 Nov 2026: the v2 strict ref tool also rejects numbered headings (`### Requirement 3: ...`) and `### REQ-X: title`. The fleet normalised them to `### Requirement: <text> (REQ-X)`.
- OpenSpec cannot parse a numbered heading in a RENAMED delta, so openregister edited 31 headings in place.
- Text such as "@e2e exclude" inside a heading becomes part of the ref, and renaming that heading later breaks every ref to it.
