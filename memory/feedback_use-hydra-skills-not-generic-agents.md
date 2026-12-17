---
name: use-hydra-skills-not-generic-agents
description: For openspec authoring (opsx-ff, openspec-propose) and apply work (opsx-apply, opsx-apply-loop), invoke via Skill tool — they carry ADR-022/024/026/032 in the container. General-purpose Agent calls bypass that and need every constraint re-described in the brief.
originSessionId: bbb35a21-d5bd-4964-af87-d9eeb95f683a
metadata:
  type: feedback
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---
When spawning subagents for OpenSpec spec authoring or applying spec changes to code, **always invoke the Hydra skill via the `Skill` tool**, not a bespoke `Agent({subagent_type: 'general-purpose'})` call.

**Why:** The Hydra skills (opsx-ff, opsx-apply, opsx-apply-loop, team-reviewer, team-architect, openspec-propose, openspec-apply-change) run with `openspec/architecture/adr-*.md` baked into the container via `COPY` at build time. They enforce:
- ADR-022 (apps consume OR abstractions) — schemas in OpenRegister registers, not parallel data layers
- ADR-024 (manifest-first) — CRUD via `manifest pages[].type:'index'|'detail'` + register schema, NOT bespoke PHP controllers + Vue list/edit components
- ADR-026 (store migration patterns) — `createObjectStore` factory + plugin system, drop/thin-wrap/hybrid migration
- ADR-032 (spec sizing + chaining) — strict spec template, dependency graph

A general-purpose Agent call sees only the brief I write — no ADR context, no cross-app awareness, no team-reviewer cross-check.

**How to apply:**
- **Spec authoring:** `Skill: opsx-ff` (or `openspec-propose` for a quick draft) — produces strict-format spec.md with `## ADDED Requirements` + `### Requirement:` + SHALL/MUST + `#### Scenario:` GIVEN/WHEN/THEN
- **Applying a spec:** `Skill: opsx-apply` — runs in container, uses team-backend / team-frontend personas, hits team-reviewer + team-security gates, validates ADR compliance
- **Loop until verified:** `Skill: opsx-apply-loop` — iterates apply→verify until clean, then auto-archives
- **Multi-spec parallel:** `Skill: opsx-pipeline` — manages parallel subagents internally, full lifecycle proposal→merged PR
- **Architectural review:** `Skill: team-architect` before merging large feature work
- **Code review:** `Skill: team-reviewer` for second-pass on apply PRs

**When general-purpose IS the right call:** ad-hoc shell operations, file moves, gh-API scripting, log inspection — anything NOT spec/code generation. For spec/code work specifically, prefer skills.

**Real-world consequence observed (2026-05-11 session):**
- ~80 procest apply PRs were spawned via `Agent({subagent_type:'general-purpose'})` instead of `Skill: opsx-apply`
- Result: waves 1-4 produced anti-pattern code (bespoke PHP CRUD controllers + Vue list/edit components instead of manifest pages). Required a 5-PR refactor sweep (procest #373-#377) to undo
- Waves 5-7+ followed the manifest-first principle only because I added explicit reminders to each brief; the skill would have enforced this automatically
- ~89 specs across procest/decidesk/pipelinq failed `openspec validate --strict` because my briefs described format loosely. Hydra-skill output would have been strict-compliant by default

**Second consequence observed (2026-05-12 session, scholiq Wave 2):**
- 5 wedge specs applied via `Agent({subagent_type:'general-purpose'})` (Sonnet, no in-container OR/nc-vue source). The agents **invented API surface that doesn't exist**:
  - manifest: `widget-ref` widgets with a `ref` prop, `visibleIf` on pages, `public: true` on pages → `tests/validate-manifest.js` failed with 14 Ajv errors against the real `app-manifest.schema.json` v1.4.0
  - OR PHP API: `ObjectService::getObjects()` / `findObjects()` / `transition()` (real: `findAll(array $config)` + `Lifecycle\TransitionEngine::transition()`), `AuditTrailService::getCurrentTenantKey()` (real: `TenantKeyService::getCurrentTenantKey(): string`), `AuditTrailService::query()/verifyChain()/getCurrentTenantId()` (don't exist) → the PHP wouldn't run
  - referenced a `CoursePublishGuard` PHP class that was never created
- Required PR #37 + #40 + scholiq#38 to undo. See also [[json-merge-revalidate]] (the dashboard agent's stub schema clobbered the real ones on merge) and [[parallel-agents-shared-files]].
- The `app-apply`/`opsx-apply` skills run in-container with OR + nc-vue source mounted — the agent can `grep 'public function'` the real classes and run `validate-manifest.js` before commit, catching all of this.

**Rule of thumb:** if the work writes a register JSON, a manifest JSON, or a `lib/` PHP file that calls OR services → it MUST go through `app-apply`/`opsx-apply` (or, if done by hand, the changed JSON must pass `validate-manifest.js` + register-validation, and every OR call must be grepped against the actual class). A bespoke `Agent` brief cannot substitute for the in-container API/schema ground truth.

**Tradeoff:** Hydra skills are heavier (run in container, slower per spec). Use general-purpose ONLY when the skill is unavailable or the work is clearly out-of-scope for the skills.
