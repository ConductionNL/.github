# ADR-144: Draft pull requests run no CI

## Status

Proposed. Numbered after ADR-143 (in flight on feature/ci-pr-light), so the citation key stays unique across the fleet (gate 95). Extends ADR-141 (the thin caller templates) and ADR-142 (the matrix per event).

## Date

2026-12-16

## Context

Ruben, 16 Dec 2026: a draft pull request is work in progress and must not start CI. When it becomes a real pull request, the full CI runs.

Until now a draft ran a quick lane in `quality.yml`: linters, static analysis, unit tests and audits, with a Quality Report that failed on purpose. The other workflows ran in full on drafts. The callers listened to GitHub's default `pull_request` types, so marking a draft ready for review started nothing.

## Decision

1. `quality.yml`: the route job gives a draft `run=false`, the same lane a work-branch push gets. Every job, the Quality Report included, reports skipped. Nothing waits on a pending check and no runner time is spent. The draft state is still read live from the API.
2. The caller template `templates/app-workflows/ci.yml` lists `types: [opened, synchronize, reopened, ready_for_review]`. Leaving draft starts the full run.
3. In the caller, `checks` skips a draft at job level. `quality` and `branch-protection` keep no draft condition there: their reusable workflows skip a draft themselves, so the required checks report skipped rather than pending.
4. Every other reusable workflow an app calls on `pull_request` skips drafts the same way.

## Consequences

- A draft costs no runner minutes. Ready pull requests run exactly as ADR-142 describes.
- A skipped Quality Report passes a ruleset. A caller that does not yet listen to `ready_for_review` keeps that skipped report after "Ready for review" until the next push. So the app callers carry the new trigger before this change reaches them (lane draft-no-ci-apps), and the merge routines merge only on a finished full run.
- The quick lane (`heavy=false`) stays in `quality.yml` with its draft gate, unused, for a later light lane.
