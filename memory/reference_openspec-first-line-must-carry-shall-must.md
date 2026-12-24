---
name: openspec-first-line-must-carry-shall-must
description: openspec --strict reads only the FIRST LINE of a requirement body when checking for SHALL/MUST — a line-wrap or an @e2e annotation on line 1 fails an already-normative requirement.
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-30T21:31:58.257Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

`openspec validate --all --strict` rejects a requirement with
`ADDED "<title>" must contain SHALL or MUST` when the **first line** of the body lacks
a normative keyword — it does not scan the whole paragraph. Two ways a perfectly
normative requirement fails:

1. **A line-wrap pushed it to line 2.** `The \`Context\` schema (slug \`context\`, …)\nMUST declare …`
   fails; reflowing so `MUST` lands on line 1 passes. Nothing else changes.
2. **An annotation occupies line 1.** An `@e2e exclude <reason>` placed directly under
   `### Requirement:` becomes the body's first line. Move it to the **end of the
   Scenario block** it applies to — that is where the passing specs put it, and it
   keeps gate-19 (e2e-coverage) satisfied.

Fixed 4 pre-existing failures in hermiq this way on 2026-07-30
(`anthropic-agent-provider`, `beta-surface-alignment`, `hermiq-context-documents-schema`,
`llm-cli-runner-exapp`, `run-analytics`): 92 passed/5 failed → **97 passed/0 failed**.
No requirement wording needed strengthening; only the first line had to say so.

⚠️ `openspec validate --strict` alone prints "Nothing to validate" — you need
`--all` (or `--changes` / `--specs`). And `openspec validate <name>` errors with
`Ambiguous item` when a change and a spec share a name; pass `--type change|spec`.

Related: [[openspec-requirement-header-form]] — the other openspec parser
trap (only `### Requirement:` parses; `archive` silently deletes legacy `### REQ-NNN:`).
**Check header form before archiving, first-line form before validating.**
