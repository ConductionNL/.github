# ADR-038: Canonical Requirement Heading Format

> **Renumbered ADR-037 → ADR-038 on 2026-08-26.** `ADR-037` was claimed by two
> documents at once. It stays with [Modular register & manifest fragments](adr-037-modular-config-fragments.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-037"; this document moved to the
> next free number. Existing citations reading "ADR-037" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status
Proposed

## Date
2026-05-24

## Context

The 2026-05-24 fleet coverage scan (12 apps, ~600 specs, ~3,000 REQs) found that **7 of 12 apps** carry specs whose REQ headings deviate from the form the `opsx-coverage-scan` regex matches. The scanner's canonical regex is `[A-Z]{2,4}-[0-9]+[a-z]*` against `^#{3,4}\s`. Observed deviations:

| Form | Example | Apps using it |
|---|---|---|
| **A — canonical** | `### Requirement: <title>` (REQ ID not in heading; lives in body) | docudesk (some), opencatalogi (some), pipelinq (~22 specs) |
| **B — legacy prefixed** | `### REQ-XX-NNN: <title>` | pipelinq (~14 specs), several docudesk, mydash, larpingapp |
| **C — heading-only Requirement** | `### Requirement: <title>` *without* a REQ ID anywhere | scholiq (all 13), openbuilt (`openbuilt-exporter`), opencatalogi (`prometheus-metrics`, `org-archimate-export`) |
| **D — ID inside title** | `### Requirement: REQ-OBxxx-NNN <Title>` | openbuilt (all 17) |
| **E — non-canonical prefix** | `CMS-T-NNN` (5-char prefix) | opencatalogi (`cms-tool`) |
| **F — plain bullets** | `- <requirement text>` under `## Requirements` | scholiq, 8 of 9 planix specs |
| **G — shorthand `@spec`** | `@spec dashboards:REQ-DASH-003` (vs canonical `@spec openspec/changes/.../tasks.md#task-N`) | mydash (26 PHP files), larpingapp |

Forms B + E violate the canonical 2-4 char prefix rule. Forms C + F + the heading-only D variant produce **zero REQ-ID hits** under the scanner's regex; the scanner falls back to synthesising IDs (e.g., `prometheus-metrics#REQ-1`, `scholiq#REQ-1`), which then propagate into `/opsx-annotate` as inconsistent identifiers that don't survive across re-scans. Form G shorthand can't be resolved to a specific ghost-change task and bypasses the `[[link]]`-graph of changes that the OpenSpec workflow relies on.

The cost is direct and measurable: every retrofit run on these 7 apps produces synthesised REQ IDs that get re-synthesised next run, breaking idempotency of `coverage-report.json` and forcing `/opsx-annotate` to make ad-hoc judgment calls about which synthesised IDs correspond to which methods. The downstream effect surfaces in `feedback_use-hydra-skills-not-generic-agents` territory: bespoke fixups proliferate to compensate for the missing canonical form.

## Decision

**Form A is canonical.** Every OpenSpec spec under every Conduction app SHALL use the following heading shape for requirements:

```markdown
### Requirement: <Concise Requirement Title>

<REQ body — the SHALL / MUST / SHOULD prose>

#### Scenario: <Concrete behaviour>
- GIVEN <state>
- WHEN <event>
- THEN <expected outcome>
```

**Key rules:**

1. **One Requirement per heading.** `### Requirement: ...` introduces exactly one requirement. Compound or grouped requirements are forbidden — split into separate `### Requirement:` headings.

2. **REQ-ID lives in the heading as a parenthesised suffix.** When a REQ ID is used (recommended for cross-spec referencing), it appears at the end of the heading in parentheses: `### Requirement: <Concise Title> (REQ-XX-NNN)`. IDs are optional — a heading without parens (`### Requirement: <Concise Title>`) is valid Form A.

   ```markdown
   ### Requirement: System MUST encrypt persisted notes (REQ-NOTES-014)
   
   The system MUST encrypt all note bodies at rest using AES-256-GCM.
   ```

   **Why heading-suffix and not a `**ID:**` body line:** the openspec validator extracts the first non-empty body line as the requirement text and tests it for RFC-2119 keywords (SHALL/MUST/SHOULD). A `**ID:**` line as the first body line gets treated as the requirement text and fails validation with "Requirement must contain SHALL or MUST keyword". The heading-suffix shape sidesteps this entirely and matches the 40+ already-canonical mydash specs + the ~22 already-canonical pipelinq specs. Validated 2026-05-24 across all 8 Phase 1c migration agents.

3. **REQ IDs (when used) match `[A-Z]{2,5}-[0-9]+[a-z]*`.** The regex relaxes the previous 2-4 prefix length to 2-5 to accommodate legacy formats like `CMS-T` and avoid forcing a sweep purely on prefix length.

4. **Scenarios live as `#### Scenario:` under each requirement.** Always present-tense GIVEN/WHEN/THEN bullets. Empty `## Scenarios` lists are not requirements — they belong in a separate `## Examples` section or are omitted.

5. **Plain bullets are NOT requirements.** A list under `## Requirements` that uses `-` or `*` bullets does not satisfy this ADR. Each bullet must be promoted to its own `### Requirement: ...` heading.

6. **`@spec` annotations use the canonical long form.** No `@spec dashboards:REQ-DASH-003`. The required form is `@spec openspec/changes/<change-slug>/tasks.md#task-N` (per ADR-003 §Spec traceability + the existing `hydra-gate-spdx` skill convention). The shorthand creates a parallel anchor system that `/opsx-annotate` doesn't understand.

### What this ADR does NOT change

- The directory structure under `openspec/specs/{capability}/spec.md` (per ADR-009)
- The `[[link]]`-based cross-referencing convention (per existing OpenSpec workflow)
- The `## Purpose`, `## Context`, `## Requirements`, `## Out-of-Scope` section ordering
- Frontmatter conventions (`status: implemented | proposed | deferred | moved`) — already canonical
- The ghost-change pattern in `/opsx-annotate` / `/opsx-reverse-spec`

This ADR is **additive on Form A** (the existing canonical) and **prescriptive against Forms B-G**.

## Migration

Per-app migration tracked in the fleet-retrofit umbrella issues (Phase 1 in each).

**Migration recipe** (executed by `team-architect` skill or a dedicated `opsx-normalize-requirement-headings` skill — see Implementation):

1. Run a per-app normalizer that:
   - Recognises Forms B-G in `openspec/specs/**/spec.md`
   - Rewrites each requirement-heading line to Form A with the ID as a parenthesised suffix
   - When a legacy `### REQ-XX-NNN: <title>` is encountered → `### Requirement: <title> (REQ-XX-NNN)`
   - Plain bullets become `### Requirement: <bullet text>` (no ID — IDs are optional)
   - Form D extracts the ID from the title: `### Requirement: REQ-OBxxx-NNN <Title>` → `### Requirement: <Title> (REQ-OBxxx-NNN)`
   - Form E (5-char prefix `CMS-T-NNN`): `### CMS-T-001: <title>` → `### Requirement: <title> (CMS-T-001)` — prefix preserved verbatim
2. Validate via `npx openspec validate --specs --strict` (once the openspec CLI is wired fleet-wide; see follow-up)
3. PR per-app to that app's `development` branch with the diff and a `chore(specs): normalize requirement headings to ADR-037 Form A` commit message

**Migration order** (smallest first, to shake out normalizer bugs):
1. planix (9 specs)
2. scholiq (13)
3. larpingapp (`search-service` was already archived — 12 remaining specs)
4. openbuilt (17, also fixes the duplicate REQ-ID problem)
5. opencatalogi (14, including `cms-tool` 5-prefix)
6. docudesk (14, mixed)
7. pipelinq (37, heaviest — split into multiple PRs if needed)
8. mydash (54 + 26 `@spec` shorthand annotations)

**Annotation shorthand migration (mydash + larpingapp):**

The `@spec dashboards:REQ-DASH-003` form is incompatible with the ghost-change workflow. Rewrite to:

```php
/**
 * ...
 * @spec openspec/changes/retrofit-2026-05-24-annotate-mydash/tasks.md#task-N
 */
```

Where `task-N` is the task in the auto-generated retrofit ghost change. This means the `@spec` rewrite blocks on `/opsx-annotate {app}` running first (so the ghost change exists). The two operations should be sequenced per app: Form A normalization → `/opsx-annotate` → `@spec` shorthand rewrite (Phase 2 of the umbrella issues).

## Implementation

Three changes land alongside this ADR:

1. **`opsx-coverage-scan` regex extension** (`hydra/.claude/skills/opsx-coverage-scan/SKILL.md` Step 3):
   - Match `^###\s+Requirement:` (Form A + C + D) as a primary recogniser
   - Continue matching `[A-Z]{2,5}-[0-9]+[a-z]*` as an optional ID extractor (used when present in heading OR body)
   - Add an explicit warning when Form B / D / E / F is detected: `⚠️ {spec}: legacy REQ heading format detected (Form X). Migrate to Form A per ADR-037.`
   - This makes the scanner tolerant of the existing fleet state during the transition while warning loudly that migration is needed.

2. **`opsx-annotate` rejection rule**: when the scanner produces a `coverage-report.json` containing the new legacy-form warnings, `/opsx-annotate` refuses to run on that app and tells the operator to run the Phase-1 migration first. This prevents annotating against synthesised IDs that will get re-synthesised next scan.

3. **`hydra-gate-req-format`** (new mechanical gate, behind `HYDRA_REVIEW_SCOPE=full` for retroactive sweeps; active by default for new specs): scans the PR diff's `openspec/specs/**/spec.md` for Forms B-G and surfaces them as findings. Same shape as `hydra-gate-spdx`. Gate config lives at `hydra/scripts/lib/check_req_format.py`.

The three implementation steps are tracked under the in-flight change `openspec/changes/adr-037-canonical-req-id-format/` and land in the same PR as this ADR. Per-app migrations land separately under the per-app umbrella issues.

## Consequences

**Positive:**
- Idempotent `coverage-report.json` across runs — same REQ ID always means the same thing.
- `/opsx-annotate` produces stable `@spec` tags that survive re-scans without churn.
- `gate-req-format` catches drift on new specs at PR time, preventing the fleet from re-fragmenting.
- One regex, one heading shape, one annotation form — eliminates the per-app fixup cottage industry.

**Negative:**
- Touch every app's openspec/specs/ once during Phase 1. ~600 spec files affected. Mostly mechanical rewriting; the per-app PRs should be diff-clean (`git diff --shortstat` should show roughly equal +/- on each requirement).
- One-time eye-pass per app to confirm the normalizer didn't mis-parse anything. Plan ~30 min review per spec file × ~600 files = ~50 person-hours of review, distributed across the fleet retrofit.
- The 26 mydash `@spec` shorthand call sites and the larpingapp ones need explicit rewrite — small mechanical PR per app after `/opsx-annotate` produces the ghost change.

**Neutral / deferred:**
- The `npx openspec validate --strict` CLI isn't wired into every app's local toolchain yet (larpingapp + pipelinq Phase-0 sub-agents both flagged "CLI not available"). A follow-up should standardize installation — likely adding `@openspec/cli` to each app's `package.json` devDeps. Not blocking on this ADR.

## References

- Fleet coverage roll-up: `apps-extra/COVERAGE-FLEET.md` (2026-05-24)
- ADR-003 §Spec traceability: canonical `@spec` long form
- ADR-009: documentation conventions
- Existing skill: `hydra/.claude/skills/opsx-coverage-scan/SKILL.md` (heading regex at Step 3)
- Existing skill: `hydra/.claude/skills/opsx-annotate/SKILL.md` (consumer of canonical IDs)
- Per-app umbrella issues: opencatalogi#664, openconnector#936, docudesk#252, mydash#292, softwarecatalog#285, larpingapp#174, procest#565, pipelinq#545, decidesk#258, planix#236, openbuilt#137, scholiq#149, nldesign#105
