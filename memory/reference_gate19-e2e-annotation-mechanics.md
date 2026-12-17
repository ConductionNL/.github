---
name: gate19-e2e-annotation-mechanics
description: "How to annotate/exclude scenarios for the gate-19 e2e-coverage gate, incl. the slug-mangling gotcha"
metadata:
  node_type: memory
  type: reference
  originSessionId: f801a21e-35d1-4e61-8b19-00af087c774e
  hub: hub_quality-coverage-and-tests
  visibility: public
---

Gate-19 (`check_e2e_coverage.py`, hydra worktrees `scripts/lib/`) makes every `#### Scenario:` in `openspec/specs/**` either COVERED (a `tests/e2e/**` file contains `@e2e <spec>::<slug>`) or EXCLUDED (`@e2e exclude <reason>`, reason REQUIRED). `coverage_pct=100` means **uncovered=0** (covered+excluded = all). Reach it like launchpad/openbuild: whole-spec exclude backend/API specs, cover a few real UI scenarios, exclude the rest.

- **slug** = kebab-case of the `#### Scenario:` title (lowercase, strip punctuation, spaces→`-`).
- **whole-spec exclude**: one `@e2e exclude <reason>` line ANYWHERE before the first `### Requirement:` heading (parser stops there). Anchor it just before `## Requirements`.
- **requirement-level exclude** (Format-A specs only): append ` @e2e exclude <reason>` INLINE to the `### Requirement:` heading line → excludes all its scenarios. Safe because Format-A slugs come from `#### Scenario:` titles, not the requirement heading.
- **scenario-level exclude**: `@e2e exclude <reason>` on its OWN line INSIDE the scenario block (the lines AFTER the `#### Scenario:` heading, before the next heading).
- Priority: whole-spec > requirement > scenario.

**GOTCHA that bit me (2026-06-04, pipelinq):** never append `@e2e exclude` to the `#### Scenario:` heading line itself. The slug is derived from the whole heading text, so `#### Scenario: Foo @e2e exclude reason` produces slug `foo-e2e-exclude-reason` AND the exclude is NOT recognised (block-scan only) → scenario stays uncovered. Sub-agents doing scenario-level excludes did exactly this on 33 scenarios; fix = move the marker to its own line under the restored heading.

To mark covered: leave the chosen scenario un-excluded AND add `@e2e <spec>::<slug>` in a test file (a comment block at the top of the spec file works — the gate greps the whole file). See [[fleet-spec-coverage-zero]] and [[gate19-e2e-coverage-rollout]].
