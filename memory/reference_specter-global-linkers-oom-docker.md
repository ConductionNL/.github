---
name: specter-global-linkers-oom-docker
description: "Specter's global linking scripts (link_external_sources_v2) can OOM WSL and take down the whole Docker daemon; intelligence-db does not auto-restart"
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  hub: dev-environment
  visibility: public
---

2026-07-12: `scripts/link_external_sources_v2.py` (no `--app` scoping — loads ALL ~9.5k stories × ~5.4k sources into memory) ran ~45 min at 80% CPU and then the **entire Docker daemon bounced** (every container "Up 20 seconds", `intelligence-db` gone entirely — it is NOT in the default compose set and has no restart policy). Data survived on the volume.

**Why:** WSL has a 22GB budget ([[wsl-memory-budget-browser-pool]]); the linker + webpack builds + phpunit-in-docker together exceed it.

**How to apply:**
- Restart the DB with `cd concurrentie-analyse && docker compose -f docker-compose.intelligence.yml up -d` (health-check takes ~10s). Verify counts afterwards — writes are committed per batch, so completed research survives.
- Prefer app-scoped scripts (`link_requirements_to_stories.py --app X`, `build_for_app(conn,'X')` driver for `build_canonical_features.py` — its `main()` has a HARDCODED app list that omits newer apps like hermiq).
- Never run the global linker concurrently with heavy builds; run it alone, ideally via the pipeline's container path.
- `build_canonical_features.py` prints a stale "Database: intelligence.db" banner but actually writes to PostgreSQL via db.py (port 5433).
- `openspec validate` CLI (1.2.0): use `openspec validate <change> --type change --strict`; `--change` flag doesn't exist. `openspec archive <change> --yes` for non-interactive. Validator gotcha: the MUST/SHALL check only scans the requirement's first line — front-load "The system MUST …".
