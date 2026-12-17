---
name: product-pages-fleet-rollout
description: "2026-05-13 fleet docs-product-pages-conformance rollout across shillinq, procest, pipelinq, scholiq — canonical layout shipped + deployed"
metadata:
  node_type: memory
  type: project
  originSessionId: 70b26b23-cca7-48b6-92d0-bc3d52140116
  hub: hub_programmes
  visibility: public
---

2026-05-13 fleet rollout: brought four apps' Docusaurus docs sites onto the canonical product-pages layout shipped same-day to [[design-system-product-pages]] (preview/product-pages/ + scripts/build-odf.py).

**Live:** [shillinq.conduction.nl](https://shillinq.conduction.nl/) · [procest.conduction.nl](https://procest.conduction.nl/) · [pipelinq.conduction.nl](https://pipelinq.conduction.nl/) · [scholiq.conduction.nl](https://scholiq.conduction.nl/) — all on canonical structure: `UseCases/ Features/ Integrations/ Technical/ user-guide/`, `installation.md`, Redocusaurus at `/api`, `nl` locale declared (escape hatch applied on scholiq for Docusaurus 3.9.2 SSR race).

PRs (all squash-merged with `--admin` after pilot greenlight, no human review): shillinq#83, procest#443, scholiq#77, pipelinq#357. Tier-3 follow-up issues stay open per app (UseCases/Integrations content, NL translation, OpenAPI spec).

Em-dash damage from upstream prose-fill commits was way worse than the audit estimated: shillinq 147, procest 357, scholiq 74+, pipelinq lower. Mechanical `' — '` → `', '` `Edit replace_all` per file did the job; deeper polish stays as tier:3.

Pattern that worked: opsx-ff → opsx-apply → build → push → admin-squash-merge → deploy-watch → cleanup, per-app in `/.claude/worktrees/{app}-docs-product-pages` off `origin/development`. Pre-flight `git fetch + git log development..origin/development` catches stale-audit findings (preset bumps + tutorial fills landed upstream after the audit ran).

Gotcha: `redocusaurus` must go in `presets:` not `plugins:` on Docusaurus 3.x. The plugin form is missing the `name` property.

Branched-agent caveat: my first parallel dispatch had agents finishing at the `opsx-ff` completion marker instead of running end-to-end. Continuation agents picked up at opsx-apply. Next time, fold the continuation expectation into the initial prompt: "do not stop after any skill invocation; the success message is intermediate, not terminal."
