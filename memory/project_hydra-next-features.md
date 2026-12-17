---
name: hydra-next-features
description: Two pipeline extensions identified during Shillinq testing — codebase scanning and bidirectional issue↔spec flow
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

## 1. Codebase-Wide Security & Quality Scanning

Currently review agents only scan PR diffs. Need a mode that scans the entire codebase and creates issues.

**Why:** Post-merge code can accumulate security debt, quality regressions, and patterns that only show up at full-codebase level (e.g., missing CSRF on ALL controllers, not just the new one).

**How to apply:**
- New label: `scan-codebase` on a repo → triggers full codebase review
- Reviewer + Security agents run in "audit mode" (not PR-scoped)
- Findings create GitHub issues with checkboxes:
  - CRITICAL: must fix (blocking)
  - WARNING: should fix (checkbox)
  - SUGGESTION: may fix (checkbox)
- Each issue is self-contained with file, line, description, suggested fix
- Could run on a schedule (weekly) or on-demand

**Implementation:** New cron or skill that launches review containers with `HYDRA_MODE=audit` instead of a PR URL. Agent reads all PHP/JS/Vue files, runs semgrep, posts findings as issues.

## 2. Bidirectional Issue ↔ Spec Flow

Current flow: Spec → Issue → Build → PR → Review → Merge (one direction)
Need: Issue → Spec → Build → PR → Review → Merge (reverse direction)

**Why:** Issues come from many sources — quality scans, bug reports, feature requests, manual observations. These should be able to enter the pipeline and get specs generated, then built automatically.

**How to apply:**
- Label an existing issue with `needs-spec` → Hydra generates a spec from the issue description
- The spec gets written to `openspec/changes/{slug}/`, committed to development
- `hydra.json` links back to the original issue
- Issue gets `ready-to-build` label → normal pipeline takes over
- Original issue tracks completion through the pipeline

**Key difference from current flow:**
- Currently Specter creates the issue AND the spec
- In reverse flow, the issue already exists — Hydra creates the spec from it
- The existing issue becomes the tracking issue (no duplicate)

**Implementation:** New orchestrate mode or cron that finds `needs-spec` issues, runs a spec-generation agent (similar to Specter's `/opsx-new` + `/opsx-ff`), then relabels as `ready-to-build`.
