---
name: specter-pipeline-v2
description: Full Specter→Hydra pipeline flow, per-app spec building phases, credential setup, containerization
originSessionId: 79339798-e2af-4873-9efa-226b663de827
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Complete pipeline redesigned 2026-04-13. Two-phase architecture:

**Phase 1 (global):** `pipeline.py` — sync, download, parse, analyze, cleanup, link, score
**Phase 2 (per-app):** `pipeline.py --app <slug>` — 9 phases: assign → clean → classify → redistribute → research-schemas → generate-schemas → dedup-schemas → quality-fix → generate-briefs
**Phase 3 (sonnet):** `push_spec_pipeline.py` — ADRs first, then specs via opsx-ff in dependency order
**Phase 4 (sync):** `sync_spec_content.py` + `sync_spec_status.py` + `sync_hydra_feedback.py`

**Why:** Phase 2 was done manually before. Now automated. Key lesson: clean before classify (junk features pollute specs). Briefs are pure data assembly (no LLM) — the container has no internet so everything must be inline.

**How to apply:** Run `pipeline.py --app decidesk --phase build-specs` for the full per-app flow. Run individual phases with `--phase clean-features` etc.

Key scripts created/refactored:
- `assign_features_to_app.py` — keyword-match shared features to app from domains table
- `fix_spec_quality.py` — dynamic keywords from features (not hardcoded), links stories+stakeholders
- `generate_spec_content.py` — self-contained briefs with app ADRs, dependency spec content, company ADRs inline
- `push_spec_pipeline.py` — reads briefs from DB, pushes ADRs first, uses opsx-ff for specs
- `sync_spec_content.py` — repo→DB sync for spec content, ADRs, and openspec changes
- `credentials.py` — unified credential management, rate-limit caching, no legacy format

Credentials: Specter has `secrets/credentials.json` (work+private), Hydra has only work token.
