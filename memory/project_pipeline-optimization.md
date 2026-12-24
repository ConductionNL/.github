---
name: pipeline-optimization
description: Hydra + Specter pipeline improvements identified during Shillinq testing (2026-04-08/09)
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

## Pipeline Optimization Plan

Identified during Shillinq end-to-end pipeline testing on 2026-04-08/09.

**Why:** The full Specter → Hydra pipeline works but has reliability, cost, and performance issues.

**How to apply:** Address these in priority order before running the pipeline on more apps.

### Priority 1: Remove all direct Anthropic API usage (use Claude CLI only)

Specter scripts that call the API directly (must migrate to `claude -p`):
- `concurrentie-analyse/scripts/dedup_schemas.py:49`
- `concurrentie-analyse/scripts/pipeline.py:302-307`
- `concurrentie-analyse/scripts/generate_schemas.py:34`
- `concurrentie-analyse/scripts/redistribute_general.py:31`
- `concurrentie-analyse/scripts/research_schemas.py:47`
- `concurrentie-analyse/scripts/clean_features_llm.py:67-68`

Hydra has `ANTHROPIC_API_KEY` as fallback in:
- `orchestrate.sh:83,281-282` (fallback after OAuth — OK as last resort)
- `cron-review.sh:89-90` (fallback — OK)
- `dev-run.sh:106-107` (fallback — OK)
- GitHub Actions workflows (`.github/workflows/hydra-build.yml:59`, `hydra-review.yml:55,80,134`) — these run in CI, not locally

### Priority 2: Reduce prompt/output sizes

- Builder JSONL logs capture full file contents in tool results → "output too large"
- Review cron log mixes JSONL with status lines → hard to parse
- Specter context gathers 15 features, 5 stories, 3 stakeholders per spec — consider reducing
- Builder system prompt includes full spec (500+ line design.md) — could summarize

### Priority 3: Improve resilience

- Add `gh` to PATH in push_spec_pipeline.py (use `shutil.which` or absolute path)
- Review containers should retry git clone on TLS failures (Docker network flakiness)
- tender-management spec needs investigation — keeps timing out despite small prompt

### Priority 4: Rate limit management

- GitHub GraphQL: fixed by switching to REST API for label ops
- Claude API daily limit: fixed by preferring personal Max account
- Consider staggering builder launches (not all 8 at once)
