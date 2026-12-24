---
name: hydra-gate-e2e-coverage
description: Enforce @e2e traceability on every Scenario declared in a changed openspec spec. A scenario that is ADDED or MODIFIED in a PR must be referenced by at least one Playwright e2e test file, OR carry a reason-bearing `@e2e exclude {reason}`. Diff-scoped per ADR-020 so untouched legacy spec scenarios never block a PR. Gate-19 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, e2e-traceability, adr-020, playwright]
---

## Purpose

Per the spec → code → test traceability chain, every scenario in an openspec spec file must have a corresponding Playwright e2e test that asserts the scenario in a real browser. This gate enforces that **going forward, mechanically**: any scenario ADDED or MODIFIED in a PR must be referenced by a ``@e2e`` annotation in an e2e test file under ``tests/e2e/**``, OR carry an intentional, reason-bearing ``@e2e exclude <reason>``. Untouched scenarios in unchanged spec files are never flagged (ADR-020 — gates scope to the PR diff).

Gate-19 is the e2e companion to gate-16 (``check_spec_coverage.py``), which enforces ``@spec`` back-references on code methods. Together they complete the spec → code → test traceability loop.

## Supported scenario formats

Two scenario formats are recognised. A single spec may use either or both.

### Format A — heading-based (classic)

```markdown
#### Scenario: Widget receives context on a detail page

- WHEN CnAppRoot mounts
- THEN useAiContext() returns the context
```

Slug: kebab-case of the heading text — ``widget-receives-context-on-a-detail-page``

### Format B — numbered list under ``**Scenarios:**`` marker

```markdown
### REQ-DECOMP-001: SettingsController Decomposition

The controller MUST be decomposed.

**Scenarios:**

1. **GIVEN** the controller has >10 deps **WHEN** decomposed **THEN** handlers created.

2. **GIVEN** handlers exist **WHEN** tests run **THEN** all tests pass.
```

Slug: ``<parent-req-slug>-scenario-<n>``

- ``parent-req-slug``: kebab-case of the full ``### REQ-...:`` or ``### Requirement:`` heading line (everything after ``###``, colon included in the slug source so the req ID is part of the slug).
- ``<n>``: 1-based item number.
- The slug is **deterministic from the heading and item number** — it does not depend on prose content, so renaming scenario text never breaks existing ``@e2e`` annotations.

Example slugs for the spec above:
- ``req-decomp-001-settingscontroller-decomposition-scenario-1``
- ``req-decomp-001-settingscontroller-decomposition-scenario-2``

## What is in scope

**UI-observable scenarios** — any scenario whose *WHEN/THEN* describes a user interaction, rendered output, navigation event, or visible state change. This is the vast majority of scenarios in Conduction apps.

**Not in scope for this gate** (use ``@e2e exclude <reason>`` with appropriate category):

- **Background jobs / cron** — not UI-observable; covered by PHPUnit/integration tests.
- **Pure-backend API contracts** — REST endpoint shape, auth, error codes; covered by Newman collections.
- **Unit-level behaviour** — internal algorithm correctness, data-transform logic; covered by PHPUnit/Jest unit tests.
- **Infrastructure plumbing** — DB migration correctness, DI wiring, PHP interface contracts.

## The two compliant markers

```ts
// In a tests/e2e/**/*.spec.ts or *.spec.js file:

// Long form — canonical path + anchor:
// @e2e openspec/specs/<spec-name>/spec.md#<scenario-slug>

// Short form — spec-name::slug:
// @e2e <spec-name>::<scenario-slug>
```

Both forms work for both Format A and Format B slugs.

### Format A example

Spec heading:
```markdown
#### Scenario: Widget receives context on a detail page
```

Slug: ``widget-receives-context-on-a-detail-page``

```ts
// @e2e ai-chat-companion::widget-receives-context-on-a-detail-page
// @e2e openspec/specs/ai-chat-companion/spec.md#widget-receives-context-on-a-detail-page
```

### Format B example

Spec (requirement heading + numbered item):
```markdown
### REQ-DECOMP-001: SettingsController Decomposition

**Scenarios:**

1. **GIVEN** ... **WHEN** ... **THEN** ...
```

Slug: ``req-decomp-001-settingscontroller-decomposition-scenario-1``

```ts
// @e2e method-decomposition::req-decomp-001-settingscontroller-decomposition-scenario-1
```

The annotation may appear anywhere in the test file — in a comment, a ``describe()`` string, or a ``test()`` title. It is not required to be on the same line as the actual assertion.

## Exclusion markers

```markdown
#### Scenario: Job runs at midnight

@e2e exclude background cron job, covered by PHPUnit integration test
```

Or at the requirement level (excludes all child scenarios):

```markdown
### Requirement: Background sync

@e2e exclude background-only, no UI surface, covered by Newman
```

Or at the whole-spec level (placed after the `## Purpose` heading — excludes every scenario):

```markdown
## Purpose

@e2e exclude pure-backend API contract, covered by Newman

### Requirement: ...
```

**``@e2e exclude`` requires a reason.** A bare ``@e2e exclude`` (no text after) is NOT compliant — it would silently hide an uncovered gap, so the gate flags it exactly like a missing annotation. The reason makes deliberate exclusions auditable by reviewers.

## Check

Run via the shared script (diff-scoped + filters automatically):

```bash
./scripts/run-hydra-gates.sh [--scope-to-diff] [--base origin/development] [app-dir]
# gate-19 line: [gate-19] e2e-coverage: PASS | FAIL — N scenario(s) missing @e2e
```

Direct invocation:

```bash
# Gate mode (diff-scoped, exit code = uncovered scenario count):
HYDRA_GATE_BASE_REF=origin/development python3 scripts/lib/check_e2e_coverage.py [app-dir]

# Report mode (full-repo, NOT diff-scoped — lists all uncovered scenarios as JSON, exits 0):
python3 scripts/lib/check_e2e_coverage.py [app-dir] --mode report
```

``--mode report`` emits:
```json
{
  "mode": "report",
  "app": "<app-id>",
  "totals": {"scenarios": N, "covered": C, "excluded": E, "uncovered": U},
  "uncovered": [{"ref": "<spec>::<slug>", "spec": "...", "scenario": "..."}],
  "coverage_pct": 75.0
}
```

## Fix action

For each flagged ``<spec>::<slug>``:

1. **Write the e2e test.** Create (or add to) a ``tests/e2e/spec-coverage/<spec-name>.spec.ts`` file. Add a ``test()`` block that drives the browser through the WHEN/THEN described in the scenario heading. Add the ``@e2e <spec>::<slug>`` annotation in a comment above or inside the test.

2. **Not UI-testable?** Add ``@e2e exclude <reason>`` on the ``#### Scenario:`` line's following block (or on the parent ``### Requirement:`` block to exclude all its scenarios). Provide a concrete reason: ``background cron job``, ``Newman collection covers this``, ``PHPUnit integration test``, ``deprecated-pending-removal``, ``experiment-behind-flag``. Never a bare ``@e2e exclude``.

3. **Whole spec not UI-testable?** (Pure API spec, pure-backend spec.) Place ``@e2e exclude <reason>`` after the spec's ``## Purpose`` heading. This excludes every scenario in the spec without requiring individual markers.

This is a **bounded, mechanical fix** — always in-scope for the builder and reviewer. Do not emit a verdict with ``gate-19 e2e-coverage: FAIL`` still present.

## Known pitfalls

- The gate is **diff-scoped**: if your PR touches a spec file, every scenario in that file is checked — not just the scenarios you changed. Plan your e2e annotations before merging a large spec addition.
- The short form annotation ``@e2e <spec>::<slug>`` is convenient but the ``<spec>`` must match the directory name under ``openspec/specs/`` exactly (the scanner uses the directory name as the spec identifier).
- **Format A slug** generation is deterministic: lower-case, strip non-alphanumeric (except ``-``), collapse spaces to ``-``. If in doubt: ``python3 -c "import check_e2e_coverage as c; print(c._slugify('Your Scenario Title'))"``.
- **Format B slug** is always ``<parent-req-slug>-scenario-<n>`` — based on the ``### REQ-...:`` / ``### Requirement:`` heading text and the item's 1-based number. Changing the prose of a numbered scenario never changes its slug; renaming the parent requirement heading does.
- A numbered item under ``**Scenarios:**`` is only detected when the line starts with ``<n>. **GIVEN**`` or ``<n>. **WHEN**`` (case-insensitive). Items starting with prose text or other bold words are not counted as scenarios.

## ADR references

- **ADR-020** — gates scope to the PR diff, not the whole repo.
- **ADR-003** — ``@spec`` spec-traceability convention (gate-16 companion).
- Companion gate: ``hydra-gate-spec-coverage`` (gate-16) — enforces ``@spec`` back-references on code methods.
