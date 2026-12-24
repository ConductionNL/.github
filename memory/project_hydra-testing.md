---
name: hydra-testing
description: Complete Hydra pipeline with 20 improvements — testing against Planix, all features implemented
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

## Pipeline Architecture (current)

```
Todo (ready-to-build)
  → In Progress:
    1. Builder (opus) — implement from spec, push branch early
    2. Automated Quality Tests — replicate CI workflow locally
    3. AI Code Review (sonnet) + AI Security Review (sonnet) — parallel
    4. Fix loop: Builder fixes CRITICAL+WARNING (sonnet, max 3 retries)
  → Review (ready-for-review) — human merges (no auto-merge)
```

## Labels (no hydra-* prefix)
ready-to-build, ready-for-code-review, ready-for-security-review, ready-for-review, needs-input, finding

## Model Selection
- Builder build: opus | Builder fix/fix-quality: sonnet | Reviewers: sonnet
- Override: HYDRA_MODEL env var

## Local Dev Commands
```bash
cd hydra
./scripts/prepare-build.sh                                    # Stage claude-code-config
docker build -f images/builder/Dockerfile -t localhost/hydra-builder:test .
docker build -f images/reviewer/Dockerfile -t localhost/hydra-reviewer:test .
docker build -f images/security/Dockerfile -t localhost/hydra-security:test .
HYDRA_IMAGE_PREFIX=localhost/hydra HYDRA_IMAGE_TAG=test \
  ./scripts/orchestrate.sh --issue-url ... --repo-url ... --spec-path ...
```

## Test Results (3 tests against Planix)
- Test 1 (admin-settings-mvp): Build → 3 fixes → both pass → merged
- Test 2 (dashboard-my-work): Build → 3 fixes → escalated
- Test 3 (time-tracking-mvp): Build → quality stage → parallel reviewers → 3 fixes → escalated

## Key Files
- `scripts/orchestrate.sh` — main pipeline orchestrator
- `scripts/run-quality.sh` — automated quality runner (PHPUnit with containerized NC)
- `scripts/lib/board-helpers.sh` — GitHub Projects v2 board operations
- `scripts/lib/pipeline-comment.sh` — pipeline status tracking
- `scripts/lib/entrypoint-common.sh` — shared container functions
- `scripts/prepare-build.sh` — stage claude-code-config for Docker build
- `images/{builder,reviewer,security}/` — 3 container images
- `agents/` — per-agent YAML configs with model selection

## Board
- Project: https://github.com/orgs/ConductionNL/projects/1/views/1 (Open Specs)
- Columns: Proposal → Specs → Design → Tasks → In Progress → Review → Archived

## Known Issues (fixed during testing)
- Verdict format inconsistency → inverted detection (match approve, not every failure)
- Round-based verdict pairing → marker comments
- PR detection matching wrong PR → branch-specific matching
- Quality stage path issues → authenticated clone + pushd/popd
- swap_labels with empty args → handle gracefully
- Builder max_turns too low → 120
- Code reviewer max_turns too low → 50
- gh CLI missing from containers → added to all 3 Dockerfiles
