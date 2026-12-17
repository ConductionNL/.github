---
name: persist-research-to-db
description: Competitor/feature/app research must be persisted to Specter's Postgres DB — never into markdown dossier folders (in apps-extra/{app}/, in concurrentie-analyse/{app}/, or anywhere else)
originSessionId: b04dd34a-ad2b-4572-b730-0bcebe35a7b5
metadata:
  type: feedback
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
All competitor research — name, URL, license, tech stack, pricing, features, pros/cons, reviews — must be inserted into the Specter intelligence DB and ONLY there.

**Why:** The DB is the queryable backbone for tender gap reports, canonical-features build, platform-feature detection, and the whole Specter → Hydra pipeline. Data that lives only in markdown files is dark data — invisible to `/tender-gap-report`, `build_canonical_features.py`, `detect_platform_features.py`, and every downstream analysis. The user discovered 525 committed markdown dossiers across `concurrentie-analyse/procest/` (297 files) and `concurrentie-analyse/pipelinq/` (228 files) and flagged them as exactly this anti-pattern.

**How to apply:**
- When doing competitor research, always upsert into `competitors` + `competitor_features` + `competitor_apps` (and `external_sources` with `source_type='review'` for pro/con signals). Do not write `overview.md` or per-competitor dossier markdown anywhere.
- The `/app-design` skill's old Step 2.3 (write `apps-extra/concurrentie-analyse/{app}/overview.md`) is deprecated and has been edited out — do not re-introduce it in this or any other skill.
- Design docs (ARCHITECTURE.md, FEATURES.md in the app repo) may reference competitors by name and summarise the landscape, but they must pull facts from the DB at generation time, not duplicate them to disk.
- `concurrentie-analyse/` itself (the private Specter repo) is a fine home for the DB, scripts, and skills — but not for static per-competitor markdown folders.
