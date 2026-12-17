---
name: github-intelligence-pipeline
description: Full pipeline from competitor GitHub issues to Conduction app specs — scripts, schema, token rotation, DON register sync
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

## Built 2026-04-10

Complete GitHub intelligence pipeline in `concurrentie-analyse/scripts/`:

### Schema (5 new tables)
- `github_organizations` — 251 orgs tracked
- `github_repos` — 30,562 repos, with `track_issues`, `repo_category`, `issues_synced_at`
- `github_issues` — issues with full body, content_hash for change detection, analyzed_at trigger
- `github_issue_comments` — bulk-fetched per repo, content_hash for re-analysis trigger
- `github_issue_features` — links analyzed issues to canonical_features
- `github_repo_apps` — junction: which apps does each repo serve?
- `github_repo_categories` — junction: which software categories does each repo belong to?

### Scripts
- `scripts/github_api.py` — Token rotation client (6 PATs, round-robin, 30K req/hr)
- `scripts/sync/sync_github_orgs.py` — Discover orgs + ALL repos per org
- `scripts/sync/sync_github_issues_v2.py` — Issues + comments, skips PRs/forks/0-issue repos, continuous mode
- `scripts/sync/sync_don_oss_register.py` — Scrapes oss.developer.overheid.nl (2,731 gov repos)
- `scripts/classify_github_repos.py` — Heuristic + LLM (Claude) relevance classification
- `scripts/analyze_github_issues.py` — LLM issue analysis (Claude or Qwen), extracts features
- `scripts/link_github_issues_to_features.py` — Matches to canonical_features OR creates new ones
- `scripts/competitive_gap_analysis.py` — Finds features competitors have that we don't

### Credentials
- `credentials.json` (gitignored) — 6 GitHub PATs for API rotation
- Hydra's `secrets/credentials.json` — Claude OAuth token for work account

### Pipeline order (in pipeline.py)
SYNC: sync_github_orgs → sync_github_issues_v2 → sync_don_oss_register
SCORE: analyze_github_issues (LLM)
LINK: classify_repos → link_requirements → link_external → map_requirements → map_competitors → build_canonical_features (preserves issue/gap features) → link_github_issues_to_features → competitive_gap_analysis

### Key fixes applied
- build_canonical_features.py preserves features from issues/gaps (no longer deletes all)
- 10 pipeline improvements: skip PRs, skip forks, skip 0-issue repos, round-robin tokens, continuous mode, keyword pre-filter before LLM, etc.

### Ecosystem gaps discovered
7 new software categories with no Conduction app: geo-gis (393 repos), identity-auth (168), content-cms (151), monitoring-quality (115), data-platform (114), communication (90), design-ui (67)
