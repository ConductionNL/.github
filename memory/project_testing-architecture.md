---
name: testing-architecture
description: Playwright + LLM test flows, CI integration, coverage metrics, and seed data for all Conduction apps
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

## Testing Architecture (decided 2024-03-24)

Three-layer testing strategy for all Conduction apps:

### 1. Playwright E2E Tests (automated, CI)
- `playwright.config.ts` at app root with global-setup auth
- `tests/e2e/` — spec files testing real pages and forms
- CI: `enable-playwright: true` in quality.yml, runs parallel to Newman
- Seed command: `php occ app:disable {app} && php occ app:enable {app}` to load schemas
- Coverage threshold: 75% spec-to-test ratio

### 2. LLM Test Flows (agent-driven)
- `tests/flows/` — markdown files describing user journeys
- Used by `/test-app`, persona testers (`/opsx:test-persona-*`)
- Same flows serve both Playwright reference and LLM agents

### 3. Spec-to-Test Coverage
- CI scans `openspec/` for `### REQ-*` requirements
- Counts Playwright `test()` calls in `tests/e2e/`
- Reports coverage ratio; threshold defaults to 75%

**Why:** Apps like Pipelinq/Procest had empty, untestable pages because schemas weren't loaded and no seed data existed. This strategy ensures every feature has testable data and verified UI coverage.

**How to apply:** When implementing features via `/opsx:apply`, always generate both Playwright tests and test flow markdowns. The design phase must include a "Seed Data" section per ADR-016.
