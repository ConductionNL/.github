# ADR-068: Skill Maturity Levels (L1–L7) and Self-Learning Skills

## Status
Proposed

## Date
2026-07-26

## Context

Two skill ecosystems exist in the fleet, and only one of them has a maturity
model:

**1. Development skills (Claude Code).** `.github/docs/claude/writing-skills.md`
defines a 7-level skill maturity framework: L1 Anatomy, L2 Triggering,
L3 Patterns, L4 Personalization, L5 Measurement, L6 Self-Improvement,
L7 AI Workforce. It is tooled (`update-skill-overview.sh` +
`skill-level-overview.html`, replicated in hydra, openbuild, pipelinq, procest,
shillinq) and live: ~20 skills already carry `learnings.md` files, and
`/skill-creator` provides the L5 eval/benchmark loop. L6 is the
learnings-to-rules pipeline: execute → capture dated atomic observations →
`learnings.md` → consolidate at ~80–100 entries → promote validated principles
into SKILL.md standing rules, with an optional two-stage
`learning-candidates.md` buffer (promote after 3+ confirmations or a resolved
eval failure).

**2. Product skills (hermiq).** hermiq's `skills-catalog` spec ports Hermes'
"self-improving skills" to OpenRegister `agentskill` objects in agentskills.io
format, and `skills-marketplace` adds quarantine + content scan + curation.
But the port is incomplete on the "self-improving" half:

- The `agentskill` schema has **no maturity/level concept** — only a
  curation lifecycle (`active → stale → archived`, plus `quarantined`).
- **No learnings capture exists.** Nothing observes skill performance during
  agent runs and nothing feeds observations back into the skill.
- `agent-evals` is **agent-scoped, not skill-scoped** — there is no way to
  measure a skill's marginal contribution (with-skill vs without-skill).
- There is no governed path for a skill to improve itself: any body edit is a
  manual curator action.

There is no official Anthropic concept of "skill levels"; the L1–L7 framework
is ours. Anthropic officially provides only the machinery (skill-creator
evals/benchmarking/A-B, hooks, dynamic context injection); community projects
(claude-reflect-system, claude-improve, self-learning-skills) implement the
same learnings loop on top. Adopting one shared maturity model across dev and
product skills prevents the two from drifting into incompatible vocabularies.

**Threat model.** A self-modifying skill is a prompt-injection amplifier:
run output influenced by untrusted content (web research, incoming Talk
messages, documents) could be laundered into a skill body that every future
run of every agent with that skill installed then trusts as instructions.
Any self-learning design that writes skill content without a trust boundary
is unacceptable.

## Decision

### 1. L1–L7 is the fleet-wide skill maturity model

The seven levels defined in `.github/docs/claude/writing-skills.md` are the
single canonical maturity model for **both** development skills and hermiq
product skills. hermiq MUST NOT invent a parallel level vocabulary. The
authoritative level definitions stay in writing-skills.md; hermiq references
them, it does not fork them.

Maturity is orthogonal to hermiq's existing curation lifecycle: a skill has
both a lifecycle state (`active`/`stale`/`archived`/`quarantined`) and a
maturity level (L1–L7). Neither derives from the other.

### 2. hermiq `agentskill` objects carry maturity metadata

The `agentskill` schema gains:

- `maturityLevel` (integer 0–7) — computed, never hand-set.
- `targetLevel` (integer 1–7) — curator intent.
- `levelEvidence` (object) — per-level booleans + evidence timestamps
  (e.g. `l5: {evalDatasetId, passRate, baselineDelta, lastValidated}`).

A `SkillMaturityService` computes L1–L3 mechanically from
frontmatter/body/files (mirroring the detection rules in
`update-skill-overview.sh`). L4 (domain personalization) is human-attested
only — never auto-detected, same rule as the dev-skill tooling. L5–L7 are
granted from evidence produced by the mechanisms below.

### 3. Self-learning is the L6 learnings-to-rules pipeline, stored in the skill's files map

Per-skill learnings live **inside the skill's agentskills.io `files` map**
(`files['learnings.md']`, `files['learning-candidates.md']`) so the
byte-for-byte SkillSerializer round-trip and external publishability are
preserved — a skill's accumulated experience travels with it.

- After each run in which an installed skill was active, the engine MAY
  append dated, atomic observations to `learning-candidates.md`.
- Candidates promote to `learnings.md` only after 3+ confirmations across
  distinct runs, or when they resolve a measured eval failure. Stale
  candidates are discarded after 30 days.
- Learnings writes go through the same redaction path as agent-memory writes
  (redact before persist; no secrets, no personal data, no raw conversation
  content) and inherit tool governance — they are not a new write channel.

### 4. Skill-scoped evals are the L5 evidence

`EvalDataset` gains skill linkage (`skillRefs`), and eval runs support a
**with-skill vs without-skill baseline mode**: the same cases run against the
agent with the skill installed and detached. Per-skill pass rate and baseline
delta populate `levelEvidence.l5`. This reuses the agent-evals engine path,
budget gates, and regression gate — no parallel eval system.

### 5. Self-modification is always a gated draft version

Skill self-improvement (consolidating learnings into an updated body) MUST
follow this path, with no shortcuts:

1. A `SkillConsolidationTask` background job (sibling of `SkillCuratorTask`)
   proposes the consolidated body as a **draft new skill version** — never an
   in-place edit of the active skill.
2. The draft routes through the **human-approval-gate** (a self-modified
   skill is never auto-applied).
3. The draft re-enters **marketplace quarantine + content scan** — a
   self-modified skill is untrusted by definition.
4. The draft must pass the **eval regression gate**: pass rate on the linked
   EvalDataset ≥ the currently active version. No evals linked → the draft
   cannot claim L5+ and the approver is told so.
5. Skill versions get history, diff, and rollback following the
   agent-versioning pattern; runs pin the exact skill version that executed.

### 6. L7 is declared orchestration, evidenced by execution

Skills MAY declare workflow metadata (`nextSkills` handoffs, delegation
roles). A skill counts as L7 only when it has actually participated in an
executed sub-agent-delegation tree or a declared chain run end-to-end —
declaration alone is "structurally L7", not mature L7 (same
structural-vs-maturity distinction as writing-skills.md).

## Consequences

- One maturity vocabulary across dev skills and product skills; the hydra
  skill-level dashboards and hermiq's catalog UI can render the same dots.
- hermiq's "self-improving skills" claim becomes real, but every self-edit
  costs a human approval — that is the point, not a limitation. Auto-apply
  MAY be revisited in a later ADR once scan + regression gates have a track
  record, and only for L5+ skills with linked evals.
- Learnings-in-files means exported/published skills carry their learnings;
  the content scan MUST treat `learnings.md` as instruction content (it is
  injected into context) and scan it accordingly.
- Eval-gated self-improvement makes evals the bottleneck by design: a skill
  without evals can reach at most L4 and cannot self-improve. This is the
  same "most skills plateau at L4" pressure the dev framework applies.
- Follow-up spec work lands in hermiq as separate changes:
  `skill-maturity-model`, `skill-learnings`, `skill-evals`,
  `skill-self-improvement`, `skill-orchestration`.

## Related

- `.github/docs/claude/writing-skills.md` — canonical L1–L7 definitions,
  learnings.md format, consolidation triggers.
- `.github/docs/claude/skill-evals.md`, `skill-checklist.md`,
  `skill-patterns.md` — L5 measurement and capture-learnings templates.
- `.github/docs/claude/skill-level-sources.md` — annotated external sources
  for the maturity model (SFIA 9, Dreyfus, e-CF/KWIV, CMMI, eval-methodology
  benchmarks) including assessed-and-excluded sources.
- hermiq specs: `skills-catalog`, `skills-marketplace`, `agent-evals`,
  `agent-memory`, `agent-versioning`, `human-approval-gate`,
  `sub-agent-delegation`.
- ADR-023 (action authorization) — approval semantics for skill approve /
  publish already defined in skills-marketplace.
- ADR-060 (test reality) — regression-gate evidence must come from real
  executed eval runs, not static grading.
