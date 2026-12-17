---
name: spec-pipeline-performance
description: Performance times and lessons for the Specter → OpenSpec → Hydra spec pipeline
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

## Pipeline execution timing (measured on shillinq)

| Step | Time | Notes |
|------|------|-------|
| `research_schemas.py --source schema-org` | ~30s | 10 schema.org types fetched |
| `research_schemas.py --source competitors` | ~20s | Scrapes GitHub for model files |
| `clean_features_llm.py` | ~8s per 100 | Via Claude CLI; was instant via API |
| `generate_core_spec.py` | instant | Creates 20 foundation features |
| SuggestGroupings | <5s | DB operations only |
| `redistribute_general.py` | ~15s per batch of 80 | Via Claude CLI |
| `check_must_haves.py --fix` | instant | DB checks + inserts |
| `generate_schemas.py` | ~15s per spec | Via Claude CLI; 32 specs = ~8 min |
| `create_app_repo.py` | ~25s | Clone, replace, push |
| `push_spec_pipeline.py` per spec | 7-9 min | Clone + Claude CLI /opsx-new + /opsx-ff |
| `push_roadmap_issues.py` | ~2s per issue | GitHub API, sequential |

**Total pipeline for new app:** ~30 min prep + 7-9 min per spec for actual generation

## Key lessons
- Claude CLI spawns MCP servers per call — ~15-20s overhead; don't use for >100 items
- Keep "already defined entities" list under 30 in generate_schemas prompt or it times out
- Always strip ``` code fences from Claude CLI output
- Use OAuth token via CLAUDE_CODE_OAUTH_TOKEN, never direct Anthropic API (no API key)
- Auto-split threshold: 200 features (was 50, too aggressive — created 100+ fragments)
- Hydra builds top 30 features by demand — spec size doesn't need to be <50
- DocuDesk is a required dependency for Print/PDF in bookkeeping apps

## Quality gate before pushing a spec
- [ ] 5+ features (not trivial)
- [ ] User stories with acceptance criteria
- [ ] Stakeholders linked
- [ ] Schema definitions (entities with properties)
- [ ] Dependencies all 'applied'
- [ ] Features clean (no garbage, no commercial)
